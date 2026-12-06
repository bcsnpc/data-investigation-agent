"""Offline browser qualification; takes projected real captures, never starts runs."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

SIZES=[(1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(360,740)]

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--fixtures',required=True);parser.add_argument('--axe',required=True);parser.add_argument('--output',required=True);parser.add_argument('--quick',action='store_true')
 args=parser.parse_args();root=Path(__file__).resolve().parents[2];out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
 fixtures=list(Path(args.fixtures).glob('*-projected.json'));assert fixtures
 report={'runs':[],'screenshots':[],'violations':[],'model_calls':0,'estate_reads':0};current={}
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='msedge',headless=True)
  page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  def route(r):
   path=r.request.url.split('http://trace.local',1)[1].split('?',1)[0]
   if path.startswith('/v1/'):r.fulfill(json=current);return
   file=root/'apps/demo-kit'/path.lstrip('/');r.fulfill(body=file.read_bytes(),content_type={'.html':'text/html','.js':'text/javascript','.css':'text/css'}[file.suffix])
  page.route('http://trace.local/**',route)
  for index,file in enumerate(fixtures):
   current=json.loads(file.read_bytes());visited=[]
   for width,height in ([(1440,900)] if args.quick else SIZES):
    page.set_viewport_size({'width':width,'height':height})
    for theme in (('light',) if args.quick else ('light','dark')):
     page.goto('http://trace.local/run-trace.html?investigation='+'a'*32);page.wait_for_selector('#layout:visible')
     page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(file,width,theme)
     screenshot=f'run-{index}-{width}-{theme}.png';page.screenshot(path=str(out/screenshot),full_page=True);report['screenshots'].append(screenshot)
     if index==0 and width==1440:
      page.add_script_tag(path=args.axe)
      # Expand every recorded stage, then test every tab for each step kind.
      page.evaluate("document.querySelectorAll('[aria-expanded=false]').forEach(n=>n.querySelector('button').click())")
      done=set()
      for step in current['steps']:
       if step['kind'] in done:continue
       item=page.locator('[role=treeitem][data-id="'+step['id']+'"]')
       if not item.count():continue
       item.click();done.add(step['kind'])
       for tab in range(page.locator('[role=tab]').count()):
        page.locator('[role=tab]').nth(tab).click();visited.append([step['kind'],page.locator('[role=tab]').nth(tab).inner_text()])
        audit=page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.filter(v=>['serious','critical'].includes(v.impact)).map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
        report['violations'].extend(audit)
        page.screenshot(path=str(out/f'{step["kind"]}-tab-{tab}.png'),full_page=True)
       page.locator('[role=treeitem]').first.focus();page.keyboard.press('ArrowDown');assert page.locator('[role=treeitem]:focus').count()==1
      for label in ('AI plans','Code checks','Everything'):
       page.get_by_role('button',name=label,exact=True).click()
       selected_row=page.locator('[role=treeitem][tabindex="0"]');assert selected_row.count()==1
       selected_row.focus();page.keyboard.press('ArrowDown');assert page.locator('[role=treeitem]:focus').count()==1
      before=page.locator('[aria-selected=true][role=treeitem]').get_attribute('data-id');page.reload();page.wait_for_selector('#layout:visible');assert page.locator('[aria-selected=true][role=treeitem]').get_attribute('data-id')==before
   report['runs'].append({'fixture':file.name,'steps':len(current['steps']),'tabs':visited})
  assert not errors,errors
  browser.close()
 (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 assert not report['violations'],report['violations']
 print(json.dumps({'runs':len(report['runs']),'screenshots':len(report['screenshots']),'serious_critical':0}))

if __name__=='__main__':main()
