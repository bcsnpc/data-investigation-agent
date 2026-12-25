import unittest
from unittest.mock import Mock
from demo_cloud_installation import restore
from investigator.adapters.demo_cloud_captures import MissingFinalCapture

class RestoreTests(unittest.TestCase):
    def test_prestart_failure_survives_web_restart_without_empty_answer(self):
        failure={'status':'FAILED','verdict':'Not started','explanation':'Another investigation needs reconciliation.','worker_started':False}
        controls=Mock();controls.get.return_value={'id':'a'*32,'status':'FAILED','failure_result':failure}
        captures=Mock()
        value=restore({'id':'a'*32},controls=controls,captures=captures,estates={},image_tag='pinned')
        self.assertEqual(value['result'],failure)
        captures.transport.start.assert_not_called()
        captures.outcome.assert_not_called()

    def test_terminal_needs_input_restores_question_without_starting_runner(self):
        identity='a'*32;attempt='b'*32
        row={'id':identity,'estate':'practice','requester_name':'Owner','requester_object_id':'owner',
             'status':'RUNNING','started_at':'2026-12-04T06:26:13Z','ticket_text':'Question','result_reference':'native:'+attempt}
        question={'text':'Choose the visual','fields':[{'field':'visual','choices':[{'id':str(i),'name':f'Visual {i}'}for i in range(12)]}]}
        controls=Mock();controls.get.side_effect=lambda key: {} if key.startswith('ui:') else {'run_id':'run','execution_name':'execution','image':'pinned'}
        captures=Mock();captures.progress.return_value=[]
        captures.outcome.return_value={'result':{'status':'NEEDS_INPUT','intake':{'question':question}}}
        for state in ('Succeeded','Failed','Stopped'):
            captures.transport.status.return_value={'properties':{'status':state}}
            case=restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
            self.assertEqual(case['status'],'CLARIFYING')
            self.assertEqual(case['_cloud_question'],question)
            self.assertTrue(case['saved_input_required'])
            self.assertNotIn('result',case)
            controls.release.assert_called_with(attempt)
        # Check status/reopen preserves the question ID and all choices.
        saved={**question,'id':'stable'}
        captures.outcome.return_value={'result':{'status':'NEEDS_INPUT','intake':{'question':{
            **question,'fields':[{**question['fields'][0],'producer_metadata':'not rendered'}]}}}}
        controls.get.side_effect=lambda key: {'question':saved,'conversation':[
            {'role':'user','text':'Question'},{'role':'assistant','text':'[object Object]'},
            {'role':'assistant','text':{'internal':'not an answer'}}]} if key.startswith('ui:') else {'run_id':'run','execution_name':'execution','image':'pinned'}
        case=restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
        self.assertEqual(case['question'],saved)
        self.assertNotIn('_cloud_question',case)
        self.assertEqual(case['conversation'],[{'role':'user','text':'Question'}])
        captures.transport.start.assert_not_called()

    def test_input_restore_preserves_case_spend_without_replaying_models(self):
        from investigator.admission_policy import deployment_limits
        limit=deployment_limits('demo').per_ticket_microdollars
        identity='a'*32;attempt='b'*32
        row={'id':identity,'estate':'practice','requester_name':'Owner','requester_object_id':'owner',
             'status':'RUNNING','started_at':'2026-12-04T06:26:13Z','ticket_text':'Question','result_reference':'native:'+attempt}
        ui={'remaining_microdollars':limit-13,'attempts':[{'execution_id':'c'*32},{'execution_id':attempt}]}
        controls=Mock();controls.get.side_effect=lambda key:ui if key.startswith('ui:') else {'run_id':'run','execution_name':'execution','image':'pinned'}
        captures=Mock();captures.progress.return_value=[]
        captures.transport.status.return_value={'properties':{'status':'Failed'}}
        captures.outcome.return_value={'result':{'status':'NEEDS_INPUT','cost':{'charged_microdollars':7},
             'intake':{'question':{'text':'Which visual?','fields':[]}}}}
        case=restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
        self.assertEqual(sum(a['result']['cost']['charged_microdollars']for a in case['attempts']),20)
        self.assertEqual(case['status'],'CLARIFYING')
        captures.transport.start.assert_not_called()

    def test_startup_failure_without_final_capture_is_not_an_answer(self):
        row={'id':'a'*32,'estate':'practice','requester_name':'Owner','requester_object_id':'owner',
             'status':'FAILED','started_at':'2026-12-04T06:26:13Z','ticket_text':'Question','result_reference':'native:'+'b'*32}
        controls=Mock();controls.get.side_effect=lambda key: {} if key.startswith('ui:') else {'run_id':'run','execution_name':'execution','image':'pinned'}
        captures=Mock();captures.progress.return_value=[]
        captures.outcome.side_effect=MissingFinalCapture('FINAL_CAPTURE_ABSENT')
        for state in ('Failed','Stopped','Cancelled'):
            captures.transport.status.return_value={'properties':{'status':state}}
            case=restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
            self.assertEqual(case['status'],'FAILED');self.assertEqual(case['result']['verdict'],'Run failed')
            self.assertEqual(case['result']['evidence'],[]);self.assertNotIn('question',case)
            controls.release.assert_called_with('b'*32)
        captures.transport.status.return_value={'properties':{'status':'Succeeded'}}
        with self.assertRaises(MissingFinalCapture):restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
        captures.transport.status.return_value={'properties':{'status':'Failed'}}
        captures.outcome.side_effect=ValueError('HARNESS_CAPTURE_SEAL_DIFFERS')
        with self.assertRaises(ValueError):restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
        captures.transport.start.assert_not_called()

    def test_pending_worker_question_survives_restart_without_start(self):
        identity='a'*32;attempt='b'*32;key='c'*64
        row={'id':identity,'estate':'practice','requester_name':'Owner','requester_object_id':'owner-oid','status':'CLARIFYING','started_at':'2026-12-02T00:00:00Z','ticket_text':'Question','result_reference':'native:'+attempt}
        ui={'id':identity,'estate_id':'practice','requester':'Owner','status':'CLARIFYING','question':{'id':'q','text':'Which report?','fields':[]},'worker_resume_key':key,'conversation':[{'role':'user','text':'Question'}]}
        run={'execution_name':'job-run','run_id':'run','image':'pinned'}
        controls=Mock();controls.get.side_effect=lambda value:ui if value.startswith('ui:') else run
        captures=Mock();captures.progress.return_value=[{'demo_event':{'phase':'Question','value':{'text':'Which report?','resume_key':key,'fields':[]}}}]
        captures.transport.status.return_value={'properties':{'status':'Running'}}
        case=restore(row,controls=controls,captures=captures,estates={},image_tag='pinned')
        self.assertEqual(case['question'],ui['question']);self.assertEqual(case['worker_resume_key'],key)
        self.assertEqual(case['status'],'CLARIFYING')
        controls.release.assert_not_called();captures.outcome.assert_not_called();captures.transport.start.assert_not_called()

    def test_replay_reopen_uses_exact_recording_not_engine(self):
        identity='a'*32;request={'text':'Question','estate_id':'practice','requester':'Owner','mode':'replay'}
        ui={'id':identity,'estate_id':'practice','requester':'Owner','request':request}
        controls=Mock();controls.get.return_value=ui
        captures=Mock();captures.saved_case.return_value={'request':request,'result':{'verdict':'As designed'},'progress':[]}
        case=restore({'id':identity,'result_reference':'replay:ref'},controls=controls,captures=captures,estates={},image_tag='pinned')
        self.assertEqual(case['result'],{'verdict':'As designed'})
        captures.outcome.assert_not_called();captures.transport.start.assert_not_called()

if __name__=='__main__':unittest.main()
