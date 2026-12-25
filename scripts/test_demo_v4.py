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
a.deepEqual(d.answerContent({display:{conclusion:{direct_answer:'Measured 308. Unchecked 999.',undecided:['Cannot establish 2029. Policy is unknown.']},queries:[{layer:'Gold',rows:[{total:308}]}]}}).lead,['Measured 308.']);
a.equal(d.technical('dbo.movement_values'),'dbo.movement_values');
a.equal(d.routing('ENGINEER'),'Data Engineering');a.equal(d.plural(1,'row'),'1 row');
a.equal(d.prose('Correct total. Catalog bookkeeping unavailable. More checks.'),'Correct total. More checks.');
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
    def test_timeout_preserves_question_without_inventing_user_choice(self):
        state=Mock();state.get.side_effect=KeyError;clock=[0];events=[]
        def sleep(seconds):clock[0]+=seconds
        answer=wait(state,'case',{'question':'Which report?','choices':['Revenue / North','Revenue / South']},events.append,
                    timeout=1800,clock=lambda:clock[0],sleep=sleep)
        self.assertIsNone(answer)
        self.assertEqual([e['phase'] for e in events],['Question']);self.assertEqual(len(events[0]['value']['fields'][0]['choices']),2)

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

    def test_terminal_input_question_all_choices_search_and_refresh(self):
        self.setup.runner.clarify=lambda _:None
        choices=[{'id':str(i),'name':f'Visual option {i}'} for i in range(15)]
        question={'text':'Choose the visual to check.','fields':[{'field':'visual','choices':choices}]}
        calls=[]
        def run(request,*,case_id,emit):
            calls.append(case_id)
            return {'status':'NEEDS_INPUT','intake':{'question':question},'ticket':{}}
        self.setup.runner.run=run
        self.submit();self.page.locator('#ask').wait_for()
        case_url=self.page.url
        self.assertEqual(self.page.locator('#statustx').inner_text(),'Waiting for your answer')
        self.assertEqual(self.page.locator('#ask .opt').count(),15)
        self.assertTrue(self.page.locator('#ask .choice-list').evaluate('(e)=>getComputedStyle(e).overflowY==="auto"'))
        self.page.get_by_role('searchbox',name='Search visual options').fill('option 14')
        self.assertEqual(self.page.locator('#ask .opt:visible').count(),1)
        self.page.locator('#ask .opt:visible').click()
        self.page.reload(wait_until='networkidle');self.page.locator('#ask').wait_for()
        self.assertEqual(self.page.url,case_url)
        self.assertEqual(self.page.locator('#ask .opt').count(),15)
        self.assertEqual(len(calls),1)
        self.assertEqual(len(self.posts),1)
        self.assertEqual(self.errors,[])

    def completed(self):
        self.page.locator('#developers').wait_for(state='attached',timeout=15000)

    def test_recorded_pause_shows_every_choice_search_and_refresh(self):
        import os
        from copy import deepcopy
        if not os.environ.get('DIA_RECORDED_TICKET_FIXTURE_KEY'):
            self.skipTest('Private capture key not configured')
        from dev.captured_ticket_fixtures import load
        pauses=load()['paused_runs']
        part=next(p for p in pauses if len(p['outcome'].get('intake',{}).get('question',{}).get('fields',[{}])[0].get('choices',[]))>8)
        outcome=deepcopy(part['outcome']);question=outcome['intake']['question']
        field=next(f for f in question['fields'] if len(f.get('choices',[]))>8)
        choices=field['choices'];calls=[]
        self.setup.runner.clarify=lambda _:None
        def run(*args,**kwargs):
            calls.append(kwargs['case_id']);return deepcopy(outcome)
        self.setup.runner.run=run
        self.submit();self.page.locator('#ask').wait_for()
        case_url=self.page.url
        self.assertEqual(self.page.locator('#statustx').inner_text(),'Waiting for your answer')
        self.assertEqual(self.page.locator('#ask .opt').count(),len(choices))
        self.assertTrue(self.page.locator('#ask .choice-list').evaluate('(e)=>getComputedStyle(e).overflowY==="auto"'))
        self.page.get_by_role('searchbox').fill(choices[-1].get('name') or choices[-1].get('label'))
        self.assertGreater(self.page.locator('#ask .opt:visible').count(),0)
        self.page.reload(wait_until='networkidle');self.page.locator('#ask').wait_for()
        self.assertEqual(self.page.url,case_url)
        self.assertEqual(self.page.locator('#ask .opt').count(),len(choices))
        self.assertEqual(len(calls),1);self.assertEqual(self.errors,[])

    def test_saved_ratio_answer_in_browser_without_live_calls(self):
        from unittest.mock import patch
        fixture=json.loads(Path('tests/fixtures/demo-receipt-share-display.json').read_bytes())
        result={'verdict':'As designed','display':fixture,'evidence':fixture['queries'],'explanation':fixture['conclusion']['direct_answer']}
        self.setup.runner.clarify=lambda _:None
        self.setup.submitted['text']='Receipt Share is about 0.62 for this selection. Why is it different?'
        with patch('investigator.demo_service.present',return_value=result):
            self.submit();self.completed()
        self.page.locator('#tab-activity').click()
        text=self.page.locator('#answer').inner_text()
        self.assertIn('92 of the 149',text);self.assertIn('0.67',text)
        self.assertIn('0.62',self.page.locator('#title').inner_text())
        # This saved capture has a model result, not a captured report value.
        # The portal must not duplicate the model result into a report node.
        self.assertEqual(self.page.locator('.trail-value').all_text_contents(),['0.6174'])
        self.assertNotIn('Reported by user',text)
        output=Path('.local/demo-kit/ui-screens-v5/ratio');output.mkdir(parents=True,exist_ok=True)
        self.page.screenshot(path=str(output/'ticket8-answer.png'),full_page=True)
        self.page.locator('.lineage-link').click()
        self.assertTrue(self.page.locator('#lineage-drawer').is_visible())
        self.page.screenshot(path=str(output/'ticket8-drawer.png'),full_page=True)
        self.assertEqual(self.errors,[])

    def test_explicit_report_selection_and_free_text_reply(self):
        self.submit();self.page.locator('.opt').first.wait_for()
        names=self.page.locator('.opt').all_text_contents();self.assertEqual(len(names),len(set(names)))
        self.page.locator('.opt').first.focus();self.page.keyboard.press('ArrowDown')
        self.assertEqual(self.page.locator('.opt[aria-checked=true]').count(),1)
        self.assertEqual(sum(u.endswith('/replies')for u in self.posts),0)
        self.page.locator('#reply-text').fill('Use the selected report.')
        self.page.locator('#ask button[type=submit]').evaluate('(b)=>{b.click();b.click();}')
        self.completed();self.assertEqual(len(self.setup.runner.calls),1)
        self.assertEqual(sum(u.endswith('/replies')for u in self.posts),1)
        self.assertEqual(self.errors,[])

    def test_list_navigation_and_reload_keep_case_without_new_submit(self):
        from threading import Event
        release=Event();self.addCleanup(release.set);self.setup.runner.clarify=lambda _:None
        def run(request,*,case_id,emit):
            self.setup.runner.calls.append(request);emit({'phase':'Planning started'});release.wait(30)
            return {'conclusion':'AS DESIGNED','business':'Mock read completed.','case':{'queries':[]}}
        self.setup.runner.run=run;self.submit();self.page.locator('#live').wait_for();original=self.page.url
        self.page.locator('#nav-investigations').click();self.assertTrue(self.page.locator('#case-list').is_visible())
        self.page.reload(wait_until='networkidle');self.page.locator('#case-rows button').first.click()
        self.page.locator('#live').wait_for();self.assertEqual(self.page.url,original)
        self.page.locator('#newbtn').click();self.page.locator('#nav-investigations').click();self.page.locator('#case-rows button').first.click()
        self.page.locator('#live').wait_for();self.assertEqual(len(self.posts),1);release.set();self.completed()
        self.assertEqual(self.errors,[])

    def test_new_case_and_reply_reset_activity_clock(self):
        from threading import Event
        release=Event();self.addCleanup(release.set)
        def run(request,*,case_id,emit):
            release.wait(20)
            return {'conclusion':'AS DESIGNED','business':'Mock read completed.','case':{'queries':[]}}
        self.setup.runner.run=run
        self.page.evaluate('window.realNow=Date.now;Date.now=()=>window.realNow()+900000')
        self.submit();self.page.locator('.opt').first.wait_for()
        self.page.evaluate('Date.now=()=>window.realNow()+1800000')
        self.page.locator('.opt').first.click();self.page.locator('#ask button[type=submit]').click()
        self.page.locator('#live').wait_for()
        age=self.page.locator('#live small').inner_text()
        self.assertLess(int(age.split('for ')[1].split('s')[0]),10)
        self.assertNotIn('Still working: waiting',self.page.locator('#current-action').inner_text())
        release.set();self.completed()
        self.page.locator('#newbtn').click();self.setup.runner.clarify=lambda _:None
        self.page.evaluate('Date.now=()=>window.realNow()+2700000')
        self.submit();self.completed();self.assertEqual(self.errors,[])

    def test_reply_error_retry_keeps_choices(self):
        self.submit();self.page.locator('.opt').first.wait_for()
        self.page.route('**/replies',lambda r:r.fulfill(status=400,content_type='application/json',body='{"error":"Reply was not accepted"}'),times=1)
        self.page.locator('.opt').first.click();self.page.locator('#ask button[type=submit]').click()
        self.page.wait_for_function('() => document.querySelector("#ask [role=alert]")?.textContent.includes("not accepted")')
        self.assertTrue(self.page.locator('.opt').first.is_enabled())
        self.page.locator('#ask button[type=submit]').click();self.completed();self.assertEqual(len(self.setup.runner.calls),1)

    def test_tabs_layout_and_exact_technical_text(self):
        self.setup.runner.clarify=lambda _:None;self.submit();self.completed()
        for name,panel in [('Evidence','evidence-section'),('For developers','developer-panel'),('Activity','activity-panel')]:
            self.page.get_by_role('tab',name=name).click();self.assertTrue(self.page.locator('#'+panel).is_visible())
        for w,h in [(1366,768),(1920,1080),(390,844)]:
            self.page.set_viewport_size({'width':w,'height':h})
            self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth>innerWidth'))
            self.assertTrue(self.page.locator('.step>div').evaluate_all('(nodes)=>nodes.filter(n=>n.getClientRects().length).every(n=>n.getBoundingClientRect().width>150)'))
        self.assertEqual(self.errors,[])

    def test_interrupted_issue_preserved(self):
        self.setup.runner.clarify=lambda _:None;self.setup.runner.run=lambda *a,**k:{'status':'INTERRUPTED','business':'Stopped at owner request.'}
        self.submit();self.completed();self.assertEqual(self.page.locator('#statustx').inner_text(),'Interrupted')
        self.page.locator('#nav-investigations').click();self.page.locator('#case-rows button').first.click();self.completed()
        self.assertEqual(self.page.locator('#statustx').inner_text(),'Interrupted');self.assertEqual(len(self.posts),1)

    def test_optional_summary_is_display_only(self):
        self.setup.runner.clarify=lambda _:None;self.page.locator('#summary').fill('My inventory question')
        self.submit();self.completed();self.assertEqual(self.page.locator('#title').inner_text(),'My inventory question')
        self.assertNotIn('summary',self.setup.runner.calls[0]);self.assertEqual(self.errors,[])

    def test_late_question_poll_cannot_resurrect_answered_question(self):
        self.page.evaluate(r"""() => {const f=fetch;window.fetch=async(...a)=>{const r=await f(...a);if(window.hold&&a[1]?.method!=='POST'&&/\/v1\/investigations\/[a-f0-9]{32}$/.test(a[0])){window.hold=false;const b=await r.text();await new Promise(ok=>window.release=ok);return new Response(b,{status:r.status,headers:{'Content-Type':'application/json'}});}return r;};}""")
        self.submit();self.page.locator('.opt').first.wait_for();self.page.evaluate('window.hold=true')
        self.page.wait_for_function('() => typeof window.release === "function"')
        self.page.locator('.opt').first.click();self.page.locator('#ask button[type=submit]').click();self.completed()
        self.page.evaluate('window.release()');self.page.wait_for_timeout(100);self.assertEqual(self.page.locator('#ask').count(),0)
        self.assertEqual(len(self.setup.runner.calls),1)



if __name__=='__main__':unittest.main()
