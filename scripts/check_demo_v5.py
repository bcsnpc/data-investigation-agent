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
 root=Path('.local/demo-kit');out=root/'ui-screens-v5';out.mkdir(exist_ok=True)
 index=json.loads((root/'v5/index.json').read_bytes());m=json.loads((root/'manifest.json').read_bytes());estates={k:load(v)for k,v in m['estates'].items()};auth=TokenAuth('offline-test-token-not-a-real-secret-000000',principal='demo-presenter',estates=estates);holder={}
 def app(env,start):return holder['app'](env,start)
 server=make_server('127.0.0.1',8796,app,handler_class=Quiet);Thread(target=server.serve_forever,daemon=True).start();reports=[]
 try:
  with tempfile.TemporaryDirectory()as tmp,sync_playwright()as pw:
   browser=pw.chromium.launch(channel='msedge',headless=True)
   for ix,entry in enumerate(index):
    recording=json.loads(Path(entry['path']).read_bytes())
    if entry.get('saved_case'):display=recording['result']['display']
    else:
     capture=json.loads((root/'fixes/engine-replay-inputs'/entry['path'].split('\\')[-1]).read_bytes());display=presentation(capture['outcome']);display['graph']=estate_graph(display['graph'],estates[recording['request']['estate_id']]);mapping=display['graph']['layers']
     for q in display['queries']:
      if q.get('native_layer')in mapping:q['layer']=mapping[q['native_layer']]
    recording['display']=display;recording['result']['display']=display
    # Preserve the recorded verdict, answer and all evidence. No model response is regenerated.
    service=DemoService(root=Path(tmp)/entry['id'],estates=estates,recordings=[recording],authorized_demo_estates=list(estates))
    ticket={'id':entry['id'],'label':'Saved example','request':recording['request']}
    holder['app']=browser_app(service,auth,port=8796,assets=Path('apps/demo-kit'),tickets=[ticket])
    ctx=browser.new_context(viewport={'width':1366,'height':768},reduced_motion='reduce');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async(text)=>{window.__copied=text}}});");page.clock.install();page.goto('http://127.0.0.1:8796/#replay',wait_until='networkidle')
    trail_folder=out/'trail';trail_folder.mkdir(exist_ok=True)
    folder=out/entry['id'];folder.mkdir(exist_ok=True);page.screenshot(path=str(folder/'form.png'),full_page=True)
    page.locator('#examples').click();page.locator('#submit').click();page.wait_for_timeout(80)
    for step in range(100):
     page.clock.run_for(200);page.wait_for_timeout(5)
     if page.locator('#caseview').is_visible():break
    page.screenshot(path=str(folder/'running.png'),full_page=True)
    page.screenshot(path=str(trail_folder/(entry['id']+'-running.png')),full_page=True)
    for step in range(350):
     page.clock.run_for(250);page.wait_for_timeout(2)
     if page.locator('#developers').count():break
    assert page.locator('#developers').count(),(entry['id'],page.locator('body').inner_text()[-300:],errors)
    assert page.locator('#statustx').inner_text()==entry['verdict'];assert not errors,errors
    def content_check():
     page.wait_for_timeout(60)
     text=page.locator('body').inner_text()
     assert not re.search(r'=\s*(?:true|false)|\b[a-z]+_[a-z_]+\s*[:=]\s*(?:true|false)',page.locator('#answer').inner_text(),re.I),(entry['id'],'answer flag')
     assert page.locator('.step>div').evaluate_all('(nodes)=>nodes.filter(n=>n.getClientRects().length).every(n=>n.getBoundingClientRect().width>150)'),(entry['id'],'squeezed activity')
     assert not re.search(r'[{]|\[\{|":|\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b|native:|query:|case-evidence:|fabric://|sql://|Verdict class|Findings per layer|Catalog bookkeeping|attestation|provenance|collector|observational snapshots',text,re.I),(entry['id'],text)
     assert '1 rows'not in text
     assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),(entry['id'],page.viewport_size,page.evaluate('({scroll:document.documentElement.scrollWidth,inner:innerWidth,wide:[...document.querySelectorAll("*")].filter(n=>n.scrollWidth>n.clientWidth+10&&!n.closest(".lin")).slice(0,20).map(n=>[n.tagName,n.id,n.className,n.scrollWidth,n.clientWidth])})'),page.evaluate("[...document.querySelectorAll('body *')].filter(n=>n.getBoundingClientRect().right>innerWidth&&!n.closest('.lin')).slice(0,12).map(n=>[n.tagName,n.id,n.className,n.getBoundingClientRect().right])"))
    # Every displayed answer number must be found in saved evidence or its explicit gap arithmetic.
    numeric=lambda text:{x.replace(',','') for x in re.findall(r'\b\d[\d,]*(?:\.\d+)?\b',text)}
    proof=json.dumps([recording['result'].get('evidence',[]),display.get('queries',[]),display.get('definitions',[])])
    supported=numeric(proof)
    values=page.locator('#answer .calc b').all_text_contents()
    if len(values)==3:
     a,b,c=[float(v.replace(',',''))for v in values];assert abs((a-b)-c)<.00011
     supported.add(values[2].replace(',','').lstrip('-'))
    answer_numbers=numeric(page.locator('#answer').inner_text())
    assert answer_numbers<=supported,(entry['id'],'unsupported answer numbers',answer_numbers-supported)
    assert page.locator('.trail-item').count()<=7
    trail_text=page.locator('#number-trail').inner_text();assert 'Not checked'not in trail_text and 'not traced'not in trail_text
    for value in page.locator('.trail-value').all_text_contents():assert numeric(value)<=numeric(proof),(entry['id'],'trail value without evidence',value)
    assert not page.locator('#lineage-drawer').is_visible()
    if page.locator('.trail-item').count():
     page.locator('.lineage-link').click();assert page.locator('#lineage-drawer').is_visible()
     assert page.locator('#lineage-drawer').bounding_box()['width']==480
     assert not page.locator('#developer-panel #graph').count()
     assert page.locator('#lineage-drawer').evaluate('(n)=>getComputedStyle(n).position')=='fixed'
     if page.locator('#graph details').count():
      page.locator('#graph details').first.evaluate('(n)=>n.open=true')
      assert page.locator('#graph details').first.locator('pre').count() or page.locator('#graph details').first.locator('table').count()
     assert not page.locator('#graph .object').filter(has_text=re.compile(r'^(movement_id|movement_type|product_name|event_day|warehouse_name)$')).count()
     drawer_folder=out/'drawer';drawer_folder.mkdir(exist_ok=True)
     if entry['id'] in ['2100e291cb8f4aa3a49643f73067ec7f','99a6af314754409db36e060e04d45227']:
      page.screenshot(path=str(drawer_folder/(entry['id']+'.png')),full_page=False)
     page.keyboard.press('Escape');assert not page.locator('#lineage-drawer').is_visible()
     page.locator('.trail-box').first.click();assert page.locator('#lineage-drawer').is_visible()
     page.locator('#close-lineage').click()
    page.locator('#number-trail').screenshot(path=str(trail_folder/(entry['id']+'-finished.png')))if page.locator('#number-trail').is_visible()else None
    content_check();page.evaluate('scrollTo(0,0)');page.screenshot(path=str(folder/'finished.png'),full_page=True)
    for viewport in [{'width':1366,'height':768},{'width':1920,'height':1080},{'width':390,'height':844}]:
     page.set_viewport_size(viewport);content_check()
     for name,selector in [('activity','#tab-activity'),('evidence','#tab-evidence'),('developers','#tab-developers')]:
      page.locator(selector).click()
      if name=='activity' and page.locator('#posts .tag').count():page.locator('#posts .tag').first.evaluate('(n)=>n.open=true')
      if name=='evidence' and page.locator('#evidence details').count():page.locator('#evidence details').first.evaluate('(n)=>n.open=true')
      content_check();page.screenshot(path=str(folder/(name+'-'+str(viewport['width'])+'.png')),full_page=True)
    page.locator('.copy').click();copied=page.evaluate('window.__copied');assert '## Queries run' in copied;assert all(q['text']in copied for q in display['queries']if q.get('text'))
    case_id=page.url.split('#')[-1];response=page.request.get('http://127.0.0.1:8796/v1/investigations/'+case_id+'/result').json();assert response==recording['result']
    assert not errors,errors
    reports.append({'id':entry['id'],'verdict':entry['verdict'],'raw_result_unchanged':True,'javascript_errors':errors,'nodes':page.locator('.gnode').count(),'queries':len(display['queries'])});ctx.close();print('PASS',entry['id'],flush=True)
   browser.close()
 finally:server.shutdown()
 (out/'checks.json').write_text(json.dumps({'status':'PASS','runs':reports,'model_calls':0,'live_admissions':0,'qualified_ui_source':__import__('subprocess').check_output(['git','rev-parse','HEAD'],text=True).strip()},indent=2),encoding='utf-8')

if __name__=='__main__':main()
