import unittest,json
from types import SimpleNamespace
from unittest.mock import patch
from investigator.onboarding_visual_plan import plans

class VisualPlanTests(unittest.TestCase):
    def fixture(self,visual):
        model='fabric://workspace/model';report='fabric://workspace/report'
        table={'id':'table','kind':'SemanticTable','parent_id':model,'name':'Entries','metadata':{}}
        column={'id':'column','kind':'SemanticColumn','parent_id':'table','name':'units','metadata':{'dataType':'int64'}}
        measure={'id':'measure','kind':'Measure','parent_id':'table','name':'Total','metadata':{'expression':"SUM('Entries'[units])"}}
        part={'id':'part','kind':'DefinitionPart','parent_id':report,'name':'definition/pages/page/visuals/visual/visual.json','metadata':{'content':json.dumps({'visual':visual})}}
        assets={a['id']:a for a in [table,column,measure,part,{'id':model,'parent_id':None,'kind':'SemanticModel','name':'Model','metadata':{}}]}
        native=SimpleNamespace(assets=assets,routes={'route':{'dialect':'DAX','container':model,'objects':[table,column,measure]}},object_nodes=lambda key:{key})
        catalog=SimpleNamespace(reports_for=lambda key:[{'id':'report-node'}],nodes={'report-node':{'properties':{'asset_id':report}},'visual-node':{'properties':{'asset_id':report+'/visual/'+part['name']}}})
        return native,catalog
    def test_static_visual_has_no_source_requirement(self):
        n,c=self.fixture({'visualType':'textbox'})
        self.assertTrue(plans(n,c,'visual-node')[0]['non_data'])
    def test_data_bindings_are_validated_not_a_ticket_scope_fallback(self):
        for kind,field in [('card',{'Measure':{'Expression':{'SourceRef':{'Entity':'Entries'}},'Property':'Total'}}),('slicer',{'Column':{'Expression':{'SourceRef':{'Entity':'Entries'}},'Property':'units'}})]:
            n,c=self.fixture({'visualType':kind,'query':{'queryState':{'Values':{'projections':[{'field':field}]}}}})
            with patch('investigator.adapters.estate_graph_static.StaticGraph.model_for_report',return_value='fabric://workspace/model'):
                result=plans(n,c,'visual-node')[0]
            self.assertEqual(result['probe_scope'],'CONNECTIVITY_ONLY');self.assertTrue(result['reference_nodes']);self.assertIn('NON_BLOCKING',str(result['exception']))
    def test_data_visual_with_unknown_binding_is_not_accepted(self):
        n,c=self.fixture({'visualType':'card','query':{'queryState':{'Values':{'projections':[{'field':{'Unknown':{}}}]}}}})
        with patch('investigator.adapters.estate_graph_static.StaticGraph.model_for_report',return_value='fabric://workspace/model'):
            with self.assertRaisesRegex(ValueError,'ONBOARDING_PROJECTION_NOT_RESOLVED'):plans(n,c,'visual-node')

    def test_combined_visual_has_one_bounded_query_and_keeps_visual_path(self):
        fields=[{kind:{'Expression':{'SourceRef':{'Entity':'Entries'}},'Property':name}}
                for kind,name in [('Column','units'),('Measure','Total')]]
        n,c=self.fixture({'visualType':'tableEx','query':{'queryState':{
            'Values':{'projections':[{'field':field} for field in fields]}}}})
        with patch('investigator.adapters.estate_graph_static.StaticGraph.model_for_report',return_value='fabric://workspace/model'):
            result=plans(n,c,'visual-node')
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]['intake'],{'visual':'visual-node'})
        self.assertIn('SUMMARIZECOLUMNS',result[0]['query'])
        self.assertIn('[Total]',result[0]['query']);self.assertIn('[units]',result[0]['query'])
        self.assertTrue(result[0]['query'].startswith('EVALUATE TOPN(1,'))

if __name__=='__main__':unittest.main()

