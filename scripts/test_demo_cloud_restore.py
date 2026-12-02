import unittest
from unittest.mock import Mock
from demo_cloud_installation import restore

class RestoreTests(unittest.TestCase):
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
