import unittest
import json
import base64
from types import SimpleNamespace
from investigator.demo_cloud_auth import EntraIdentity, cloud_facade, person_name


class AuthTests(unittest.TestCase):
    def test_platform_mode_requires_aad_tenant_and_allowlisted_object(self):
        identity=EntraIdentity(tenant_id='tenant',client_id='app',allowed_object_ids=['owner'],platform_auth=True)
        def headers(claims,provider='aad'):
            body={'auth_typ':provider,'claims':[{'typ':k,'val':v} for k,v in claims.items()]}
            return {'HTTP_X_MS_CLIENT_PRINCIPAL':base64.b64encode(json.dumps(body).encode()).decode()}
        self.assertEqual(identity.resolve(headers({'tid':'tenant','oid':'owner','name':'Actual Owner'}))['name'],'Actual Owner')
        for value in ({},headers({'tid':'other','oid':'owner'}),headers({'tid':'tenant','oid':'other'}),headers({'tid':'tenant','oid':'owner'},'github')):
            with self.assertRaises(PermissionError):identity.resolve(value)

    def setUp(self):
        self.claims = {'tid': 'tenant', 'oid': 'owner', 'name': 'Actual Owner'}
        self.identity = EntraIdentity(tenant_id='tenant', client_id='app', allowed_object_ids=['owner'], verify=lambda t:self.claims)

    def test_signature_verifier_required_unsigned_headers_not_enough(self):
        with self.assertRaisesRegex(PermissionError, 'AUTHENTICATION_REQUIRED'):
            self.identity.resolve({'HTTP_X_MS_CLIENT_PRINCIPAL': '{"name":"Owner"}'})
        self.assertEqual(self.identity.resolve({'HTTP_X_MS_TOKEN_AAD_ID_TOKEN': 'signed'})['name'], 'Actual Owner')

    def test_wrong_tenant_and_unlisted_object_refused(self):
        self.claims['tid'] = 'other'
        with self.assertRaisesRegex(PermissionError, 'AUTHENTICATION_REQUIRED'):
            self.identity.resolve({'HTTP_X_MS_TOKEN_AAD_ID_TOKEN':'signed'})
        self.claims.update(tid='tenant', oid='other')
        with self.assertRaisesRegex(PermissionError, 'ACCOUNT_NOT_ALLOWED'):
            self.identity.resolve({'HTTP_X_MS_TOKEN_AAD_ID_TOKEN':'signed'})

    def test_anonymous_page_api_and_minimal_health(self):
        app = cloud_facade(None, self.identity, hostname='demo.example', assets='.', tickets=[], ready=lambda:False)
        for path, expected in [('/', '302'),('/v1/investigations','401'),('/v1/health','200')]:
            statuses=[]
            body=b''.join(app({'HTTP_HOST':'demo.example','PATH_INFO':path},lambda s,h:statuses.append(s)))
            self.assertTrue(statuses[0].startswith(expected))
            if path.endswith('health'): self.assertEqual(body,b'{"ready": false}')

    def test_signed_health_remains_minimal(self):
        app=cloud_facade(None,self.identity,hostname='demo.example',assets='.',tickets=[],ready=lambda:True)
        statuses=[]
        body=b''.join(app({'HTTP_HOST':'demo.example','PATH_INFO':'/v1/health','HTTP_X_MS_TOKEN_AAD_ID_TOKEN':'signed'},lambda s,h:statuses.append(s)))
        self.assertEqual(body,b'{"ready": true}')

    def test_placeholder_person_is_not_shown(self):
        for value in ('demo-presenter','presenter','demo',None,''):
            self.assertEqual(person_name(value),'Unknown user')
        self.assertEqual(person_name('Leela Mounika Garaga'),'Leela Mounika Garaga')

    def test_run_status_requires_auth_and_reads_only(self):
        from unittest.mock import Mock
        service=Mock();service.run_status.return_value={'blocking':{'state':'RECONCILIATION_REQUIRED','case_id':'a'*32}}
        app=cloud_facade(service,self.identity,hostname='demo.example',assets='.',tickets=[])
        env={'HTTP_HOST':'demo.example','PATH_INFO':'/v1/run-status','REQUEST_METHOD':'GET'}
        list(app(env,lambda s,h:None));service.run_status.assert_not_called()
        env['HTTP_X_MS_TOKEN_AAD_ID_TOKEN']='signed'
        result=json.loads(b''.join(app(env,lambda s,h:None)))
        self.assertEqual(result['blocking']['case_id'],'a'*32)
        service.run_status.assert_called_once()

    def test_session_uses_verified_identity_and_shared_history(self):
        service=SimpleNamespace(mode='REPLAY',live_enabled=False,default_estate='practice',live_runner=None,
                                estates={'healthnet':{'name':'HealthNet Analytics','secrets':['must-not-leak']}})
        app=cloud_facade(service,self.identity,hostname='demo.example',assets='.',tickets=[])
        statuses=[]
        body=b''.join(app({'HTTP_HOST':'demo.example','PATH_INFO':'/v1/session','REQUEST_METHOD':'GET',
                          'HTTP_X_MS_TOKEN_AAD_ID_TOKEN':'signed'},lambda s,h:statuses.append(s)))
        value=json.loads(body)
        self.assertEqual(value['principal'],'Actual Owner')
        self.assertEqual(value['initials'],'AO')
        self.assertTrue(value['history_shared'])
        self.assertFalse(value['live_enabled'])
        self.assertEqual(value['estates'],[{'id':'healthnet','name':'HealthNet Analytics'}])
        self.assertNotIn('must-not-leak',body.decode())

    def test_login_preserves_only_valid_investigation_link(self):
        app=cloud_facade(None,self.identity,hostname='demo.example',assets='.',tickets=[])
        for query, expected in [('investigation='+'a'*32, '%3Finvestigation%3D'),
                                ('investigation=https://evil.example', 'post_login_redirect_uri=%2F')]:
            headers=[]
            list(app({'HTTP_HOST':'demo.example','PATH_INFO':'/','QUERY_STRING':query},lambda s,h:headers.extend(h)))
            location=dict(headers)['Location']
            self.assertIn(expected,location)
            self.assertNotIn('evil',location)


if __name__ == '__main__': unittest.main()
