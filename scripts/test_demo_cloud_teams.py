import unittest
from investigator.demo_teams_identity import TeamsIdentity,permitted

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

if __name__=='__main__':unittest.main()
