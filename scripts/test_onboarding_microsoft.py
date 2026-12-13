import unittest
from investigator.adapters.onboarding_microsoft import MicrosoftOnboarding


class Gateway:
    def __init__(self):self.seen=[]
    def http(self,identity,method,url,body=None):
        self.seen.append((method,url))
        if url.endswith('refreshes?$top=20'):raise ValueError('missing exact route')


class MicrosoftStageTests(unittest.TestCase):
    def test_candidate_scan_validates_original_collection_snapshot(self):
        from unittest.mock import patch
        from types import SimpleNamespace
        from datetime import datetime,timezone
        from investigator.shared_state import sha
        config={'estate':'collection'};snapshot={'retained':'native collection'}
        receipt={'run_id':'scan-run','estate':'collection','config_hash':sha(config),
                 'graph_snapshot_hash':sha(snapshot),'observed_at':datetime.now(timezone.utc).isoformat()}
        seen=[]
        def get(namespace,identity):
            seen.append((namespace,identity))
            if namespace=='graph_scan_run':return {'body':receipt}
            self.assertEqual(identity,'collection')
            return {'body':snapshot}
        ports=MicrosoftOnboarding({}, {'graph':{'estate':'isolated-candidate'}}, [],
            state=SimpleNamespace(get=get),gateway=None,scan_config=config,scan_run='scan-run')
        with patch('scan_estate_graph.validate'):
            # Valid receipt proceeds to collection completeness, not mismatch.
            config['workspace']='workspace';config['owners']=[];receipt['config_hash']=sha(config)
            self.assertEqual(ports.scan()['reason'],'FRESH_SCAN_NOT_COMPLETE')
            receipt['graph_snapshot_hash']='wrong'
            self.assertEqual(ports.scan()['reason'],'FRESH_SCAN_RECEIPT_DOES_NOT_MATCH')
        self.assertIn(('graph_asset_catalog','collection'),seen)

    def test_model_protocol_refusal_is_caught_before_visuals_without_fallback(self):
        from unittest.mock import Mock
        from types import SimpleNamespace
        from urllib.error import HTTPError
        from test_round28_xmla import W,M
        objects=[dict(id='table',kind='SemanticTable',name='Entries',parent_id='model',metadata={}),
                 dict(id='column',kind='SemanticColumn',name='id',parent_id='table',metadata={})]
        route=dict(kind='DAX',dialect='DAX',objects=objects,container='fabric://'+W+'/'+M,
            workspace=W,model=M,config={'fabric':{}})
        ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=None)
        ports.native=SimpleNamespace(routes={'route':route})
        ports.reader=Mock(side_effect=HTTPError('https://example.invalid',401,'denied',{},None))
        result=ports.model_transport_access()
        self.assertEqual(result['reason'],'MODEL_QUERY_TRANSPORT_NOT_USABLE')
        self.assertEqual(result['failure']['http_status'],401)
        self.assertFalse(result['transport_review']['applied'])
        ports.reader.assert_called_once()

    def test_transient_read_retry_is_metered_and_denials_are_not_retried(self):
        from unittest.mock import Mock,patch
        from urllib.error import URLError,HTTPError
        from types import SimpleNamespace
        ports=MicrosoftOnboarding({}, {'max_requests':20}, [],state=None,gateway=None)
        events=[]
        def meter(call):events.append('admitted');return call()
        ports.meter=SimpleNamespace(used=0,__call__=meter)
        class Meter:
            used=0
            def __call__(self,call):events.append('admitted');return call()
        ports.meter=Meter();operation=Mock(side_effect=[URLError('temporary'),{'ok':True}])
        with patch('time.sleep'):
            self.assertEqual(ports._metered(operation),{'ok':True})
        self.assertEqual(len(events),2)
        operation=Mock(side_effect=HTTPError('https://example.invalid',403,'forbidden',{},None))
        with self.assertRaises(HTTPError):ports._metered(operation)
        self.assertEqual(operation.call_count,1)

    def test_permission_failure_does_not_hide_other_database_rights_or_read_data(self):
        from types import SimpleNamespace
        from unittest.mock import Mock,patch
        routes={name:{'objects':[{'id':name}]} for name in ('first','second')}
        def prepare(identity,*args,**kwargs):
            return {'kind':'SOURCE_SQL','config':{'sql':{'server':'server','database':identity,'auth':{}}}}
        ports=MicrosoftOnboarding({'layers':[]},{},[],state=None,gateway=None)
        ports.native=SimpleNamespace(routes=routes,object_nodes=lambda identity:{identity},prepare=prepare)
        ports._metered=lambda call:call()
        ports.reader=Mock()
        with patch('investigator.adapters.sql_permissions_audit.run',side_effect=[
                {'status':'WRITE_RIGHTS_FOUND','findings':[{'source_status':'UNVERIFIED'}]},
                {'status':'NO_WRITE_RIGHTS_FOUND'}]) as audit:
            result=ports.access()
        self.assertEqual(result['reason'],'ACCESS_WRITE_PERMISSION_FOUND')
        self.assertEqual([a['database'] for a in result['permission_inventory']['audits']],['first','second'])
        self.assertEqual(audit.call_count,2)
        ports.reader.assert_not_called()

    def test_bounded_history_route_is_checked_before_access(self):
        gateway=Gateway();ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=gateway,http_identity='reader',collector={'subjects':{'model-node':{'kind':'MODEL','workspace':'workspace','item':'model'}}})
        routes=ports.history_routes()
        self.assertTrue(any(url.endswith('refreshes?$top=20') for _,url,_ in routes))
        self.assertEqual(len(routes),3)
        # The route inventory comes from configured native fact subjects, not every retained item.
        ports.collector=None
        self.assertEqual(ports.history_routes(),[])
    def test_database_layer_uses_only_its_declared_table_route(self):
        from types import SimpleNamespace
        table={'id':'table','metadata':{'schema_name':'dbo','name':'Entries','type_desc':'USER_TABLE','columns':[{'name':'id','data_type':'int'}]}}
        route={'container':'database','asset_ids':['table'],'objects':[table],'dialect':'T-SQL'}
        ports=MicrosoftOnboarding({'layers':[{'asset_id':'database','role':'APPLICATION'}]}, {}, [],state=None,gateway=None)
        ports.native=SimpleNamespace(routes={'route':route},object_nodes=lambda identity:{identity},prepare=lambda *args,**kwargs:route)
        ports.factory=SimpleNamespace(prepare=lambda identity,nodes:route)
        ports.reader=lambda *args,**kwargs:{'rows':[{'id':'private-row-value'}]}
        result=ports.access()
        self.assertEqual(result,{'status':'PASS','checks':[{'layer':'APPLICATION','rows':1}]})
        self.assertNotIn('private-row-value',str(result))

    def test_external_scan_receipt_cannot_reuse_stale_or_different_scope(self):
        from datetime import datetime,timedelta,timezone
        from types import SimpleNamespace
        from unittest.mock import patch
        from investigator.shared_state import sha
        config={'estate':'example','workspace':'workspace','owners':['item'],'authentication':{'mode':'federated_reader'},
                'storage':{},'definition_uri_prefix':'https://example.invalid/snapshots','budget':{},'max_requests':10,'approval':'Existing metadata-only scan'}
        snapshot={'revision':1}
        valid={'run_id':'scan-run','estate':'example','config_hash':sha(config),'graph_snapshot_hash':sha(snapshot),
               'observed_at':datetime.now(timezone.utc).isoformat(),'owners':[{'owner':'fabric://workspace/item','status':'UNAVAILABLE'}]}
        def state_for(body):return SimpleNamespace(get=lambda namespace,identity:{'body':body if namespace=='graph_scan_run' else snapshot})
        variants=[{'estate':'other'},{'run_id':'other'},{'config_hash':'different'},{'graph_snapshot_hash':'different'},
                  {'observed_at':(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()}]
        with patch('scan_estate_graph.execute') as execute:
            for change in variants:
                ports=MicrosoftOnboarding({}, {'graph':{'estate':'example'}}, [],state=state_for({**valid,**change}),gateway=None,scan_config=config,scan_run='scan-run')
                self.assertEqual(ports.scan()['reason'],'FRESH_SCAN_RECEIPT_DOES_NOT_MATCH')
            ports=MicrosoftOnboarding({}, {'graph':{'estate':'example'}}, [],state=state_for(valid),gateway=None,scan_config=config,scan_run='scan-run')
            self.assertEqual(ports.scan()['reason'],'FRESH_SCAN_NOT_COMPLETE')
            execute.assert_not_called()

    def test_no_scan_configuration_cannot_relabel_old_inventory_as_fresh(self):
        ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=None)
        self.assertEqual(ports.scan(),{'status':'FAIL','reason':'FRESH_SCAN_CONFIGURATION_REQUIRED'})

if __name__=='__main__':unittest.main()
