"""Synthetic protocol smoke; real captured regressions are tested separately."""
from pathlib import Path
import json
import unittest
from investigator.offline_portal_flow import check
from investigator.guided_intake import Catalog


class FlowTests(unittest.TestCase):
    def test_synthetic_display_filter_wording_through_portal_and_worker(self):
        from test_ticket_target_confirmation import TargetConfirmationTests
        from test_declared_predicate_adapter import field
        from copy import deepcopy
        fixture=TargetConfirmationTests();self.addCleanup(fixture.doCleanups)
        factory,intake,native,f=fixture.fixture()
        # Retained synthetic report definitions, not a ticket-specific resolver.
        for part in (f.page,f.visual):f.modify(part,lambda d:d.pop('filterConfig',None))
        f.modify(f.slicer,lambda d:d['visual'].pop('objects',None))
        f.dimension['name']='dim_competition';f.column['name']='competition_name'
        f.modify(f.slicer,lambda d:d['visual'].update(
            query={'queryState':{'Values':{'projections':[{'field':field('dim_competition','competition_name')}]}}},
            visualContainerObjects={'title':[{'properties':{'text':{'expr':{'Literal':{'Value':"'Competition Name'"}}}}}]}))
        season_table={**deepcopy(f.dimension),'id':'resolved/seasons','kind':'SemanticTable','name':'dim_season'}
        season={'id':'resolved/seasons/season','parent_id':season_table['id'],
                'kind':'SemanticColumn','name':'season','metadata':{'dataType':'string'}}
        f.model['context']['model_assets'].extend([season_table,season])
        for asset in (season_table,season):native.assets[asset['id']]=asset
        extra=f.part('definition/pages/p/visuals/season/visual.json',{'name':'season','visual':{
            'visualType':'slicer','query':{'queryState':{'Values':{'projections':[{'field':field('dim_season','season')}]}}}}})
        extra['parent_id']=f.report['report']['id'];native.assets[extra['id']]=extra
        raw=factory.graph.intake_catalog()
        # The real graph projection must expose these same retained columns;
        # the first recorded extraction intentionally drops them, like the
        # failed live trace. Code must reject it and accept the repair.
        for key,name,asset in (('competition_name','competition_name',f.column),('season','season',season)):
            raw['nodes'].append({'id':key,'kind':'COLUMN','label':name,
                'properties':{'asset_id':asset['id'],'native_kind':'SemanticColumn',
                    'filter_bindings':[{'label':'Competition Name' if key=='competition_name' else 'Season',
                                        'page':intake['page'],'slicer':'retained-'+key}]}})
        for node in raw['nodes']:
            node['label']={'r':'Cricket Analytics','p':'Season overview','v':'Runs card','m':'Runs'}.get(node['id'],node['label'])
        catalog=Catalog(raw)
        recording=json.loads((Path(__file__).parent/'fixtures/offline-ticket-flow.json').read_text())
        recording.update(ticket='In {report}, on the {page} page, the {visual} shows 26,151. I selected Competition: Indian Premier League and Season: 2026, with all other filters cleared.',
            answer='Page: {page}. Visual: {visual}. Shows 26,151. Competition: Indian Premier League; Season: 2026; all other filters cleared.',
            reported_figure='26151',reported_quote='26,151',omit_filters_first=True,
            filters=[{'field':'Competition','value':'Indian Premier League'},{'field':'Season','value':'2026'}])
        routes={k:{**r,'label':'Recorded model','asset_ids':[a['id'] for a in r['objects']],
                   'path_nodes':list(catalog.nodes)} for k,r in native.routes.items()}
        queries=[]
        def compile_candidate(*args,**kwargs):
            result=factory.candidate_query_for(*args,**kwargs);queries.append(result['query']);return result
        receipt=check(estate='cricket',catalog=catalog,intake=intake,routes=routes,
            candidate_query=compile_candidate,context_for=lambda *_:{},recording=recording)
        self.assertEqual(receipt['status'],'PASS',receipt)
        self.assertTrue(queries)
        self.assertTrue(all("'dim_competition'[competition_name]" in q and "'dim_season'[season]" in q for q in queries))

    def test_every_configured_estate_has_all_three_portal_worker_flows(self):
        from test_ticket_target_confirmation import TargetConfirmationTests
        fixture=TargetConfirmationTests();self.addCleanup(fixture.doCleanups)
        factory,intake,native,_=fixture.fixture()
        catalog=Catalog(factory.graph.intake_catalog())
        routes={key:{**row,'label':'Recorded semantic layer','asset_ids':[o['id'] for o in row['objects']],
            'path_nodes':list(catalog.nodes)} for key,row in native.routes.items()}
        estates=sorted({value['id'] for p in (Path(__file__).parents[1]/'config/estates').glob('*.json')
                       if (value:=json.loads(p.read_text())).get('id')})
        self.assertTrue(estates)
        for estate in estates:
            with self.subTest(estate=estate):
                receipt=check(estate=estate,catalog=catalog,intake=intake,routes=routes,
                    candidate_query=factory.candidate_query_for,context_for=lambda *_:{})
                self.assertEqual(receipt['status'],'PASS',receipt)
                self.assertEqual(len(receipt['scenarios']),3)
                self.assertTrue(all(r['same_logical_run'] for r in receipt['scenarios']))
                self.assertEqual(receipt['estate_reads'],0)
                self.assertIn('EVALUATOR',receipt['model_roles'])


if __name__=='__main__':unittest.main()
