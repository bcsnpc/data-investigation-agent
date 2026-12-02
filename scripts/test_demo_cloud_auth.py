import unittest
from investigator.demo_cloud_auth import EntraIdentity, cloud_facade, person_name


class AuthTests(unittest.TestCase):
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

    def test_placeholder_person_is_not_shown(self):
        for value in ('demo-presenter','presenter','demo',None,''):
            self.assertEqual(person_name(value),'Unknown user')
        self.assertEqual(person_name('Leela Mounika Garaga'),'Leela Mounika Garaga')


if __name__ == '__main__': unittest.main()
