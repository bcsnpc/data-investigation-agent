import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from investigator.estate_graph_api import GraphAPI
from investigator.guided_intake import Catalog
from investigator.intake_filter_completeness import require_named_filters
from investigator.intake_prompt_scope import filter_columns


class FilterCatalogTests(unittest.TestCase):
    def catalog(self):
        specs=[('p','PAGE',{},'Page'),('s','SLICER',{},'Region Name'),
               ('t','TABLE',{'asset_id':'model/table/regions'},'Regions'),
               ('c','COLUMN',{'native_kind':'SemanticColumn','asset_id':'model/table/regions/column/name'},'region_name'),
               ('h','COLUMN',{'native_kind':'SemanticColumn','hidden':True},'Hidden'),
               ('raw','COLUMN',{'native_kind':'SqlColumn'},'Source field')]
        nodes=[dict(id=i,kind=k,properties=p,label=l,owner='owner') for i,k,p,l in specs]
        edges=[dict(source=a,target=b,kind=k) for a,b,k in
               [('p','s','CONTAINS'),('s','c','COMPUTED_FROM'),('t','c','CONTAINS')]]
        graph=GraphAPI.__new__(GraphAPI)
        graph.allowed={n['id'] for n in nodes};graph.estate='example';graph.identity='reader';graph.at='recorded'
        graph.gateway=SimpleNamespace(graph_objects=Mock())
        graph.repository=SimpleNamespace(path_records=Mock(return_value={'nodes':nodes,'edges':edges,'truncated':False}))
        return Catalog(graph.intake_catalog()),graph

    def test_real_projection_has_only_visible_model_filter_columns_and_bindings(self):
        catalog,graph=self.catalog();rows=filter_columns(catalog,'')
        self.assertEqual([r['id'] for r in rows],['c'])
        self.assertEqual(rows[0]['slicer_bindings'],[{'label':'Region Name','page':'p','slicer':'s'}])
        self.assertNotIn('s',catalog.nodes)
        graph.repository.path_records.assert_called_once()

    def test_omitted_explicit_filter_is_rejected_without_inventing_value(self):
        catalog,_=self.catalog()
        for details in ({},{'filters':[]}):
            with self.subTest(details=details),self.assertRaisesRegex(ValueError,'EXPLICIT_FILTERS_DROPPED:region'):
                require_named_filters(catalog,'Region: North.',{'page':'p','details':details})
        for field in ('c','Region','Region Name','region_name'):
            require_named_filters(catalog,'Region: North.',{'page':'p','details':{'filters':[{'field':field,'value':'North'}]}})

    def test_other_page_and_narrative_mentions_do_not_create_filters(self):
        catalog,_=self.catalog()
        require_named_filters(catalog,'The Region number is high.',{'page':'p'})
        require_named_filters(catalog,'Region: North.',{'page':'another-page'})
        require_named_filters(catalog,'Unknown: North.',{'page':'p'})

    def test_repeated_model_omission_is_internal_blocker_not_same_user_question(self):
        from investigator.guided_text_resolver import Resolver
        catalog,_=self.catalog()
        model=SimpleNamespace(complete=Mock(return_value={'content':[{
            'type':'tool_use','id':'recorded','name':'resolve_intake','input':{
                'proposal':{'version':'IntakeRequest/1','page':'p','details':{}},
                'provenance':{},'figure_mentions':[]}}]}))
        result=Resolver(catalog=catalog,model=model,record=lambda _:None).resolve('Region: North.')
        self.assertEqual(result['status'],'BLOCKED')
        self.assertEqual(result['code'],'INTAKE_FILTER_EXTRACTION_INCOMPLETE')
        self.assertNotIn('question',result)
        self.assertEqual(model.complete.call_count,2)


if __name__=='__main__':unittest.main()
