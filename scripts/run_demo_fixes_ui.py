"""One predeclared demo-fixes live rehearsal through the actual UI, never retry."""
import json,time,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path('.local/demo-kit/fixes');plan=json.loads((root/'live-plan.json').read_bytes())
ticket=next(t for t in plan['tickets']if t['id']==sys.argv[1]);folder=root/'ui'/ticket['id'];folder.mkdir(parents=True,exist_ok=True)
assert not(folder/'submit-intent.json').exists(),'Existing intent: inspect the saved case; do not resubmit'
qualification=json.loads((root/'qualified-image.json').read_bytes());assert qualification['status']=='SUCCESS' and qualification['shards']==8
manifest=json.loads(Path('.local/demo-kit/manifest.json').read_bytes());assert manifest['native']['image']==qualification['image']
with sync_playwright()as pw:
 browser=pw.chromium.launch(channel='msedge',headless=True);ctx=browser.new_context(viewport={'width':1366,'height':980});page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8788/',wait_until='networkidle')
 page.locator('#presets').select_option(ticket.get('preset',''))
 if not ticket.get('preset'):
  page.locator('#estate').select_option(ticket['estate']);page.locator('#text').fill(ticket['text'])
 page.locator('#mode').select_option('live')
 (folder/'submit-intent.json').write_text(json.dumps({'at':time.time(),'ticket':ticket,'image':qualification['image']}),encoding='utf8');started=time.monotonic()
 with page.expect_response(lambda r:r.url.endswith('/v1/investigations')and r.request.method=='POST',timeout=180000)as pending:page.locator('#submit').click()
 response=pending.value;admitted=response.json();(folder/'admission.json').write_text(json.dumps({'http':response.status,'response':admitted}),encoding='utf8');assert response.status==202,admitted
 print('ADMITTED',ticket['id'],admitted['case_id'],flush=True)
 case_path=admitted['status_url'];last=None;replies=set()
 for _ in range(1500):
  state=page.request.get('http://127.0.0.1:8788'+case_path).json()
  marker=(state['status'],len(state.get('progress',[])))
  if marker!=last:print('STATUS',ticket['id'],marker,flush=True);last=marker
  if state['status']=='CLARIFYING':
   question=state['question'];assert question['id']not in replies,'Reply did not advance'
   page.locator('#reply-form').wait_for(state='visible',timeout=15000)
   for field in question['fields']:
    selected=ticket['selections'][field['field']]
    assert sum(c['name']==selected for c in field['choices'])==1
    page.locator('#reply-choices select[data-field="'+field['field']+'"]').select_option(label=selected)
   assert question['fields'],'Unplanned free-text question: no invented reply'
   (folder/('reply-'+question['id']+'.json')).write_text(json.dumps(question),encoding='utf8');replies.add(question['id']);page.locator('#reply-submit').click()
  elif state['status']not in ('RUNNING','RESUMING'):break
  page.wait_for_timeout(3000)
 else:raise RuntimeError('UI observation deadline; existing run is uncertain, never resubmit')
 result=page.request.get('http://127.0.0.1:8788'+state['result_url']).json();page.locator('#result').wait_for(state='visible',timeout=20000)
 page.screenshot(path=str(folder/'result.png'),full_page=True)
 row={'ticket':ticket['id'],'case_id':admitted['case_id'],'status':state['status'],'verdict':result.get('verdict'),'expected_verdict':ticket['expected'],'ui_wall_seconds':round(time.monotonic()-started,2),'api_elapsed_seconds':state.get('elapsed_seconds'),'engine_seconds':result.get('wall_seconds'),'cost_microdollars':(result.get('cost')or{}).get('charged_microdollars'),'queries':len(result.get('evidence',[])),'model_calls':result.get('model_calls'),'javascript_errors':errors,'result':result}
 (folder/'result.json').write_text(json.dumps(row,indent=2),encoding='utf8');print('FINISHED',json.dumps({k:v for k,v in row.items()if k!='result'}),flush=True)
 ctx.close();browser.close()
