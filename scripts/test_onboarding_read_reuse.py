import copy,json,unittest
from investigator.adapters.onboarding_read_reuse import ReadReuse,Proof
from test_round28_xmla import W,M,T,reader


class ReuseTests(unittest.TestCase):
    def fixture(self):
        report='fabric://'+W+'/report';model='fabric://'+W+'/'+M
        path='definition/pages/page/visuals/card/visual.json';visual=report+'/visual/'+path
        def asset(identity,kind,parent,name,metadata):
            return dict(id=identity,kind=kind,parent_id=parent,name=name,metadata=metadata)
        assets=[asset(report,'Report','fabric://'+W,'Report',{'datasetId':M}),
            asset(model,'SemanticModel','fabric://'+W,'Model',{}),
            asset(visual,'ReportVisual',report,'Card',{}),
            asset('visual-definition','DefinitionPart',report,path,{'content':json.dumps({'measure':'Quantity','filters':[]})}),
            asset('model-definition','DefinitionPart',model,'model.bim',{'content':json.dumps({'model':{'tables':[]}})})]
        nodes=[{'id':'visual','kind':'VISUAL','properties':{'asset_id':visual}}]
        config={'fabric':{'workspace_id':W,'auth':{'mode':'fabric_cli','tenant_id':T,'python':'python'},'native_reader':reader()}}
        receipt={'traversal':{'coverage':{'visuals':1,'fully_traversable':1,'gaps':[]},'exceptions':[],
            'probes':[{'visual':'visual','layer':'SEMANTIC','rows':1,'scope':'CONNECTIVITY_ONLY','validation':'allowed'}]}}
        entry=dict(receipt=receipt,assets=copy.deepcopy(assets),nodes=copy.deepcopy(nodes),configuration=copy.deepcopy(config))
        return assets,nodes,config,entry

    def plan(self):return dict(intake={'visual':'visual'},probe_scope='CONNECTIVITY_ONLY',scope_evidence={})

    def test_same_target_definition_reader_and_scope_reuse_readability_only(self):
        a,n,c,e=self.fixture();cache=ReadReuse([e],assets=a,nodes=n,configuration=c)
        proof=cache(None,'visual',self.plan())
        self.assertIsInstance(proof,Proof);self.assertEqual(len(proof.receipt_hash),64)
        self.assertNotIn('rows',vars(proof));self.assertNotIn('values',vars(proof))
        report=a[2]['parent_id'];page=report+'/page/page'
        a[2]['parent_id']=page
        a.append(dict(id=page,kind='ReportPage',parent_id=report,name='Page',metadata={}))
        e['assets']=copy.deepcopy(a)
        cache=ReadReuse([e],assets=a,nodes=n,configuration=c)
        self.assertIsInstance(cache(None,'visual',self.plan()),Proof)

    def test_measure_filter_reader_or_askback_change_needs_a_new_read(self):
        for change in ('measure','filter','reader','target','ask_back'):
            a,n,c,e=self.fixture();plan=self.plan()
            if change=='measure':a[-1]['metadata']['content']='changed measure definition'
            if change=='filter':a[-2]['metadata']['content']='changed saved filter'
            if change=='reader':c['fabric']['native_reader']['account']='different@example.test'
            if change=='target':n[0]['properties']['asset_id']='other-visual'
            if change=='ask_back':plan['intake']['choice']='another target'
            with self.subTest(change=change):
                cache=ReadReuse([e],assets=a,nodes=n,configuration=c)
                self.assertIsNone(cache(None,'visual',plan))

    def test_versioned_graph_uses_exact_native_identity_not_a_display_name(self):
        a,n,c,e=self.fixture();n[0]['id']='candidate-visual'
        cache=ReadReuse([e],assets=a,nodes=n,configuration=c)
        plan=self.plan();plan['intake']={'visual':'candidate-visual'}
        proof=cache(None,'candidate-visual',plan)
        self.assertEqual(proof.captured_visual,'visual')
        n[0]['properties']['asset_id']='same-label-different-native-report'
        self.assertFalse(ReadReuse([e],assets=a,nodes=n,configuration=c).proofs)

    def test_saved_filter_probe_large_result_or_reused_receipt_cannot_be_laundered(self):
        for change in ('scope','rows','recursive'):
            a,n,c,e=self.fixture();probe=e['receipt']['traversal']['probes'][0]
            if change=='scope':probe['scope']='SAVED_DEFAULT'
            if change=='rows':probe['rows']=2
            if change=='recursive':probe['rows']=None;probe['execution']='REUSED_READABILITY_PROOF'
            with self.subTest(change=change),self.assertRaises(ValueError):
                ReadReuse([e],assets=a,nodes=n,configuration=c)

    def test_changed_physical_schema_or_transformation_does_not_reuse(self):
        for kind in ('schema','code'):
            a,n,c,e=self.fixture()
            item=dict(id='physical',kind='SqlColumn',parent_id='table',name='amount',metadata={'type':'integer'})
            if kind=='code':item=dict(id='code',kind='DefinitionPart',parent_id='job',name='notebook-content.py',metadata={'content':'old code'})
            a.append(item);e['assets'].append(copy.deepcopy(item))
            item['metadata']={'type':'string'} if kind=='schema' else {'content':'changed code'}
            self.assertFalse(ReadReuse([e],assets=a,nodes=n,configuration=c).proofs)


if __name__=='__main__':unittest.main()
