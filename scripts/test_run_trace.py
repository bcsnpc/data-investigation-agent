"""Offline contract and access tests for the read-only run trace."""
import ast
import io
import json
from pathlib import Path
from unittest.mock import Mock
import pytest
from investigator.run_trace import project, message_diff, pairs, query_diff, scrub, gates
from investigator.worker_console import ConsoleSteps
from build_run_trace_code import build, FILES
ROOT=Path(__file__).resolve().parents[1]

def test_message_prefix_changes_are_not_hidden():
 assert message_diff([1,2],[1,2,3])=={'earlier_count':2,'new':[3],'prefix_changed':False}
 assert message_diff([1,2],[1,9])['new']==[9]
 assert message_diff([1,2],[1,9])['prefix_changed']

def test_tool_pairs_by_id_not_position():
 response={'content':[{'type':'tool_use','id':'b'},{'type':'tool_use','id':'a'}]}
 messages=[{'content':[{'type':'tool_result','tool_use_id':'a','content':'ok'}]}]
 assert pairs(messages,response)[0]['result'] is None
 assert pairs(messages,response)[1]['result']['content']=='ok'

def test_redaction_and_first_five_including_nested_json():
 source={'password':'private','content':json.dumps({'rows':[{'amount':i} for i in range(9)]}),'text':'Bearer private-key'}
 out=scrub(source)
 assert 'password' not in out and 'private-key' not in str(out)
 assert len(json.loads(out['content'])['rows'])==5
 assert json.loads(out['content'])['rows_total']==9

def test_diff_preserves_both_texts():
 parts=query_diff('SELECT amount FROM a','SELECT TOP 251 amount FROM a')
 assert ''.join(p['before'] for p in parts)=='SELECT amount FROM a'
 assert ''.join(p['after'] for p in parts)=='SELECT TOP 251 amount FROM a'

def test_grouping_uses_recorded_turns_only():
 events=[{'sequence':1,'event':'run_start','timestamp':'2026-01-01T00:00:00Z'},
  {'sequence':2,'event':'turn_start','turn':4},
  {'sequence':3,'event':'model_start','role':'investigator','call_id':'r'},
  {'sequence':4,'event':'model_end','call_id':'r','duration_seconds':2}]
 records=[{'kind':'worker-step-events','value':{'events':events}},
  {'kind':'guided-case-event','value':{'event':'REASONING_REQUEST','reservation':'r','body':{'messages':[]}}}]
 result=project(records)
 assert result['steps'][2]['parent']=='turn-4'
 assert result['steps'][2]['duration']==2
 assert project(records[1:])['limitations']
 assert not any(s['id'].startswith('turn-') for s in project(records[1:])['steps'])

def test_anchor_allowlist_and_real_source():
 result=build(ROOT,'a'*40)
 assert set(result['files'])=={'scripts/investigator/'+f for f in FILES}
 for excerpt in result['excerpts'].values():
  lines=(ROOT/excerpt['file']).read_text(encoding='utf8').splitlines()
  assert excerpt['source']=='\n'.join(lines[excerpt['start']-1:excerpt['end']])

def test_every_raised_error_prefix_is_reviewed():
 mapping=json.loads((ROOT/'scripts/investigator/trace_error_gates.json').read_text())
 def prefix(n):
  if isinstance(n,ast.Constant) and isinstance(n.value,str):return n.value
  if isinstance(n,ast.BinOp):return prefix(n.left)
  if isinstance(n,ast.JoinedStr):return ''.join(v.value for v in n.values[:1] if isinstance(v,ast.Constant))
 for file in ('query_sql.py','query_dax.py','investigative_queries.py','ai_investigation.py'):
  for n in ast.walk(ast.parse((ROOT/'scripts/investigator'/file).read_text())):
   if isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call):
    codes=[prefix(n.exc.args[0])] if n.exc.args else []
    codes.extend(prefix(k.value) for k in n.exc.keywords if k.arg=='reason_code')
    for code in filter(None,codes):assert code in mapping,(file,code)
 assert all(1<=v<=8 for v in mapping.values())

def test_unknown_gate_is_not_a_fabricated_pass():
 assert all(g['status']=='not recorded' for g in gates({'error':'NEW_FAILURE'},{}))
 assert [g['status'] for g in gates({'error':'BAD'}, {'BAD':3})][:4]==['passed','passed','failed','not run']

def test_projection_does_not_print_payload(capsys):
 project([{'kind':'guided-case-event','value':{'event':'REASONING_REQUEST','reservation':1,'body':{'messages':[{'content':'private prompt'}]}}}])
 assert capsys.readouterr().out==''

def test_check_owner_name_and_retained_event():
 stream=io.StringIO();console=ConsoleSteps('run',stream=stream)
 console.observe('guided-case-event',{'event':'WORKER_CHECK','check':'tool_schema','role':'investigator','passed':True})
 value=json.loads(stream.getvalue())
 assert value['name']=='tool_schema' and value['role']=='investigator'
 assert console.retained==[value]

def test_trace_authentication_required():
 from investigator.demo_cloud_auth import EntraIdentity,cloud_facade
 claims={'tid':'t','oid':'owner','name':'Owner'}
 identity=EntraIdentity(tenant_id='t',client_id='a',allowed_object_ids=['owner'],verify=lambda t:claims)
 service=Mock();service.trace_saved.return_value={'steps':[]}
 app=cloud_facade(service,identity,hostname='host',assets='.',tickets=[])
 env={'HTTP_HOST':'host','PATH_INFO':'/v1/investigations/'+'a'*32+'/trace','REQUEST_METHOD':'GET'}
 status=[];list(app(env,lambda s,h:status.append(s)))
 assert status[0].startswith('401');service.trace_saved.assert_not_called()
 env['HTTP_X_MS_TOKEN_AAD_ID_TOKEN']='signed';status=[];list(app(env,lambda s,h:status.append(s)))
 assert status[0].startswith('200')

def test_retained_steps_reuse_existing_capture_and_are_not_source_payloads(tmp_path):
 from investigator.run_capture import DurableCapture,record_value
 from test_process_tape import bootstrap
 published=[]
 capture=DurableCapture(tmp_path/'capture',lambda key,raw:published.append((key,raw)),run_id='trace-retention',bootstrap=bootstrap())
 capture.record('guided-case-event',{'event':'WORKER_CHECK','check':'tool_schema','role':'investigator','passed':True})
 refs=[r for r in capture.records if r['key'].endswith('-worker-step-events.json')]
 assert len(refs)==1
 raw=next(raw for key,raw in published if key==refs[0]['key'])
 events=record_value(raw)['events']
 assert [e['event'] for e in events]==['run_start','check']
 assert all(e['schema']=='dia-worker-step-v1' for e in events)
 assert all('body' not in e for e in events)

def test_cached_query_does_not_claim_new_execution():
 result=gates({'status':'SUCCEEDED','cached':True},{})
 assert result[6]['status']=='not run (cache hit)'
 assert result[7]['status']=='reused'

def test_partial_reader_only_reads_trace_batches():
 from investigator.run_trace import partial_records
 transport=Mock()
 transport.list_captures.return_value='<EnumerationResults><Blobs><Blob><Name>demo-kit/runner/run/00000001-header.json</Name></Blob><Blob><Name>demo-kit/runner/run/00000002-worker-step-events.json</Name></Blob></Blobs></EnumerationResults>'
 transport.capture.return_value=b'{"events":[]}'
 assert partial_records(transport,'run')==[{'kind':'worker-step-events','value':{'events':[]}}]
 transport.capture.assert_called_once_with('demo-kit/runner/run/00000002-worker-step-events.json')

def test_historical_code_index_is_allowlisted_and_commit_bound():
 path=ROOT/'apps/demo-kit/run-trace-code-history.json'
 if not path.exists():pytest.skip('Portal artifact is not in this package')
 for image,index in json.loads(path.read_bytes()).items():
  assert '@sha256:' in image
  assert set(index['files'])=={'scripts/investigator/'+f for f in FILES}
  assert all(e['commit']==index['commit'] and e['file'] in index['files'] for e in index['excerpts'].values())
  result=project([],run={'image_source':'different'},code_index=index)
  assert result['commit'] is None

def test_retry_requests_with_same_reservation_are_distinct():
 records=[{'kind':'guided-case-event','value':{'event':'REASONING_REQUEST','reservation':'same','body':{'model':'first','messages':[]}}},
 {'kind':'guided-case-event','value':{'event':'REASONING_REQUEST','reservation':'same','body':{'model':'second','messages':[]}}},
 {'kind':'guided-case-event','value':{'event':'REASONING_RESPONSE','reservation':'same','body':{'content':[{'type':'text','text':'done'}]}}}]
 result=project(records)
 calls=[s for s in result['steps'] if s['kind']=='ai']
 assert result['stats']['ai_calls']==2
 assert [s['detail']['request']['model'] for s in calls]==['first','second']
 assert not calls[0]['detail']['response'] and calls[1]['detail']['response']['content']


def test_schema_check_is_consumed_once_in_draft_group():
 events=[{'event':'check','sequence':1,'check':'tool_schema','status':'PASS'},
         {'event':'check','sequence':2,'check':'conclusion_contract','status':'PASS'},
         {'event':'check','sequence':3,'check':'delivery_finding','status':'FAIL'}]
 result=project([{'kind':'worker-step-events','value':{'events':events}}])
 checks=[c for s in result['steps'] for c in s['detail'].get('checks',[])]
 assert [c['check'] for c in checks]==['tool_schema','conclusion_contract','delivery_finding']
