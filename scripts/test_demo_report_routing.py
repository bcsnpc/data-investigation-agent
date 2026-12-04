"""Offline channel routing: synthetic catalogs only, no model or estate calls."""
import importlib.util
from pathlib import Path
import tempfile
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'infra/servicenow/web-overlay'


@unittest.skipUnless(SOURCE.exists(), 'Portal deployment files excluded from worker shards')
class RoutingTests(unittest.TestCase):
    def setUp(self):
        spec=importlib.util.spec_from_file_location('report_routing', SOURCE/'demo_report_routing.py')
        self.module=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.module)
        self.estates={'a':{'enabled':True,'mode':'live','name':'Operations'},'b':{'enabled':True,'mode':'live','name':'Clinical'}}
        self.catalogs={'a':[{'id':'a1','kind':'report','name':'Stock Health abc123'},
                            {'id':'a2','kind':'report','name':'Stock Health def456'}],
                       'b':[{'id':'b1','kind':'report','name':'Hospital Visits'}]}
    def resolve(self,text,selection=''):
        return self.module.resolve(text,self.catalogs,self.estates,selection)
    def test_report_names_select_estate_without_fixture_or_ticket_rules(self):
        self.assertEqual(self.resolve('In Hospital Visits, why are visits lower?'),{'estate_id':'b'})
        self.assertEqual(self.resolve('Stock Health shows 50'),{'estate_id':'a'})
        self.assertIn('question',self.resolve('notHospital VisitsExample'))
    def test_unknown_never_defaults_and_choices_are_real(self):
        result=self.resolve('My number is wrong')
        self.assertEqual(len(result['choices']),3)
        choice=result['choices'][-1]
        self.assertEqual(self.resolve('My number is wrong',choice['id']),{'estate_id':'b','report':'Hospital Visits'})
        with self.assertRaises(ValueError):self.resolve('My number is wrong','forged')
    def test_duplicate_cross_estate_requires_choice(self):
        self.catalogs['b'].append({'id':'b2','kind':'report','name':'Stock Health abc123'})
        self.assertIn('question',self.resolve('Stock Health abc123'))
    def test_two_separate_named_reports_never_choose_longest(self):
        self.assertIn('question',self.resolve('Compare Stock Health abc123 and Hospital Visits'))
    def test_disabled_and_nonreports_never_offered(self):
        self.estates['b']['mode']='disabled'
        self.catalogs['a'].append({'id':'v1','kind':'visual','name':'Secret total'})
        self.assertEqual(len(self.resolve('unclear')['choices']),2)
    def test_no_catalog_no_silent_selection(self):
        self.catalogs={}
        self.assertEqual(self.resolve('anything')['choices'],[])


@unittest.skipUnless(SOURCE.exists(), 'Portal deployment files excluded from worker shards')
class PortalPatchTests(unittest.TestCase):
    def test_patch_qualified_base_only_and_no_auto_submit_choice(self):
        spec=importlib.util.spec_from_file_location('patch_ui',SOURCE/'patch_report_ui.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ('v4.js','index.html'):
                result=subprocess.run(['git','show','06e5a8b6:apps/demo-kit/'+name],cwd=ROOT,capture_output=True)
                if result.returncode:self.skipTest('Pinned UI source not present in shallow checkout; Docker patch is checked during build')
                (root/name).write_bytes(result.stdout)
            module.patch(root)
            script=(root/'v4.js').read_text(encoding='utf8')
            self.assertNotIn('Choose an estate above',script)
            self.assertIn("await api('/v1/resolve-report'",script)
            self.assertNotIn('select.onchange',script)
            self.assertIn('hidden><label for="ticket-estate"',(root/'index.html').read_text(encoding='utf8'))
            with self.assertRaises(ValueError): module.patch(root)
