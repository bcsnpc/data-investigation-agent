"""Build exact source excerpts from a recorded image/commit association, offline."""
import ast
import json
import subprocess
from pathlib import Path


def build(record_path, output):
    record=json.loads(Path(record_path).read_text(encoding='utf8'))
    commit=record['preflight']['image_source']; image=record['worker_image']
    events={}
    names=('REASONING_REQUEST','REASONING_RESPONSE','DEMO_EVIDENCE_READ','QUERY_DISPATCH','QUERY_RESULT',
           'DELIVERY_EVALUATION_CLASSIFIED','DEMO_INTAKE','GUIDED_INTAKE_ADMISSION','GUIDED_TEXT_CHECKED','GUIDED_TEXT_RESPONSE')
    files=subprocess.check_output(['git','grep','-l','-E','|'.join(names),commit,'--','scripts/*.py','scripts/**/*.py'],text=True).splitlines()
    for file in files:
        file=file.removeprefix(commit+':')
        if not file.endswith('.py') or Path(file).name.startswith('test_'):continue
        source=subprocess.check_output(['git','show',commit+':'+file]).decode('utf-8-sig');lines=source.splitlines()
        if not any(n in source for n in names):continue
        tree=ast.parse(source)
        for node in ast.walk(tree):
            if not isinstance(node,ast.Constant) or node.value not in names:continue
            # Only the actual event emission dictionary, not a consumer's comparison.
            parents=[n for n in ast.walk(tree) if isinstance(n,ast.Dict) and node in n.values and
                     any(isinstance(k,ast.Constant) and k.value=='event' and v is node for k,v in zip(n.keys,n.values))]
            if not parents:continue
            funcs=[n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.lineno<=node.lineno<=n.end_lineno]
            if not funcs:continue
            fn=min(funcs,key=lambda n:n.end_lineno-n.lineno)
            start=max(fn.lineno,node.lineno-12);end=min(fn.end_lineno,start+29)
            event_key=node.value
            if node.value in ('REASONING_REQUEST','REASONING_RESPONSE'):
                # Multiple adapters emit these names. Never select an adapter
                # merely because its filename sorted last.
                provider=Path(file).stem.removeprefix('reasoning_')
                if provider not in ('anthropic','bedrock','nvidia','openai'):continue
                event_key+=':'+provider
            events[event_key]={'file':file,'function':fn.name,'start':start,'end':end,
                 'source':'\n'.join(lines[start-1:end]),'commit':commit,
                 'url':f'https://github.com/bcsnpc/data-investigation-agent/blob/{commit}/{file}#L{start}-L{end}'}
    references=[]
    for file,function in [('scripts/cloud_guided_investigator.py','ai_configuration'),
                          ('scripts/investigator/ai_investigation.py','toolbox'),
                          ('scripts/investigator/ai_investigation.py','dispatch'),
                          ('scripts/investigator/ai_investigation.py','repair_delivery'),
                          ('scripts/investigator/ai_investigation.py','evaluate_draft'),
                          ('scripts/investigator/investigative_queries.py','validate'),
                          ('scripts/investigator/live_gateway.py','validate_sql'),
                          ('scripts/investigator/live_gateway.py','validate_dax'),
                          ('scripts/investigator/live_gateway.py','sql')]:
        source=subprocess.check_output(['git','show',commit+':'+file]).decode('utf-8-sig');lines=source.splitlines()
        fn=next(n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef) and n.name==function)
        start=fn.lineno;end=min(fn.end_lineno,start+29)
        references.append({'file':file,'function':function,'start':start,'end':end,'source':'\n'.join(lines[start-1:end]),
                           'commit':commit,'url':f'https://github.com/bcsnpc/data-investigation-agent/blob/{commit}/{file}#L{start}-L{end}'})
    Path(output).write_text(json.dumps({image:{'commit':commit,'build_record':record_path,'events':events,'references':references}},indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    build('docs/saved-delivery-deployment-verification.json','apps/demo-kit/inspector-code.json')
