"""Staging facade: service callers see only their own cases; browser flow stays shared."""
import importlib.util
import io
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch

SOURCE=Path(__file__).resolve().parents[1]/'infra/servicenow/web-overlay/demo_cloud_auth.py'


@unittest.skipUnless(SOURCE.exists(), 'Web overlay is tested in the full repository; worker image excludes web deployment files')
class FacadeTests(unittest.TestCase):
    def setUp(self):
        stub=types.ModuleType('investigator.adapters.demo_cloud_identity');stub.EntraIdentity=object
        with patch.dict('sys.modules',{'investigator.adapters.demo_cloud_identity':stub}):
            spec=importlib.util.spec_from_file_location('investigator.sn_overlay_auth',SOURCE)
            self.auth=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.auth)
        class Identity:
            def resolve(self,env): return {'name':'Owner','object_id':'owner'}
        self.identity=Identity()
        self.rows=[{'id':'a'*32,'estate':'test','requester_object_id':'owner'},
                   {'id':'b'*32,'estate':'test','requester_object_id':'other'}]
        self.service=types.SimpleNamespace(estates={'test':{}},list_history=lambda **kw:self.rows,
            history=types.SimpleNamespace(get=lambda case:next(r for r in self.rows if r['id']==case)))
        self.app=self.auth.cloud_facade(self.service,self.identity,hostname='main.example.test',
            assets=Path('.'),tickets=[],service_identity=self.identity,additional_hosts=['stage.example.test'])

    def call(self,path='/v1/investigations',*,bearer=True,host='stage.example.test'):
        env={'PATH_INFO':path,'HTTP_HOST':host,'REQUEST_METHOD':'GET','QUERY_STRING':'','wsgi.input':io.BytesIO()}
        if bearer: env['HTTP_AUTHORIZATION']='Bearer synthetic'
        response=[]
        data=b''.join(self.app(env,lambda status,headers:response.append(status)))
        return response[0],json.loads(data)

    def test_service_history_is_caller_scoped(self):
        status,value=self.call()
        self.assertEqual(status,'200 OK');self.assertEqual(value['investigations'],self.rows[:1])

    def test_report_route_is_authenticated_and_does_not_submit(self):
        seen=[]
        self.service.resolve_report=lambda text,selection: seen.append((text,selection)) or {'estate_id':'clinical'}
        raw=json.dumps({'text':'Visits is different','selection':''}).encode()
        env={'PATH_INFO':'/v1/resolve-report','HTTP_HOST':'stage.example.test','REQUEST_METHOD':'POST',
             'CONTENT_LENGTH':str(len(raw)),'wsgi.input':io.BytesIO(raw),'HTTP_AUTHORIZATION':'Bearer synthetic'}
        response=[]
        result=json.loads(b''.join(self.app(env,lambda status,headers:response.append(status))))
        self.assertEqual(response,['200 OK']);self.assertEqual(result,{'estate_id':'clinical'})
        self.assertEqual(seen,[('Visits is different','')])
        env.update(HTTP_ORIGIN='https://other.test', **{'wsgi.input':io.BytesIO(raw)})
        response=[]
        self.app(env,lambda status,headers:response.append(status))
        self.assertEqual(response,['403 Forbidden']);self.assertEqual(len(seen),1)

    def test_browser_keeps_existing_shared_history(self):
        status,value=self.call(bearer=False,host='main.example.test')
        self.assertEqual(status,'200 OK');self.assertEqual(value['investigations'],self.rows)

    def test_other_callers_case_and_unregistered_host_are_refused(self):
        self.assertEqual(self.call('/v1/investigations/'+('b'*32)+'/result')[0],'403 Forbidden')
        self.assertEqual(self.call(host='other.example.test')[0],'403 Forbidden')
