"""Offline provenance, coverage and fail-closed tests for the documentation build."""
import ast
import copy
import json
import tempfile
import unittest
from pathlib import Path
import build_flow_explorer as b


@unittest.skipUnless((b.ROOT/'scripts/flow-explorer-parser/node_modules/acorn/package.json').exists(),
    'Flow explorer requires npm ci --prefix scripts/flow-explorer-parser; dedicated workflow installs it')
class ExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=json.loads(b.DEFAULT.read_text(encoding='utf8'))
        cls.data=b.resolve(cls.source)

    def test_exact_source_symbols(self):
        for n in self.data['nodes']:
            for s in n['snippets']:
                with self.subTest(node=n['id'],symbol=s['symbol']):
                    original=b.git_text(self.data['pinned_commit'],s['file'])
                    self.assertEqual(s['text'],''.join(original.splitlines(keepends=True)[s['start']-1:s['end']]))
                    self.assertTrue(all(s['start']<=v<=s['end']for v in s['highlight']))
                    self.assertIn(self.data['pinned_commit'],s['permalink'])

    def test_source_validation_fails_closed(self):
        bad=copy.deepcopy(self.source);bad['nodes'][0]['code_refs'][0]['symbol']='not_a_real_function'
        with self.assertRaisesRegex(ValueError,'Unresolved'):b.resolve(bad)
        bad=copy.deepcopy(self.source);bad['nodes'][0].update(code_refs=[],record_refs=[])
        with self.assertRaisesRegex(ValueError,'lacks source'):b.resolve(bad)

    def test_highlight_resolution(self):
        ref=copy.deepcopy(self.source['nodes'][0]['code_refs'][0]);ref['highlight']['symbol']='missing'
        with self.assertRaisesRegex(ValueError,'Highlight'):b.snippet(self.source['pinned_commit'],ref,self.source['repository'])

    def test_secrets_rejected_without_echo(self):
        for example in ['sk-ant-'+('x'*35),'AccountKey='+('a'*30),'postgresql://u:p@server', 'client_secret="'+('a'*24)+'"']:
            with self.assertRaisesRegex(ValueError,'withheld'):b.secret_check(example)

    def test_inventory_and_failure_coverage(self):
        self.assertEqual(self.data['coverage']['percent'],100)
        self.assertEqual(self.data['coverage']['failure_paths'],self.data['coverage']['failure_paths_in_scenarios'])
        inventory=(b.DEFAULT.parent/'inventory.md').read_text(encoding='utf8')
        for n in self.data['nodes']:self.assertIn(n['id'],inventory)
        for n in self.data['nodes']:
            if n['guardrails']:self.assertTrue(n['code_refs']or n['record_refs'])

    def test_missing_failure_scenario_rejected(self):
        bad=copy.deepcopy(self.source);bad['scenarios']=[]
        with self.assertRaisesRegex(ValueError,'Failures missing'):b.resolve(bad)

    def test_html_data_matches_map(self):
        html=(b.DEFAULT.parent/'dia-flow-explorer.html').read_text(encoding='utf8')
        embedded=json.loads(html.split('const DATA=',1)[1].split(';\nconst $=',1)[0])
        self.assertEqual([n['id']for n in embedded['nodes']],[n['id']for n in self.source['nodes']])
        self.assertEqual([e['id']for e in embedded['edges']],[e['id']for e in self.source['edges']])
        self.assertEqual(embedded['pinned_commit'],self.source['pinned_commit'])
        b.secret_check(html)
        self.assertIn("connect-src 'none'",html)
        self.assertNotIn('<script src=',html)
        self.assertNotIn('<link ',html)
        executable=(b.ROOT/'scripts/flow_explorer_template.html').read_text(encoding='utf8')
        self.assertNotIn('fetch(',executable)
        self.assertNotIn('XMLHttpRequest',executable)

    def test_reject_unknown_language_instead_of_heuristic_excerpt(self):
        with self.assertRaisesRegex(ValueError,'parser'):
            b.snippet(self.source['pinned_commit'],{'file':'CLAUDE.md','symbol':'x'},self.source['repository'])


if __name__=='__main__':unittest.main()
