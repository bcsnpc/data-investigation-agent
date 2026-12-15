import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from threading import RLock
from unittest.mock import Mock
from investigator.demo_cloud_stop import stop,poll,project
from investigator.investigation_api import RequestError

class StopTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.identity='a'*32;self.attempt='b'*32;self.records={}
        self.case={'id':self.identity,'estate_id':'estate','status':'RUNNING','mode':'LIVE','attempts':[{'execution_id':self.attempt}]}
        self.records['ui:'+self.identity]=self.case
        self.records[self.attempt]={'execution_name':'job-demo-123'}
        controls=Mock()
        controls.get.side_effect=lambda k:self.records[k]
        def intent(k,v):
            if 'stop:'+k in self.records:return False
            self.records['stop:'+k]=v;return True
        controls.stop_intent.side_effect=intent
        self.s=SimpleNamespace(root=Path(self.tmp.name),lock=RLock(),controls=controls,history=Mock(),stop_transport=Mock(),_write=Mock())
        self.s.history.get.return_value={'estate':'estate','status':'RUNNING'}
        self.s.stop_transport.status.return_value={'properties':{'status':'Running'}}

    def test_duplicate_stop_sends_one_named_execution_request(self):
        for _ in range(2):stop(self.s,self.identity,'owner',{'estate'})
        self.s.stop_transport.stop.assert_called_once_with('job-demo-123')
        self.s.controls.release.assert_not_called()

    def test_tracking_failed_but_native_running_can_be_stopped(self):
        self.s.history.get.return_value['status']='FAILED'
        stop(self.s,self.identity,'owner',{'estate'})
        self.s.stop_transport.stop.assert_called_once_with('job-demo-123')
        self.s.controls.release.assert_not_called()

    def test_native_terminal_releases_only_exact_admission_without_stop(self):
        self.s.history.get.return_value['status']='FAILED'
        self.s.stop_transport.status.return_value={'properties':{'status':'Succeeded'}}
        stop(self.s,self.identity,'owner',{'estate'})
        self.s.stop_transport.stop.assert_not_called()
        self.s.controls.release.assert_called_once_with(self.attempt)

    def test_finished_worker_question_is_durably_cancelled(self):
        self.case.update(status='CLARIFYING',question={'text':'Choose a field'})
        self.s.history.get.return_value['status']='CLARIFYING'
        self.s.stop_transport.status.return_value={'properties':{'status':'Succeeded'}}
        stop(self.s,self.identity,'owner',{'estate'})
        intent=self.records['stop:'+self.identity]
        self.assertTrue(intent['confirmed'])
        value=self.s._write.call_args.args[1]
        self.assertEqual(value['status'],'INTERRUPTED')
        self.assertNotIn('question',value)
        self.s.stop_transport.stop.assert_not_called()
        self.assertEqual(poll(self.s,self.identity,intent)['status'],'INTERRUPTED')

    def test_uncertain_stop_is_not_automatically_retried(self):
        self.s.stop_transport.stop.side_effect=RuntimeError('network')
        with self.assertRaises(RequestError):stop(self.s,self.identity,'owner',{'estate'})
        stop(self.s,self.identity,'owner',{'estate'})
        self.assertEqual(self.s.stop_transport.stop.call_count,1)
        self.s.controls.release.assert_not_called()

    def test_no_execution_reference_never_releases_or_stops_another_job(self):
        del self.records[self.attempt]
        with self.assertRaisesRegex(RequestError,'UNCERTAIN'):stop(self.s,self.identity,'owner',{'estate'})
        self.s.stop_transport.stop.assert_not_called();self.s.controls.release.assert_not_called()

    def test_proven_preparation_failure_can_cancel_without_an_execution(self):
        del self.records[self.attempt]
        self.records['prestart:'+self.attempt]={'confirmed_no_start':True}
        stop(self.s,self.identity,'owner',{'estate'})
        self.assertEqual(self.s._write.call_args.args[1]['status'],'INTERRUPTED')
        self.s.controls.release.assert_called_once_with(self.attempt)
        self.s.stop_transport.stop.assert_not_called()
        self.s.stop_transport.status.assert_not_called()

    def test_outside_estate_refused(self):
        with self.assertRaises(KeyError):stop(self.s,self.identity,'owner',{'other'})
        self.s.stop_transport.stop.assert_not_called()

    def test_confirmed_terminal_preserves_evidence_and_releases_exact_attempt(self):
        intent={'confirmed':False,'attempt':self.attempt,'execution_name':'job-demo-123'}
        self.s.stop_transport.status.return_value={'properties':{'status':'Stopped'}}
        self.case['result']={'evidence':[{'text':'SELECT 1'}],'cost':{'charged_microdollars':50}}
        value=poll(self.s,self.identity,intent)
        self.assertEqual(value['status'],'INTERRUPTED')
        self.assertEqual(value['result']['cost']['charged_microdollars'],50)
        self.assertEqual(len(value['result']['evidence']),1)
        self.s.controls.release.assert_called_once_with(self.attempt)

    def test_running_poll_does_not_claim_stopped(self):
        value=poll(self.s,self.identity,{'confirmed':False,'attempt':self.attempt,'execution_name':'job-demo-123'})
        self.assertEqual(value['status'],'STOPPING');self.s.controls.release.assert_not_called()

    def test_pre_worker_question_can_stop_without_azure(self):
        self.case['attempts']=[];self.s.history.get.return_value['status']='CLARIFYING'
        stop(self.s,self.identity,'owner',{'estate'})
        self.s.stop_transport.stop.assert_not_called()
        self.assertEqual(self.s._write.call_args.args[1]['status'],'INTERRUPTED')

    def test_natural_finish_after_request_not_labelled_stopped(self):
        self.assertEqual(project(self.case,{'confirmed':True,'native_status':'Succeeded'})['result']['verdict'],'Ended')
