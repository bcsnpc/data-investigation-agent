import unittest
from unittest.mock import Mock,patch
from investigator.demo_cloud_budget import Budget

class BudgetTests(unittest.TestCase):
    def test_cash_protection_refuses_before_other_checks(self):
        budget=Budget(Mock(),round_start=100,cash_at_start=12000000,estates={'practice':{'mode':'live'}})
        budget.total=lambda:101
        with self.assertRaisesRegex(ValueError,'PROTECTED'):budget.admit({'estate_id':'practice'})

    def test_existing_shared_cap_still_refuses(self):
        budget=Budget(Mock(),round_start=100,cash_at_start=20000000,estates={'practice':{'mode':'live'}})
        budget.total=lambda:100
        with patch('investigator.provider_budget.report',return_value={'providers':{'anthropic':{'ceiling_microdollars':20000000,'committed_microdollars':10000000}}}):
            with self.assertRaisesRegex(ValueError,'DEMO_SHARED_BUDGET_PROTECTED'):budget.admit({'estate_id':'practice'})

if __name__=='__main__':unittest.main()
