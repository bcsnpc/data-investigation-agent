"""Replay every saved demo run in Edge through the same API. No live runner installed."""
import json,re,tempfile,time
from pathlib import Path
from threading import Thread
from wsgiref.simple_server import make_server,WSGIRequestHandler
from playwright.sync_api import sync_playwright
from investigator.demo_service import DemoService,browser_app
from investigator.demo_projection import presentation,estate_graph
from investigator.investigation_api import TokenAuth
from investigator.estate_config import load

class Quiet(WSGIRequestHandler):
 def log_message(self,*args):pass

def main():
 root=Path('.local/demo-kit');out=root/'ui-screens-v4';out.mkdir(exist_ok=True)
 index=json.loads((root/'v4/index.json').read_bytes());m=json.loads((root/'manifest.json').read_bytes());estates={k:load(v)for k,v in m['estates'].items()};auth=TokenAuth('offline-test-token-not-a-real-secret-000000',principal='demo-presenter',estates=estates);holder={}
 def app(env,start):return holder['app'](env,start)
 server=make_server('127.0.0.1',8796,app,handler_class=Quiet);Thread(target=server.serve_forever,daemon=True).start();reports=[]
 try:
  with tempfile.TemporaryDirectory()as tmp,sync_playwright()as pw:
   browser=pw.chromium.launch(channel='msedge',headless=True)
   for ix,entry in enumerate(index):
    recording=json.loads(Path(entry['path']).read_bytes());capture=json.loads((root/'fixes/engine-replay-inputs'/entry['path'].split('\\')[-1]).read_bytes());display=presentation(capture['outcome']);display['graph']=estate_graph(display['graph'],estates[recording['request']['estate_id']]);mapping=display['graph']['layers'];
    for q in display['queries']:
     if q.get('native_layer')in mapping:q['layer']=mapping[q['native_layer']]
    recording['display']=display;recording['result']['display']=display
    # Preserve the recorded verdict, answer and all evidence. No model response is regenerated.
    service=DemoService(root=Path(tmp)/entry['id'],estates=estates,recordings=[recording],authorized_demo_estates=list(estates))
    ticket={'id':entry['id'],'label':'Saved example','request':recording['request']}
    holder['app']=browser_app(service,auth,port=8796,assets=Path('apps/demo-kit'),tickets=[ticket])
    ctx=browser.new_context(viewport={'width':1366,'height':768},reduced_motion='reduce');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async(text)=>{window.__copied=text}}});");page.clock.install();page.goto('http://127.0.0.1:8796/#replay',wait_until='networkidle');page.locator('#text').fill(recording['request']['text']);page.locator('#submit').click();page.wait_for_timeout(80)
    folder=out/entry['id'];folder.mkdir(exist_ok=True)
    for step in range(100):
     page.clock.run_for(200);page.wait_for_timeout(5)
     if page.locator('#caseview').is_visible():break
    page.screenshot(path=str(folder/'waiting.png'),full_page=True)
    page.clock.run_for(1600);page.screenshot(path=str(folder/'mid-run.png'),full_page=True)
    for step in range(300):
     page.clock.run_for(250);page.wait_for_timeout(2)
     if page.locator('#developers').count():break
    assert page.locator('#developers').count(),(entry['id'],page.locator('body').inner_text()[-300:])
    text=page.locator('body').inner_text();assert '{'not in text,(entry['id'],'brace');assert not re.search(r'\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b|native:|query:|case-evidence:',text,re.I),(entry['id'],'id');assert '[object Object]'not in text
    assert page.locator('.answer .v').inner_text()==entry['verdict'];assert not errors,errors
    expected={'094d865e6aeb4efa821edc3096725ccc':{'Source app':'7,661','Bronze':'7,661','Silver':'7,661','Gold':'8,765','Model':'8,765'},'61349a920d75427790695f492fad9bb7':{'Source app':'0','Bronze':'0','Model':'0'},'7d39a4d63b6142ef8ee2fdd8c1250ba0':{'Source app':'17','Bronze':'17','Model':'17'},'d91903b16ac44785b77efb0b2c8621cb':{'Source app':'1,939.26','Bronze':'1,939.26','Silver / Gold':'1,939.26','Model':'1,939.26'}}
    for layer,value in expected.get(entry['id'],{}).items():assert page.locator('.gnode[data-layer=\"'+layer+'\"] .val').inner_text()==value,(entry['id'],layer,value)
    page.screenshot(path=str(folder/'finished.png'),full_page=True);page.locator('#developers').evaluate('(e)=>e.open=true');page.screenshot(path=str(folder/'developers.png'),full_page=True)
    dev_text=page.locator('body').inner_text();assert '{'not in dev_text;assert not re.search(r'\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b|native:|query:|case-evidence:',dev_text,re.I);assert not re.search(r'charged_microdollars|duration_seconds|evidence_ids|asset_ids|blocking_failures',dev_text)
    page.locator('.copy').click();copied=page.evaluate('window.__copied');assert '## Queries run' in copied;assert all(q['text']in copied for q in display['queries']if q.get('text'));
    page.locator('.activity-history').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)');tags=page.locator('.tag:visible');
    if tags.count():
     tags.first.click();assert page.locator('#detail').is_visible();page.locator('#close-detail').click()
    # Verify the raw result is exactly the recording; display supplements are evidence-only.
    case_id=page.url.split('#')[-1];response=page.request.get('http://127.0.0.1:8796/v1/investigations/'+case_id+'/result').json();assert response==recording['result']
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth');page.set_viewport_size({'width':390,'height':844});assert not page.evaluate('document.documentElement.scrollWidth>innerWidth');page.screenshot(path=str(folder/'mobile.png'),full_page=True)
    reports.append({'id':entry['id'],'verdict':entry['verdict'],'raw_result_unchanged':True,'javascript_errors':errors,'nodes':page.locator('.gnode').count(),'queries':len(display['queries'])});ctx.close();print('PASS',entry['id'],flush=True)
   browser.close()
 finally:server.shutdown()
 (out/'checks.json').write_text(json.dumps({'status':'PASS','runs':reports,'model_calls':0,'live_admissions':0,'qualified_ui_source':__import__('subprocess').check_output(['git','rev-parse','HEAD'],text=True).strip()},indent=2),encoding='utf-8')

if __name__=='__main__':main()

