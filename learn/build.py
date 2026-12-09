"""Build Markdown lessons and one offline HTML file from pinned source."""
import ast,hashlib,html,json,math,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'learn'))
from course import MODULES,PATHS,PIN
from teaching import DETAILS,SCENARIOS
from plain_course import LESSONS
BASE='https://github.com/bcsnpc/data-investigation-agent/blob/'+PIN+'/'
L=ROOT/'learn';cache={}
def source(file):
    if file not in cache:cache[file]=subprocess.check_output(['git','show',PIN+':'+file],cwd=ROOT).decode('utf-8-sig')
    return cache[file]
def excerpt(file,symbol):
    s=source(file);nodes=ast.parse(s).body
    for part in symbol.split('.'):
        n=next(n for n in nodes if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name==part);nodes=n.body
    lines=s.splitlines();end=min(n.end_lineno,n.lineno+44);code='\n'.join(lines[n.lineno-1:end]);notes=[]
    for x in ast.walk(n):
        if not hasattr(x,'lineno') or x.lineno>end:continue
        if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)):note='Defines '+x.name+'; the caller supplies its parameters. Indentation delimits the function body.'
        elif isinstance(x,ast.If):note='Tests '+ast.unparse(x.test)+'. A true condition enters the indented block; inspect its return or exception before interpreting the outcome.'
        elif isinstance(x,ast.Raise):note='Raises '+(ast.unparse(x.exc) if x.exc else 'the current exception')+'. The caller must handle this failure; this is not a successful result.'
        elif isinstance(x,ast.Return):note='Returns '+(ast.unparse(x.value) if x.value else 'None')+' to the caller, ending this invocation.'
        elif isinstance(x,ast.For):note='Iterates over '+ast.unparse(x.iter)+', binding each item to '+ast.unparse(x.target)+'. A Python loop is not by itself an AI call.'
        else:continue
        if x.lineno not in [a['line'] for a in notes]:notes.append({'line':x.lineno,'note':note})
        if len(notes)==5:break
    return dict(file=file,symbol=symbol,start=n.lineno,end=end,function_end=n.end_lineno,text=code,notes=notes,url=BASE+file+'#L'+str(n.lineno),sha256=hashlib.sha256(code.encode()).hexdigest())
def group(file):
    f=file.lower()
    for terms,num in [(['test_','/tests/'],16),(['grade','rubric','fixture','round','evaluation'],17),(['teams','servicenow','portal','demo_service','demo_cloud_auth'],3),(['admission','budget','usage_policy','spend'],4),(['estate_config','estate_manifest','/estates/'],12),(['scan','catalog','lineage','discovery'],11),(['evidence','citation','reference','coverage'],9),(['delivery','evaluator','conclusion','repair'],10),(['resolver','intake','screenshot','routing'],7),(['reasoning','provider','anthropic','prompt'],6),(['query','gateway','xmla','sql','dax','reader'],8),(['replay','inspector','history','capture'],15),(['security','guard','redact','permission'],13),(['cloud','deploy','docker','infra/','managed_identity'],2),(['investigat','pause','orchestrat'],5)]:
        if any(t in f for t in terms):return num
    return 1
def inventory():
    inv=json.loads((L/'data/inventory.json').read_text(encoding='utf-8-sig'));by={i:[] for i in range(1,18)}
    for r in inv['files']:
        r['purpose']=r['doc'].split('\n')[0] if r['doc'] else ('Declares '+', '.join(r['symbols'][:5])+'.' if r['symbols'] else 'Artifact '+Path(r['file']).name+'; purpose inferred from its path, detailed behavior unverified.')
        by[group(r['file'])].append(r)
    lines=['# Repository inventory',f'Pinned commit: `{PIN}`. {len(inv["files"])} tracked files in scripts, apps and infra.','Grouping is a teaching index, not a runtime graph. Descriptions use module docstrings or declared symbols; path-only inferences are labelled. Historical helpers remain indexed, not executed.']
    for i,rows in by.items():
        lines+=['\n## '+str(i)+'. '+MODULES[i-1][1],'']
        lines+=['- ['+r['file']+']('+BASE+r['file']+') — '+r['purpose']+' **'+r['status']+'.**' for r in rows]
    (L/'inventory.md').write_text('\n'.join(lines),encoding='utf-8');return inv
def inline(s):
    s=html.escape(s);s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s);s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',s)
def markdown(text):
    out=[];lines=text.splitlines();i=0
    while i<len(lines):
        line=lines[i]
        if line.startswith('```'):
            lang=line[3:];block=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):block.append(lines[i]);i+=1
            copy='<button class="copy" type="button">Copy command</button>' if lang=='powershell' else ''
            if lang=='mermaid':
                labels=re.findall(r'\["([^"]+)"\]','\n'.join(block))
                out.append('<figure aria-label="Boundary flow"><div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">'+' <span aria-hidden="true">→</span> '.join('<span class="notice">'+html.escape(t)+'</span>' for t in labels)+'</div><details><summary>Mermaid source</summary><pre>'+html.escape('\n'.join(block))+'</pre></details></figure>')
            else:out.append('<div class="codewrap">'+copy+'<pre class="'+lang+'"><code>'+html.escape('\n'.join(block))+'</code></pre></div>')
        elif line.startswith('#'):
            n=len(line)-len(line.lstrip('#'));title=line[n:].strip();anchor=re.sub('[^a-z0-9]+','-',title.lower()).strip('-');out.append(f'<h{n} id="{anchor}">'+inline(title)+f'</h{n}>')
        elif line.startswith('- '):out.append('<p class="bullet">• '+inline(line[2:])+'</p>')
        elif line.strip():out.append('<p>'+inline(line)+'</p>')
        i+=1
    return '\n'.join(out)
def main():
    b=json.loads((L/'data/boundaries.json').read_text(encoding='utf-8-sig'));nodes={n['id']:n for n in b['nodes']};inv=inventory()
    normal={r['id']:r for r in json.loads((L/'data/lab-results.json').read_text(encoding='utf-8-sig'))['labs']};exercises={r['id']:r for r in json.loads((L/'data/exercise-results.json').read_text(encoding='utf-8-sig'))['labs']}
    units=[];excerpts=[];modules=[]
    for mi,(path,title,concept,items) in enumerate(MODULES,1):
        plain_module,example,plain_units=LESSONS[mi-1]
        module=dict(id=mi,path=path,title=plain_module,units=[],quiz=[])
        for ui,(boundary,unit_title,selector) in enumerate(items,1):
            identity=f'{mi:02d}_{ui:02d}';node=nodes[boundary];ref=next(r for r in node['code_refs'] if r['file'].endswith('.py'));code=excerpt(ref['file'],ref['symbol']);excerpts.append({'unit':identity,**code})
            lab=normal[identity];exercise=exercises[identity];assert lab['status']==exercise['status']=='PASS'
            command=f'.local\\llm-env\\Scripts\\python.exe -B learn/labs/{identity}.py';test_source=''
            if not selector.startswith('@'):
                parts=selector.split('.');test_code=excerpt('scripts/'+parts[0]+'.py','.'.join(parts[1:]));excerpts.append({'unit':identity+'-lab',**test_code})
                test_source='Read the [exact assertion and fixtures]('+test_code['url']+'). Negative cases assert refusal; they therefore count as a passing lab.'
            notes='\n'.join('- **Line '+str(n['line'])+':** '+n['note'] for n in code['notes'])
            explanation=concept+'\n\n'+node['description']+'\n\nThe caller supplies '+', '.join(node['inputs'])+'. The declared output is '+', '.join(node['outputs'])+'. Trace these values before following the callers. Source-level placement: '+node['where']+'. See [Azure deployment snapshot](../deployment.md) for dated live readback and remaining verification gaps.'
            guards='; '.join(node['guardrails']) or 'No independent guard is declared here; callers and downstream consumers apply their own checks.'
            text=f'# {unit_title}\n\n## Objectives\n- Identify the caller, input and output of `{ref["symbol"]}`.\n- Explain the distinction between this code boundary and an external service.\n- Run the assertion and explain what its negative control proves.\n\n## Understand\n{explanation}\n\n## Follow the boundary\nConstraints: {guards}\n\nA successful mocked call does not verify live credentials, model accuracy or current totals. A configured route is not an observed permission grant. See the [boundary index](../boundaries.md) for connected tools and failure edges.\n\n## Real code\n[{ref["file"]} — {ref["symbol"]}]({code["url"]})\n\nExact lines {code["start"]}–{code["end"]} at `{PIN}`. '+('The remainder of this function is behind the source link.' if code['end']<code['function_end'] else 'This is the complete function.')+'\n\n```python\n'+code['text']+'\n```\n\n### Key lines\n'+notes+'\n\n## Try it\nRun from the repository root. The helper imports real production code with in-memory or recorded ports. It does not start Azure, a ticket or a provider request.\n\n```powershell\n'+command+'\n```\n\n'+test_source+'\n\nMeasured runtime in the batch: '+str(lab['seconds'])+' seconds; fresh-process startup can take longer.\n\n### Captured expected output\n```text\n'+lab['output'].rstrip()+'\n```\n\n## Change and observe\nRun the companion negative control. It changes scope, mode or proposed operation in an existing real assertion, or inserts a rejected action into recorded lab responses. Compare the assertion name with the normal lab. Refusal is an expected outcome. No production file is edited.\n\n```powershell\n'+command+' --exercise\n```\n\n```text\n'+exercise['output'].rstrip()+'\n```\n\n## If someone asks\n**Where does this behavior live?** In `'+ref['file']+'`, at `'+ref['symbol']+'`; this is pinned code, not a rewritten sketch.\n\n**What does the lab establish?** The named assertions passed with controlled ports. It does not establish current deployment state or arbitrary ticket accuracy.\n\n**What should I inspect if it fails?** Check source and dependency versions, then the traceback and assertion. Never disable a guard or enable live access to make an offline lab pass.\n\n## Key terms\n[Boundary](../glossary.md#boundary) · [Evidence](../glossary.md#evidence) · [Replay](../glossary.md#replay) · [Mock](../glossary.md#mock) · [Pinned commit](../glossary.md#pinned-commit)\n'
            detail,q1,a1,q2,a2=DETAILS[mi]
            text=text.replace('## Follow the boundary',detail+'\n\n## Follow the boundary',1)
            if ui==1:
                diagram='```mermaid\nflowchart LR\n  A["Caller input"] --> B["'+node['title'].replace('"','')+'"] --> C["Validated result or explicit refusal"]\n```\n\n'
                text=text.replace('## Real code',diagram+'## Real code',1)
            qa_start=text.index('**What does the lab establish?**');qa_end=text.index('## Key terms')
            text=text[:qa_start]+'**'+q1+'** '+a1+'\n\n**'+q2+'** '+a2+'\n\n'+text[qa_end:]
            minutes=max(4,math.ceil(len(re.findall(r'\w+',text))/200+len(code['text'].splitlines())/35+(lab['seconds']+exercise['seconds'])/60+2))
            text=text.replace('## Objectives',f'Estimated time: {minutes} minutes, including slower code reading and two minutes to inspect the exercise.\n\n## Objectives',1)
            (L/'units'/f'{identity}.md').write_text(text,encoding='utf-8')
            rendered=markdown((L/'units'/f'{identity}.md').read_text(encoding='utf-8'))
            highlighted='<div class="codewrap"><pre class="source"><code>'+''.join('<span class="line '+('highlight' if num in [n['line'] for n in code['notes']] else '')+'"><span class="ln">'+str(num)+'</span>'+html.escape(line)+'\n</span>' for num,line in enumerate(code['text'].splitlines(),code['start']))+'</code></pre></div>'
            rendered=rendered.replace('<div class="codewrap"><pre class="python"><code>'+html.escape(code['text'])+'</code></pre></div>',highlighted,1)
            plain_title,plain_explanation=plain_units[ui-1]
            following=plain_units[ui][0] if ui<4 else (LESSONS[mi][0] if mi<17 else 'You have reached the end. Revisit any lesson when you need it.')
            say=' '.join(re.split(r'(?<=[.!?]) +',plain_explanation)[:2])
            short=f'# {plain_title}\n\n## What this step does\n{plain_explanation}\n\n## Picture it\n{example} This lesson explains one part of how DIA handles that situation; it is an illustration, not a new live result.\n\n## How to explain it to someone\n{say}\n\n## What comes next\n{following}. Use Next below to continue. You do not need to read the code to move on.\n'
            if identity=='17_04':short=short.replace('You have reached the end. Revisit any lesson when you need it.. Use Next below to continue. You do not need to read the code to move on.', 'You have reached the end. Revisit any lesson when you need it, or open the optional code when you are ready.')
            if identity=='01_01':short=short.replace('## What this step does','Follow the lessons in order using Next. There is one course. Each page is a short explanation; code and exercises are optional. The Where DIA runs reference is for looking up hosting details, not a second version to study.\n\n## What this step does',1)
            technical=rendered.replace('<h1 ', '<h2 ',1).replace('</h1>','</h2>',1)
            rendered=markdown(short)+'<details class="technical"><summary>Optional: see the code and try it on your laptop</summary><p>These are the detailed source notes. To run the exercise, open PowerShell on your laptop and first enter <code>cd C:\\temp\\dia-r26-build</code>. Then use Copy command in Try it. A PASS means this recorded test passed; it does not start a live investigation.</p>'+technical+'</details>'
            text=short+'\n## Optional technical reference and laptop exercise\n'+text
            (L/'units'/f'{identity}.md').write_text(text,encoding='utf-8')
            unit_title=plain_title
            minutes=max(1,math.ceil(len(short.split())/180))
            unit=dict(id=identity,module=mi,path=path,title=unit_title,minutes=minutes,html=rendered,text=text,lab_seconds=lab['seconds'],source=ref['file']);units.append(unit);module['units'].append(identity)
            module['quiz'].append(dict(question='What is the main point of "'+plain_title+'"?',options=[plain_explanation.split('. ')[0]+'.','This step can change business data whenever it finds a problem.','A successful local exercise proves every live connection works.','A missing result should always be treated as zero.'],answer=0,explanation=plain_explanation))
        module['quiz'].append(dict(question='Which explanation best fits "'+plain_module+'"?',options=[plain_units[0][1],'DIA can skip its checks if the question sounds familiar.','Every completed worker run proves its answer is correct.','A saved result proves the data is still the same today.'],answer=0,explanation=plain_units[0][1]))
        for qi,q in enumerate(module['quiz']):
            rotation=(mi+qi)%4;q['options']=q['options'][rotation:]+q['options'][:rotation];q['answer']=(-rotation)%4
        module['minutes']=sum(u['minutes'] for u in units if u['module']==mi);modules.append(module)
    data=dict(deployment=markdown((L/'deployment-intro.md').read_text(encoding='utf-8'))+'<details class="technical"><summary>Optional: exact Azure names, versions and audit evidence</summary>'+markdown((L/'deployment.md').read_text(encoding='utf-8'))+'</details>',pin=PIN,paths=['Start here','Follow a question','Understand the data setup','Handle problems and explain results'],modules=modules,units=units,glossary=markdown((L/'glossary.md').read_text(encoding='utf-8-sig')),boundaries=markdown((L/'boundaries.md').read_text(encoding='utf-8-sig')),optional=markdown((L/'optional-labs.md').read_text(encoding='utf-8-sig')),total_minutes=sum(u['minutes'] for u in units))
    (L/'data/excerpts.json').write_text(json.dumps(excerpts,indent=2),encoding='utf-8');(L/'data/course.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    direct={e['file'] for e in excerpts};covered=[r for r in inv['files'] if r['file'] in direct]
    (L/'coverage.md').write_text('# Coverage and limits\n\n'+f'{len(covered)}/{len(inv["files"])} files ({len(covered)/len(inv["files"])*100:.2f}%) have an exact unit source or lab-assertion reference. All files are indexed. Indexing is not a claim that every file is taught.\n\n## Not directly walked through\n\n'+'\n'.join('- `'+r['file']+'`: '+('historical/fixture/test support; not a separate current-runtime lesson' if any(t in r['status'] for t in ['historical','fixture']) else 'supporting artifact indexed; detailed behavior and current use unverified') for r in inv['files'] if r['file'] not in direct)+'\n',encoding='utf-8')
    (L/'site/dia-learn.html').write_text((L/'site/template.html').read_text(encoding='utf-8').replace('/*COURSE_DATA*/',json.dumps(data,ensure_ascii=True).replace('<','\\u003c')),encoding='utf-8')
    (L/'data/source-hashes.json').write_text(json.dumps({f:hashlib.sha256(source(f).encode()).hexdigest() for f in cache},indent=2))
    print(json.dumps(dict(pin=PIN,units=len(units),minutes=data['total_minutes'],direct_files=len(covered),inventory=len(inv['files']))))
if __name__=='__main__':main()
