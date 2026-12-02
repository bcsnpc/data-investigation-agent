"""Replay every saved demo run in Edge through the same API. No live runner installed."""
import json,re,tempfile,time
from pathlib import Path
from threading import Thread
from wsgiref.simple_server import make_server,WSGIRequestHandler
from playwright.sync_api import sync_playwright
from investigator.demo_service import DemoService,browser_app
from investigator.demo_projection import presentation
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
    recording=json.loads(Path(entry['path']).read_bytes());capture=json.loads((root/'fixes/engine-replay-inputs'/entry['path'].split('\\')[-1]).read_bytes());display=presentation(capture['outcome']);recording['display']=display;recording['result']['display']=display
    # Preserve the recorded verdict, answer and all evidence. No model response is regenerated.
    service=DemoService(root=Path(tmp)/entry['id'],estates=estates,recordings=[recording],authorized_demo_estates=list(estates))
    ticket={'id':entry['id'],'label':'Saved example','request':recording['request']}
    holder['app']=browser_app(service,auth,port=8796,assets=Path('apps/demo-kit'),tickets=[ticket])
    ctx=browser.new_context(viewport={'width':1366,'height':768},reduced_motion='reduce');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.clock.install();page.goto('http://127.0.0.1:8796/#replay',wait_until='networkidle');page.locator('#text').fill(recording['request']['text']);page.locator('#submit').click();page.wait_for_timeout(80)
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
    page.screenshot(path=str(folder/'finished.png'),full_page=True);page.locator('#developers').evaluate('(e)=>e.open=true');page.screenshot(path=str(folder/'developers.png'),full_page=True)
    tags=page.locator('.tag');
    if tags.count():
     tags.first.click();assert page.locator('#detail').is_visible();page.locator('#close-detail').click()
    # Verify the raw result is exactly the recording; display supplements are evidence-only.
    case_id=page.url.split('#')[-1];response=page.request.get('http://127.0.0.1:8796/v1/investigations/'+case_id+'/result').json();assert response==recording['result']
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth');page.set_viewport_size({'width':390,'height':844});assert not page.evaluate('document.documentElement.scrollWidth>innerWidth');page.screenshot(path=str(folder/'mobile.png'),full_page=True)
    reports.append({'id':entry['id'],'verdict':entry['verdict'],'raw_result_unchanged':True,'javascript_errors':errors,'nodes':page.locator('.gnode').count(),'queries':len(display['queries'])});ctx.close();print('PASS',entry['id'],flush=True)
   browser.close()
 finally:server.shutdown()
 (out/'checks.json').write_text(json.dumps({'status':'PASS','runs':reports,'model_calls':0,'live_admissions':0},indent=2),encoding='utf-8')

if __name__=='__main__':main()

