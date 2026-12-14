"""Regression: the demo adapter must submit the real frozen-worker spec contract."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from demo_native_installation import frozen_budget_spec, check_frozen_case_budget
from cloud_guided_investigator import specification

class FrozenBudgetTests(unittest.TestCase):
    def spec(self):
        return {'version':'guided-investigation/1','ticket':{'text':'Why this number?'},
                'assets':{},'graph':{'estate':'practice','identity':'reader','allowed_objects':[]},
                'reasoning':dict(model='installed-model',rate_card={},secret_reference={},gateway_identity='ai',worker_identity='worker'),
                'max_requests':40}

    def validate_worker(self, spec):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'spec.json';path.write_text(json.dumps(spec),encoding='utf8')
            with patch('cloud_guided_investigator.reference',return_value=path):
                return specification({'spec':{}})

    def test_default_preserves_no_override_and_actual_worker_accepts(self):
        original=self.spec();fixed=frozen_budget_spec(original,3000000)
        self.assertEqual(fixed,original);self.assertNotIn('diagnostic_budget',fixed)
        self.assertEqual(self.validate_worker(fixed),original)

    def test_saved_failure_shape_is_rejected_by_actual_worker(self):
        broken=self.spec();broken['diagnostic_budget']={'actual_usage_limit_microdollars':3000000}
        with self.assertRaisesRegex(ValueError,'GUIDED_OWNER_DIAGNOSTIC_BUDGET_REQUIRED'):
            self.validate_worker(broken)
        with self.assertRaisesRegex(ValueError,'GUIDED_OWNER_DIAGNOSTIC_BUDGET_REQUIRED'):
            frozen_budget_spec(broken,3000000)

    def test_exact_approved_override_is_preserved(self):
        original=self.spec();original['diagnostic_budget']={'label':'UNSCORED_STATIC_DIAGNOSTIC','actual_usage_limit_microdollars':3000000}
        fixed=frozen_budget_spec(original,3000000)
        self.assertEqual(self.validate_worker(fixed),original)

    def test_reduced_or_invalid_cap_is_refused_not_silently_raised(self):
        for amount in (0,True,3000001,None):
            with self.assertRaisesRegex(ValueError,'REMAINING_COST_BOUND'):check_frozen_case_budget(amount)
        check_frozen_case_budget(2600000)
        with self.assertRaisesRegex(ValueError,'CONTINUATION_REQUIRED'):
            frozen_budget_spec(self.spec(),2600000)

if __name__=='__main__':unittest.main()
