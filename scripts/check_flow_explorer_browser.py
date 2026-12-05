"""Offline Edge checks; no server, saved auth session, estate access or AI calls."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]


def main():
    out=ROOT/'.local/flow-explorer/screens';out.mkdir(parents=True,exist_ok=True)
    results=[]
    with sync_playwright()as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        for width,height in [(1366,768),(1920,1080)]:
            context=browser.new_context(viewport={'width':width,'height':height},offline=True,reduced_motion='reduce')
            page=context.new_page();errors=[];requests=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:requests.append(r.url)if r.url.startswith(('http:','https:'))else None)
            page.goto((ROOT/'docs/flow-explorer/dia-flow-explorer.html').as_uri())
            page.wait_for_selector('.node')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), 'Page-level horizontal overflow'
            counts=page.evaluate('({nodes:FLOW_EXPLORER.data.nodes.length,edges:FLOW_EXPLORER.data.edges.length})')
            assert page.locator('.node').count()==counts['nodes']
            assert page.locator('.edge').count()==counts['edges']
            page.screenshot(path=str(out/f'overview-{width}.png'))
            scenarios=page.evaluate('FLOW_EXPLORER.data.scenarios.map(s=>({id:s.id,n:s.nodes.length}))')
            for s in scenarios:
                page.select_option('#scenario',s['id'])
                for i in range(s['n']-1):page.click('#next')
                assert page.evaluate('FLOW_EXPLORER.index')==s['n']-1
                assert page.locator('#details').inner_text().strip()
                if s['id']in ('repair','snow','ambiguous','unresolved'):
                    page.screenshot(path=str(out/f'{s["id"]}-{width}.png'))
            page.select_option('#scenario','happy');page.click('#play');page.wait_for_timeout(2700)
            assert page.evaluate('FLOW_EXPLORER.index')>=2
            page.click('#play');assert not page.evaluate('FLOW_EXPLORER.playing')
            old=page.evaluate('FLOW_EXPLORER.index');page.click('#back');assert page.evaluate('FLOW_EXPLORER.index')==old-1
            for overlay in ('guard','hosting','identities'):
                page.check('#'+overlay)
                cls={'guard':'guard','hosting':'hosting','identities':'identity'}[overlay]
                assert page.locator('.node.'+cls).count()>0
            page.fill('#search','Investigator.run');page.locator('#results button').first.click()
            assert page.locator('#nodeTitle').inner_text()=='Investigator turn'
            assert page.locator('.code-line.mark').count()>0
            page.click('[data-tab="guards"]');assert page.locator('#details a').count()>0
            page.click('[data-tab="failures"]');page.locator('[data-path]').first.click()
            assert 'Handoff' in page.locator('#nodeLane').inner_text()
            page.click('#all');page.click('#fit');page.screenshot(path=str(out/f'all-paths-{width}.png'))
            # Every node and every tab, including record-only nodes.
            for id in page.evaluate('FLOW_EXPLORER.data.nodes.map(n=>n.id)'):
                page.evaluate('(id)=>FLOW_EXPLORER.choose(id,false)',id)
                for tab in ('what','code','guards','failures'):
                    page.click('[data-tab="'+tab+'"]')
                    assert page.locator('#details').inner_text().strip()
            page.locator('.node').first.focus();page.keyboard.press('Enter')
            assert page.locator('#nodeTitle').inner_text()
            assert not errors,errors
            assert not requests,requests
            results.append(dict(width=width,height=height,nodes=counts['nodes'],edges=counts['edges'],scenarios=len(scenarios),all_nodes_tabs=True,keyboard=True,network_requests=0,page_errors=0,horizontal_overflow=False))
            context.close()
        browser.close()
    (ROOT/'docs/flow-explorer/browser-verification.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))


if __name__=='__main__':main()
