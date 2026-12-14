import json,unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import quote
from investigator.guided_intake import Catalog
from investigator.ticket_target_confirmation import confirm,query_proof,resolution,TargetNeedsInput
from investigator.estate_graph_contract import digest


class TargetConfirmationTests(unittest.TestCase):
    def fixture(self):
        from test_declared_predicate_adapter import DeclaredPredicateAdapterTests
        from investigator.adapters.intake_candidate_scope import plan
        f=DeclaredPredicateAdapterTests();f.setUp();self.addCleanup(f.doCleanups)
        model_id='fabric://'+f.model['workspace']+'/'+f.model['native_id']
        report=f.report['report'];report.update(kind='Report',parent_id='fabric://'+f.model['workspace'],metadata={'datasetId':f.model['native_id']})
        model={'id':model_id,'kind':'SemanticModel','name':'Model','parent_id':report['parent_id'],'metadata':{}}
        f.table['parent_id']=model_id;f.dimension['parent_id']=model_id
        for part in f.parts:part['parent_id']=report['id']
        assets={a['id']:a for a in [report,model,*f.model['context']['model_assets'],*f.parts]}
        nodes=[{'id':'r','kind':'REPORT','label':'Report','properties':{'asset_id':report['id']}},
               {'id':'p','kind':'PAGE','label':'Page','properties':{'asset_id':'native-page'}},
               {'id':'v','kind':'VISUAL','label':'Revenue card','properties':{'asset_id':report['id']+'/visual/'+quote(f.visual['name'],safe='')}},
               {'id':'m','kind':'MEASURE','label':'Revenue','properties':{'asset_id':f.measure['id']}}]
        edges=[{'source':a,'target':b,'kind':kind}for a,b,kind in [('r','p','CONTAINS'),('p','v','CONTAINS'),('v','m','COMPUTED_FROM')]]
        catalog=Catalog({'nodes':nodes,'edges':edges})
        native=SimpleNamespace(assets=assets,routes={'dax':{'container':model_id,'dialect':'DAX','objects':f.model['context']['model_assets']}},object_nodes=lambda asset:{'graph:'+asset})
        factory=SimpleNamespace(graph=SimpleNamespace(intake_catalog=lambda:{'nodes':nodes,'edges':edges}),
                                candidate_query_for=lambda *args,**kw:plan(native,*args,**kw))
        intake={'report':'r','page':'p','visual':'v','description':'Revenue card','details':{}}
        return factory,intake,native,f

    def test_named_target_and_saved_filters_are_compiled_before_any_query(self):
        factory,intake,native,f=self.fixture();confirmed=confirm(factory,{'intake':intake})
        self.assertEqual(confirmed['scope']['target'],'v');self.assertEqual(confirmed['scope']['measure'],'m')
        self.assertIn('TREATAS',confirmed['query'])
        self.assertTrue(confirmed['scope']['filters'])
        self.assertEqual(confirmed['native_addresses']['page'],'native-page')
        self.assertEqual(confirmed['intake_hash'],digest(intake))

    def test_other_page_missing_visual_and_unknown_filter_are_not_confirmed(self):
        factory,intake,native,f=self.fixture()
        for change in ({'page':'outside'},{'visual':None},{'details':{'filters':[{'field':'unknown','value':'x'}]}}):
            with self.subTest(change=change),self.assertRaises(ValueError):confirm(factory,{'intake':{**intake,**change}})

    def test_missing_selection_asks_before_model_or_query(self):
        factory,intake,native,f=self.fixture()
        for field in ('report','page','visual'):
            with self.subTest(field=field),self.assertRaises(TargetNeedsInput) as caught:
                confirm(factory,{'intake':{**intake,field:None}})
            answer=caught.exception.run()
            self.assertEqual(answer['status'],'NEEDS_INPUT')
            self.assertEqual(answer['question']['fields'][0]['field'],field)
            self.assertTrue(answer['question']['choices'])

    def test_stated_filters_reconstruct_scope_without_claiming_slicer_state(self):
        factory,intake,native,f=self.fixture()
        f.modify(f.slicer,lambda doc:doc['visual'].update(syncGroup={'groupName':'synthetic'}))
        other=f.part('definition/pages/p/visuals/other/visual.json',
                     {'name':'other','visual':{'visualType':'SyntheticOtherVisual'}})
        other['parent_id']=f.report['report']['id'];native.assets[other['id']]=other
        with self.assertRaises(TargetNeedsInput):confirm(factory,{'intake':intake})
        stated={**intake,'details':{'filters':[]}}
        confirmation=confirm(factory,{'intake':stated})
        self.assertIn('not read',confirmation['qualification'])
        self.assertTrue(confirmation['scope']['filters'])  # Fixed report predicates remain.
        f.modify(f.visual,lambda doc:doc.update(filterConfig={'unknownModifier':True}))
        with self.assertRaises(TargetNeedsInput):confirm(factory,{'intake':stated})

    def test_factory_returns_question_without_triage_or_model(self):
        from investigator.guided_investigator_installation import Factory
        factory=Factory.__new__(Factory)
        question=TargetNeedsInput('scope',{'question':'Confirm scope','choices':[]})
        factory.setup=Mock(side_effect=question)
        factory.triage_for=Mock(side_effect=AssertionError('triage must not run'))
        factory.model_for=Mock(side_effect=AssertionError('model must not run'))
        self.assertEqual(factory({'intake':{}}).run()['status'],'NEEDS_INPUT')
        factory.triage_for.assert_not_called();factory.model_for.assert_not_called()

    def test_only_exact_cited_recreation_carries_confirmed_scope(self):
        factory,intake,native,f=self.fixture();confirmation=confirm(factory,{'intake':intake})
        context={'target_confirmation':confirmation,'layers':{'dax':native.routes['dax']}}
        query={'id':'query:synthetic','status':'SUCCEEDED','purpose':'recreate','layer':'dax',
               'text':confirmation['query'],'result':{'rows':[{'value':12}]}}
        proof=query_proof(query,context);self.assertTrue(proof['verified'])
        case={'intake':intake,'context':context,'queries':[query],'evidence':{}}
        args={'evidence_ids':[query['id']]}
        self.assertEqual(resolution(args,case)['selected'],'v')
        self.assertEqual(resolution(args,case)['observations'][0]['value'],12)
        for changed in ({'text':'EVALUATE ROW("value",[Revenue])'},{'status':'ERROR'},{'truncated':True},{'layer':'other'}):
            self.assertIsNone(query_proof({**query,**changed},context))
        self.assertIsNone(resolution({'evidence_ids':[]},case))
        other=deepcopy(case);other['intake']['details']['filters']=[{'field':'other','value':'x'}]
        self.assertIsNone(resolution(args,other))


if __name__=='__main__':unittest.main()
