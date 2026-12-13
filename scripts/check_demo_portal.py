"""Browser QA of the portal with a mocked runner only; no estate/model calls."""
import argparse
import json
from pathlib import Path
from threading import Thread
from unittest.mock import patch
from copy import deepcopy
from wsgiref.simple_server import make_server, WSGIRequestHandler
from playwright.sync_api import sync_playwright
from test_demo_conversation import PortalTests
from investigator.demo_service import browser_app

class Quiet(WSGIRequestHandler):
    def log_message(self, *args): pass

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--screens',type=Path,default=Path('.local/demo-kit/portal-qa'))
a=p.parse_args();a.screens.mkdir(parents=True,exist_ok=True)
t=PortalTests();t.setUp()
app=browser_app(t.service,t.auth,port=8794,assets=Path('apps/demo-kit'),tickets=[])
server=make_server('127.0.0.1',8794,app,handler_class=Quiet)
Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  page=browser.new_page(viewport={'width':1366,'height':980});errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8794/')
  # The synthetic estate is mapped into the existing selector for this mock only.
  page.locator('#estate').evaluate('(e)=>{e.options[0].value="draft";e.value="draft"}')
  page.locator('#text').fill(t.submitted['text']);page.locator('#mode').select_option('live')
  page.locator('#submit').click();page.locator('#reply-form').wait_for(state='visible')
  assert page.locator('#case-state').inner_text()=='Waiting for your reply'
  assert not t.runner.calls
  identity=page.url.split('#')[-1]
  page.screenshot(path=str(a.screens/'desktop-question.png'),full_page=True)
  page.reload();page.locator('#reply-form').wait_for(state='visible')
  assert not t.runner.calls
  page.set_viewport_size({'width':390,'height':844})
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.screenshot(path=str(a.screens/'mobile-question.png'),full_page=True)
  choice=page.locator('#reply-choices select option').nth(1).get_attribute('value')
  page.locator('#reply-choices select').select_option(choice)
  page.locator('#reply-submit').click();page.locator('#result').wait_for(state='visible')
  assert page.url.endswith('#'+identity);assert len(t.runner.calls)==1
  assert page.locator('#conversation .message').count()==4
  assert page.locator('#case-state').inner_text()=='Answered'
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.screenshot(path=str(a.screens/'mobile-answer.png'),full_page=True)
  page.set_viewport_size({'width':1366,'height':980})
  page.screenshot(path=str(a.screens/'desktop-answer.png'),full_page=True)
  assert not errors,errors
  browser.close()
 report={'status':'PASS','paid_calls':0,'estate_reads':0,'mock_runner_calls':len(t.runner.calls),
         'same_case_reply':True,'waiting_reload':True,'desktop_mobile':True,'javascript_errors':errors}
 (a.screens/'portal-checks.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 print(json.dumps(report))
finally:
 server.shutdown();t.doCleanups()
