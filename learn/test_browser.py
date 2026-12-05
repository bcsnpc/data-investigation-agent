"""Offline browser tests and screenshots; never opens a portal or submits a ticket."""
import json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.local/learn/screens';OUT.mkdir(parents=True,exist_ok=True)
data=json.loads((ROOT/'learn/data/course.json').read_text(encoding='utf-8-sig'));requests=[];errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(**({'channel':'msedge'} if os.name=='nt' else {}),headless=True)
    context=browser.new_context(viewport={'width':1366,'height':768},offline=True)
    page=context.new_page();page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'learn/site/dia-learn.html').as_uri());page.wait_for_selector('#content h1')
    assert page.locator('#content h1').inner_text()==data['units'][0]['title']
    page.screenshot(path=str(OUT/'unit.png'),full_page=False)
    assert page.locator('#prev').is_disabled()
    for u in data['units']:
        page.evaluate('(id)=>show(id)',u['id']);assert page.locator('#content h1').inner_text()==u['title']
        assert page.locator('.source .ln').count()>0
        assert not page.locator('details.technical').get_attribute('open')
        assert page.locator('#content h1').count()==1
        assert page.locator('#content > h2').count()==4
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('.copy').count()==2
    assert page.locator('#next').is_disabled()
    page.evaluate('show("05_02")');page.locator('details.technical > summary').click();page.locator('#try-it').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'lab.png'))
    page.evaluate('window.copied="";Object.defineProperty(navigator,"clipboard",{value:{writeText:async t=>{window.copied=t}},configurable:true})')
    page.locator('.copy').first.click();assert '05_02.py' in page.evaluate('window.copied');assert page.locator('.copy').first.inner_text()=='Copied'
    page.locator('#complete').click();assert page.locator('#complete').inner_text()=='Mark incomplete';page.reload();assert '1/68 complete' in page.locator('#remaining').inner_text()
    page.locator('#progress').click();assert '1 of 68' in page.locator('#content').inner_text();page.screenshot(path=str(OUT/'progress.png'))
    page.locator('#search').fill('scope');assert page.locator('.result').count()>0;page.locator('#search').press('Enter');assert page.locator('#content h1').count()==1;assert page.locator('#complete').count()==1
    for m in data['modules']:
        page.evaluate('(id)=>quiz(id)',m['id'])
        for i,q in enumerate(m['quiz']):
            page.locator(f'[data-answer="{i}"]').click();assert 'Select an answer' in page.locator(f'#feedback-{i}').inner_text()
            wrong=(q['answer']+1)%4;page.locator(f'input[name="q{i}"][value="{wrong}"]').check();page.locator(f'[data-answer="{i}"]').click();assert 'Not quite.' in page.locator(f'#feedback-{i}').inner_text()
            page.locator(f'input[name="q{i}"][value="{q["answer"]}"]').check();page.locator(f'[data-answer="{i}"]').click();assert page.locator(f'#feedback-{i}').inner_text().startswith('Correct.')
    page.evaluate('quiz(10)');page.locator('input[name="q0"]').first.check();page.locator('[data-answer="0"]').click();page.screenshot(path=str(OUT/'knowledge-check.png'))
    page.locator('#glossary').click();assert page.locator('#content h1').inner_text()=='Glossary'
    page.locator('#optional').click();assert 'Optional manual labs' in page.locator('#content h1').inner_text();assert page.locator('.copy').count()==1
    page.locator('#boundary').click();assert 'Tools, boundaries' in page.locator('#content h1').inner_text()
    page.evaluate('show("01_01")');page.locator('#next').click();assert '01_02' in page.locator('#crumb').inner_text();page.locator('#prev').click();assert '01_01' in page.locator('#crumb').inner_text()
    page.locator('details.technical > summary').click()
    # Clipboard API unavailable: real document copy fallback stays operable.
    page.evaluate('Object.defineProperty(navigator,"clipboard",{value:undefined,configurable:true})');page.locator('.copy').first.click();assert page.locator('.copy').first.inner_text() in ('Copied','Select and copy the command')
    other=browser.new_context(viewport={'width':1366,'height':768},offline=True)
    other.add_init_script('Object.defineProperty(window,"localStorage",{get(){throw Error("storage blocked")}})');q=other.new_page();q.goto((ROOT/'learn/site/dia-learn.html').as_uri());q.locator('#complete').click();assert '1/68' in q.locator('#remaining').inner_text();assert 'unavailable' in q.locator('#status').inner_text()
    assert not errors,errors;assert not [r for r in requests if not r.startswith('file:')],requests
    browser.close()
print(json.dumps({'units':68,'quiz_questions':85,'network_requests':0,'screenshots':str(OUT),'errors':errors}))
