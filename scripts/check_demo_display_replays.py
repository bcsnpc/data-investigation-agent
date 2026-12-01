import argparse,json,re,time
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description='Replay-only browser checks for the installed four-ticket demo; no model or estate reads. Requires Playwright and Edge.');parser.add_argument('--manifest',type=Path,default=Path('.local/demo-kit/manifest.json'));parser.add_argument('--screens',type=Path,default=Path('.local/demo-kit/ui-screens'));parser.add_argument('--base-url',default='http://127.0.0.1:8788');args=parser.parse_args();base=args.base_url.rstrip('/');r=args.manifest.parent;out=args.screens;out.mkdir(parents=True,exist_ok=True);m=json.loads(args.manifest.read_bytes());reports=[]
expected=[{'Source app':'7,661','Bronze':'7,661','Silver':'7,661','Gold':'8,765','Model':'8,765'}, {'Source app':'0','Bronze':'0','Model':'0'}, {'Source app':'17','Bronze':'17','Model':'17'}, {'Source app':'1,939.26','Bronze':'1,939.26','Gold':'1,939.26','Model':'1,939.26'}]
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 baseline_tickets=m['tickets'][:4]
 for ix,t in enumerate(baseline_tickets):
  ctx=b.new_context(viewport={'width':1366,'height':900});page=ctx.new_page();page.clock.install();errors=[];posts=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def inspect(req):
   if req.method=='POST':
    v=req.post_data_json;assert v['mode']=='replay';posts.append(req.url)
  page.on('request',inspect);page.goto(base+'/#replay',wait_until='networkidle');page.locator('#presets').select_option(t['id']);page.locator('#mode').select_option('replay');page.locator('#speed').select_option('5');page.locator('#submit').click()
  captured=False;live_states={}
  for step in range(600):
   page.clock.run_for(200);n=page.locator('#progress li').count();done=page.locator('#result').is_visible()
   if n>=3 and not captured and not done:
    page.clock.run_for(400)
    live_states={box.get_attribute('data-layer'):{'state':box.get_attribute('data-state'),'value':box.locator('.v').inner_text()} for box in page.locator('#trace .layer').all()}
    prefix=json.loads(Path(m['recordings'][ix]).read_bytes())['progress'][:page.locator('#progress li').count()]
    observed={page.evaluate('(x)=>DiaDisplay.role(x)',e.get('layer')) for e in prefix if e.get('phase')=='Query' and isinstance(e.get('value'),list)}
    checked={name for name,x in live_states.items() if x['state']!='unchecked'}
    assert checked==observed,(t['id'],checked,observed)
    page.screenshot(path=str(out/(t['id']+'-live.png')),full_page=True);captured=True
   if done:break
  assert done and captured,(t['id'],n,done)
  status=page.request.get(base+'/v1/investigations/'+page.url.split('#')[-1]).json()
  returned=page.request.get(base+status['result_url']).json()
  baseline=json.loads(Path(m['recordings'][ix]).read_bytes())['result'];assert returned==baseline

  text=page.locator('body').inner_text();assert '{' not in text,text[:500];assert not re.search(r'\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b',text,re.I),text
  assert not re.search(r'\b\w+_\w+\b|native:|query:',text),text
  states={}
  for box in page.locator('#trace .layer').all():
   name=box.get_attribute('data-layer');state=box.get_attribute('data-state');value=box.locator('.v').inner_text();states[name]={'state':state,'value':value}
   if name in expected[ix]:assert value==expected[ix][name] and state!='unchecked',(t['id'],name,state,value)
   else:assert state=='unchecked',(t['id'],name,state)
  assert [k for k,v in states.items()if v['state']=='changed']==(['Gold']if ix==0 else[]),states
  assert page.locator('#mode-badge').inner_text()=='Replay';assert not errors;assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.screenshot(path=str(out/(t['id']+'-result.png')),full_page=True)
  # SQL/DAX is preserved and remains collapsed until explicitly requested.
  detail=page.locator('#evidence details').first;assert not detail.locator('pre').is_visible();detail.locator('summary').click();assert detail.locator('pre').is_visible()
  if ix==len(baseline_tickets)-1:
   with page.expect_popup() as pop:page.locator('#raw-link').click()
   popup=pop.value;popup.wait_for_load_state();assert popup.url.startswith('blob:');popup.close()
   page.set_viewport_size({'width':390,'height':844});assert not page.evaluate('document.documentElement.scrollWidth>innerWidth');page.screenshot(path=str(out/'mobile-result.png'),full_page=True)
  reports.append({'ticket':t['id'],'states':states,'live_states':live_states,'verdict':page.locator('#verdict').inner_text(),'visible_text_clean':True,'raw_result_unchanged':True,'queries_expand':True,'javascript_errors':errors,'post_mode':'replay','screenshots':[t['id']+'-live.png',t['id']+'-result.png']});ctx.close()
 b.close()
(out/'checks.json').write_text(json.dumps({'status':'PASS','model_calls':0,'live_admissions':0,'reports':reports},indent=2),encoding='utf8');print(json.dumps(reports))
