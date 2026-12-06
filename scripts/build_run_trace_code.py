"""Build trace excerpts from seven reviewed source files, without importing them."""
import ast
import hashlib
import json
from pathlib import Path

FILES = ('ai_investigation.py','investigative_queries.py','query_sql.py','query_dax.py',
         'delivery_evaluator.py','adapters/reasoning_anthropic.py','conclusion_contract.py')
PREFIX = 'scripts/investigator/'
# Function + statement anchors; line numbers are always derived from the AST.
ANCHORS = {
 'loop': ('ai_investigation.py','run','self.presentation.complete'),
 'tools': ('ai_investigation.py','run',"b.get('type')=='tool_use'"),
 'request': ('adapters/reasoning_anthropic.py','complete',"body={'model'"),
 'authorize': ('adapters/reasoning_anthropic.py','authorize_body',"REASONING_ENDPOINT"),
 'shape': ('ai_investigation.py','_dispatch',"'tool_schema'"),
 'path': ('investigative_queries.py','_run','LAYER_OUTSIDE_TICKET_PATH'),
 'sql': ('query_sql.py','compile_query',"statements=parse"),
 'sql_objects': ('query_sql.py','compile_query','SQL_OBJECT_UNAVAILABLE'),
 'sql_cap': ('query_sql.py','compile_query',"qualified.set('limit'"),
 'dax': ('query_dax.py','compile_query','parser=Parser'),
 'dax_cap': ('query_dax.py','compile_query',"'EVALUATE TOPN('"),
 'reserve': ('investigative_queries.py','_run','self.reserve('),
 'execute': ('investigative_queries.py','_run','self.execute('),
 'save': ('investigative_queries.py','_run',"'QUERY_RESULT'"),
 'result': ('ai_investigation.py','run',"'tool_result'"),
 'draft': ('ai_investigation.py','_dispatch','UNKNOWN_EVIDENCE_REFERENCE'),
 'repair': ('ai_investigation.py','run','repair_context'),
 'evaluator': ('ai_investigation.py','evaluate_draft','evaluate'),
 'evaluator_policy': ('delivery_evaluator.py','evaluate',"blocking=['question']"),
 'contract': ('conclusion_contract.py','validate','def validate'),
}

CAPTIONS={'loop':'Call the model with the current case.','tools':'Extract the requested tool calls.','request':'Build the model API request.','authorize':'Authorize the model endpoint and request shape.','shape':'Validate the tool arguments.','path':'Check the admitted layer, dialect and purpose.','sql':'Parse and validate read-only SQL.','sql_objects':'Bind objects to the estate catalog.','sql_cap':'Apply the bounded SQL result limit.','dax':'Parse DAX and bind model references.','dax_cap':'Apply the DAX result limit.','reserve':'Reserve the physical read budget.','execute':'Execute the validated read.','save':'Save the query result as evidence.','result':'Return tool feedback to the model.','draft':'Validate the proposed finding and citations.','repair':'Return the rejected draft and repair context.','evaluator':'Ask the evaluator to review the draft.','evaluator_policy':'Separate blocking failures from warnings.','contract':'Validate the answer contract.'}

def build(root, commit):
 root=Path(root);sources={f:(root/PREFIX/f).read_text(encoding='utf-8-sig') for f in FILES}
 excerpts={}
 for key,(file,function,pattern) in ANCHORS.items():
  source=sources[file];lines=source.splitlines();tree=ast.parse(source)
  matches=[n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==function]
  hits=[(fn,i+1) for fn in matches for i in range(fn.lineno-1,fn.end_lineno) if pattern in lines[i]]
  if not hits:raise ValueError('TRACE_ANCHOR_MISSING:'+key)
  fn,line=hits[0];start=max(fn.lineno,line-3);end=min(fn.end_lineno,line+12)
  excerpts[key]={'caption':CAPTIONS[key],'file':PREFIX+file,'function':function,'start':start,'end':end,'highlight':[line],
    'source':'\n'.join(lines[start-1:end]),'commit':commit,
    'url':f'https://github.com/bcsnpc/data-investigation-agent/blob/{commit}/{PREFIX}{file}#L{start}-L{end}'}
 return {'commit':commit,'files':{PREFIX+f:hashlib.sha256(s.encode()).hexdigest() for f,s in sources.items()},'excerpts':excerpts}

if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 manifest=json.loads((root/'image-source-manifest.json').read_bytes())
 (root/'run-trace-code.json').write_text(json.dumps(build(root,manifest['engine_revision'])),encoding='utf8')
