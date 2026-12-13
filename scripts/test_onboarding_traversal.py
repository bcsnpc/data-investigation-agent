import unittest
from types import SimpleNamespace
from investigator.onboarding_traversal import traverse
from investigator.investigation_read_tools import ReadTools


class TraversalTests(unittest.TestCase):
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
    def test_no_visuals_is_not_ready(self):
        f=SimpleNamespace(graph=SimpleNamespace(intake_catalog=lambda:{'nodes':[],'edges':[]}))
        r=traverse(f,None,{'layers':[]},lambda *a:None,default_plan=lambda *a:None)
        self.assertEqual(r['status'],'FAIL');self.assertEqual(r['coverage']['visuals'],0)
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
