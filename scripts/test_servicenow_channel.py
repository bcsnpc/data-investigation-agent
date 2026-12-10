"""Offline channel contracts: no ServiceNow, estate or provider calls."""
import asyncio
from copy import deepcopy
from decimal import Decimal
import hashlib
import hmac
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch, AsyncMock
import time
import shutil

ROOT = Path(__file__).resolve().parents[1] / 'apps' / 'servicenow-connector'


def module(name):
    spec = importlib.util.spec_from_file_location('sn_' + name, ROOT / (name + '.py'))
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value); return value


security, channel, renderer = module('security'), module('channel'), module('renderer')
snow_transport = module('snow')
durable_store = module('store')
durable_worker = module('worker')
api_transport = module('api')
service_identity = module('service_identity')


class ServiceIdentityTests(unittest.TestCase):
    def setUp(self):
        self.settings={'tenant':'home','principal_id':'machine','client_id':'client','audience':'aud',
                       'users':[{'tenant_id':'caller-tenant','object_id':'caller','name':'Native name'}]}
        self.claims={'tid':'home','oid':'machine','azp':'client','roles':['DIA.Invoke']}
        self.env={'HTTP_AUTHORIZATION':'Bearer synthetic','HTTP_X_DIA_SERVICE':'servicenow',
                  'HTTP_X_DIA_SERVICE_TENANT':'caller-tenant','HTTP_X_DIA_SERVICE_USER':'caller',
                  'PATH_INFO':'/v1/investigations','REQUEST_METHOD':'GET'}
    def resolve(self):
        return service_identity.ServiceIdentity(self.settings,verify=lambda t:self.claims).resolve(self.env)
    def test_exact_machine_and_configured_caller(self):
        self.assertEqual(self.resolve()['name'],'Native name')
        for field in ('tid','oid','azp','roles'):
            old=self.claims[field];self.claims[field]='other'
            with self.assertRaises(PermissionError): self.resolve()
            self.claims[field]=old
    def test_no_teams_state_stop_or_other_caller(self):
        for path in ('/v1/teams/state/abc','/v1/investigations/'+('a'*32)+'/stop','/admin'):
            self.env['PATH_INFO']=path
            with self.assertRaises(PermissionError): self.resolve()
        self.env['PATH_INFO']='/v1/investigations'
        self.env['HTTP_X_DIA_SERVICE_USER']='someone-else'
        with self.assertRaises(PermissionError): self.resolve()


class APIPortTests(unittest.IsolatedAsyncioTestCase):
    async def test_report_lookup_retries_timeouts_only(self):
        import httpx
        calls=[]
        async def handler(request):
            calls.append(request.url.path)
            if len(calls)<3: raise httpx.ReadTimeout('private details',request=request)
            return httpx.Response(200,json={'estate_id':'test'})
        async def token(): return 'test-token'
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            api=api_transport.API('https://example.test',token,client=client)
            with patch.object(api_transport.asyncio,'sleep',new_callable=AsyncMock):
                self.assertEqual(await api.resolve_report('question',{'tenant_id':'t','object_id':'u'}),{'estate_id':'test'})
        self.assertEqual(calls,['/v1/resolve-report']*3)

    async def test_lookup_exhaustion_is_safe_and_submit_never_retries(self):
        import httpx
        calls=[]
        async def handler(request):
            calls.append(request.url.path)
            raise httpx.ReadTimeout('private details',request=request)
        async def token(): return 'test-token'
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            api=api_transport.API('https://example.test',token,client=client)
            with patch.object(api_transport.asyncio,'sleep',new_callable=AsyncMock):
                with self.assertRaisesRegex(TimeoutError,'^DIA_REPORT_LOOKUP_TIMEOUT$'):
                    await api.resolve_report('question',{'tenant_id':'t','object_id':'u'})
            with self.assertRaises(httpx.ReadTimeout):
                await api.submit({}, {'tenant_id':'t','object_id':'u'})
        self.assertEqual(calls,['/v1/resolve-report']*3+['/v1/investigations'])

    async def test_replay_without_start_time_has_no_invented_date(self):
        import httpx
        async def handler(request):
            return httpx.Response(200, json={'investigations':[
                {'id':i,'status':'COMPLETED','estate':'test','ticket_text':'A question','started_at':None}
                for i in ('saved1','saved2')]})
        async def token(): return 'test-token'
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            api=api_transport.API('https://example.test',token,client=client)
            result=await api.saved('A question','test',{'tenant_id':'t','object_id':'u'})
        self.assertEqual(result,{'case_id':'saved1','date':'unknown date'})

    async def test_summary_description_blank_line_matches_saved_ticket(self):
        import httpx
        async def handler(request):
            self.assertEqual(request.url.params['search'], 'Revenue differs this month')
            return httpx.Response(200, json={'investigations':[
                {'id':'saved','status':'COMPLETED','estate':'test',
                 'ticket_text':'Revenue differs this month','started_at':'2026-12-03'}]})
        async def token(): return 'test-token'
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            api=api_transport.API('https://example.test',token,client=client)
            result=await api.saved('Revenue differs\n\nthis month','test',{'tenant_id':'t','object_id':'u'})
        self.assertEqual(result['case_id'],'saved')

    async def test_saved_requires_exact_ticket_estate_and_completed_state(self):
        import httpx
        seen=[]
        async def handler(request):
            seen.append(request)
            return httpx.Response(200, json={'investigations':[
                {'id':'wrong','status':'COMPLETED','estate':'other','ticket_text':'My number is wrong'},
                {'id':'near','status':'COMPLETED','estate':'test','ticket_text':'My number is wrong today'},
                {'id':'active','status':'RUNNING','estate':'test','ticket_text':'My number is wrong'},
                {'id':'saved','status':'COMPLETED','estate':'test','ticket_text':'My number is wrong','started_at':'2026-12-03'}]})
        async def token(): return 'test-token'
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            api=api_transport.API('https://example.test',token,client=client)
            result=await api.saved('My number is wrong','test',{'tenant_id':'tenant','object_id':'caller'})
        self.assertEqual(result,{'case_id':'saved','date':'2026-12-03'})
        self.assertEqual(seen[0].headers['X-DIA-Service'],'servicenow')
        self.assertNotIn('X-DIA-Teams-User',seen[0].headers)

    def test_api_refuses_credentials_paths_and_case_traversal(self):
        for url in ('http://example.test','https://user:pass@example.test','https://example.test/path'):
            with self.assertRaises(ValueError): api_transport.API(url,None)
        for value in ('../state','a/b','?x=1'):
            with self.assertRaises(ValueError): api_transport.identity(value)


class DurabilityTests(unittest.IsolatedAsyncioTestCase):
    def test_nonfinite_and_negative_costs_refused(self):
        for value in ('NaN', 'Infinity', '-0.01'):
            with self.assertRaises(ValueError): durable_store.money(value)
        self.assertEqual(durable_store.money('0.125'), Decimal('0.125'))

    async def test_uncertain_submission_is_not_repeated_or_reported_with_secrets(self):
        from contextlib import asynccontextmanager
        reports, finishes, calls = [], [], []
        class Store:
            async def take(self): return ('lease', event())
            async def incident(self, incident): return None
            @asynccontextmanager
            async def locked(self, incident): yield True
            async def finish(self, *args, **kwargs): finishes.append(kwargs)
            async def active(self): return []
        class Channel:
            async def process(self, e):
                calls.append(e)
                raise TimeoutError('private credential must not be logged')
        async def report(*args): reports.append(args)
        await durable_worker.Worker(Store(), Channel(), report).tick()
        self.assertEqual(len(calls), 1)
        self.assertEqual(finishes, [{'attention': True}])
        self.assertEqual(reports[0][0], 'TimeoutError')
        self.assertNotIn('private credential', str(reports))

    async def test_poll_rechecks_phase_after_acquiring_lock(self):
        from contextlib import asynccontextmanager
        calls=[]
        class Store:
            async def take(self): return None
            async def active(self): return [{'incident_id':'a'*32,'phase':'running'}]
            @asynccontextmanager
            async def locked(self, incident): yield True
            async def incident(self, incident): return {'incident_id':incident,'phase':'complete'}
        class Channel:
            async def poll(self, record): calls.append(record)
        async def report(*args): pass
        await durable_worker.Worker(Store(), Channel(), report).tick()
        self.assertFalse(calls)

    async def test_pending_write_failure_moves_poll_to_attention(self):
        from contextlib import asynccontextmanager
        saved=[]
        class Store:
            async def take(self): return None
            async def active(self): return [{'incident_id':'a'*32,'phase':'running'}]
            @asynccontextmanager
            async def locked(self, incident): yield True
            async def incident(self, incident): return {'incident_id':incident,'phase':'running'}
            async def save(self, record): saved.append(dict(record))
        class Channel:
            async def poll(self, record): raise RuntimeError('SN_WRITE_RECONCILIATION_REQUIRED')
            async def fail(self, record, message): raise RuntimeError('SN_WRITE_RECONCILIATION_REQUIRED')
        async def report(*args): pass
        await durable_worker.Worker(Store(), Channel(), report).tick()
        self.assertEqual(saved[0]['phase'], 'attention')

    async def test_failure_handoff_does_not_resubmit_or_release_budget(self):
        handed=[]
        record={'incident_id':'a'*32,'phase':'submit-pending'}
        class Store:
            async def incident(self, incident): return dict(record)
        class Channel:
            async def fail(self, record, message): handed.append((record,message))
        async def report(*args): pass
        await durable_worker.Worker(Store(),Channel(),report).handoff('a'*32)
        self.assertEqual(len(handed),1)
        self.assertIn('needs review',handed[0][1])


class TransportTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.calls = []
        self.effects = {}
        outer = self
        class Response:
            status_code = 200
            def __init__(self, body): self.body = body
            def json(self): return self.body
        class Client:
            async def request(self, method, url, **kwargs):
                outer.calls.append((method, url, kwargs))
                if url.endswith('/oauth_token.do'):
                    return Response({'access_token':'test-only-token','token_type':'Bearer','expires_in':300})
                return Response({'result': {'sys_id':'b'*32,'assignment_group':{'value':outer.native_group}}})
        class Effects:
            async def claim(self, incident, key, payload):
                if key in outer.effects:return outer.effects[key]
                outer.effects[key]='pending';return 'new'
            async def done(self, incident, key):outer.effects[key]='done'
        async def credentials():return 'test-client','test-secret'
        self.native_group='d'*32
        self.client=Client()
        self.snow=snow_transport.Snow('https://sandbox.service-now.com',credentials,Effects(),
            group='d'*32,routing_groups=['e'*32],states={'in_progress':'2','awaiting_caller':'3','resolved':'6'},client=self.client)

    async def test_dedicated_oauth_reused_and_write_fields_mapped(self):
        await self.snow.write('b'*32,{'comments':'Read-only answer','state':'in_progress'},key='one')
        await self.snow.write('b'*32,{'work_notes':'Checked evidence'},key='two')
        self.assertEqual(sum(url.endswith('/oauth_token.do') for _,url,_ in self.calls),1)
        self.assertEqual([kw['json'] for method,url,kw in self.calls if method=='PATCH'][0]['state'],'2')
        self.assertNotIn('admin',str(self.calls))
        self.assertTrue(all('/api/global/dia_channel/incidents/' in url for method,url,_ in self.calls if method=='PATCH'))
        self.assertFalse(any('/api/now/table/' in url for _,url,_ in self.calls))

    async def test_done_effect_does_not_duplicate_journal(self):
        await self.snow.write('b'*32,{'comments':'Answer'},key='one')
        await self.snow.write('b'*32,{'comments':'Answer'},key='one')
        self.assertEqual(sum(method=='PATCH' for method,_,_ in self.calls),1)

    async def test_uncertain_effect_is_not_retried(self):
        self.effects['one']='pending'
        with self.assertRaisesRegex(RuntimeError,'RECONCILIATION'):
            await self.snow.write('b'*32,{'comments':'Answer'},key='one')
        self.assertFalse(self.calls)

    async def test_wrong_group_never_written(self):
        self.native_group='f'*32
        with self.assertRaises(PermissionError):
            await self.snow.write('b'*32,{'comments':'Answer'},key='one')
        self.assertFalse(any(method=='PATCH' for method,_,_ in self.calls))

    async def test_reject_fields_routes_and_state_before_network(self):
        for body in ({'priority':'1'},{'assignment_group':'f'*32},{'state':'closed'},{'comments':'x'*12001}):
            with self.assertRaises(ValueError):await self.snow.write('b'*32,body,key='one')
        self.assertFalse(self.calls)

    async def test_reject_url_in_identifier(self):
        with self.assertRaises(ValueError):await self.snow.image('https://attacker.test')
        self.assertFalse(self.calls)

    async def test_attachment_stream_bound_and_magic(self):
        outer=self
        payload=b'\x89PNG\r\n\x1a\n'+b'synthetic'
        class Response:
            status_code=200
            def json(self):return {'result':[{'sys_id':'a'*32,'table_sys_id':'b'*32,'table_name':'incident',
                'content_type':'image/png','size_bytes':len(payload)}]}
        original=self.client.request
        async def request(method,url,**kwargs):
            if url.endswith('/api/now/attachment'):return Response()
            return await original(method,url,**kwargs)
        class Stream:
            status_code=200
            headers={'content-type':'image/png'}
            async def __aenter__(self):return self
            async def __aexit__(self,*args):pass
            async def aiter_bytes(self):yield payload
        self.client.request=request
        self.client.stream=lambda *args,**kwargs:Stream()
        self.assertTrue((await self.snow.image('b'*32)).startswith('data:image/png;base64,'))
        payload=b'not a PNG'
        with self.assertRaisesRegex(ValueError,'MAGIC'):await self.snow.image('b'*32)
        payload=b'x'*(snow_transport.LIMIT+1)
        self.assertIsNone(await self.snow.image('b'*32))


def event(**overrides):
    value = dict(event_id='a'*32, incident_id='b'*32, number='INC001', kind='new', caller_id='c'*32,
                 caller_name='Test Caller', caller_email='caller@example.test', actor_id='c'*32,
                 actor_username='caller', assignment_group='d'*32, short_description='A report is wrong',
                 description='The card shows 308 rather than 262.', attachments=False)
    value.update(overrides); return value


class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.body = json.dumps(event()).encode(); self.ts = '1800000000'; self.key = b'x'*32
    def signature(self, body=None):
        return hmac.new(self.key, self.ts.encode()+b'\n'+(body or self.body), hashlib.sha256).hexdigest()
    def test_valid(self):
        self.assertEqual(security.authenticate(self.body,self.ts,self.signature(),self.key,now=1800000000),event())
    def test_invalid_signature(self):
        with self.assertRaises(PermissionError): security.authenticate(self.body,self.ts,'0'*64,self.key,now=1800000000)
    def test_expired_and_future(self):
        for now in (1800000301,1799999699):
            with self.assertRaises(PermissionError): security.authenticate(self.body,self.ts,self.signature(),self.key,now=now)
    def test_body_tampering(self):
        with self.assertRaises(PermissionError): security.authenticate(self.body+b' ',self.ts,self.signature(),self.key,now=1800000000)
    def test_duplicate_json(self):
        body=self.body[:-1]+b',"kind":"reply"}'
        with self.assertRaises(ValueError): security.authenticate(body,self.ts,self.signature(body),self.key,now=1800000000)
    def test_schema_disallows_credentials_and_urls(self):
        for key in ('password','callback_url','requester','mode'):
            with self.assertRaises(ValueError): security.validate(event(**{key:'secret'}))
    def test_bounds_and_identifiers(self):
        for patch in ({'incident_id':'../incident'}, {'text':'x'*6001}, {'attachments':'true'}, {'kind':'delete'}):
            with self.assertRaises(ValueError): security.validate(event(**patch))


class MemoryStore:
    """Test double only; explicitly not a production durability claim."""
    def __init__(self): self.events=set(); self.records={}; self.reservations={}; self.spent=Decimal('0')
    async def enqueue(self,e):
        key=(e['incident_id'],e['event_id'])
        if key in self.events:return False
        self.events.add(key);return True
    async def incident(self,i):return deepcopy(self.records.get(i))
    async def save(self,r):self.records[r['incident_id']]=deepcopy(r)
    async def reserve(self,i,forecast,stop,cap):
        if i in self.reservations:return False
        if self.spent+sum(self.reservations.values())+forecast>min(stop,cap):return False
        self.reservations[i]=forecast;return True
    async def settle(self,i,cost):self.spent+=cost;self.reservations.pop(i,None)


class API:
    def __init__(self):self.submissions=[];self.replies=[];self.saved_value=None;self.state={'status':'RUNNING','progress':[]}
    async def saved(self,*args):return self.saved_value
    async def resolve_report(self,*args):return {'estate_id':'test-estate'}
    async def submit(self,body,caller):self.submissions.append((body,caller));return {'case_id':'e'*32}
    async def reply(self,*args):self.replies.append(args)
    async def status(self,*args):return self.state
    async def result(self,*args):return {'verdict':'AS_DESIGNED'}


class Snow:
    def __init__(self):self.writes={}
    async def write(self,i,body,*,key):self.writes.setdefault(key,(i,body))
    async def image(self,i):return None


class Render:
    def question(self,q):return q['text']
    def progress(self,e):return e['sentence']
    def final(self,*args):return {'verdict':'AS_DESIGNED','routing':'Business owner','customer':'As designed',
                                'engineer':'Checked definition','cost':0.5}


class FlowTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store,self.api,self.snow=MemoryStore(),API(),Snow()
        self.app=channel.Channel(store=self.store,dia=self.api,snow=self.snow,render=Render(),
            callers={'caller@example.test':{'name':'Test Caller','object_id':'bound-user'}}, group='d'*32,
            default_group='f'*32,routing={'Business owner':'1'*32},estate='test-estate',portal='https://portal.example.test')
    async def start(self):
        await self.app.process(event());return await self.store.incident('b'*32)
    async def test_duplicate_event(self):
        self.assertEqual(await self.app.accept(event()),'queued')
        self.assertEqual(await self.app.accept(event()),'duplicate')
    async def test_report_clarification_has_no_admission_until_answer(self):
        calls=[]
        async def route(text,caller,selection=''):
            calls.append(selection)
            if selection=='chosen':return {'estate_id':'hospital','report':'Visits'}
            return {'question':'Which report?', 'choices':[{'id':'chosen','name':'Visits','detail':'Clinical'}]}
        self.api.resolve_report=route
        record=await self.start()
        self.assertEqual(record['phase'],'report-choice')
        self.assertFalse(self.api.submissions);self.assertFalse(self.store.reservations)
        await self.app.process(event(kind='reply',text='1'))
        body=self.api.submissions[0][0]
        self.assertEqual(body['estate_id'],'hospital');self.assertEqual(body['report'],'Visits')
        self.assertEqual(calls,['','chosen'])
    async def test_report_free_text_routes_without_changing_original_question(self):
        lookups=[]
        async def route(text,caller,selection=''):
            lookups.append(text)
            if 'Revenue' in text:return {'estate_id':'billing'}
            return {'question':'Which report?', 'choices':[]}
        self.api.resolve_report=route
        record=await self.start();original=record['text']
        await self.app.process(event(kind='reply',text='Revenue'))
        body=self.api.submissions[0][0]
        self.assertEqual(body['estate_id'],'billing');self.assertTrue(body['text'].startswith(original))
        self.assertEqual(lookups[-1],'Revenue')
    async def test_loop_and_other_group(self):
        for e in (event(actor_username='dia.integration'),event(assignment_group='0'*32)):
            self.assertEqual(await self.app.accept(e),'ignored')
    async def test_unlisted_caller(self):
        await self.app.process(event(caller_email='other@example.test'))
        self.assertFalse(self.api.submissions)
        self.assertEqual(next(iter(self.snow.writes.values()))[1]['assignment_group'],'f'*32)
    async def test_submit_once_and_real_caller(self):
        await self.start();await self.app.process(event(event_id='1'*32))
        self.assertEqual(len(self.api.submissions),1)
        self.assertEqual(self.api.submissions[0][0]['requester'],'Test Caller')
        self.assertEqual(self.api.submissions[0][0]['estate_id'],'test-estate')
    async def test_saved_never_silent_replay(self):
        self.api.saved_value={'date':'2026-12-01'};r=await self.start()
        self.assertEqual(r['phase'],'saved-choice');self.assertFalse(self.api.submissions)
        await self.app.process(event(kind='reply',text='Show saved answer'))
        self.assertEqual(self.api.submissions[0][0]['mode'],'replay')
    async def test_existing_saved_answer_is_read_without_resubmission(self):
        self.api.saved_value={'date':'2026-12-01','case_id':'saved-case'}
        self.api.state={'status':'COMPLETED','mode':'LIVE'}
        await self.start()
        self.assertFalse(self.api.submissions)
        await self.app.process(event(kind='reply',text='Show saved answer'))
        record=await self.store.incident('b'*32)
        self.assertEqual(record['case_id'],'saved-case')
        self.assertEqual(record['phase'],'complete')
        self.assertEqual(record['mode'],'replay')
        self.assertFalse(self.api.submissions)
        self.assertFalse(self.store.reservations)
    async def test_replay_does_not_charge_saved_cost(self):
        self.api.saved_value={'date':'2026-12-01'};await self.start();self.store.spent=Decimal('9')
        await self.app.process(event(kind='reply',text='Show saved answer'))
        self.api.state={'status':'COMPLETED'}
        await self.app.poll(await self.store.incident('b'*32))
        self.assertEqual(self.store.spent,Decimal('9'));self.assertFalse(self.store.reservations)
    async def test_budget_includes_reservations(self):
        limits=channel.deployment_limits('servicenow')
        self.store.spent=Decimal(limits.stop_microdollars-limits.forecast_microdollars)/1000000+Decimal('0.01')
        r=await self.start()
        self.assertFalse(self.api.submissions);self.assertEqual(r['phase'],'attention')
    async def test_report_timeout_handoff_explains_no_run_started(self):
        with patch.object(self.api,'resolve_report',new_callable=AsyncMock,side_effect=TimeoutError('DIA_REPORT_LOOKUP_TIMEOUT')):
            r=await self.start()
        self.assertEqual(r['phase'],'attention')
        self.assertFalse(self.api.submissions)
        self.assertFalse(self.store.reservations)
        self.assertIn('No investigation was started',str(self.snow.writes))
    async def test_progress_at_most_three(self):
        r=await self.start()
        self.api.state['progress']=[{'phase':p,'sentence':'Captured finding'} for p in ('Pick target','Finding','Checks','Query')]*10
        await self.app.poll(r);await self.app.poll(r)
        self.assertEqual(len(self.snow.writes),4)
    async def test_ask_back_number_and_actor(self):
        r=await self.start();self.api.state={'status':'CLARIFYING','question':{'id':'question','text':'Which report?',
            'fields':[{'field':'report','choices':[{'id':'actual-id','name':'Exact report'}]}]}}
        await self.app.poll(r)
        await self.app.process(event(kind='reply',actor_id='0'*32,text='1'));self.assertFalse(self.api.replies)
        await self.app.process(event(kind='reply',text='1'))
        self.assertEqual(self.api.replies[0][1]['answers'],{'report':'actual-id'})
    async def test_free_text(self):
        r=await self.start();r.update(phase='waiting',question={'id':'q','fields':[]});await self.store.save(r)
        await self.app.process(event(kind='reply',text='Use all dates'))
        self.assertEqual(self.api.replies[0][1]['text'],'Use all dates')
    async def test_final_routes_without_auto_resolve(self):
        r=await self.start();self.api.state={'status':'COMPLETED'};await self.app.poll(r)
        fields=self.snow.writes['final:'+'e'*32][1]
        self.assertEqual(fields['state'],'in_progress');self.assertEqual(fields['assignment_group'],'1'*32)
        self.assertEqual(self.store.spent,Decimal('0.5'))
    async def test_failure_handoff(self):
        r=await self.start();self.api.state={'status':'FAILED'};await self.app.poll(r)
        self.assertEqual(self.store.records['b'*32]['phase'],'attention')
        self.assertIn('b'*32,self.store.reservations)

    async def test_admission_refusal_retains_link_and_releases_only_proven_zero(self):
        self.api.state = {'status':'FAILED','error':'ADMISSION_REFUSED'}
        async def result(*args):
            return {'worker_started':False,'admission_reason':'DEMO_ADMISSION_STOP',
                    'message':'Untrusted text must not be displayed'}
        self.api.result = result
        record = await self.start()
        self.assertEqual(record['case_id'], 'e'*32)
        self.assertEqual(record['phase'], 'attention')
        self.assertNotIn('b'*32, self.store.reservations)
        notes = '\n'.join(x[1].get('work_notes','') for x in self.snow.writes.values())
        self.assertIn('spending limit', notes)
        self.assertIn('e'*32, notes)
        self.assertNotIn('Untrusted', notes)
        self.assertNotIn('started investigating', notes)

    async def test_unknown_refusal_does_not_release_reservation(self):
        self.api.state = {'status':'FAILED','error':'ADMISSION_REFUSED'}
        async def result(*args): return {'worker_started':False,'admission_reason':'UNKNOWN'}
        self.api.result = result
        await self.start()
        self.assertIn('b'*32, self.store.reservations)


@unittest.skipUnless(shutil.which('node'), 'Node display renderer tested separately; absent from worker image')
class RendererTests(unittest.TestCase):
    def test_actual_api_cost_and_conversation_total_are_preserved(self):
        for result, expected in [({'cost':{'charged_microdollars':844087}},.844087),
                                 ({'conversation_cost_microdollars':1161252,'cost':{'charged_microdollars':2}},1.161252),
                                 ({'cost':{'charged_microdollars':0}},0)]:
            value=renderer.Renderer().final({'mode':'live'},result,'https://portal.example.test')
            self.assertEqual(value['cost'],expected)
            self.assertIn(f'${expected:.6f}',value['engineer'])

    def test_missing_or_invalid_cost_does_not_release_reservation(self):
        for result in [{},{'cost':{'charged_microdollars':-1}},{'cost':{'charged_microdollars':'unknown'}}]:
            value=renderer.Renderer().final({'mode':'live'},result,'https://portal.example.test')
            self.assertIsNone(value['cost'])

    def test_evidence_preserves_named_values_without_guessing_the_measure(self):
        result={'verdict':'UNRESOLVED','display':{'queries':[{'layer':'Gold','object':'movement_values',
            'rows':[{'units_sum':1420,'record_count':19}]}]}}
        value=renderer.Renderer().final({'mode':'REPLAY'},result,'https://portal.example.test')
        self.assertIn('units_sum = 1,420',value['engineer'])
        self.assertIn('record_count = 19',value['engineer'])
        self.assertIn('movement_values',value['engineer'])

    def test_plain_question_with_distinct_numbers(self):
        text=renderer.Renderer().question({'text':'Which report?', 'fields':[{'choices':[
            {'id':'a','name':'Inventory Health e1b8e1'}, {'id':'b','name':'Inventory Health 0fd86f'}]}]})
        self.assertIn('1.',text);self.assertIn('2.',text)
        self.assertIn('e1b8e1',text);self.assertIn('0fd86f',text)
        self.assertNotIn('{',text)
    def test_journal_bounded_and_plain(self):
        result={'verdict':'AS_DESIGNED','display':{'conclusion':{'direct_answer':'The definition differs.',
            'routing':'BUSINESS_OWNER','undecided':['established=false']},'queries':[]}}
        value=renderer.Renderer().final({'mode':'REPLAY'},result,'https://portal.example.test')
        self.assertIn('Saved answer',value['customer'])
        self.assertNotIn('=false',value['engineer']);self.assertLess(len(value['engineer']),12000)


class ReceiverTests(unittest.IsolatedAsyncioTestCase):
    async def request(self, *, ready=True, signed=True, body=None, tick=False, enabled=True):
        with patch.dict('sys.modules', {'security': security}): receiver = module('receiver')
        accepted=[]
        class Port:
            async def accept(self,e):accepted.append(e);return 'queued'
        async def worker_tick(tick_id):
            accepted.append(tick_id)
            return 'processed'
        app=receiver.create_app(Port(),lambda:b'x'*32,durable_ready=lambda:ready,
                                tick=worker_tick if tick else None, enabled=lambda: enabled)
        data=body if body is not None else json.dumps(event()).encode()
        timestamp=str(int(time.time()))
        digest=hmac.new(b'x'*32,timestamp.encode()+b'\n'+data,hashlib.sha256).hexdigest() if signed else '0'*64
        scope={'type':'http','path':'/api/servicenow/tick' if tick else '/api/servicenow/events','method':'POST','headers':[
            (b'content-type',b'application/json'),(b'x-dia-timestamp',timestamp.encode()),(b'x-dia-signature',digest.encode())]}
        sent=[]
        async def receive():return {'type':'http.request','body':data}
        async def send(value):sent.append(value)
        await app(scope,receive,send)
        return sent[0]['status'],accepted
    async def test_signed_queued(self):
        status,accepted=await self.request();self.assertEqual(status,202);self.assertEqual(len(accepted),1)
    async def test_forged_refused(self):
        status,accepted=await self.request(signed=False);self.assertEqual(status,401);self.assertFalse(accepted)
    async def test_no_durable_store_no_admission(self):
        status,accepted=await self.request(ready=False);self.assertEqual(status,503);self.assertFalse(accepted)
    async def test_paused_connector_never_queues(self):
        status,accepted=await self.request(enabled=False);self.assertEqual(status,503);self.assertFalse(accepted)
    async def test_oversize_refused(self):
        status,accepted=await self.request(body=b'x'*32769);self.assertEqual(status,413);self.assertFalse(accepted)
    async def test_signed_wakeup_is_awaited_and_never_becomes_a_ticket(self):
        status,accepted=await self.request(body=json.dumps({'tick_id':'a'*32}).encode(),tick=True)
        self.assertEqual(status,202);self.assertEqual(accepted,['a'*32])
    async def test_tick_rejects_event_payload_and_forged_signature(self):
        status,accepted=await self.request(body=json.dumps(event()).encode(),tick=True)
        self.assertEqual(status,400);self.assertFalse(accepted)
        status,accepted=await self.request(body=json.dumps({'tick_id':'a'*32}).encode(),tick=True,signed=False)
        self.assertEqual(status,401);self.assertFalse(accepted)


class RuntimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_startup_checks_durable_store_and_shutdown_closes_clients(self):
        with patch.dict('sys.modules', {'security':security}): receiver=module('receiver')
        with patch.dict('sys.modules', {'api':api_transport,'channel':channel,'receiver':receiver,
                'renderer':renderer,'snow':snow_transport,'store':durable_store,'worker':durable_worker}):
            runtime=module('runtime')
        calls=[]
        class Conn:
            async def __aenter__(self): return self
            async def __aexit__(self,*args): pass
            async def execute(self,sql): calls.append(sql)
        class Client:
            async def aclose(self): calls.append('closed')
        async def connect(): return Conn()
        async def secrets(name):
            calls.append(name)
            return 'x'*32
        async def token(): raise AssertionError('No API token required on startup')
        config={'instance':'https://example.service-now.com','group':'a'*32,'routes':{},
            'default_group':'b'*32,'states':{'in_progress':'2','awaiting_caller':'3','resolved':'6'},
            'api_url':'https://example.test','callers':{},'estate':'test','portal_url':'https://example.test',
            'enabled':False}
        app=runtime.create_runtime(config,secrets=secrets,connect=connect,token=token,
                                   snow_client=Client(),api_client=Client())
        messages=iter([{'type':'lifespan.startup'},{'type':'lifespan.shutdown'}]);sent=[]
        async def receive(): return next(messages)
        async def send(value): sent.append(value)
        await app({'type':'lifespan'},receive,send)
        self.assertEqual([v['type'] for v in sent],['lifespan.startup.complete','lifespan.shutdown.complete'])
        self.assertEqual(calls.count('closed'),2)
        self.assertIn('SELECT tick_id FROM dia_servicenow.ticks LIMIT 0',calls)
        self.assertNotIn('servicenow-dia-client-secret',calls)


if __name__=='__main__':unittest.main()
