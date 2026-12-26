"""The two real saved runs, encrypted at rest. No native/model fallback."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from dev.captured_ticket_fixtures import load


class CapturedScopeLineage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get('DIA_RECORDED_TICKET_FIXTURE_KEY'):
            if os.environ.get('DIA_REQUIRE_CAPTURED_FLOWS') == '1':
                raise RuntimeError('CAPTURED_FIXTURE_KEY_REQUIRED')
            raise unittest.SkipTest('Private capture key not configured')
        cls.fixture = load()['scope_lineage_runs']

    def test_real_dated_intake_reaches_investigator_start_without_io(self):
        from investigator.adapters.intake_candidate_scope import plan
        from investigator.guided_investigator_installation import Factory
        from investigator.ticket_target_confirmation import confirm
        from investigator.shared_state import SharedState
        from investigator.adapters.native_catalog_projection import project
        part = next(p for p in self.fixture if p['kind'] == 'dated_scope')
        catalog = deepcopy(part['catalog']); intake = deepcopy(part['intake'])
        nodes = catalog['nodes']; allowed = {n['id'] for n in nodes}
        assets,_=project(part['assets'],nodes)
        members = [a for a in assets.values() if a['kind'] in ('SemanticTable','SemanticColumn','Measure')]
        route = {'container':part['model_id'],'dialect':'DAX','label':'Recorded model',
                 'objects':members,'path_nodes':sorted(allowed)}
        native = SimpleNamespace(assets=assets, routes={'model':route},
            object_nodes=lambda asset:{n['id'] for n in nodes if n.get('properties',{}).get('asset_id') == asset})
        graph = SimpleNamespace(allowed=allowed, intake_catalog=lambda:deepcopy(catalog),
                                path_to_source=lambda _:deepcopy(catalog))
        with TemporaryDirectory() as root:
            state = SharedState.offline(Path(root)/'state.sqlite'); state.migrate()
            factory = Factory(state=state, graph=graph, routes={'model':route},
                native=Mock(side_effect=AssertionError('No query may execute')),
                context_for=lambda *_:{},triage_for=lambda *_:SimpleNamespace(run=lambda:{'facts':[]}),
                model_for=Mock(side_effect=AssertionError('No model may execute')),
                reserve=Mock(),persist=Mock(),job_runs=Mock(),refresh_history=Mock(),
                candidate_query_for=lambda *args,**kwargs:plan(native,*args,**kwargs),confirm_target=confirm)
            # Real worker setup and scope compiler. Stub only where AI would start.
            case={'id':'offline-capture','estate':'offline','intake':intake}
            prepared=factory.setup(case)
            proof=prepared['context']['target_confirmation']
            bounds=intake['details']['date_range']
            date_filter=next(r for r in proof['scope']['filters'] if r['operator']=='DATE_RANGE')
            self.assertEqual(date_filter['values'],[bounds['from'],bounds['to']])
            column=next(a for a in members if a['id']==date_filter['field_id'])
            self.assertEqual(column['name'],'event_day')
            self.assertEqual(next(a for a in members if a['id']==column['parent_id'])['name'],'Activity')
            self.assertIn('DATEVALUE',proof['query'])
            with patch.object(factory,'model_for',return_value=Mock()), patch(
                    'investigator.guided_investigator_installation.Investigator') as start:
                factory(case)
            start.assert_called_once()
            handed=start.call_args.kwargs['context']['target_confirmation']
            self.assertEqual(handed['scope'],proof['scope'])
            self.assertEqual(handed['query'],proof['query'])
            factory.native.assert_not_called(); factory.reserve.assert_not_called()
        self.assertEqual(part['intake'],intake)

    @unittest.skipUnless(shutil.which('node'),'Browser/Node image gate verifies the saved result rendering')
    def test_real_checked_lineage_and_scope_render_by_content(self):
        part=next(p for p in self.fixture if p['kind']=='checked_lineage')
        script=r"""
const fs=require('fs'),a=require('node:assert/strict'),d=require(process.argv[1]);
const r=JSON.parse(fs.readFileSync(0,'utf8')),v=r.display;
const trail=d.numberTrail(v.graph,v.queries,v.reported,v);
const checked=['Source app','Bronze','Silver','Gold','Model'];
for(const layer of checked)a.ok(trail.items.some(n=>n.layer===layer),layer);
const drawer=d.drawerNodes(v.graph,v.queries,v.reported,v);
for(const layer of checked)a.ok(drawer.some(n=>n.layer===layer),layer);
a.equal(trail.items.find(n=>n.layer==='Model').scopeLabel,'Selected report scope');
for(const n of trail.items.filter(n=>n.evidenceRows!=null)){
 a.equal(n.value,null);a.ok(n.evidenceRows>0);
}
const q=v.queries.find(q=>q.scope_evidence);
const label=globalThis.diaScopeLabel;
a.equal(label(JSON.parse(JSON.stringify(q)),JSON.parse(JSON.stringify(v.ticket_scope))),'Selected report scope');
const changed=JSON.parse(JSON.stringify(v.ticket_scope));changed.filters.push({field_id:'different',values:[1]});
a.equal(label(q,changed),'Model result (filter scope not confirmed)');
"""
        result=subprocess.run(['node','-e',script,str(Path(__file__).parents[1]/'apps/demo-kit/v4.js')],
            input=json.dumps(part['result']),capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)


if __name__ == '__main__': unittest.main()
