"""Offline channel contracts: no provider, estate or cloud calls."""
import asyncio
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import AsyncMock

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('dia_teams_service',ROOT/'apps/teams-bot/service.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)

def activity():return {'id':'message-1','serviceUrl':'https://smba.trafficmanager.net/teams/',
    'channelData':{'tenant':{'id':'tenant'}},'from':{'aadObjectId':'owner','name':'Real User'},
    'conversation':{'id':'chat','conversationType':'personal'},'text':'In Inventory Health, Movement Units shows 308 for Coastal. The stock app shows 262.'}

@unittest.skipUnless(shutil.which('node'),'Node required for shared portal templates')
class ChannelTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.api=AsyncMock();self.msg=AsyncMock();self.msg.send.return_value='card-1'
        self.store=s.Store(':memory:');self.t=0
        async def sleep(n):self.t+=max(n,0.1)
        self.c=s.Channel(self.api,self.msg,self.store,tenant='tenant',users=['owner'],portal='https://portal.example',estate='fixture',clock=lambda:self.t,sleep=sleep)
        self.api.history.return_value=[]
        self.api.resolve_report.return_value={'estate_id':'resolved-estate'}
        self.api.submit.return_value={'case_id':'case1'}
        self.api.get.return_value={'case_id':'case1','status':'COMPLETED','mode':'REPLAY'}
        self.api.result.return_value={'verdict':'As designed','explanation':'The definitions differ.'}
    async def start(self):
        await self.c.receive(activity())
        a=activity();a["id"]="start";a["value"]={"action":"start","draft_id":next(iter(self.c.drafts))}
        await self.c.receive(a)

    async def asyncTearDown(self):
        if self.c.tasks:await asyncio.gather(*self.c.tasks)
        self.store.db.close()
    async def test_unlisted_wrong_tenant_and_channel_refused_before_submit(self):
        for mutate in (lambda a:a['from'].update(aadObjectId='other'),lambda a:a['channelData']['tenant'].update(id='wrong'),lambda a:a['conversation'].update(conversationType='channel')):
            a=activity();mutate(a)
            with self.assertRaises(PermissionError):await self.c.receive(a)
        self.api.submit.assert_not_called()
    async def test_submit_real_requester_once_and_update_same_card_after_ten_seconds(self):
        await self.start();await self.c.receive(activity())
        await asyncio.gather(*self.c.tasks)
        self.api.submit.assert_awaited_once();self.assertEqual(self.api.submit.call_args.args[0]['requester'],'Real User')
        self.assertEqual(self.api.submit.call_args.args[1]['object_id'],'owner')
        self.assertGreaterEqual(self.msg.send.await_count,2);self.assertEqual(self.msg.update.call_args.args[1],'card-1');self.assertGreaterEqual(self.t,10)
    async def test_shared_resolver_overrides_configured_estate(self):
        self.api.resolve_report.return_value={'estate_id':'different-estate','report':'Discovered report'}
        await self.start()
        body=self.api.submit.call_args.args[0]
        self.assertEqual(body['estate_id'],'different-estate')
        self.assertEqual(body['report'],'Discovered report')
        self.assertEqual(body['mode'],'live')

    async def test_unknown_post_result_never_resubmitted(self):
        self.api.submit.side_effect=TimeoutError()
        await self.start()
        await self.c.receive(activity());self.api.submit.assert_awaited_once()
    async def test_askback_owner_and_stale_question(self):
        self.c.watch=lambda r:None
        await self.start()
        a=activity();a['id']='reply';a['value']={'action':'reply','case_id':'case1','question_id':'q','answers':{},'reply_text':'Use North'}
        self.api.get.return_value={'status':'CLARIFYING','question':{'id':'q'}}
        await self.c.receive(a);self.assertEqual(self.api.reply.call_args.args[1]['text'],'Use North')
        a['id']='reply2';a['value']['question_id']='old'
        with self.assertRaises(ValueError):await self.c.receive(a)
        a['from']['aadObjectId']='other';self.c.users.add('other')
        with self.assertRaises(PermissionError):await self.c.receive(a)
    async def test_transient_poll_failure_recovers_without_resubmit(self):
        self.api.get.side_effect=[TimeoutError(),{'case_id':'case1','status':'COMPLETED'}]
        await self.start();await asyncio.gather(*self.c.tasks)
        self.assertEqual(self.api.get.await_count,2)
        self.api.submit.assert_awaited_once()
        self.assertEqual((await self.store.get('active'))['status'],'closed')

    async def test_unavailable_and_failure_not_reported_as_verdict(self):
        self.api.get.side_effect=TimeoutError()
        await self.start();await asyncio.gather(*self.c.tasks)
        self.assertIn('Updates interrupted',json.dumps(self.msg.update.call_args.args[2]))
        card=s.render({'case_id':'case1','status':'FAILED'},None,'https://portal.example')
        self.assertIn('did not finish',json.dumps(card));self.assertNotIn('As designed',json.dumps(card))
    async def test_help_history_status_do_not_submit(self):
        self.api.history.return_value=[];self.api.health.return_value={'status':'ok'}
        for cmd in ('help','history','status'):
            a=activity();a['text']=cmd;await self.c.receive(a)
        self.api.submit.assert_not_called()
    def test_card_uses_portal_templates_hides_internal_ids_and_limits_size(self):
        value={'verdict':'Deviation','display':{'conclusion':{'direct_answer':'Values differ. native:abcdefabcdef', 'routing':'ENGINEER'},'queries':[]}}
        card=s.render({'case_id':'case1','mode':'REPLAY'},value,'https://portal.example')
        visible=json.dumps(card)
        self.assertNotIn('native:',visible);self.assertIn('Replay',visible);self.assertIn('Data Engineering',visible)
        self.assertLess(len(json.dumps(card).encode()),24000)
    async def test_attachment_ssrf_and_wrong_type_refused(self):
        for url,kind in [('http://localhost/private','image/png'),('https://evil.example/a','image/png'),('https://allowed.example/a','application/json')]:
            with self.assertRaises(ValueError):await s.image_attachment([dict(contentUrl=url,contentType=kind)],AsyncMock(),'not-a-real-token',{'allowed.example'})

    async def test_resume_stored_reference_without_resubmitting(self):
        record=dict(case_id='case1',user=self.c.user(activity()),ref={'serviceUrl':activity()['serviceUrl'],'conversation':activity()['conversation']},updated=0,message_id='old-card')
        await self.store.put('active',record)
        await self.c.restore();await asyncio.gather(*self.c.tasks)
        self.api.submit.assert_not_called()
        self.assertEqual(self.msg.update.call_args.args[1],'old-card')
        self.assertEqual((await self.store.get('active'))['status'],'closed')

    async def test_poll_timeout_is_not_an_investigation_verdict(self):
        self.api.get.return_value={'case_id':'case1','status':'RUNNING'}
        async def long_sleep(n):self.t+=3601
        self.c.sleep=long_sleep
        await self.start();await asyncio.gather(*self.c.tasks)
        self.assertIn('may still be running',json.dumps(self.msg.update.call_args.args[2]))
        self.api.result.assert_not_called()

    def test_utf8_card_symbols_survive_windows_subprocess(self):
        card=s.render({'case_id':'case1','status':'RUNNING','mode':'REPLAY'},None,'https://portal.example')
        self.assertNotIn('\u00c2',json.dumps(card,ensure_ascii=False))

class IntentAndCards(unittest.TestCase):
    def test_intents(self):
        for message,expected in [('help','help'),('hi','greeting'),('thanks','greeting'),('what can you do?','help'),('new','new'),('My report is wrong','candidate'),('42','candidate'),('In Sales, Revenue shows 42 but I expected 20.','candidate')]:
            self.assertEqual(s.ux.intent(message),expected,message)
    def test_confirm_missing_fields_and_explicit_start(self):
        c=s.ux.confirm('The report shows 42','draft')
        self.assertIn('not given',json.dumps(c));self.assertEqual(c['actions'][0]['data']['action'],'start')
    def test_adaptive_structure_names_and_size(self):
        value={'verdict':'Deviation','explanation':'movement_values duplicates product_id.','handoff':'movement_values product_id'}
        c=s.render({'case_id':'case','mode':'REPLAY','saved_date':'2026-12-01'},value,'https://portal.example')
        self.assertIn('movement_values',json.dumps(c));self.assertIn('Saved answer from 2026-12-01',json.dumps(c))
        self.assertEqual(c['body'][1]['style'],'attention')
        huge=s.render({'case_id':'case'},dict(value,handoff='word '*20000),'https://portal.example')
        self.assertLess(len(json.dumps(huge).encode()),24000)
    def test_askback_excludes_unmatched_and_duplicate_choices(self):
        state={'case_id':'case','ticket':{'text':'Inventory Health is wrong'},'question':{'id':'q','text':'Which report?', 'fields':[{'field':'report','choices':[{'id':str(i),'name':n} for i,n in enumerate(['Inventory Health','Inventory Health','Unrelated Billing','Other health'])]}]}}
        c=s.render(state,None,'https://portal.example');v=json.dumps(c)
        self.assertNotIn('Unrelated Billing',v);self.assertEqual(v.count('Inventory Health'),2)
        self.assertIn('Something else',v)

class RegressionCards(unittest.TestCase):
    def test_report_suffixes_preserve_choices_and_payload(self):
        choices=[{'id':'first','name':'Inventory Health 0fd86f'},{'id':'second','name':'Inventory Health e1b8e1'}]
        state={'case_id':'case','ticket':{'text':'In Inventory Health'},'question':{'id':'q','text':'Which report?', 'fields':[{'field':'report','choices':choices}]}}
        c=s.render(state,None,'https://portal.example')
        actions=[a for b in c['body'] for a in b.get('actions',[]) if a.get('data',{}).get('answers')]
        self.assertEqual(len(actions),2)
        for a,choice in zip(actions,choices):
            self.assertIn(choice['name'],a['title']);self.assertEqual(a['data']['answers']['report'],choice['id'])
    def test_heartbeat_keeps_current_action(self):
        c=s.render({'case_id':'case','status':'RUNNING','progress':[{'phase':'Query started','sentence':'Checking Gold now.'},{'phase':'Heartbeat','sentence':'The runner is still working.'}]},None,'https://portal.example')
        v=json.dumps(c);self.assertIn('Checking Gold now.',v);self.assertNotIn('The runner is still working.',v);self.assertIn('Refresh status',v)

class ConfirmationTests(ChannelTests):
    async def test_greetings_help_and_missing_never_submit(self):
        for i,t in enumerate(['hi','thanks','what can you do?','help','new','My report is wrong']):
            a=activity();a.update(id=str(i),text=t);await self.c.receive(a)
        self.api.submit.assert_not_called()
    async def test_text_only_is_draft_edit_and_duplicate_start(self):
        await self.c.receive(activity());self.api.submit.assert_not_called()
        identity=next(iter(self.c.drafts));a=activity();a.update(id='start',value={'action':'start','draft_id':identity})
        await self.c.receive(a);a['id']='second-click';await self.c.receive(a)
        self.api.submit.assert_awaited_once()
    async def test_expired_draft_never_submits(self):
        await self.c.receive(activity());identity=next(iter(self.c.drafts));self.t=1801
        a=activity();a.update(id='start',value={'action':'start','draft_id':identity});await self.c.receive(a)
        self.api.submit.assert_not_called()
    async def test_saved_answer_requires_explicit_choice(self):
        self.api.history.return_value=[dict(id='case1',ticket_text=activity()['text'],estate='fixture',status='COMPLETED',started_at='2026-12-01')]
        await self.c.receive(activity());self.api.submit.assert_not_called()
        self.assertIn('Show saved answer',json.dumps(self.msg.send.call_args.args[1]))
        a=activity();a.update(id='show',value={'action':'saved','draft_id':next(iter(self.c.drafts))});await self.c.receive(a)
        self.api.submit.assert_not_called();self.api.result.assert_awaited_once()

if __name__=='__main__':unittest.main()
