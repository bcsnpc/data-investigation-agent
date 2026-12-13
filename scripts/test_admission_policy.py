"""Admission is independent of ticket wording and business expectations."""
import inspect
import json
import unittest
from investigator.admission_policy import normal, evaluation, replay, BudgetLimits, deployment_limits
from investigator.demo_cloud_inputs import ticket_files, canonical
import hashlib
from unittest.mock import patch


class AdmissionPolicyTests(unittest.TestCase):
    def test_normal_has_no_content_input(self):
        self.assertEqual(set(inspect.signature(normal).parameters),
                         {'authorized', 'estate', 'budget_available'})
        normal(authorized=True, estate={'mode':'live'}, budget_available=True)
        for args in [dict(authorized=False, estate={'mode':'live'}, budget_available=True),
                     dict(authorized=True, estate={'mode':'live'}, budget_available=False),
                     dict(authorized=True, estate={}, budget_available=True)]:
            with self.assertRaises(ValueError): normal(**args)

    def test_reserved_estate_message(self):
        with self.assertRaisesRegex(ValueError, '^This estate is reserved for testing\\.$'):
            normal(authorized=True, estate={'mode':'evaluation_only'}, budget_available=True)

    def test_evaluation_requires_trusted_runner_and_versioned_seal(self):
        args=dict(runner_authorized=True, estate={'mode':'evaluation_only'},
                  ticket_id='synthetic-id', dataset_version='v-test',
                  sealed_index={'v-test': ['synthetic-id']})
        evaluation(**args)
        for change in ({'runner_authorized':False},{'dataset_version':'other'}, {'ticket_id':'other'}):
            with self.assertRaises(ValueError): evaluation(**{**args,**change})

    def test_replay_requires_selection(self):
        self.assertEqual('Replay', replay(selected_run_id='saved',available_runs={'saved'}))
        with self.assertRaises(ValueError): replay(selected_run_id='',available_runs={'saved'})

    def test_obsolete_saved_intake_never_changes_new_ticket(self):
        blueprint={'spec':{}, 'qualified_text':'synthetic question',
                   'saved_intake':{'report':'must not be trusted'}}
        for text in ('synthetic question','entirely new wording'):
            descriptor={'text':text,'config_reference':'sha256:'+hashlib.sha256(canonical(blueprint)).hexdigest()}
            self.assertEqual({'text':text},json.loads(ticket_files(descriptor,blueprint)['demo-ticket.json']))

    def test_budget_config_validation(self):
        limits=deployment_limits('demo')
        with self.assertRaises(ValueError):
            BudgetLimits.parse({**limits.__dict__,'forecast_microdollars':0})
        with self.assertRaises(ValueError):
            BudgetLimits.parse({**limits.__dict__,'stop_microdollars':True})

    def test_execution_ceiling_is_loaded_from_validated_config(self):
        from investigator.admission_policy import ticket_limit_microdollars
        with patch('investigator.admission_policy.deployment_configuration',return_value={'execution':{'per_ticket_microdollars':2345678}}):
            self.assertEqual(ticket_limit_microdollars(),2345678)
        for invalid in (True,0,-1,'2345678'):
            with patch('investigator.admission_policy.deployment_configuration',return_value={'execution':{'per_ticket_microdollars':invalid}}):
                with self.assertRaises(ValueError):ticket_limit_microdollars()


if __name__=='__main__': unittest.main()
