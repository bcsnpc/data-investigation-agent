import json,unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import quote
from investigator.guided_intake import Catalog
from investigator.ticket_target_confirmation import confirm,query_proof,resolution,TargetNeedsInput,TargetSetupBlocked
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

    def test_portal_uses_saved_scope_proof_without_importing_the_engine(self):
        import sys
        from unittest.mock import patch
        from investigator.ticket_target_confirmation import recorded_query_proof
        from investigator.demo_projection import query as display
        confirmation={'layer':'model','intake_hash':'hash','native_addresses':{'visual':'native-visual'},
            'scope':{'target':'visual','measure':'measure','filters':[],'ask_back_choice':{'page':'page'}}}
        proof={**deepcopy(confirmation['scope']),'verified':True,
            'basis':'EXACT_COMPILED_TICKET_RECONSTRUCTION',
            'native_addresses':confirmation['native_addresses'],'intake_hash':'hash'}
        context={'target_confirmation':confirmation,'layers':{'model':{'dialect':'DAX','objects':[]}}}
        row={'id':'evidence','layer':'model','status':'SUCCEEDED','purpose':'recreate',
             'text':'EVALUATE ROW("value", 1)','scope_evidence':proof,'result':{'rows':[{'value':1}]}}
        with patch.dict(sys.modules,{'investigator.investigative_queries':None}):
            self.assertEqual(display(row,context)['scope_evidence'],proof)
            self.assertNotIn('scope_evidence',display({**row,'scope_evidence':None},context))
        for changed in ({'intake_hash':'other'},{'verified':False},{'target':'other'},
                        {'filters':[{'field':'different'}]}):
            self.assertIsNone(recorded_query_proof({**row,'scope_evidence':{**proof,**changed}},context))

    def test_display_filter_label_uses_its_page_slicer_column_without_value_translation(self):
        factory,intake,native,f=self.fixture()
        f.modify(f.slicer,lambda doc:doc['visual'].update(visualContainerObjects={'title':[
            {'properties':{'text':{'expr':{'Literal':{'Value':"'Area Name'"}}}}}]}))
        supplied={**intake,'details':{'filters':[{'field':'Area','value':'North'}]}}
        result=confirm(factory,{'intake':supplied})
        self.assertTrue(any(r['values']==['North'] for r in result['scope']['filters']))
        self.assertEqual(supplied['details']['filters'][0],{'field':'Area','value':'North'})

    def test_same_filter_label_on_other_page_does_not_steal_binding(self):
        factory,intake,native,f=self.fixture()
        f.modify(f.slicer,lambda doc:doc['visual'].update(visualContainerObjects={'title':[
            {'properties':{'text':{'expr':{'Literal':{'Value':"'Area Name'"}}}}}]}))
        other=f.part('definition/pages/elsewhere/visuals/slicer/visual.json',
            {'visual':{'visualType':'slicer','visualContainerObjects':{'title':[
                {'properties':{'text':{'expr':{'Literal':{'Value':"'Area Name'"}}}}}]},
                'query':{'queryState':{'Values':{'projections':[{'field':{'Column':{
                    'Expression':{'SourceRef':{'Entity':'Unknown'}},'Property':'outside'}}}]}}}}})
        other['parent_id']=f.report['report']['id'];native.assets[other['id']]=other
        value=confirm(factory,{'intake':{**intake,'details':{'filters':[{'field':'Area','value':'North'}]}}})
        self.assertTrue(any(r['values']==['North'] for r in value['scope']['filters']))

    def test_retained_column_display_names_captions_and_synonyms_bind(self):
        from investigator.adapters.intake_candidate_scope import filter_column
        for key,value in [('displayName','Sales area'),('caption','Sales area'),('synonyms',['Sales area'])]:
            factory,intake,native,f=self.fixture()
            column=next(a for a in f.model['context']['model_assets']
                        if a['kind']=='SemanticColumn' and a['name']=='Region')
            column.setdefault('metadata',{})[key]=value
            self.assertEqual(filter_column(f.model,'Sales area',f.visual['id']),column['id'])

    def test_unknown_label_names_bound_candidates(self):
        from investigator.adapters.intake_candidate_scope import filter_column,FilterColumnNeedsInput
        factory,intake,native,f=self.fixture()
        with self.assertRaises(FilterColumnNeedsInput) as caught:
            filter_column(f.model,'Unknown label',f.visual['id'])
        self.assertTrue(caught.exception.choices)
        self.assertTrue(all('.' in choice['name'] for choice in caught.exception.choices))

    def test_visual_projection_caption_resolves_to_native_column(self):
        from investigator.adapters.intake_candidate_scope import filter_column
        factory,intake,native,f=self.fixture()
        def caption(doc):
            projection=doc['visual']['query']['queryState']['Values']['projections'][0]
            projection['displayName']='Sales territory'
        f.modify(f.slicer,caption)
        self.assertEqual(filter_column(f.model,'Sales territory',f.visual['id']),f.column['id'])

    def test_model_culture_caption_keeps_its_explicit_column_binding(self):
        from investigator.adapters.intake_candidate_scope import filter_column
        factory,intake,native,f=self.fixture()
        f.model['context']['model_assets'].append({'id':'model-definition','kind':'DefinitionPart',
            'name':'model.bim','metadata':{'content':json.dumps({'model':{'cultures':[{
                'name':'en-US','translations':[{'object':{'table':'Customers','column':'Region'},
                    'property':'Caption','value':'Sales territory'}]}]}})}})
        self.assertEqual(filter_column(f.model,'Sales territory',f.visual['id']),f.column['id'])

    def test_ambiguous_column_synonym_lists_each_candidate(self):
        from investigator.adapters.intake_candidate_scope import filter_column,FilterColumnNeedsInput
        factory,intake,native,f=self.fixture()
        f.column['metadata']['synonyms']=['Area']
        other={**deepcopy(f.column),'id':'another-region','name':'Alternative region'}
        f.model['context']['model_assets'].append(other)
        from test_declared_predicate_adapter import field
        part=f.part('definition/pages/p/visuals/alternative/visual.json',{'visual':{
            'visualType':'slicer','query':{'queryState':{'Values':{'projections':[
                {'field':field('Customers','Alternative region')}]}}}}})
        part['parent_id']=f.report['report']['id']
        with self.assertRaises(FilterColumnNeedsInput) as caught:
            filter_column(f.model,'Area',f.visual['id'])
        self.assertEqual({c['id'] for c in caught.exception.choices},{f.column['id'],other['id']})

    def test_native_linguistic_synonyms_bind_only_accepted_terms_to_exact_columns(self):
        from investigator.adapters.intake_candidate_scope import filter_column,FilterColumnNeedsInput
        for nested in (False,True):
            with self.subTest(nested=nested):
                factory,intake,native,f=self.fixture()
                binding={'ConceptualEntity':'Customers','ConceptualProperty':'Region'}
                entity={**({'Definition':{'Binding':binding}} if nested else {'Binding':binding}),
                    'Terms':[{'Sales territory':{}},{'Generated area':{'State':'Generated'}},
                             {'Rejected area':{'State':'Deleted'}},{'Guessed area':{'State':'Suggested'}}]}
                linguistic={'Entities':{'region':entity,'wrong':{'Binding':{
                    'ConceptualEntity':'Other table','ConceptualProperty':'Region'},'Terms':[{'Wrong table alias':{}}]}}}
                f.model['context']['model_assets'].append({'id':'native-model-definition','kind':'DefinitionPart',
                    'name':'model.bim','metadata':{'content':json.dumps({'model':{'cultures':[{
                        'name':'en-US','linguisticMetadata':{'contentType':'json','content':json.dumps(linguistic)}}]}})}})
                for label in ('Sales territory','Generated area'):
                    self.assertEqual(filter_column(f.model,label,f.visual['id']),f.column['id'])
                for label in ('Rejected area','Guessed area','Wrong table alias'):
                    with self.assertRaises(FilterColumnNeedsInput):filter_column(f.model,label,f.visual['id'])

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
        with self.assertRaises(TargetSetupBlocked):confirm(factory,{'intake':stated})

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
