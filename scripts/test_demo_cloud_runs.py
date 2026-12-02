import tempfile
import unittest
from unittest.mock import Mock,MagicMock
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
            runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:35000000,round_start=0,admit=Mock(),progress=Mock())
            with self.assertRaisesRegex(ValueError,'35USD'):runner.admit({},case_id='a'*32)
            controls.release.assert_called_once_with('a'*32)
            runner.prepare.assert_not_called()

    def test_restart_never_clears_server_claim(self):
        with tempfile.TemporaryDirectory() as root:
            controls=Mock();controls.claim.side_effect=ValueError('ACTIVE_OR_UNCERTAIN')
            runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,round_start=0,admit=Mock(),progress=Mock())
            with self.assertRaises(ValueError):runner.admit({},case_id='a'*32)
            controls.release.assert_not_called();runner.prepare.assert_not_called()

if __name__=='__main__':unittest.main()
