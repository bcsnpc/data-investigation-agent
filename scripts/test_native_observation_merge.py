from copy import deepcopy
import unittest
from investigator.adapters.native_observation_merge import merge
from test_round28_xmla import W,M,P


class ObservationTests(unittest.TestCase):
    def fixture(self):
        asset=dict(id='fabric://'+W+'/'+M,kind='Lakehouse',name='Raw',parent_id='fabric://'+W,
            metadata=dict(id=M,workspaceId=W,type='Lakehouse',displayName='Raw'),content_hash='a'*64)
        observed=deepcopy(asset);observed['provenance']={'source':'NATIVE_API_READ'}
        observed['metadata']['properties']={'sqlEndpointProperties':dict(id=P,connectionString='endpoint.example.test',provisioningStatus='Success')}
        return asset,observed

    def test_retains_only_exact_binding_and_does_not_mutate_source_capture(self):
        asset,observed=self.fixture();before=deepcopy(asset)
        result=merge([asset],[observed])[0]
        self.assertEqual(asset,before)
        self.assertEqual(result['metadata']['properties']['sqlEndpointProperties'],dict(id=P,connectionString='endpoint.example.test'))
        self.assertIn('retained_observation_hash',result['provenance'])

    def test_different_identity_or_endpoint_is_not_a_fallback(self):
        for kind in ('identity','endpoint','credential'):
            asset,observed=self.fixture()
            if kind=='identity':observed['metadata']['workspaceId']=P
            if kind=='endpoint':asset['metadata']['properties']={'sqlEndpointProperties':dict(id=P,connectionString='different.example.test')}
            if kind=='credential':observed['metadata']['properties']['sqlEndpointProperties']['connectionString']='Server=example;Password=synthetic'
            with self.subTest(kind=kind),self.assertRaises(ValueError):merge([asset],[observed])

    def test_source_connection_is_metadata_not_a_credential_container(self):
        source=dict(id='fabric-connection://'+P,kind='SourceConnection',name='SQL source',parent_id=None,
            provenance={'source':'NATIVE_API_READ'},metadata=dict(id=P,connectionDetails=dict(type='SQL',path='server.example.test;application')))
        self.assertEqual(merge([],[source]),[source])
        source['metadata']['password']='synthetic'
        with self.assertRaises(ValueError):merge([],[source])
