import tempfile
import unittest
from unittest.mock import Mock,MagicMock,patch
from investigator.demo_cloud_runs import RunControl,CloudHarnessRunner

class RunControlTests(unittest.TestCase):
    def test_failed_admission_owner_is_attention_not_running(self):
        control=RunControl(Mock());control._operation=Mock(return_value=('a'*32,'healthnet','FAILED'))
        self.assertEqual(control.blocking()['state'],'RECONCILIATION_REQUIRED')
        self.assertEqual(control.blocking()['case_id'],'a'*32)
        control._operation=Mock(return_value=None)
        self.assertIsNone(control.blocking())
    def test_claim_conflict_refuses_and_closes(self):
        connection=MagicMock();connection.cursor.return_value.__enter__.return_value.fetchone.return_value=None
        control=RunControl(lambda:connection)
        with self.assertRaisesRegex(ValueError,'ACTIVE_OR_UNCERTAIN'):control.claim('a'*32)
        connection.close.assert_called_once()
        self.assertIn('ON CONFLICT(identity) DO NOTHING',connection.cursor.return_value.__enter__.return_value.execute.call_args.args[0])

    def test_release_cannot_release_another_case(self):
        connection=MagicMock();control=RunControl(lambda:connection);control.release('a'*32)
        sql,values=connection.cursor.return_value.__enter__.return_value.execute.call_args.args
        self.assertIn("body->>'case_id'=%s",sql);self.assertEqual(values,('a'*32,))

    def test_budget_refusal_releases_only_pre_submission_claim(self):
        with tempfile.TemporaryDirectory() as root:
            controls=Mock()
            runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:70000000,round_start=0,admit=Mock(),progress=Mock())
            with self.assertRaisesRegex(ValueError,'DEMO_ADMISSION_STOP'):runner.admit({},case_id='a'*32)
            controls.release.assert_called_once_with('a'*32)
            runner.prepare.assert_not_called()

    def test_stale_cost_refuses_and_releases_before_prepare(self):
        from investigator.demo_cloud_budget import Budget
        budget=Budget(Mock(),round_start=0,cash_at_start=20000000,
                      estates={'practice':{'mode':'live','runner':{'platform_cost_observation':{'observed_at':0}}}})
        with tempfile.TemporaryDirectory() as root:
            controls=Mock()
            runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,
                                      round_start=0,admit=budget.admit,progress=Mock())
            with self.assertRaisesRegex(ValueError,'OBSERVATION_STALE'):
                runner.admit({'estate_id':'practice'},case_id='b'*32)
            controls.release.assert_called_once_with('b'*32)
            runner.prepare.assert_not_called()
            self.assertEqual(runner.claims,{})

    def test_only_proven_prestart_failure_releases_claim(self):
        from investigator.demo_runner import HarnessRunner
        from investigator.adapters.demo_cloud_launcher import BeforeStartError
        for error,released in [(BeforeStartError('502 before start'),True),(TimeoutError('start uncertain'),False)]:
            with self.subTest(error=type(error).__name__),tempfile.TemporaryDirectory() as root:
                controls=Mock()
                runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,
                                          round_start=0,admit=lambda _: {},progress=Mock())
                runner.admit({},case_id='c'*32)
                with patch.object(HarnessRunner,'run',side_effect=error),self.assertRaises(type(error)):
                    runner.run({},case_id='c'*32,emit=Mock())
                self.assertEqual(controls.release.called,released)
                self.assertEqual('c'*32 in runner.claims,not released)

    def test_terminal_reconciliation_clears_only_the_same_local_hold(self):
        with tempfile.TemporaryDirectory() as root:
            controls=Mock()
            runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,
                round_start=0,admit=lambda _: {},progress=Mock())
            runner.claims={'a'*32:1,'b'*32:2};runner.owned_case='a'*32
            runner.release_terminal('a'*32)
            self.assertEqual(runner.claims,{'b'*32:2})
            self.assertIsNone(runner.owned_case)
            controls.release.assert_called_once_with('a'*32)

    def test_stuck_claim_recovers_automatically_before_next_admission(self):
        from investigator.demo_cloud_runs import reconcile_claim
        for state in ('Succeeded','Failed','Stopped'):
            with self.subTest(state=state),tempfile.TemporaryDirectory() as root:
                records={'admission':{'case_id':'a'*32},'a'*32:{'execution_name':'old-execution'}}
                controls=Mock();controls.get.side_effect=lambda k:records[k]
                def release(identity):
                    if records.get('admission',{}).get('case_id')==identity:records.pop('admission')
                def claim(identity):
                    if 'admission' in records:raise ValueError('ACTIVE')
                    records['admission']={'case_id':identity}
                controls.release.side_effect=release;controls.claim.side_effect=claim
                transport=Mock();transport.status.return_value={'properties':{'status':state}}
                runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,
                    round_start=0,admit=lambda _: {},progress=Mock())
                runner.claims={'a'*32:1};runner.reconcile=lambda:reconcile_claim(runner,controls,transport)
                runner.admit({},case_id='b'*32)
                self.assertEqual(set(runner.claims),{'b'*32})
                self.assertEqual(records['admission']['case_id'],'b'*32)
                controls.release.assert_called_once_with('a'*32)
                transport.stop.assert_not_called();runner.prepare.assert_not_called()

    def test_reconciliation_keeps_active_and_uncertain_dispatches(self):
        from investigator.demo_cloud_runs import reconcile_claim
        for state in ('Running','Unknown',None):
            records={'admission':{'case_id':'a'*32}}
            if state is not None:records['a'*32]={'execution_name':'execution'}
            controls=Mock();controls.get.side_effect=lambda k:records[k]
            transport=Mock();transport.status.return_value={'properties':{'status':state}}
            runner=Mock();reconcile_claim(runner,controls,transport)
            runner.release_terminal.assert_not_called()

    def test_proven_prestart_claim_recovers_without_native_stop(self):
        from investigator.demo_cloud_runs import reconcile_claim
        records={'admission':{'case_id':'a'*32},'prestart:'+'a'*32:{'confirmed_no_start':True}}
        controls=Mock();controls.get.side_effect=lambda k:records[k]
        runner=Mock();transport=Mock();reconcile_claim(runner,controls,transport)
        runner.release_terminal.assert_called_once_with('a'*32)
        transport.status.assert_not_called();transport.stop.assert_not_called()

    def test_restart_never_clears_server_claim(self):
        with tempfile.TemporaryDirectory() as root:
            controls=Mock();controls.claim.side_effect=ValueError('ACTIVE_OR_UNCERTAIN')
            runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,round_start=0,admit=Mock(),progress=Mock())
            with self.assertRaises(ValueError):runner.admit({},case_id='a'*32)
            controls.release.assert_not_called();runner.prepare.assert_not_called()

if __name__=='__main__':unittest.main()
