import copy
import unittest
from datetime import datetime,timedelta,timezone
from investigator.adapters.workspace_permission_sources import check
from investigator.estate_graph_contract import digest


class WorkspaceSourcesTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime.now(timezone.utc)
        self.manifest={'layers':[{'asset_id':'fabric://workspace/item'}],
                       'adapters':[{'options':{'authentication':{'principal_id':'reader'}}}]}
        self.receipt={'manifest_hash':digest(self.manifest),'observed_at':self.now.isoformat(),
            'audited_principals':['reader'],'workspaces':[{'workspace':'workspace','pagination_complete':True,
                'item_access_complete':True,'assignments':[],'item_access':[]}]}
        self.receipt['workspaces'][0]['item_access']=[{'item':'item','pagination_complete':True,'access':[]}]

    def test_native_collector_requires_each_item_and_cannot_hide_a_failed_api(self):
        from investigator.adapters.workspace_permission_sources import observe
        calls=[]
        def fetch(path):
            calls.append(path)
            if path.endswith('roleAssignments'):return {'value':[]}
            if path.endswith('/items'):return {'value':[{'id':'item','type':'SemanticModel'}]}
            self.assertTrue(path.endswith('/users?type=SemanticModel'))
            raise RuntimeError('permission inventory unavailable')
        with self.assertRaises(RuntimeError):observe(self.manifest,fetch=fetch,audited_principals=['reader'])
        self.assertEqual(len(calls),3)

    def test_missing_stale_wrong_scope_and_incomplete_metadata_cannot_pass(self):
        for receipt in (None,{}, {**self.receipt,'manifest_hash':'other'},
                        {**self.receipt,'observed_at':(self.now-timedelta(minutes=11)).isoformat()},
                        {**self.receipt,'audited_principals':[]}):
            self.assertEqual(check(self.manifest,receipt,now=self.now)['status'],'FAIL')
        self.receipt['workspaces'][0]['item_access_complete']=False
        self.assertEqual(check(self.manifest,self.receipt)['status'],'FAIL')

    def test_direct_write_source_is_exact_and_other_users_are_not_dia(self):
        self.receipt['workspaces'][0]['assignments']=[
            {'id':'own-assignment','role':'Contributor','principal':{'id':'reader','type':'ServicePrincipal'}},
            {'id':'other-assignment','role':'Admin','principal':{'id':'other','type':'User'}}]
        result=check(self.manifest,self.receipt)
        self.assertEqual(len(result['findings']),1)
        self.assertEqual(result['findings'][0]['source']['assignment_id'],'own-assignment')

    def test_shared_grant_membership_must_be_observed(self):
        self.receipt['workspaces'][0]['assignments']=[
            {'id':'group-assignment','role':'Member','principal':{'id':'shared','type':'Group'}}]
        result=check(self.manifest,self.receipt)
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(len(result['unverified_memberships']),1)
        self.receipt['memberships']={'shared':['reader','other']}
        result=check(self.manifest,self.receipt)
        self.assertEqual(result['findings'][0]['source']['kind'],'group')
        self.assertEqual(result['findings'][0]['source']['via_principals'],['reader'])

    def test_effective_execute_is_not_mislabelled_as_direct_and_read_build_is_preserved(self):
        item={'item':'item','pagination_complete':True,'access':[{'principal':{'id':'reader','type':'ServicePrincipal'},
              'itemAccessDetails':{'permissions':['Read','Explore'],'additionalPermissions':['ReadData']}}]}
        self.receipt['workspaces'][0]['item_access']=[item]
        self.assertEqual(check(self.manifest,self.receipt)['status'],'PASS')
        item['access'][0]['itemAccessDetails']['permissions'].append('Execute')
        original=copy.deepcopy(self.receipt)
        result=check(self.manifest,self.receipt)
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(result['findings'][0]['source_status'],'UNVERIFIED')
        self.assertEqual(self.receipt,original)


if __name__=='__main__':unittest.main()
