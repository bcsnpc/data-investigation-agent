"""Offline card designer fixtures from saved cases; never a runner."""
import argparse,json,sys,re
from pathlib import Path
from service import render
from replay_cards import visible
import ux

def main():
 p=argparse.ArgumentParser();p.add_argument('--cases',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
 cases=[];count=0
 manifest_path=a.cases.parent/'manifest.json';m=json.loads(manifest_path.read_bytes());projections=json.loads(Path(m['presentation_file']['path']).read_bytes())['recordings'];mapped={}
 for name in m['recordings']:
  rec=json.loads(Path(name).read_bytes())
  if rec.get('sha256') in projections:mapped[rec['live_case_id']]=projections[rec['sha256']]
 for f in a.cases.glob('*.json'):
  r=json.loads(f.read_bytes())
  if not r.get('result'):continue
  state=dict(case_id=r.get('id',r.get('live_case_id','saved')),mode='REPLAY',saved_date=r.get('started_at','date unavailable'),progress=r.get('progress',[]),status='COMPLETED',ticket=r.get('request',{}))
  c=render(state,r['result'],'https://portal.example');v=visible(c)
  assert not re.search(r'[{}]|\b(?:native|query|case-evidence):|\b(?=[a-f0-9]*[a-f])[a-f0-9]{9,}\b|=\s*(?:true|false)',v,re.I),f.name
  assert len(json.dumps(c).encode())<24000
  count+=1
 gallery=[]
 for label,ident in [('coastal','e98bbd36063c470498dc7b4054306965'),('8765','aec5867db750412da53a6f0ce704e979')]:
  r=json.loads((a.cases/(ident+'.json')).read_bytes());ticket=r['request']['text'];result=r['result']
  if ident in mapped:result['display']=mapped[ident]
  state=dict(case_id=ident,mode='REPLAY',saved_date=r['started_at'],ticket=r['request'],progress=r.get('progress',[]),display=result.get('display',{}),status='COMPLETED')
  question=dict(id='display-test',text='Which report do you mean?',fields=[dict(field='report',choices=[dict(id='ui-fixture',name='Inventory Health',detail='Display test only; not a live clarification')])])
  queries=result.get('display',{}).get('queries',[])[:2]
  progress=dict(state,status='RUNNING',progress=[dict(phase='Query',layer=q.get('layer'),label=q.get('purpose','Read-only check')) for q in queries],display=dict(state['display'],queries=queries,definitions=[]))
  for name,c in [('welcome',ux.help_card(True)),('help',ux.help_card()),('confirm',ux.confirm(ticket,'display-test')),('progress',render(progress,None,'https://portal.example')),('askback',render(dict(state,status='CLARIFYING',question=question),None,'https://portal.example')),('final',render(state,result,'https://portal.example'))]:
   gallery.append(dict(name=label+'-'+name,card=c));(a.output/(label+'-'+name+'.json')).write_text(json.dumps(c,indent=2),encoding='utf8')
 (a.output/'cards.js').write_text('const cards='+json.dumps(gallery)+';',encoding='utf8')
 (a.output/'checks.json').write_text(json.dumps(dict(saved_case_cards=count,model_calls=0,askback='Display fixtures, not live runs'),indent=2))
 print(count,'saved case and recording projections passed')
if __name__=='__main__':main()
