import unittest
from copy import deepcopy
from datetime import datetime,timezone,timedelta
from types import SimpleNamespace
from unittest.mock import Mock
from investigator.ticket_setup_cache import build,install,require,prepared,NeedsRescan,FRESHNESS_SECONDS


class SetupCacheTests(unittest.TestCase):
    def test_cached_metadata_preparation_cannot_open_or_admit_an_unqualified_select(self):
        from collections import defaultdict
        from investigator.adapters.ai_native_catalog import NativeCatalog
        native=NativeCatalog.__new__(NativeCatalog)
        native.routes={'route':{'kind':'SOURCE_SQL','database':'records','objects':[
            {'id':'qualified','metadata':{'name':'Entries'}},
            {'id':'unqualified','metadata':{'name':'Other'}}]}}
        native.object_nodes=lambda identity:{identity}
        native.opened=defaultdict(set)
        native.ticket_setup_cache={'routes':{'route':{'objects':{'qualified':{}}}}}
        native.source_read=Mock(side_effect=AssertionError('No native read is allowed'))
        metadata=native.prepare('route',read_schema=False)
        self.assertEqual({a['id']for a in metadata['objects']},{'qualified','unqualified'})
        self.assertEqual(native.opened,{})
        selected=native.prepare('route',{'qualified'})
        self.assertEqual([a['id']for a in selected['objects']],['qualified'])
        with self.assertRaisesRegex(NeedsRescan,'SELECTED_SCHEMA_MISSING'):
            native.prepare('route',{'unqualified'})
        native.source_read.assert_not_called()

    def test_schema_only_onboarding_reuse_never_skips_permission_audit(self):
        from investigator.adapters.onboarding_microsoft import MicrosoftOnboarding
        from unittest.mock import patch
        ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=None,setup_schema_cache={'schema':'only'})
        ports._catalog=Mock()
        ports.permission_inventory=Mock(return_value={'status':'FAIL','audits':[], 'exceptions':[]})
        ports.reader=Mock(side_effect=AssertionError('A failed permission audit must prevent SELECT'))
        with patch('investigator.adapters.workspace_permission_sources.check',return_value={'status':'PASS'}):
            result=ports.access()
        self.assertEqual(result['status'],'FAIL')
        ports.permission_inventory.assert_called_once();ports.reader.assert_not_called()

    def test_reused_setup_proof_keeps_original_engine_and_time_and_exact_runtime(self):
        from investigator.estate_onboarding import qualify,require_ready
        from investigator.ticket_setup_cache import require_readiness
        from test_estate_onboarding import Ports
        receipt=qualify({},Ports(),engine='a'*64)
        original=deepcopy(receipt)
        pins=receipt['runtime_pins']
        self.assertEqual(require_readiness({},receipt,runtime_pins=pins,engine='a'*64),'a'*64)
        self.assertEqual(receipt,original)
        # Current ticket readiness remains engine-pinned; reusable metadata
        # facts do not authorize running that ticket under a different engine.
        with self.assertRaisesRegex(ValueError,'LATEST_MATCHING'):
            require_ready({},receipt,engine='b'*64)
        with self.assertRaisesRegex(ValueError,'LATEST_MATCHING'):
            require_readiness({},receipt,runtime_pins=pins,engine='b'*64)
        for changed in ({**pins,'route_policy_hash':'changed'}, {**pins,'graph_snapshot_hash':'changed'}):
            with self.assertRaisesRegex(ValueError,'RUNTIME_PINS_CHANGED'):
                require_readiness({},receipt,runtime_pins=changed,engine='a'*64)
        with self.assertRaisesRegex(ValueError,'LATEST_MATCHING'):
            require_readiness({'changed':True},receipt,runtime_pins=pins,engine='a'*64)
        receipt['ticket_setup']['version']='unknown'
        with self.assertRaises(NeedsRescan):require_readiness({},receipt,runtime_pins=pins,engine='a'*64)
    def test_missing_selected_schema_is_a_plain_early_stop_not_a_model_turn(self):
        from investigator.guided_investigator_installation import Factory
        factory=Factory.__new__(Factory)
        factory.setup=Mock(side_effect=NeedsRescan('TICKET_SETUP_SELECTED_SCHEMA_MISSING'))
        factory.model_for=Mock(side_effect=AssertionError('must not call AI'))
        result=factory({'intake':{}}).run()
        self.assertEqual(result['status'],'BLOCKED')
        self.assertIn('needs re-scan',result['business'])
        factory.model_for.assert_not_called()

    def fixture(self):
        route={'kind':'SOURCE_SQL','dialect':'T-SQL','container':'source',
               'asset_ids':['table'],'database':'records','objects':[
                   {'id':'table','metadata':{'name':'Entries','schema_name':'app','type_desc':'USER_TABLE'}}]}
        return SimpleNamespace(config={'sql':{'auth':{'mode':'managed_identity','client_id':'reader'}},
                                       'storage':{'database':'ephemeral'}},routes={'route':route},assets={
            'column':{'id':'column','parent_id':'table','kind':'SqlColumn',
                      'metadata':{'name':'units','data_type':'int'}}})

    def test_schema_is_retained_without_native_read_or_credentials(self):
        native=self.fixture();cache=build(native,graph_hash='graph')
        self.assertEqual(cache['routes']['route']['objects']['table']['columns'][0]['name'],'units')
        self.assertNotIn('config',str(cache));self.assertNotIn('client_id',str(cache))
        install(native,cache,graph_hash='graph')
        self.assertTrue(prepared(native,native.routes['route'],{'table'}))
        with self.assertRaisesRegex(NeedsRescan,'SELECTED_SCHEMA_MISSING'):
            prepared(native,native.routes['route'],{'unknown'})

    def test_stale_future_and_changed_graph_are_refused_without_refresh(self):
        now=datetime.now(timezone.utc);native=self.fixture();cache=build(native,graph_hash='graph',observed_at=now.isoformat())
        original=deepcopy(cache)
        require(cache,graph_hash='graph',now=now+timedelta(seconds=FRESHNESS_SECONDS))
        for at in (now-timedelta(seconds=1),now+timedelta(seconds=FRESHNESS_SECONDS+1)):
            with self.assertRaises(NeedsRescan):require(cache,graph_hash='graph',now=at)
        with self.assertRaisesRegex(NeedsRescan,'GRAPH_CHANGED'):require(cache,graph_hash='other')
        self.assertEqual(cache,original)

    def test_reader_or_route_change_needs_rescan(self):
        native=self.fixture();cache=build(native,graph_hash='graph')
        native.config['sql']['auth']['client_id']='different-reader'
        with self.assertRaisesRegex(NeedsRescan,'READER_OR_ROUTE_CHANGED'):install(native,cache,graph_hash='graph')

    def test_ephemeral_inventory_location_does_not_change_reader_binding(self):
        native=self.fixture();cache=build(native,graph_hash='graph');native.config['storage']['database']='other-ephemeral'
        install(native,cache,graph_hash='graph')

    def test_unknown_schema_is_not_filled_with_guessed_columns(self):
        native=self.fixture();native.assets={};cache=build(native,graph_hash='graph');install(native,cache,graph_hash='graph')
        with self.assertRaisesRegex(NeedsRescan,'SELECTED_SCHEMA_MISSING'):prepared(native,native.routes['route'],{'table'})

    def test_missing_route_identity_is_refused_before_any_investigator_turn(self):
        from investigator.ticket_setup_cache import before_investigation
        native=self.fixture();cache=build(native,graph_hash='graph')
        install(native,cache,graph_hash='graph');before_investigation(native)
        native.ticket_setup_cache['routes']['route'].pop('database')
        with self.assertRaisesRegex(NeedsRescan,'ROUTE_IDENTITY_MISSING'):
            before_investigation(native)

    def test_cache_install_never_resolves_or_records_rotating_credentials(self):
        native=self.fixture();cache=build(native,graph_hash='graph')
        native.source_read=Mock(side_effect=AssertionError('No credential or native read during cache install'))
        native.endpoint=Mock(side_effect=AssertionError('No metadata read during cache install'))
        original=deepcopy(cache)
        install(native,cache,graph_hash='graph')
        self.assertEqual(cache,original)
        native.source_read.assert_not_called();native.endpoint.assert_not_called()
        self.assertNotIn('client_id',str(cache));self.assertNotIn('secret_version',str(cache))

    def test_versioned_credential_rotation_preserves_schema_but_not_identity_or_vault_changes(self):
        from test_managed_sql_worker import AUTH
        native=self.fixture()
        reference={'vault_url':'https://synthetic-vault.vault.azure.net','secret_name':'reader-cache',
                   'secret_version':'a'*32,'identity':deepcopy(AUTH)}
        native.config['sql']['auth']={'mode':'key_vault_user_cache','tenant_id':AUTH['tenant_id'],
            'client_id':AUTH['client_id'],'principal_id':AUTH['principal_id'],
            'account':'reader@synthetic.invalid','scope':'https://database.windows.net/.default','reference':reference}
        from investigator.adapters.vault_user_cache import validate
        validate(native.config['sql']['auth'])
        cache=build(native,graph_hash='graph');original=deepcopy(cache)
        reference['secret_version']='b'*32
        install(native,cache,graph_hash='graph')
        self.assertEqual(cache,original)  # Rotation cannot renew the clock.
        for field,value in (('vault_url','https://other-vault.vault.azure.net'),('secret_name','other-cache')):
            prior=reference[field];reference[field]=value
            with self.assertRaisesRegex(NeedsRescan,'READER_OR_ROUTE_CHANGED'):
                install(native,cache,graph_hash='graph')
            reference[field]=prior
        native.config['sql']['auth']['client_id']='44444444-4444-4444-4444-444444444444'
        with self.assertRaisesRegex(NeedsRescan,'READER_OR_ROUTE_CHANGED'):
            install(native,cache,graph_hash='graph')

    def test_legacy_cache_keeps_its_exact_binding_until_onboarding_upgrades_it(self):
        native=self.fixture();cache=build(native,graph_hash='graph');cache.pop('reader_scope_hash')
        install(native,cache,graph_hash='graph')
        native.config['sql']['auth']['client_id']='other-reader'
        with self.assertRaises(NeedsRescan):install(native,cache,graph_hash='graph')


if __name__=='__main__':unittest.main()
