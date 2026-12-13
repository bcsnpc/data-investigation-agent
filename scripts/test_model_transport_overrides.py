"""Exact model transport selection and non-mutating setup proposals."""
from copy import deepcopy
import unittest
from test_round28_xmla import W,M,P,T,setting,reader
from investigator.adapters.dax_transport import select,validate_overrides
from investigator.adapters.model_transport_readiness import assess
from metadata_config import worker_configuration

OTHER='55555555-5555-4555-8555-555555555555'


class TransportTests(unittest.TestCase):
    def fabric(self):
        return dict(workspace_id=W,auth=dict(mode='fabric_cli',tenant_id=T,python='python'),
                    native_reader={**reader(),'model_ids':[M,OTHER]},dax_transport_overrides={M:setting()})

    def test_exact_override_and_other_model_stays_rest(self):
        fabric=self.fabric();before=deepcopy(fabric)
        self.assertEqual(select(fabric,W,M)['dax_transport'],setting())
        self.assertNotIn('dax_transport',select(fabric,W,OTHER))
        self.assertEqual(fabric,before)
        config=dict(version=1,fabric=fabric,storage=dict(database='.local/synthetic/catalog.sqlite'))
        self.assertNotIn('dax_transport_overrides',worker_configuration(config,dict(workspace=W,native_model_id=M))['fabric'])

    def test_binding_cannot_expand_scope_or_workspace(self):
        for mutation in ('workspace','models','reader'):
            fabric=self.fabric()
            if mutation=='workspace':fabric['dax_transport_overrides'][M]['workspace_id']=OTHER
            if mutation=='models':fabric['dax_transport_overrides'][M]['models'][OTHER]='Other model'
            if mutation=='reader':fabric['native_reader']['model_ids']=[OTHER]
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_overrides(fabric)

    def test_observed_sso_proposal_never_applies_itself(self):
        fabric=self.fabric();fabric['auth']['mode']='federated_reader';fabric.pop('dax_transport_overrides')
        asset=dict(id='fabric://'+W+'/'+M,kind='SemanticModel',name='Synthetic model',
                   metadata=dict(native_connections=dict(value=[dict(connectivityType='Automatic')])))
        before=deepcopy(fabric)
        result=assess([asset],dict(fabric=fabric))[0]
        self.assertEqual(result['status'],'XMLA_APPROVAL_REQUIRED')
        self.assertFalse(result['proposal']['applied']);self.assertEqual(fabric,before)
        fabric['dax_transport_overrides']={M:setting()}
        self.assertEqual(assess([asset],dict(fabric=fabric))[0]['status'],'CONFIGURED_XMLA')
        asset['metadata']={}
        self.assertEqual(assess([asset],dict(fabric=fabric))[0]['status'],'UNVERIFIED')

    def test_unassigned_security_definitions_do_not_prove_reader_restriction(self):
        import json
        fabric=self.fabric();fabric['auth']['mode']='federated_reader'
        asset=dict(id='fabric://'+W+'/'+M,kind='SemanticModel',name='Synthetic model',metadata={})
        part=dict(kind='DefinitionPart',parent_id=asset['id'],name='model.bim',
                  metadata=dict(content=json.dumps(dict(model=dict(roles=[dict(name='Restricted',
                    tablePermissions=[dict(name='Sales',filterExpression='FALSE()')])])))))
        result=assess([asset,part],dict(fabric=fabric))[0]
        self.assertTrue(result['security_roles_defined'])
        self.assertEqual(result['status'],'UNVERIFIED')
        self.assertNotIn('proposal',result)

    def test_service_principal_rls_is_not_offered_xmla_as_a_security_bypass(self):
        fabric=self.fabric();fabric['auth']['mode']='federated_reader'
        asset=dict(id='fabric://'+W+'/'+M,kind='SemanticModel',name='Synthetic model',
                   metadata=dict(isEffectiveIdentityRolesRequired=True))
        result=assess([asset],dict(fabric=fabric))[0]
        self.assertEqual(result['status'],'READER_SECURITY_REVIEW_REQUIRED')
        self.assertNotIn('proposal',result)
        self.assertFalse(result['applied'])


if __name__=='__main__':unittest.main()
