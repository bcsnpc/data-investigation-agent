import unittest
from copy import deepcopy
from investigator.estate_onboarding import qualify,require_ready,STAGES


class Ports:
    def __init__(self,fail=None):self.calls=[];self.fail=fail
    def readiness_pins(self):return {'graph_snapshot_hash':'graph'}
    def __getattr__(self,name):
        if name not in STAGES:raise AttributeError(name)
        def call():
            self.calls.append(name)
            if name==self.fail:return {'status':'FAIL','reason':'MISSING_NATIVE_ROUTE'}
            row={'status':'PASS'}
            if name=='traversal':row['coverage']={'visuals':2,'fully_traversable':2,'gaps':[]}
            if name=='ticket_budget':
                from investigator.ticket_setup_cache import build
                from types import SimpleNamespace
                row['setup_cache']=build(SimpleNamespace(routes={},config={}),graph_hash='graph')
            if name=='ticket_flow':
                row.update(live_ai_calls=0,estate_reads=0,scenarios=[{'scenario':s,'status':'PASS',
                    'portal_final':'COMPLETED','same_case':True,'same_logical_run':True,
                    'model_tokens_carried':True} for s in ('direct','ask_back','explicit_scope')])
            return row
        return call


class ReadinessTests(unittest.TestCase):
    def test_order_and_full_coverage(self):
        ports=Ports();receipt=qualify({'environment':'shared'},ports,engine='code')
        self.assertEqual(ports.calls,list(STAGES));self.assertEqual(receipt['status'],'READY')
        require_ready({'environment':'shared'},receipt,engine='code')
    def test_stop_first_failure_and_do_not_skip_a_stage(self):
        for stage in STAGES:
            ports=Ports(stage);r=qualify({},ports,engine='code')
            self.assertEqual(ports.calls,list(STAGES[:STAGES.index(stage)+1]));self.assertEqual(r['status'],'NOT_READY')
            with self.assertRaises(ValueError):require_ready({},r,engine='code')
    def test_changed_config_or_engine_invalidates_readiness(self):
        r=qualify({'environment':'shared'},Ports(),engine='one')
        for m,e in [({},'one'),({'environment':'shared'},'two')]:
            with self.assertRaisesRegex(ValueError,'LATEST_MATCHING'):require_ready(m,r,engine=e)

    def test_ticket_budget_stage_cannot_be_skipped_or_hide_failed_traversal(self):
        r=qualify({},Ports(),engine='code')
        r['stages'].pop()
        with self.assertRaisesRegex(ValueError,'STAGES_INCOMPLETE'):require_ready({},r,engine='code')
        r=qualify({},Ports(),engine='code')
        next(s for s in r['stages'] if s['stage']=='traversal')['status']='FAIL'
        with self.assertRaisesRegex(ValueError,'BLOCKING_GAPS_REMAIN'):require_ready({},r,engine='code')
    def test_source_gap_cannot_be_waived_by_a_config_exception(self):
        r=qualify({},Ports(),engine='code');gap={'visual':'Visual','layer':'SOURCE','reason':'SCOPE_NOT_COMPILED'}
        r['status']='NOT_READY';next(s for s in r['stages']if s['stage']=='traversal')['status']='FAIL';r['coverage']={'visuals':2,'fully_traversable':1,'gaps':[gap]}
        with self.assertRaises(ValueError):require_ready({},r,engine='code')
        with self.assertRaisesRegex(ValueError,'BLOCKING_GAPS_REMAIN'):
            require_ready({},r,engine='code',exceptions=[{**gap,'acceptance_reason':'Source scope is outside this demonstration.'}])
        with self.assertRaises(ValueError):require_ready({},r,engine='code',exceptions=[{**gap,'acceptance_reason':' '}])
    def test_native_error_does_not_leak_private_diagnostics(self):
        class Broken(Ports):
            def config(self):raise RuntimeError('password=example credential and data row')
        r=qualify({},Broken(),engine='code')
        self.assertNotIn('password',str(r));self.assertEqual(len(r['stages']),1)
    def test_report_does_not_claim_zero_visual_coverage_when_traversal_did_not_run(self):
        from investigator.estate_onboarding import markdown
        receipt=qualify({},Ports('access'),engine='code')
        page=markdown('Estate',receipt)
        self.assertIn('| traversal | NOT_RUN |',page)
        self.assertIn('Visual coverage: not measured.',page)
        self.assertNotIn('0 / 0',page)

    def test_runtime_pins_ignore_ticket_words_but_track_graph_changes(self):
        from types import SimpleNamespace
        from investigator.estate_onboarding import runtime_inputs
        documents={'usage_policy':{'version':1},'graph_asset_catalog':{'revision':1}}
        state=SimpleNamespace(get=lambda namespace,identity:{'body':documents[namespace]})
        gateway=SimpleNamespace(policy={'identities':{'reader':{'role':'reader','http':[]}}})
        spec={'graph':{'estate':'example','allowed_objects':['node']},'assets':{'path':'assets.json'},'ticket':{'text':'first wording'}}
        first=runtime_inputs(state,{'environment':'shared'},spec,gateway)
        spec['ticket']['text']='different wording'
        self.assertEqual(first,runtime_inputs(state,{'environment':'shared'},spec,gateway))
        documents['graph_asset_catalog']={'revision':2}
        self.assertNotEqual(first,runtime_inputs(state,{'environment':'shared'},spec,gateway))

    def test_zero_visuals_cannot_pass(self):
        class Empty(Ports):
            def traversal(self):return {'status':'PASS','coverage':{'visuals':0,'fully_traversable':0,'gaps':[]}}
        self.assertEqual(qualify({},Empty(),engine='code')['status'],'NOT_READY')

    def test_missing_pre_scan_snapshot_is_explicit_and_cannot_enable_a_live_estate(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from investigator.estate_onboarding import runtime_inputs,require_installed_ready
        manifest={'environment':'shared'}
        spec={'graph':{'estate':'example'},'assets':{'path':'assets.json'}}
        receipt=qualify(manifest,Ports(),engine='code')
        def get(namespace,identity):
            if namespace=='graph_asset_catalog':raise KeyError(identity)
            return {'body':receipt if namespace=='estate_onboarding' else {'version':1}}
        state=SimpleNamespace(get=get)
        receipt['runtime_pins']=runtime_inputs(state,manifest,spec,SimpleNamespace(policy={'identities':{}}))
        self.assertIsNone(receipt['runtime_pins']['graph_snapshot_hash'])
        with patch('investigator.estate_onboarding.engine_hash',return_value='code'):
            with self.assertRaisesRegex(ValueError,'LATEST_RUNTIME_ONBOARDING_REQUIRED'):
                require_installed_ready(state,manifest,spec=spec)

    def test_readiness_report_keeps_exact_grant_source_and_unknown_provenance(self):
        from investigator.estate_onboarding import markdown
        receipt=qualify({},Ports(),engine='code')
        stage=next(s for s in receipt['stages'] if s['stage']=='access')
        stage['permission_inventory']={'audits':[{'database':'example','permission_audit':{'status':'WRITE_RIGHTS_FOUND','findings':[
            {'scope_name':'[dbo].[Entries]','permission_name':'UPDATE','sources':[{'kind':'role','principal_name':'shared-writer','permission_name':'UPDATE','scope_name':'dbo'}]},
            {'scope_name':'[dbo].[Other]','permission_name':'INSERT','sources':[]}]}}]}
        page=markdown('Estate',receipt)
        self.assertIn('role: shared-writer / UPDATE / dbo',page)
        self.assertIn('UNVERIFIED — no matching native grant source',page)

    def test_staging_runtime_receipt_cannot_replace_the_live_context_receipt(self):
        from investigator.estate_onboarding import readiness_key
        manifest={'environment':'shared'}
        live={'graph_scope_hash':'live','graph_snapshot_hash':'captured-live'}
        staged={'graph_scope_hash':'staged','graph_snapshot_hash':'captured-candidate'}
        live_key=readiness_key(manifest,engine='live-code',runtime_pins=live)
        stage_key=readiness_key(manifest,engine='candidate-code',runtime_pins=staged)
        self.assertNotEqual(live_key,stage_key)
        records={live_key:'live receipt',stage_key:'candidate receipt'}
        self.assertEqual(records[live_key],'live receipt')
        self.assertNotEqual(stage_key,readiness_key(manifest,engine='other-code',runtime_pins=staged))

if __name__=='__main__':unittest.main()
