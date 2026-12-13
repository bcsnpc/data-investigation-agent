"""Offline replay of saved demo evidence and delivery contracts; never dispatches."""
import json,hashlib,subprocess,types
from copy import deepcopy
from pathlib import Path
from investigator.demo_service import present
from investigator.terminal_findings import attach
from investigator.guided_text_resolver import comparison_proposal
from investigator.conclusion_contract import validate

root=Path('.local/demo-kit');out=root/'fixes';out.mkdir(exist_ok=True)
baseline=types.ModuleType('investigator._demo_baseline_contract');exec(subprocess.check_output(['git','show','c99d67af:scripts/investigator/conclusion_contract.py']),baseline.__dict__)
results=[];hashes={}
for path in sorted((root/'native').glob('*.jsonl')):
 if len(path.stem)!=32:continue
 raw=path.read_bytes();hashes[str(path)]=hashlib.sha256(raw).hexdigest()
 events=[json.loads(x) for x in raw.splitlines()]
 for event in events:
  if event.get('event')!='OUTCOME':continue
  original=event['value']['result'];body=original.get('result',original);case=body.get('case')
  if not case:continue
  rewritten=attach(body,queries=case.get('queries',[]),context=case.get('context',{}))
  before=present(original)['verdict'];after=present(rewritten)['verdict']
  assert before==after,(path,before,after)
  # Recheck the actual saved conclusion against code, not a replacement LLM answer.
  contract='NOT_PRESENT'
  if body.get('conclusion') and case.get('context',{}).get('conclusion_contract')=='question-first-v1':
   def check(fn):
    try:fn(body['conclusion'],case);return 'PASS'
    except ValueError as error:return 'EXISTING_REJECTION:'+str(error)
   previous=check(baseline.validate);contract=check(validate);assert previous==contract,(path,previous,contract)
  results.append({'attempt':path.stem,'before':before,'after':after,'saved_conclusion_contract':contract,'queries':len(case.get('queries',[]))})
for name,sha in hashes.items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
f=json.loads(Path('scripts/fixtures/demo-fixes-filtered-trace.json').read_bytes());source=f['intake']['source'];intake=comparison_proposal(source['text'],{'proposal':f['intake'],'figure_mentions':source['figure_mentions']})
draft=deepcopy(f['draft']);draft['evidence_ids']=draft['checked']
validate(draft,{'intake':intake,'context':f['context'],'queries':f['queries']})
report={'status':'PASS','estate_reads':0,'model_calls':0,'saved_outcomes_replayed':len(results),'classification_regressions':0,'saved_files_unchanged':True,'results':results,'counterfactual_saved_first_draft':{'original_final':'UNRESOLVED','saved_first_draft':'DEVIATION','fixed_contract':'ACCEPTED','note':'Revalidates the recorded draft, not a new live answer or quality score.'}}
(out/'offline-replay.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items()if k!='results'}))
