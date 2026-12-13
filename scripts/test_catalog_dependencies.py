import unittest
from investigator.catalog_dependencies import dependencies,relationship_paths,filter_members
from investigator.adapters.ai_native_catalog import NativeCatalog


def asset(identity,kind,parent,name,**meta):
    return dict(id=identity,kind=kind,parent_id=parent,name=name,metadata=meta,content_hash='a'*64)


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.assets=[asset('fabric://w/m','SemanticModel','fabric://w','Model')]
        for t in ('Measures','Facts','Bridge','Region','Unrelated'):
            self.assets.append(asset(t,'SemanticTable','fabric://w/m',t))
            self.assets.append(asset(t+'/key','SemanticColumn',t,'key',dataType='int64'))
        self.assets += [asset('base','Measure','Measures','Base',expression='COUNTROWS(Facts)'),
                        asset('total','Measure','Measures','Total',expression='[Base]'),
                        asset('r1','SemanticRelationship','fabric://w/m','R1',fromTable='Facts',toTable='Bridge'),
                        asset('r2','SemanticRelationship','fabric://w/m','R2',fromTable='Bridge',toTable='Region')]
    def test_disconnected_home_and_nested_measure(self):
        out=dependencies(self.assets,{'total'})
        self.assertTrue({'total','base','Facts'}<=out)
        self.assertNotIn('Unrelated',out)
        self.assertNotIn('Region',out)
    def test_no_cross_model_resolution_and_cycle_terminates(self):
        self.assets += [asset('other','SemanticModel','fabric://x','Other'),asset('otherhome','SemanticTable','other','Measures'),asset('othermeasure','Measure','otherhome','Base',expression='COUNTROWS(Unknown)')]
        self.assertIn('Facts',dependencies(self.assets,{'total'}))
        self.assets[-1]['parent_id']='Measures'
        self.assertNotIn('base',dependencies(self.assets,{'total'}))
        self.assets[-1]['name']='Other'
        self.assets[-1]['metadata']['expression']='[Total]'
        next(a for a in self.assets if a['id']=='base')['metadata']['expression']='[Other]'
        self.assertIn('total',dependencies(self.assets,{'total'}))
    def test_relationship_path_not_entire_component(self):
        out=relationship_paths(self.assets,{'Facts','Region'})
        self.assertTrue({'Facts','Bridge','Region'}<=out)
        self.assertNotIn('Unrelated',out)
        self.assertNotIn('Measures',out)
    def test_slicer_page_report_filters(self):
        field=lambda table:{'Column':{'Expression':{'SourceRef':{'Entity':table}},'Property':'key'}}
        self.assets += [asset('report','Report',None,'Report',filter=field('Region')),
                        asset('page','ReportPage','report','Page',filter=field('Bridge')),
                        asset('visual','ReportVisual','page','Visual'),
                        asset('slicer','ReportVisual','page','Slicer',visual={'visualType':'slicer','query':field('Region')}),
                        asset('chart','ReportVisual','page','Other chart',visual={'visualType':'barChart','query':field('Unrelated')})]
        refs=filter_members(self.assets,{'visual','total'})
        self.assertEqual(refs,{'Region/key','Bridge/key'})
        self.assertIn('Region',dependencies(self.assets,refs|{'total'}))
    def test_filter_aliases_are_local_to_each_native_declaration(self):
        def declaration(table):
            return {'From':[{'Name':'d','Entity':table}], 'Where':[{'Column':{'Expression':{'SourceRef':{'Source':'d'}},'Property':'key'}}]}
        self.assets += [asset('report','Report',None,'Report',filters=[declaration('Region'),declaration('Bridge')]),asset('page','ReportPage','report','Page'),asset('visual','ReportVisual','page','Visual')]
        self.assertEqual(filter_members(self.assets,{'visual','total'}),{'Region/key','Bridge/key'})
    def test_real_catalog_preparation_opens_referenced_tables_only(self):
        nodes=[dict(id='node:'+a['id'],kind='TABLE' if a['kind']=='SemanticTable' else 'MEASURE',properties={'asset_id':a['id']}) for a in self.assets]
        catalog=NativeCatalog(assets=self.assets,graph_nodes=nodes,configuration={},endpoint=lambda _:None,sql_read=lambda *a:None,record=lambda _:None)
        route=next(iter(catalog.routes))
        prepared=catalog.prepare(route,{'node:total'})
        ids={a['id'] for a in prepared['objects']}
        self.assertTrue({'total','base','Facts','Facts/key'}<=ids)
        self.assertNotIn('Unrelated',ids)
        extra=catalog.associated_nodes({'nodes':[next(n for n in nodes if n['id']=='node:total')]})
        self.assertIn('node:Facts',{n['id'] for n in extra})

if __name__=='__main__':unittest.main()
