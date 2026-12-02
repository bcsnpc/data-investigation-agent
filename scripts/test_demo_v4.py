"""Presentation/event contracts; no provider or estate access."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import shutil
import unittest
from unittest.mock import Mock
from investigator.demo_projection import event, graph, definitions, presentation, query,estate_graph
from investigator.demo_runner import trace_events
from investigator.demo_pause import wait,send,resume,NAMESPACE


class ProjectionTests(unittest.TestCase):
    def test_shared_sql_connector_is_one_combined_layer_from_config(self):
        estate={'connectors':[{'id':'warehouse','kind':'fabric-sql','objects':['sql://host/db/object/12']}],
                'layers':{'silver':{'connectors':['warehouse'],'objects':[]},'gold':{'connectors':['warehouse'],'objects':[]}}}
        g=estate_graph({'nodes':[{'asset_id':'sql://host/db/object/12','layer_id':'native-route'}],'layers':{}},estate)
        self.assertEqual(g['layers']['native-route'],'Silver / Gold')
        self.assertEqual(len(g['nodes']),1)
    def test_graph_only_native_edges_and_queried_objects_no_name_guess(self):
        context={'layers':{'s':{'label':'source','objects':[{'id':'sql://db/table/a','name':'app.a'}]}},'system_of_record':{'layer':'s'},
                 'path':{'nodes':[{'id':'v','kind':'VISUAL','label':'Card','properties':{}},
                    {'id':'m','kind':'MEASURE','label':'Units','properties':{}}],
                    'edges':[{'source':'v','target':'m','provenance':{'source':'report definition'}}]}}
        before=deepcopy(context);g=graph(context,[{'layer':'s','asset_ids':['sql://db/table/a']}])
        self.assertEqual(context,before);self.assertEqual(len(g['edges']),1)
        self.assertEqual(g['nodes'][-1]['layer'],'Source app')
        self.assertFalse(any(e['target']=='sql://db/table/a' for e in g['edges']))

    def test_exact_executed_query_duration_error_and_five_rows(self):
        row={'text':'SELECT x FROM a','executed_text':'SELECT TOP (251) x FROM a','result':{'rows':[{'x':i}for i in range(8)]},'duration_seconds':1.2}
        p=query(row,{});self.assertEqual(p['text'],row['executed_text']);self.assertEqual(len(p['rows']),5)
        self.assertEqual(p['row_count'],8);self.assertEqual(p['duration_seconds'],1.2)
        self.assertIsNone(query({},{} )['text'])
        context={'layers':{'s':{'label':'Application','objects':[{'id':'native-table','metadata':{'schema_name':'app','name':'entries'}}]}}}
        self.assertEqual(query({'layer':'s','asset_ids':['native-table']},context)['object'],'Application / app.entries')

    def test_missing_fields_not_invented_and_no_reference_is_called_definition_read(self):
        self.assertEqual(definitions({'evidence':{'id':{'kind':'RETAINED_DEFINITION_REFERENCE'}}}),[])
        self.assertIsNone(presentation({})['business']);self.assertEqual(presentation({})['definitions'],[])
        value=presentation({'outputs':{'technical':json.dumps({'stopping_point':'Source unavailable','private_debug_blob':{'internal_field':'hidden'}})}})
        self.assertEqual(value['technical'],{'stopping_point':'Source unavailable'})

    def test_exact_excerpt_uses_retained_native_span(self):
        text='# metadata {}\njoin(a,b)\n';start=text.index('join')
        case={'context':{'path':{'nodes':[{'provenance':{'source_id':'part','span':{'kind':'TEXT','start':start,'end':start+9}}}]}},
              'evidence':{'id':{'tool':'get_evidence','result':{'asset_id':'part','content':text,'name':'Notebook'}}}}
        self.assertEqual(definitions(case)[0]['text'],'join(a,b)')

    def test_events_do_not_leak_model_prompt_and_unknown_is_logged(self):
        projected=trace_events({'event':'REASONING_REQUEST','body':{'secret':'hidden'}})
        self.assertEqual(projected[0]['phase'],'Planning started');self.assertNotIn('hidden',str(projected))
        with self.assertLogs('investigator.demo_projection',level='INFO'):
            self.assertEqual(event({'phase':'unknown'})['sentence'],'Working…')
        self.assertEqual(event({'phase':'Query'})['sentence'],'Finished a read-only check.')

    @unittest.skipUnless(shutil.which('node'),'JavaScript assertions run in the full repository/browser gate; worker has no Node runtime')
    def test_browser_templates_metric_and_node_states(self):
        source=Path(__file__).resolve().parents[1]/'apps/demo-kit/v4.js'
        js="""
const a=require('node:assert/strict'),d=require(SOURCE);
const q=(layer,text,rows,asset)=>({layer,text,rows,asset_ids:[asset]});
let rows=[q('Source app','SELECT SUM(units) FROM a WHERE day=1',[{total:1420}],'s'),q('Gold','SELECT SUM(units),COUNT(*) FROM b WHERE day=1',[{total:1659,rows:80}],'g')];
a.equal(d.metric({rows:[{units:2}],result:{rows:[{units:2},{units:17}]}},17).value,17);
a.equal(d.values(rows).Gold.value,1659);a.equal(d.values(rows)['Source app'].value,1420);
let nodes=d.nodeStates({nodes:[{id:'s',asset_id:'s',layer:'Source app'},{id:'g',asset_id:'g',layer:'Gold'},{id:'x',asset_id:'x'}]},rows,null);
a.equal(nodes[0].state,'matches');a.equal(nodes[1].state,'changed');a.equal(nodes[2].state,'unchecked');
a.equal(d.clean('native:abcdef123456 query:abcdef123456 Inventory Health e1b8e1'),'Inventory Health');
a.equal(d.sentence({phase:'Planning started'}),'Working out the next check.');
a.equal(d.sections({explanation:'Explained.\\nHow it is calculated: SUM.\\nCould not decide: policy.\\nRouting: engineer'}).routing,'engineer');
""".replace('SOURCE',json.dumps(str(source)))
        r=subprocess.run(['node','-e',js],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)


class PauseTests(unittest.TestCase):
    def test_same_case_row_is_updated_after_resuming_without_another_submit(self):
        state=Mock();state.get.return_value={'body':{'id':'original','status':'NEEDS_INPUT','intake':{'picked':'native'}},'revision':3}
        engine=Mock();engine.case_id='original';engine.resume_answer.return_value={'status':'ANSWERED','business':'Checked.'}
        cases=Mock();cases.namespace='case-table'
        self.assertEqual(resume(state,cases,'original',engine,'North')['status'],'ANSWERED')
        state.put.assert_called_once_with('case-table','original',{'id':'original','status':'ANSWERED','intake':{'picked':'native'},'outcome':engine.resume_answer.return_value},revision=3)
        cases.submit.assert_not_called()
    def test_timeout_uses_recorded_candidate_and_emits_assumption(self):
        state=Mock();state.get.side_effect=KeyError;clock=[0];events=[]
        def sleep(seconds):clock[0]+=seconds
        answer=wait(state,'case',{'question':'Which report?','choices':['Revenue / North','Revenue / South']},events.append,
                    timeout=1800,clock=lambda:clock[0],sleep=sleep)
        self.assertIn('Revenue / North',answer);self.assertIn('assumption',answer)
        self.assertEqual(events[-1]['phase'],'Assumption');self.assertEqual(len(events[0]['value']['fields'][0]['choices']),2)

    def test_free_text_mailbox_reply_bound_to_exact_question_and_idempotent(self):
        state=Mock();saved={}
        def get(namespace,key):
            if key not in saved:raise KeyError(key)
            return {'body':saved[key]}
        state.get.side_effect=get;state.put.side_effect=lambda ns,k,v:saved.update({k:v})
        def emit(event):send(state,event['value']['resume_key'],'Use September, North only.')
        self.assertEqual(wait(state,'case',{'question':'Which scope?','choices':['North','South']},emit),'Use September, North only.')
        key=next(iter(saved));send(state,key,'Use September, North only.')
        with self.assertRaisesRegex(ValueError,'ALREADY_RECORDED'):send(state,key,'Different answer')

    def test_engine_resume_preserves_queries_evidence_and_usage_without_reinitializing(self):
        from investigator.ai_investigation import Investigator
        engine=Investigator.__new__(Investigator)
        engine.state={'outcome':{'status':'NEEDS_INPUT'},'pending':None,'messages':[],
                      'queries':[{'id':'old-read'}],'evidence':{'old-evidence':{'value':4}},'model_calls':5,'tools_used':9}
        engine.save=Mock();engine.run=Mock(return_value={'status':'ANSWERED'})
        self.assertEqual(engine.resume_answer('North')['status'],'ANSWERED')
        self.assertEqual(engine.state['queries'],[{'id':'old-read'}]);self.assertEqual(engine.state['model_calls'],5)
        self.assertEqual(engine.state['messages'][-1]['content'],'North');engine.save.assert_called_once()


class InflightPauseTests(unittest.TestCase):
    def test_heartbeat_is_emitted_while_the_existing_runner_is_alive(self):
        from test_demo_kit import DemoTests
        from threading import Event
        import time
        setup=DemoTests();setup.setUp();self.addCleanup(setup.doCleanups)
        release=Event();self.addCleanup(release.set)
        setup.runner.run=lambda *a,**k:(release.wait(15) or {'status':'ANSWERED'})
        def run(*args,**kwargs):
            release.wait(15)
            return {'conclusion':'AS DESIGNED','business':'Read finished.','case':{'queries':[]}}
        setup.runner.run=run
        _,raw=setup.call('/v1/investigations',setup.submitted);path=json.loads(raw)['status_url'];deadline=time.monotonic()+8
        while time.monotonic()<deadline:
            state=json.loads(setup.call(path)[1])
            if any(e['phase']=='Heartbeat' for e in state['progress']):break
            time.sleep(.05)
        self.assertTrue(any(e['phase']=='Heartbeat' for e in state['progress']))
        release.set()
        for _ in range(100):
            if json.loads(setup.call(path)[1])['status']=='COMPLETED':break
            time.sleep(.01)

    def test_worker_question_reply_never_admits_or_launches_again(self):
        from test_demo_kit import DemoTests
        from threading import Event
        import time
        setup=DemoTests();setup.setUp();self.addCleanup(setup.doCleanups)
        waiting=Event();released=Event();received=[]
        def run(request,*,case_id,emit):
            setup.runner.calls.append(request)
            emit({'phase':'Question','value':{'text':'Which scope?','resume_key':'a'*64,
                 'fields':[{'field':'choice','choices':[{'id':'n','name':'North'},{'id':'s','name':'South'}]}]}})
            waiting.set();released.wait(10)
            return {'conclusion':'AS DESIGNED','business':'North checked.','case':{'queries':[]}}
        setup.runner.run=run
        setup.runner.reply=lambda key,text:(received.append((key,text)),released.set())
        code,raw=setup.call('/v1/investigations',setup.submitted);path=json.loads(raw)['status_url'];self.assertTrue(waiting.wait(2))
        state=json.loads(setup.call(path)[1]);self.assertEqual(state['status'],'CLARIFYING')
        code,_=setup.call(path+'/replies',{'question_id':state['question']['id'],'answers':{},'text':'North, September only.'})
        self.assertEqual(code,202)
        for _ in range(100):
            state=json.loads(setup.call(path)[1])
            if state['status']=='COMPLETED':break
            time.sleep(.01)
        self.assertEqual(state['status'],'COMPLETED');self.assertEqual(len(setup.runner.calls),1)
        self.assertEqual(received,[('a'*64,'North, September only.')])
        self.assertTrue(any(m['text']=='North, September only.' for m in state['conversation']))


class BrowserNavigationTests(unittest.TestCase):
    """Exercise the real portal with a mock runner; never use the live API."""
    def setUp(self):
        import importlib.util
        import sys
        if sys.platform != 'win32' or importlib.util.find_spec('playwright') is None:
            self.skipTest('Edge browser checks run locally with the installed demo browser environment')
        from threading import Thread
        from wsgiref.simple_server import make_server, WSGIRequestHandler
        from test_demo_conversation import PortalTests
        from investigator.demo_service import browser_app
        from playwright.sync_api import sync_playwright
        self.setup=PortalTests();self.setup.setUp();self.addCleanup(self.setup.doCleanups)
        class Quiet(WSGIRequestHandler):
            def log_message(self,*args):pass
        self.server=make_server('127.0.0.1',0,browser_app(self.setup.service,self.setup.auth,
            port=0,assets=Path('apps/demo-kit'),tickets=[]),handler_class=Quiet)
        # The same-origin guard must use the actual randomly allocated port.
        self.server.set_app(browser_app(self.setup.service,self.setup.auth,port=self.server.server_port,
            assets=Path('apps/demo-kit'),tickets=[]))
        Thread(target=self.server.serve_forever,daemon=True).start();self.addCleanup(self.server.shutdown)
        self.pw=sync_playwright().start();self.addCleanup(self.pw.stop)
        self.browser=self.pw.chromium.launch(channel='msedge',headless=True);self.addCleanup(self.browser.close)
        self.page=self.browser.new_page();self.errors=[];self.posts=[]
        self.page.on('pageerror',lambda e:self.errors.append(str(e)))
        self.page.on('request',lambda r:self.posts.append(r.url)if r.method=='POST'else None)
        self.url='http://127.0.0.1:'+str(self.server.server_port)+'/'
        self.page.goto(self.url,wait_until='networkidle')

    def submit(self):
        self.page.locator('#text').fill(self.setup.submitted['text']);self.page.locator('#submit').click()

    def test_report_reply_survives_a_late_question_poll_and_double_click(self):
        # Hold a real GET response in the browser after the server has replied.
        # Release it after the reply POST and the new poll have completed.
        self.page.evaluate("""() => {const fetch0=window.fetch;window.fetch=async(...args)=>{
          const response=await fetch0(...args);if(window.holdNextStatus&&args[1]?.method!=='POST'&&/\\/v1\\/investigations\\/[a-f0-9]{32}$/.test(args[0])){
            window.holdNextStatus=false;const body=await response.text();await new Promise(r=>window.releaseStatus=r);
            return new Response(body,{status:response.status,headers:{'Content-Type':'application/json'}});
          }return response;};}""")
        self.submit();self.page.locator('.opt').first.wait_for()
        original=self.page.url
        self.page.evaluate('window.holdNextStatus=true')
        self.page.wait_for_function('() => typeof window.releaseStatus === "function"',timeout=10000)
        self.page.locator('.opt').first.click()
        self.page.wait_for_timeout(250)
        self.assertEqual(sum(url.endswith('/replies') for url in self.posts),0)
        self.assertEqual(len(self.setup.runner.calls),0)
        self.assertEqual(self.page.locator('.opt').first.get_attribute('aria-pressed'),'true')
        self.assertEqual(self.page.locator('#statustx').inner_text(),'Waiting for your answer')
        self.assertEqual(self.page.locator('#live').count(),0)
        self.page.locator('#ask button[type=submit]').evaluate('(button)=>{button.click();button.click();}')
        self.page.locator('#developers').wait_for(timeout=10000)
        self.page.evaluate('window.releaseStatus()');self.page.wait_for_timeout(200)
        self.assertEqual(self.page.url,original);self.assertEqual(self.page.locator('#ask').count(),0)
        self.assertEqual(len(self.setup.runner.calls),1)
        self.assertEqual(sum(url.endswith('/replies')for url in self.posts),1)
        self.assertEqual(self.errors,[])

    def test_top_navigation_reload_and_root_reopen_keep_the_same_running_issue(self):
        from threading import Event
        release=Event();self.addCleanup(release.set);self.setup.runner.clarify=lambda _:None
        def run(request,*,case_id,emit):
            self.setup.runner.calls.append(request);emit({'phase':'Planning started'});release.wait(30)
            return {'conclusion':'AS DESIGNED','business':'Mock read completed.','case':{'queries':[]}}
        self.setup.runner.run=run;self.submit();self.page.locator('#live').wait_for();original=self.page.url
        before=self.page.locator('#live small').inner_text()
        self.page.wait_for_timeout(1200)
        self.assertNotEqual(self.page.locator('#live small').inner_text(),before)
        self.assertEqual(self.page.locator('#progress .current').count(),1)
        self.page.locator('#nav-estates').click();self.assertTrue(self.page.locator('#estate-list').is_visible())
        self.page.reload(wait_until='networkidle');self.assertTrue(self.page.locator('#estate-list').is_visible())
        self.page.locator('#nav-investigations').click();self.assertEqual(self.page.url,original)
        self.assertTrue(self.page.locator('#caseview').is_visible())
        self.page.locator('#newbtn').click();self.assertTrue(self.page.locator('#composeview').is_visible())
        self.page.reload(wait_until='networkidle');self.assertTrue(self.page.locator('#composeview').is_visible())
        self.page.locator('#nav-investigations').click();self.assertEqual(self.page.url,original)
        self.page.reload(wait_until='networkidle');self.page.locator('#live').wait_for();self.assertEqual(self.page.url,original)
        self.page.goto(self.url,wait_until='networkidle');self.page.locator('#live').wait_for();self.assertEqual(self.page.url,original)
        self.assertEqual(len(self.posts),1);self.assertEqual(len(self.setup.runner.calls),1)
        release.set();self.page.locator('#developers').wait_for(timeout=10000)
        self.page.locator('#nav-estates').click();self.page.locator('#nav-investigations').click()
        self.page.locator('#developers').wait_for();self.assertEqual(self.page.locator('#developers').count(),1)
        self.assertEqual(self.errors,[])

    def test_reply_failure_keeps_options_clickable_for_a_retry(self):
        self.submit();self.page.locator('.opt').first.wait_for()
        self.page.route('**/replies',lambda route:route.fulfill(status=400,content_type='application/json',body='{"error":"Reply was not accepted"}'),times=1)
        self.page.locator('.opt').first.click()
        self.page.locator('#ask button[type=submit]').click()
        self.page.wait_for_function('() => document.querySelector("#ask [role=alert]")?.textContent.includes("not accepted")')
        self.assertTrue(self.page.locator('.opt').first.is_enabled())
        self.page.locator('.opt').first.click();self.page.locator('#ask button[type=submit]').click();self.page.locator('#developers').wait_for(timeout=10000)
        self.assertEqual(len(self.setup.runner.calls),1);self.assertEqual(self.errors,[])

    def test_keyboard_choice_requires_send_and_free_text_reply_works(self):
        self.submit();self.page.locator('.opt').first.wait_for()
        self.page.locator('.opt').first.focus();self.page.keyboard.press('ArrowDown')
        self.assertEqual(self.page.locator('.opt[aria-checked=true]').count(),1)
        self.assertEqual(sum(url.endswith('/replies')for url in self.posts),0)
        self.page.locator('#reply-text').fill('Please use the selected report.')
        self.page.get_by_role('button',name='Send answer',exact=True).click()
        self.page.locator('#developers').wait_for()
        self.assertEqual(len(self.setup.runner.calls),1)
        self.assertEqual(self.errors,[])

    def test_reading_older_activity_does_not_autoscroll(self):
        from threading import Event
        release=Event();self.addCleanup(release.set);self.setup.runner.clarify=lambda _:None
        def run(request,*,case_id,emit):
            self.setup.runner.calls.append(request)
            for i in range(24):emit({'phase':'Planning started','sentence':'Checking the recorded path.'})
            release.wait(30)
            emit({'phase':'Planning finished','sentence':'Finished the recorded check.'})
            return {'conclusion':'AS DESIGNED','business':'Mock check complete.','case':{'queries':[]}}
        self.setup.runner.run=run;self.submit();self.page.locator('#live').wait_for()
        self.page.mouse.wheel(0,-5000);self.page.wait_for_timeout(200)
        before=self.page.evaluate('scrollY');release.set();self.page.locator('#developers').wait_for()
        self.assertTrue(self.page.locator('#latest').is_visible())
        self.assertLessEqual(self.page.evaluate('scrollY'),before+10)
        self.page.locator('#latest').click();self.assertTrue(self.page.locator('#latest').is_hidden())

    def test_portal_mobile_and_desktop_have_one_page_scroll(self):
        self.setup.runner.clarify=lambda _:None
        self.submit();self.page.locator('#developers').wait_for()
        for width,height in [(1366,768),(390,844)]:
            self.page.set_viewport_size({'width':width,'height':height})
            self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth > innerWidth'))
            self.assertEqual(self.page.locator('#thread').evaluate('(n)=>getComputedStyle(n).overflowY'),'visible')
        self.assertEqual(self.errors,[])

    def test_interrupted_issue_stays_interrupted_after_navigation(self):
        self.setup.runner.clarify=lambda _:None
        self.setup.runner.run=lambda *a,**k:{'status':'INTERRUPTED','business':'Stopped at owner request.'}
        self.submit();self.page.locator('#developers').wait_for()
        self.assertEqual(self.page.locator('#statustx').inner_text(),'Interrupted')
        self.page.locator('#nav-estates').click();self.page.locator('#nav-investigations').click()
        self.page.locator('#developers').wait_for()
        self.assertEqual(self.page.locator('#statustx').inner_text(),'Interrupted')
        self.assertEqual(len(self.posts),1);self.assertEqual(self.page.locator('#ask').count(),0)

    def test_late_admission_response_does_not_replace_the_selected_tab(self):
        from threading import Event
        release=Event();self.addCleanup(release.set);self.setup.runner.clarify=lambda _:None
        def run(request,*,case_id,emit):
            self.setup.runner.calls.append(request);release.wait(30)
            return {'conclusion':'AS DESIGNED','business':'Mock finished.','case':{'queries':[]}}
        self.setup.runner.run=run
        self.page.evaluate("""() => {const fetch0=window.fetch;window.fetch=async(...args)=>{
          const response=await fetch0(...args);if(args[0]==='/v1/investigations'&&args[1]?.method==='POST'){
            const body=await response.text();await new Promise(r=>window.releaseAdmission=r);
            return new Response(body,{status:response.status,headers:{'Content-Type':'application/json'}});
          }return response;};}""")
        self.submit();self.page.wait_for_function('() => typeof window.releaseAdmission === "function"')
        self.page.locator('#nav-estates').click();self.page.evaluate('window.releaseAdmission()');self.page.wait_for_timeout(200)
        self.assertTrue(self.page.locator('#estate-list').is_visible())
        self.page.locator('#nav-investigations').click();self.page.locator('#live').wait_for()
        self.assertTrue(self.page.locator('#caseview').is_visible());self.assertEqual(len(self.posts),1)
        release.set();self.page.locator('#developers').wait_for();self.assertEqual(self.errors,[])


if __name__=='__main__':unittest.main()
