"""Authenticated, read-only run trace projection. No model or estate clients."""
import difflib
import json
import re
from datetime import datetime
from .demo_inspector import sealed_records

SECRET_KEY=re.compile(r'(?i)^(?:authorization|password|api.?key|client.?secret|access.?token|refresh.?token|connection.?string|signature|thinking)$')
SECRET_TEXT=re.compile(r'(?i)(?:Bearer\s+\S+|sk-ant-[\w-]+|\beyJ[\w-]+\.[\w-]+\.[\w-]+|(?:password|pwd|AccountKey|client_secret)\s*[=:]\s*[^\s;,]+|(?:Server|Data Source)\s*=\s*[^\n]+|https?://[^\s]*\?[^\s]+)')

def scrub(value):
 """Apply to every view, including Raw. Result rows are bounded before export."""
 if isinstance(value,str):
  if value.lstrip().startswith(('{','[')):
   try:return json.dumps(scrub(json.loads(value)),ensure_ascii=False)
   except (ValueError,RecursionError):pass
  from .planner_recording import _safe
  value=SECRET_TEXT.sub('[redacted]',value)
  try:_safe(value.encode())
  except ValueError:return '[withheld by secret protection]'
  return value
 if isinstance(value,list):return [scrub(v) for v in value if not isinstance(v,dict) or v.get('type') not in ('thinking','redacted_thinking')]
 if isinstance(value,dict):
  out={}
  for key,v in value.items():
   if SECRET_KEY.fullmatch(str(key)):continue
   if key=='rows' and isinstance(v,list):out['rows_total']=len(v);v=v[:5]
   out[str(key)]=scrub(v)
  return out
 return value if value is None or isinstance(value,(int,float,bool)) else None

def message_diff(previous,current):
 i=0
 while i<min(len(previous),len(current)) and previous[i]==current[i]:i+=1
 return {'earlier_count':i,'new':current[i:],'prefix_changed':i<len(previous)}

def pairs(messages,response):
 results={}
 for message in messages:
  content=message.get('content',[])
  if isinstance(content,list):
   for block in content:
    if isinstance(block,dict) and block.get('type')=='tool_result':results[block.get('tool_use_id')]=block
 return [{'call':b,'result':results.get(b.get('id'))} for b in response.get('content',[]) if isinstance(b,dict) and b.get('type')=='tool_use']

def query_diff(proposed,executed):
 return [{'kind':kind,'before':proposed[a:b],'after':executed[c:d]} for kind,a,b,c,d in difflib.SequenceMatcher(None,proposed or '',executed or '').get_opcodes()]

GATES=('Shape','Ticket path, dialect and purpose','Grammar','Objects in estate graph','Row cap','Budget reservation','Read-only execution and response bounds','Evidence saved or reused')

def gates(query,error_map):
 successful=query.get('status')=='SUCCEEDED'
 reasons=[query.get(k) for k in ('error','reason','failure_class','error_type')]
 match=next(((reason,gate) for reason in reasons if reason for error,gate in error_map.items() if str(reason).startswith(error)),None)
 reason=match[0] if match else next((r for r in reasons if r),None)
 failure=match[1] if match else None
 if query.get('native_dispatched') is True and not successful:failure=7
 return [{'name':name,'status':('reused' if query.get('cached') and i==8 else 'not run (cache hit)' if query.get('cached') and i in (6,7) else 'passed' if successful else 'failed' if failure==i else 'passed' if failure and i<failure else 'not run' if failure else 'not recorded'),
          'reason':reason if failure==i else None,'inferred':bool(successful or failure)} for i,name in enumerate(GATES,1)]

def audit_steps(records):
 """Legacy WORKER_* hooks already in the capture: retain order, not guessed time."""
 out=[];turn=None;role=None;call=None
 direct={'WORKER_TURN_START':'turn_start','WORKER_TURN_END':'turn_end','WORKER_STAGE_START':'stage_start',
         'WORKER_STAGE_END':'stage_end','WORKER_QUERY':'query','WORKER_LINEAGE':'lineage','WORKER_REPAIR':'repair','WORKER_CHECK':'check'}
 for ordinal,r in enumerate(records):
  v=r.get('value',{});name=v.get('event');e=None
  if name=='WORKER_TURN_START':turn=v.get('turn')
  if name=='WORKER_MODEL_START':role=v.get('role');e={**v,'event':'role_start'}
  elif name=='WORKER_MODEL_END':
   if call is not None:out.append({**v,'event':'model_end','call_id':call,'sequence':ordinal,'turn':turn})
   e={**v,'event':'role_end'}
  elif name=='REASONING_REQUEST':call=str(v.get('reservation'));e={'event':'model_start','call_id':call,'role':role}
  elif name in direct:e={**v,'event':direct[name]}
  elif name=='DELIVERY_EVALUATION_CLASSIFIED':
   for check,value in v.get('checks',{}).items():
    if isinstance(value,dict):out.append({'sequence':ordinal,'event':'check','role':'evaluator','turn':turn,
      'check':check,'status':'PASS' if value.get('passed') else 'FAIL','reason':value.get('reason'),
      'blocking':check in v.get('blocking_failures',[]),'details':value})
  if e:
   e.update(sequence=ordinal,turn=e.get('turn',turn))
   if name=='WORKER_CHECK':e.update(status='PASS' if v.get('passed') else 'FAIL',name=v.get('check'))
   if name=='WORKER_QUERY':e['target']=', '.join(v.get('target_names',[]))
   out.append(e)
 return out

def project(records, *, run=None, ticket=None, code_index=None, error_map=None):
 run=run or {};code_index=code_index or {};error_map=error_map or {}
 steps=[];events=[];requests={};responses={};queries={};final={};all_messages=[];evaluations=[];packets=[];pending_packet={}
 for record in records:
  v=record.get('value',{})
  if record.get('kind')=='worker-step-events':events.extend(v.get('events',[]))
  if record.get('kind')=='worker-code-index':code_index=v
  if record.get('kind') in ('guided-investigator-result','result'):final=v
  event=v.get('event')
  if event=='REASONING_REQUEST':
   key=str(v.get('reservation'));body=v.get('body',{});requests[key]=body;all_messages.extend(body.get('messages',[]))
   packet={'key':key,'request':body,'response':{}};packets.append(packet);pending_packet[key]=packet
  if event=='REASONING_RESPONSE':
   key=str(v.get('reservation'));response=v.get('response',v.get('body',{}));responses[key]=response
   if key in pending_packet:pending_packet[key]['response']=response
  if event=='DELIVERY_EVALUATION_CLASSIFIED':
   evaluations.extend({'name':k,'value':v,'blocking':k in record['value'].get('blocking_failures',[])} for k,v in record['value'].get('checks',{}).items() if isinstance(v,dict))
  if event=='QUERY_RESULT':queries[v.get('query',{}).get('id')]=v.get('query',{})
 case=final.get('case',{});labels={}
 def collect_labels(v):
  if isinstance(v,dict):
   identity=v.get('id') or v.get('asset_id');name=v.get('name') or v.get('label') or v.get('metadata',{}).get('name')
   if isinstance(identity,str) and isinstance(name,str):labels[identity]=name
   for item in v.values():collect_labels(item)
  elif isinstance(v,list):
   for item in v:collect_labels(item)
 collect_labels(case.get('context',{}))
 for key,value in case.get('context',{}).get('layers',{}).items():labels[key]=value.get('label',key)
 all_messages.extend(case.get('messages',case.get('state',{}).get('messages',[])))
 for q in case.get('queries',[]):queries.setdefault(q.get('id'),q)
 retained_steps=bool(events)
 if not events:events=audit_steps(records)
 events=sorted(events,key=lambda e:e.get('sequence',0))
 commit=next((e.get('commit') for e in events if e.get('event')=='run_start'),None)
 if not commit:commit=code_index.get('commit') if run.get('image_source')==code_index.get('commit') else None
 code=code_index.get('excerpts',{}) if commit and commit==code_index.get('commit') else {}
 def excerpt(keys):return [code[k] for k in keys if k in code]
 def stamp(value):
  try:return datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()
  except (AttributeError,ValueError):return None
 origin=next((stamp(e.get('timestamp')) for e in events if stamp(e.get('timestamp')) is not None),None)
 def add(id,kind,label,parent=None,event=None,**detail):
  e=event or {};when=stamp(e.get('timestamp'));duration=e.get('duration_seconds')
  step={'id':id,'kind':kind,'label':label,'parent':parent,'sequence':e.get('sequence'),'code_site':e.get('code'),
        'offset':None if when is None or origin is None else max(0,when-origin-(duration or 0)),
        'duration':duration,'status':e.get('status'),'detail':detail}
  steps.append(step);return step
 root=add('run','stage','Run',event=next((e for e in events if e.get('event')=='run_end'),None))
 remaining_packets=list(packets)
 active='run';turns={};calls={};previous={};systems={};paired_queries=set();pending_checks=[]
 for e in events:
  name=e.get('event');seq=str(e.get('sequence'));turn=e.get('turn')
  if name=='turn_start':
   active='turn-'+str(turn);turns[turn]=add(active,'stage','Turn '+str(turn),'run',e)
  elif name=='turn_end' and turn in turns:turns[turn]['duration']=e.get('duration_seconds')
  elif name=='role_end':
   if active.startswith('role-'):
    found=next((s for s in steps if s['id']==active),None)
    if found:found['duration']=e.get('duration_seconds')
   active=turns.get(turn,{}).get('id','run')
  elif name=='role_start' and e.get('role') not in ('investigator',):
   active='role-'+seq;add(active,'stage',str(e.get('role','Role')).title(),'run',e)
  elif name=='model_start':
   key=str(e.get('call_id'));packet=next((p for p in remaining_packets if p['key']==key),{})
   if packet:remaining_packets.remove(packet)
   body=packet.get('request',{});response=packet.get('response',{})
   role=e.get('role');diff=message_diff(previous.get(role,[]),body.get('messages',[]));previous[role]=body.get('messages',[])
   calls[key]=add('call-'+seq,'ai','AI plan' if role=='investigator' else str(role or 'AI').title()+' call',active,e,
      request=body or None,response=response or None,delta=diff,system_same=systems.get(role)==body.get('system'),plans=pairs(all_messages,response),
      excerpts=excerpt(['evaluator' if role=='evaluator' else 'loop','tools','request','authorize']),request_origin='Captured API body' if body else 'Not recorded')
   systems[role]=body.get('system')
   for tool in calls[key]['detail']['plans']:
    if tool['call'].get('name') not in ('run_sql','run_dax','submit_finding','evaluate_delivery'):
     add('tool-'+seq+'-'+str(len(steps)),'tool',tool['call'].get('name','Tool call'),active,None,call=tool['call'],tool_result=tool['result'])
  elif name=='model_end' and str(e.get('call_id')) in calls:
   step=calls[str(e.get('call_id'))];step['duration']=e.get('duration_seconds');step['detail']['usage']={k:e.get(k) for k in ('input_tokens','output_tokens')}
  elif name=='query':
   q=queries.get(e.get('evidence_id'),{});paired_queries.add(e.get('evidence_id'))
   add('query-'+seq,'query',(e.get('language') or 'Query')+' on '+labels.get(e.get('layer'),e.get('layer') or e.get('route') or 'recorded target'),turns.get(turn,{}).get('id',active),e,
       query=q,metadata=e,shape_checks=pending_checks[:],gates=gates({**(q or e),'cached':e.get('cached')},error_map),diff=query_diff(q.get('text',''),q.get('executed_text','')),
       excerpts=excerpt(['shape','path',*(['dax','dax_cap'] if e.get('language')=='DAX' else ['sql','sql_objects','sql_cap']),'reserve','execute','save','result']))
   pending_checks.clear()
  elif name=='check':
   if e.get('role')=='evaluator':
    match=next((v for v in evaluations if v['name']==(e.get('name') or e.get('check'))),None)
    if match:
     evaluations.remove(match);e={**e,'reason':match['value'].get('reason'),'blocking':match['blocking'],'details':match['value']}
   if (e.get('name') or e.get('check'))=='tool_schema':
    pending_checks.append(e);continue
   add('check-'+seq,'checks',e.get('name') or e.get('check') or 'Check',active if e.get('role')=='evaluator' else turns.get(turn,{}).get('id',active),e,
       checks=[*pending_checks,e],excerpts=excerpt(['evaluator','evaluator_policy'] if e.get('role')=='evaluator' else ['draft','repair']))
   pending_checks.clear()
  elif name in ('stage_start','stage_end','evidence','lineage','repair','verdict'):
   if name.endswith('_start'):continue
   add('event-'+seq,'checks' if name=='repair' else 'stage',(e.get('step') or e.get('event')).replace('_',' ').capitalize(),active,e,metadata=e)
 # Adjacent checks in the same captured stage form one checklist.
 grouped=[]
 for step in steps:
  if step['kind']=='checks' and grouped and grouped[-1]['kind']=='checks' and grouped[-1]['parent']==step['parent'] and 'checks' in step['detail'] and 'checks' in grouped[-1]['detail']:
   grouped[-1]['detail']['checks'].extend(step['detail']['checks']);grouped[-1]['label']='Evaluator checks' if any(c.get('role')=='evaluator' for c in grouped[-1]['detail']['checks']) else 'Draft checks'
   if step['status']=='FAIL':grouped[-1]['status']='FAIL'
  else:grouped.append(step)
 steps=grouped
 # Pair rejected feedback only to a recorded call in the same turn.
 for step in steps:
  if step['kind']!='checks':continue
  candidates=[p['result'] for c in calls.values() if c['parent']==step['parent'] for p in c['detail']['plans'] if p['call'].get('name') in ('submit_finding','evaluate_delivery') and p.get('result') and p['result'].get('is_error')]
  if candidates:step['detail']['tool_result']=candidates[-1]
 # Legacy captures have the real call order, but no retained step timestamps.
 # Never manufacture turn numbers, timing, or a hierarchy from ordinal guesses.
 if not calls:
  for packet in packets:
   key=packet['key'];body=packet['request'];response=packet['response']
   add('call-'+str(len(steps)),'ai','Recorded AI call','run',request=body,response=response,
       delta=message_diff([],body.get('messages',[])),plans=pairs(all_messages,response),excerpts=[])
 if not packets:
  for value in case.get('evidence',{}).values():
   if isinstance(value,dict) and value.get('kind')=='MODEL_RESPONSE':
    response=value.get('response',{})
    add('response-'+str(len(steps)),'ai','Recorded model response','run',request=None,response=response,delta={},plans=pairs(all_messages,response),excerpts=[],request_origin='Request body not recorded')
 for key,q in queries.items():
  if key not in paired_queries:
   add('query-'+str(len(steps)),'query','Recorded query','run',query=q,gates=gates(q,error_map),diff=query_diff(q.get('text',''),q.get('executed_text','')),excerpts=[])
 if len(steps)==1:root['detail']['message']='No trace events were retained for this run.'
 end=next((e for e in reversed(events) if e.get('event')=='run_end'),{})
 verdict=next((e.get('verdict') for e in reversed(events) if e.get('event')=='verdict'),final.get('verdict') or final.get('conclusion',{}).get('verdict_class'))
 for i,key in enumerate(queries,1):labels[key]='E'+str(i)
 return scrub({'labels':labels,'ticket':ticket,'run_id':run.get('run_id'),'commit':commit,'steps':steps,'verdict':verdict,
     'in_progress':not end and run.get('status') in ('RUNNING','STARTED','PENDING','CLARIFYING','QUEUED','RESUMING','STOPPING'),
     'stats':{'total_seconds':end.get('duration_seconds',final.get('timing',{}).get('wall_seconds')),'ai_calls':len(packets) or sum(s['kind']=='ai' for s in steps),'queries':sum(e.get('event')=='query' for e in events) or len(queries),
              'allowed':sum(e.get('event')=='query' and e.get('validation')=='allowed' for e in events) if any(e.get('event')=='query' for e in events) else sum(bool(q.get('executed_text')) for q in queries.values()),
              'drafts':sum(b.get('name')=='submit_finding' for p in packets for b in p['response'].get('content',[]) if isinstance(b,dict)),
              'input_tokens':sum(e.get('input_tokens') or 0 for e in events if e.get('event')=='model_end') or None,
              'channel':run.get('channel') or next((e.get('channel') for e in events if e.get('channel') not in (None,'not_recorded')),None)},
     'limitations':[] if retained_steps else ['Console step events were not retained for this older run. Available WORKER hooks supply order and turn boundaries; missing timestamps are not estimated.'],
     'raw_result':final})

def partial_records(transport,run_id):
 """Read immutable uploaded batches while the final seal does not yet exist."""
 import xml.etree.ElementTree as ET
 from .run_capture import record_value,ENCODING
 if not re.fullmatch(r'[A-Za-z0-9-]{1,100}',run_id):raise ValueError('RUN_ID_INVALID')
 prefix='demo-kit/runner/'+run_id+'/'
 document=ET.fromstring(transport.list_captures(prefix));records=[]
 names=sorted(b.findtext('Name') or '' for b in document.findall('./Blobs/Blob'))
 if len(names)>20000:raise ValueError('CAPTURE_TOO_LARGE')
 for name in names:
  if not re.fullmatch(re.escape(prefix)+r'\d{8}-(normal-audit-batch|worker-step-events|worker-code-index)\.json',name):continue
  raw=transport.capture(name)
  if len(raw)>32*1024*1024:raise ValueError('CAPTURE_TOO_LARGE')
  envelope=json.loads(raw);value=record_value(raw,ENCODING if envelope.get('version')==ENCODING else None)
  if name.endswith('-normal-audit-batch.json'):records.extend(value.get('records',[]))
  else:records.append({'kind':'worker-step-events' if name.endswith('-worker-step-events.json') else 'worker-code-index','value':value})
 return records

def inspect_saved(case_id, *, history, controls, captures, estates):
 row=history.get(case_id)
 if row['estate'] not in estates:raise PermissionError('ACCOUNT_NOT_ALLOWED')
 ref=row.get('result_reference','')
 if not ref.startswith('native:'):raise ValueError('SAVED_CAPTURE_UNAVAILABLE')
 identity=ref.removeprefix('native:')
 if not re.fullmatch('[0-9a-f]{32}',identity):raise ValueError('CAPTURE_REFERENCE_INVALID')
 run=controls.get(identity)
 from pathlib import Path
 mapping=Path(__file__).with_name('trace_error_gates.json')
 historical=Path(__file__).resolve().parents[2]/'apps/demo-kit/run-trace-code-history.json'
 index=json.loads(historical.read_text()).get(run.get('image'),{}) if historical.is_file() else {}
 if index:run={**run,'image_source':index['commit']}
 active=row.get('status') in ('RUNNING','RESUMING','CLARIFYING','STOPPING','PENDING','QUEUED')
 try:records=sealed_records(captures.transport,run['run_id'])
 except RuntimeError as error:
  if not active or str(error)!='CLOUD_HTTP_404':raise
  records=partial_records(captures.transport,run['run_id'])
 result=project(records,run={**run,'status':row.get('status')},ticket=row.get('ticket_text'),code_index=index,error_map=json.loads(mapping.read_text()))
 if active:result['limitations'].append('This run is in progress. The final capture seal is not yet available.')
 return result
