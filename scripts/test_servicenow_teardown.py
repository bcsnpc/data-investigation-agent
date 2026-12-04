"""No cloud calls: teardown must preserve another channel and newer portal work."""
import copy
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class TeardownTests(unittest.TestCase):
    def load(self):
        with patch.dict(sys.modules, {'provision_identity': type('Stub', (), {'request': None, 'BASE': '/test'})}):
            spec = importlib.util.spec_from_file_location('sn_teardown', ROOT/'infra/servicenow/teardown_web.py')
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        return module

    def test_preserves_teams_and_deactivates_only_recorded_revisions(self):
        module = self.load()
        state = {'properties': {'configuration': {'ingress': {'traffic': [
            {'revisionName': 'teams', 'weight': 0, 'label': 'staging'},
            {'revisionName': 'dia-demo-web--servicenow-cost-1203', 'weight': 100, 'label': 'servicenow-staging'}]}}}}
        calls = []
        def request(method, path, body=None):
            calls.append((method, path))
            if method == 'PATCH': state['properties']['configuration'] = copy.deepcopy(body['properties']['configuration'])
            return copy.deepcopy(state)
        with patch.object(module, 'request', request), patch.object(sys, 'argv', ['teardown', '--processing-disabled']):
            module.main()
        self.assertIn({'revisionName': 'teams', 'weight': 0, 'label': 'staging'}, state['properties']['configuration']['ingress']['traffic'])
        self.assertEqual(sum('/deactivate?' in p for _, p in calls), len(module.REVISIONS))
        self.assertFalse(any('teams/' in p for _, p in calls))

    def test_newer_portal_refuses_without_mutation(self):
        module = self.load(); calls = []
        def request(method, path, body=None):
            calls.append(method)
            return {'properties': {'configuration': {'ingress': {'traffic': [{'revisionName': 'newer-owner-work', 'weight': 100}]}}}}
        with patch.object(module, 'request', request), patch.object(sys, 'argv', ['teardown', '--processing-disabled']):
            with self.assertRaisesRegex(RuntimeError, 'advanced'): module.main()
        self.assertEqual(calls, ['GET'])
