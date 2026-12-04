"""Offline refusal reporting: no admission bypass or uncertain-cost release."""
import importlib.util
from pathlib import Path
import unittest
from copy import deepcopy

SOURCE = Path(__file__).resolve().parents[1] / 'infra/servicenow/web-overlay/demo_admission_reporting.py'


@unittest.skipUnless(SOURCE.exists(), 'Web overlay not packaged in worker')
class ReportingTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('admission_reporting', SOURCE)
        self.module = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.module)
        class Base:
            def _continue(self, case):
                if self.error: raise ValueError(self.error)
                self.started += 1
            def submit(self, *args):
                case = {'id': 'a'*32, 'status': 'RUNNING', 'attempts': self.attempts}
                try: self._continue(case)
                except Exception:
                    case.update(status='FAILED', error='ADMISSION_REFUSED')
                    self.saved = deepcopy(case)
                    raise
                self.saved = case
                return case['id']
        class Service(self.module.AdmissionReporting, Base): pass
        self.service = Service()
        self.service.started = 0; self.service.attempts = []; self.service.error = None

    def test_known_refusals_retain_id_and_safe_reason_without_start(self):
        for reason in self.module.MESSAGES:
            self.service.error = reason
            self.assertEqual(self.service.submit({}, 'owner', []), 'a'*32)
            result = self.service.saved['result']
            self.assertEqual(result['admission_reason'], reason)
            self.assertIs(result['worker_started'], False)
            self.assertEqual(self.service.saved['status'], 'FAILED')
        self.assertEqual(self.service.started, 0)

    def test_unknown_error_or_started_attempt_keeps_uncertain_handling(self):
        self.service.error = 'private diagnostic not for display'
        with self.assertRaises(ValueError): self.service.submit({}, 'owner', [])
        self.assertNotIn('result', self.service.saved)
        self.service.error = 'ONLY_ALREADY_GRADED_TICKETS'; self.service.attempts = [{}]
        with self.assertRaises(ValueError): self.service.submit({}, 'owner', [])
        self.assertNotIn('result', self.service.saved)

    def test_success_unchanged(self):
        self.assertEqual(self.service.submit({}, 'owner', []), 'a'*32)
        self.assertEqual(self.service.started, 1)
        self.assertNotIn('result', self.service.saved)
