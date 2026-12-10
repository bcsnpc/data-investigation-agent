"""Exercise the offline two-level explorer in a fresh Edge profile ($0)."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]

def main():
    out = ROOT / '.local/flow-explorer/screens/v2'
    out.mkdir(parents=True, exist_ok=True)
    receipts = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        for width, height in [(1366,768),(1920,1080)]:
            context = browser.new_context(viewport={'width':width,'height':height}, offline=True, reduced_motion='reduce')
            page = context.new_page(); errors=[]; requests=[]
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('request', lambda r: requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
            page.goto((ROOT/'docs/flow-explorer/dia-flow-explorer.html').as_uri())
            assert page.locator('.group').count()==9
            assert page.locator('.overview-edge').count()<=12
            # Proper intersections and overlapping interiors are forbidden. Shared endpoints are permitted.
            segments=page.evaluate('FLOW_EXPLORER.overviewSegments')
            for i,(a,b) in enumerate(segments):
                assert a[0]==b[0] or a[1]==b[1]
                for c,d in segments[i+1:]:
                    if a[1]==b[1] and c[0]==d[0]:
                        assert not(min(a[0],b[0])<c[0]<max(a[0],b[0]) and min(c[1],d[1])<a[1]<max(c[1],d[1]))
                    elif a[0]==b[0] and c[1]==d[1]:
                        assert not(min(c[0],d[0])<a[0]<max(c[0],d[0]) and min(a[1],b[1])<c[1]<max(a[1],b[1]))
                    elif a[0]==b[0]==c[0]==d[0]:
                        assert max(min(a[1],b[1]),min(c[1],d[1]))>=min(max(a[1],b[1]),max(c[1],d[1]))
                    elif a[1]==b[1]==c[1]==d[1]:
                        assert max(min(a[0],b[0]),min(c[0],d[0]))>=min(max(a[0],b[0]),max(c[0],d[0]))
            assert page.is_disabled('#all')
            page.screenshot(path=str(out/f'overview-{width}.png'))
            page.click('#howBtn'); assert page.is_visible('#how'); page.click('#howBtn'); assert not page.is_visible('#how')
            # Every group/page has bounded nodes and all nodes remain reachable.
            reached=set()
            for g in range(10):
                page.locator(f'[data-group="{g}"]').click()
                while True:
                    ids=page.locator('.node').evaluate_all('(els)=>els.map(e=>e.dataset.node)')
                    assert 0<len(ids)<=6
                    reached.update(ids)
                    if g in (2,4): page.screenshot(path=str(out/f'drill-{g}-page-{page.evaluate("FLOW_EXPLORER.page")}-{width}.png'))
                    if page.is_disabled('#nextPage'): break
                    page.click('#nextPage')
                if not page.is_disabled('#prevPage'):
                    before=page.evaluate('FLOW_EXPLORER.page');page.click('#prevPage');assert page.evaluate('FLOW_EXPLORER.page')==before-1
                page.click('#overview')
            assert len(reached)==page.evaluate('FLOW_EXPLORER.data.nodes.length')
            page.locator('[data-group="1"]').click()
            page.check('#guard');assert page.locator('[data-guard]').count()>0
            page.locator('[data-guard]').first.click();assert page.locator('[data-tab="guards"]').get_attribute('aria-selected')=='true'
            page.check('#hosting');assert page.locator('.pill').count()>0
            page.uncheck('#roles');assert page.locator('.accent').count()==0
            page.check('#roles');assert page.locator('.accent').count()>0
            page.click('[data-tab="what"]');page.check('#identities');assert 'Identity and permission boundary' in page.locator('#details').inner_text()
            old=page.locator('#canvas').inner_html();page.click('#all');assert page.locator('#canvas').inner_html()!=old
            for button in ('plus','minus','fit'):
                if button=='fit':page.click('#plus')
                if page.is_disabled('#'+button):
                    assert button=='fit'  # Already exactly fitted: visibly disabled, no silent no-op.
                else:
                    old=page.locator('#canvas').get_attribute('width');page.click('#'+button);assert old!=page.locator('#canvas').get_attribute('width')
            scenarios=page.evaluate('FLOW_EXPLORER.data.scenarios.map(s=>({id:s.id,n:s.nodes.length,edges:s.edges}))')
            steps=0
            for s in scenarios:
                page.select_option('#scenario',s['id'])
                for i in range(s['n']):
                    assert page.evaluate('FLOW_EXPLORER.index')==i
                    assert page.locator('[data-tab="code"]').get_attribute('aria-selected')=='true'
                    assert page.evaluate('''()=>{const r=document.querySelector('.node.selected').getBoundingClientRect(),v=document.querySelector('#viewport').getBoundingClientRect();return r.left>=v.left-1&&r.right<=v.right+1&&r.top>=v.top-1&&r.bottom<=v.bottom+1}'''), (s['id'],i)
                    shown=page.locator('#canvas [data-edge]').evaluate_all('(els)=>els.map(e=>e.dataset.edge)')
                    assert set(shown)<=set(s['edges'])
                    assert page.is_disabled('#all')
                    if s==scenarios[0] and i==4:page.screenshot(path=str(out/f'scenario-mid-{width}.png'))
                    if i<s['n']-1:page.click('#next')
                    steps+=1
                assert page.is_disabled('#next')
            page.select_option('#scenario',scenarios[0]['id']);page.locator('[data-step="4"]').click();assert page.evaluate('FLOW_EXPLORER.index')==4
            page.click('#back');assert page.evaluate('FLOW_EXPLORER.index')==3
            page.click('#play');page.wait_for_timeout(2700);page.click('#play');assert not page.evaluate('FLOW_EXPLORER.playing')
            page.fill('#search','Investigator.run');page.press('#search','Enter');assert page.locator('#nodeTitle').inner_text()=='Investigator turn'
            assert page.locator('.code-line.mark').count()>0
            page.screenshot(path=str(out/f'search-{width}.png'))
            page.fill('#search','worker');page.press('#search','ArrowDown');target=page.locator('#results .active').get_attribute('data-jump');page.press('#search','Enter');assert page.evaluate('FLOW_EXPLORER.selected')==target
            page.fill('#search','worker');page.press('#search','ArrowDown');page.press('#search','ArrowUp');assert page.locator('#results button').first.get_attribute('class')=='active'
            page.press('#search','Escape');assert not page.is_visible('#results')
            # Preserve all source tabs, snippet controls, failure branches and keyboard selection.
            for node in page.evaluate('FLOW_EXPLORER.data.nodes.map(n=>n.id)'):
                page.evaluate('(id)=>FLOW_EXPLORER.choose(id)',node)
                for tab in ('what','code','guards','failures'):
                    page.click(f'[data-tab="{tab}"]');assert page.locator('#details').inner_text().strip()
                page.click('[data-tab="code"]')
                for i in range(page.locator('[data-snippet]').count()):
                    page.locator(f'[data-snippet="{i}"]').click();assert page.locator('.code-line').count()>0
            failure_node=page.evaluate('FLOW_EXPLORER.data.nodes.find(n=>n.failure_edges.length).id')
            page.evaluate('(id)=>FLOW_EXPLORER.choose(id)',failure_node)
            page.click('[data-tab="failures"]');page.locator('[data-path]').first.click()
            assert 'Handoff' in page.locator('#nodeLane').inner_text()
            page.locator('#details [data-jump]').first.click()
            assert page.locator('[data-tab="code"]').get_attribute('aria-selected')=='true'
            page.locator('.node').first.focus();page.keyboard.press('Enter')
            assert not errors,errors
            assert not requests,requests
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            receipts.append({'viewport':[width,height],'groups':10,'overview_blocks':9,'overview_edges':len(segments),'overview_crossings':0,'nodes_reached':len(reached),'scenario_steps_checked':steps,'scenarios':len(scenarios),'max_drill_nodes':6,'errors':errors,'external_requests':requests})
            context.close()
        browser.close()
    (ROOT/'docs/flow-explorer/browser-verification.json').write_text(json.dumps(receipts,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipts,indent=2))
if __name__=='__main__':main()
