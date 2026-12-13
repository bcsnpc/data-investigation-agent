import unittest
from types import SimpleNamespace
from investigator.onboarding_traversal import traverse
from investigator.investigation_read_tools import ReadTools


class TraversalTests(unittest.TestCase):
    def test_reused_readability_never_claims_a_new_result_or_skips_validation(self):
        from unittest.mock import Mock,patch
        from investigator.adapters.onboarding_read_reuse import Proof
        visual={'id':'visual','kind':'VISUAL','label':'Card','properties':{}}
        source={'id':'source','kind':'TABLE','properties':{'asset_id':'source'}}
        route={'kind':'SOURCE_SQL','path_nodes':['source'],'objects':[{'id':'source'}]}
        path={'nodes':[source],'edges':[],'truncated':False}
        factory=SimpleNamespace(graph=SimpleNamespace(intake_catalog=lambda:{'nodes':[visual],'edges':[]}),
            routes={'route':route},target_path=lambda _:path,resolve_path=lambda _:path,prepare=lambda *a:route)
        probe=Mock(side_effect=AssertionError('A cached readability proof must not run a data query'))
        with patch('investigator.onboarding_traversal.validate',return_value='validated') as validate:
            result=traverse(factory,None,{'layers':[]},probe,
                default_plan=lambda *a:dict(intake={'visual':'visual'},layer='route',query='query',probe_scope='CONNECTIVITY_ONLY'),
                read_reuse=lambda *a:Proof('a'*64,'b'*64,'visual'))
        validate.assert_called_once();probe.assert_not_called()
        self.assertEqual(result['status'],'PASS')
        check=result['probes'][0];self.assertIsNone(check['rows'])
        self.assertEqual(check['execution'],'REUSED_READABILITY_PROOF')

    def test_independent_branch_needs_its_source_not_unrelated_estate_layers(self):
        from unittest.mock import patch
        visual={'id':'visual','kind':'VISUAL','label':'Card','properties':{}}
        node={'id':'source','kind':'TABLE','label':'Entries','properties':{'asset_id':'source'}}
        route={'kind':'SOURCE_SQL','dialect':'T-SQL','path_nodes':['source'],
               'objects':[{'id':'source','metadata':{'schema_name':'dbo','name':'Entries','columns':[{'name':'id'}]}}]}
        graph=SimpleNamespace(intake_catalog=lambda:{'nodes':[visual],'edges':[]})
        path={'nodes':[node],'edges':[],'truncated':False}
        factory=SimpleNamespace(graph=graph,routes={'source-route':route},target_path=lambda intake:path,
                                resolve_path=lambda path:path,prepare=lambda *args:route)
        plan=lambda *args:{'intake':{},'layer':'model-route','query':'unused'}
        with patch('investigator.onboarding_traversal.validate',side_effect=lambda query,*a,**k:query):
            result=traverse(factory,None,{'layers':[{'asset_id':'unrelated','role':'REFINED'}]},
                            lambda *a,**k:{'rows':[{'id':1}]},default_plan=plan)
        self.assertEqual(result['status'],'PASS')
        route['kind']='FABRIC_SQL'
        with patch('investigator.onboarding_traversal.validate',side_effect=lambda query,*a,**k:query):
            result=traverse(factory,None,{'layers':[]},lambda *a,**k:{'rows':[]},default_plan=plan)
        self.assertEqual(result['coverage']['gaps'][0]['reason'],'TRAVERSAL_SOURCE_NOT_REACHED')
        route['kind']='SOURCE_SQL';route['asset_ids']=['warehouse-db']
        with patch('investigator.onboarding_traversal.validate',side_effect=lambda query,*a,**k:query):
            result=traverse(factory,None,{'layers':[{'asset_id':'app-db','role':'APPLICATION'},
                            {'asset_id':'warehouse-db','role':'SERVING'}]},
                            lambda *a,**k:{'rows':[{}]},default_plan=plan)
        self.assertEqual(result['coverage']['gaps'][0]['reason'],'TRAVERSAL_SOURCE_NOT_REACHED')
    def test_identical_visual_probes_share_results_but_different_scope_does_not(self):
        from unittest.mock import Mock,patch
        visuals=[{'id':key,'kind':'VISUAL','label':key,'properties':{}}for key in ('one','two','different')]
        source={'id':'source','kind':'TABLE','label':'Entries','properties':{'asset_id':'source'}}
        route={'kind':'SOURCE_SQL','path_nodes':['source'],'objects':[{'id':'source'}]}
        graph=SimpleNamespace(intake_catalog=lambda:{'nodes':visuals,'edges':[]})
        path={'nodes':[source],'edges':[],'truncated':False}
        factory=SimpleNamespace(graph=graph,routes={'route':route},target_path=lambda _:path,
                                resolve_path=lambda _:path,prepare=lambda *args:route)
        def plan(catalog,identity):
            return {'intake':{},'layer':'route','query':'other-filter'if identity=='different'else'same-filter'}
        probe=Mock(return_value={'rows':[{}]})
        with patch('investigator.onboarding_traversal.validate',side_effect=lambda query,*a,**k:query):
            result=traverse(factory,None,{'layers':[]},probe,default_plan=plan)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['coverage']['fully_traversable'],3)
        self.assertEqual(probe.call_count,2)
        self.assertTrue(all(call.kwargs['timeout_seconds']==30 for call in probe.call_args_list))

    def test_no_visuals_is_not_ready(self):
        f=SimpleNamespace(graph=SimpleNamespace(intake_catalog=lambda:{'nodes':[],'edges':[]}))
        r=traverse(f,None,{'layers':[]},lambda *a:None,default_plan=lambda *a:None)
        self.assertEqual(r['status'],'FAIL');self.assertEqual(r['coverage']['visuals'],0)

    def test_shared_layer_objects_use_one_probe_per_visual(self):
        from unittest.mock import Mock,patch
        visual={'id':'visual','kind':'VISUAL','label':'Card','properties':{}}
        objects=[{'id':key,'metadata':{'schema_name':'dbo','name':key,'columns':[{'name':'id'}]}}
                 for key in ('first','second')]
        route={'kind':'SOURCE_SQL','dialect':'T-SQL','path_nodes':['source'],'asset_ids':['db'],'objects':objects}
        path={'nodes':[{'id':'source','properties':{'asset_id':'db'}}],'edges':[],'truncated':False}
        factory=SimpleNamespace(graph=SimpleNamespace(intake_catalog=lambda:{'nodes':[visual],'edges':[]}),
            routes={'source':route},target_path=lambda _:path,resolve_path=lambda _:path,prepare=lambda *a:route)
        native=SimpleNamespace(assets={key:{'parent_id':'db'} for key in ('first','second')},opened={})
        factory.registry=factory.routes
        probe=Mock(return_value={'rows':[{}]})
        with patch('investigator.onboarding_traversal.validate',side_effect=lambda q,*a,**k:q):
            result=traverse(factory,native,{'layers':[{'asset_id':'db','role':'APPLICATION'}]},probe,
                default_plan=lambda *a:dict(intake={},layer='model',query='unused'))
        self.assertEqual(result['status'],'PASS');self.assertEqual(probe.call_count,1)
        probe.reset_mock()
        with patch('investigator.onboarding_traversal.validate',side_effect=lambda q,*a,**k:q):
            result=traverse(factory,native,{'layers':[]},probe,
                default_plan=lambda *a:dict(intake={},layer='model',query='unused'))
        self.assertEqual(result['status'],'PASS');self.assertEqual(probe.call_count,1)
        self.assertEqual(result['probes'][0]['layer'],'UNDECLARED')
    def test_unsupported_default_scope_is_a_gap_not_unfiltered_fallback(self):
        graph=SimpleNamespace(intake_catalog=lambda:{'nodes':[{'id':'visual','kind':'VISUAL','label':'Card','properties':{}}],'edges':[]})
        def unsupported(*args):raise ValueError('CANDIDATE_DECLARED_SCOPE_UNSUPPORTED')
        r=traverse(SimpleNamespace(graph=graph),None,{'layers':[]},lambda *a:None,default_plan=unsupported)
        self.assertEqual(r['coverage']['fully_traversable'],0)
        self.assertEqual(r['coverage']['gaps'][0]['layer'],'TRAVERSAL')
    def test_found_graph_candidate_activates_before_query_check(self):
        events=[]
        node={'id':'table','kind':'TABLE','label':'Entries','properties':{}}
        graph=SimpleNamespace(path_to_source=lambda identity:events.append('path') or {'nodes':[node],'edges':[]})
        queries=SimpleNamespace(layers={})
        tools=ReadTools(graph=graph,path={'nodes':[node],'edges':[]},queries=queries,intake={},job_runs=None,refresh_history=None,
            expand=lambda path:events.append('activate') or {'lower':{'dialect':'T-SQL'}})
        result=tools.candidates({'words':'Entries'})
        self.assertEqual(events,['path','activate']);self.assertIn('lower',result['activated_layers'])

if __name__=='__main__':unittest.main()
