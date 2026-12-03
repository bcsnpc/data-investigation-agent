import unittest
import io
import json
from unittest.mock import Mock
from investigator.demo_teams_identity import TeamsIdentity,permitted
from investigator.demo_cloud_auth import cloud_facade

class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.claims={'tid':'home','oid':'bot','azp':'client','roles':['DIA.Invoke']}
        self.identity=TeamsIdentity({'home_tenant':'home','principal_id':'bot','client_id':'client',
             'users':[{'tenant':'teams','object_id':'owner','name':'Native Owner'}]},verify=lambda t:self.claims)
        self.env={'HTTP_AUTHORIZATION':'Bearer test','HTTP_X_DIA_TEAMS_TENANT':'teams','HTTP_X_DIA_TEAMS_USER':'owner'}
    def test_real_caller_and_separately_allowed_user(self):
        self.env['HTTP_X_DIA_TEAMS_NAME']='Forged name'
        self.assertEqual(self.identity.resolve(self.env)['name'],'Native Owner')
        for key,value in [('tid','wrong'),('oid','wrong'),('azp','wrong'),('roles',[])]:
            old=self.claims[key];self.claims[key]=value
            with self.assertRaises(PermissionError):self.identity.resolve(self.env)
            self.claims[key]=old
    def test_unlisted_or_wrong_tenant_user(self):
        for key in ('HTTP_X_DIA_TEAMS_TENANT','HTTP_X_DIA_TEAMS_USER'):
            value=self.env[key];self.env[key]='other'
            with self.assertRaises(PermissionError):self.identity.resolve(self.env)
            self.env[key]=value
    def test_no_stop_admin_or_arbitrary_routes(self):
        for path in ('/','/v1/investigations/'+'a'*32+'/stop','/admin','/v1/budget'):
            self.assertFalse(permitted({'REQUEST_METHOD':'POST','PATH_INFO':path}))
        self.assertTrue(permitted({'REQUEST_METHOD':'POST','PATH_INFO':'/v1/investigations/'+'a'*32+'/replies'}))

    def request(self,path,method='GET',body=None,host='staging.example'):
        service=getattr(self,'service',None) or Mock()
        self.service=service
        app=cloud_facade(service,Mock(),hostname='live.example',additional_hosts=('staging.example',),assets='.',tickets=[],teams_identity=self.identity)
        raw=json.dumps(body).encode();statuses=[]
        env=dict(self.env,HTTP_HOST=host,PATH_INFO=path,REQUEST_METHOD=method,CONTENT_LENGTH=str(len(raw)))
        env['wsgi.input']=io.BytesIO(raw)
        result=json.loads(b''.join(app(env,lambda s,h:statuses.append(s))))
        return statuses[0],result

    def test_staging_is_exact_host_and_case_access_is_owner_only(self):
        self.service=Mock();self.service.history.get.return_value={'requester_object_id':'someone-else'}
        self.assertTrue(self.request('/v1/investigations/'+'a'*32)[0].startswith('403'))
        self.assertTrue(self.request('/v1/session',host='other.example')[0].startswith('403'))
        self.service.history.get.side_effect=KeyError()
        self.assertTrue(self.request('/v1/investigations/'+'b'*32)[0].startswith('403'))

    def test_state_is_namespaced_and_cannot_write_budget_fields(self):
        status,_=self.request('/v1/teams/state/active','PUT',{'status':'closed'})
        self.assertTrue(status.startswith('200'))
        sql,args=self.service.controls._operation.call_args.args
        self.assertIn('dia_web.run_control',sql)
        self.assertTrue(args[0].startswith('teams:'))
        self.service.controls._operation.reset_mock()
        self.assertTrue(self.request('/v1/teams/state/active','PUT',{'budget':100})[0].startswith('400'))
        self.service.controls._operation.assert_not_called()

    def test_first_channel_read_has_no_prior_state(self):
        self.service=Mock();self.service.controls.get.side_effect=KeyError('absent')
        status,body=self.request('/v1/teams/state/active')
        self.assertEqual(status,'200 OK')
        self.assertEqual(body,{'value':None})
        self.service.controls._operation.assert_not_called()

    def test_live_spend_stop_does_not_submit(self):
        self.service=Mock();self.service.history.teams_test_spend.return_value=8000000
        status,body=self.request('/v1/investigations','POST',{'mode':'live','text':'question'})
        self.assertTrue(status.startswith('409'))
        self.assertEqual(body['error'],'TEAMS_TEST_SPEND_STOP')
        self.service.submit.assert_not_called()

if __name__=='__main__':unittest.main()
