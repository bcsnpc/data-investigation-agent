"""Regression coverage from encrypted, unedited normal-run model outputs.

These partial captures are not a claim of complete end-to-end replay.
"""
import os
import unittest
from dev.captured_ticket_fixtures import load,verify_responses,investigator
from investigator.guided_intake import Catalog
from investigator.intake_filter_completeness import require_named_filters


class CapturedFlows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get('DIA_RECORDED_TICKET_FIXTURE_KEY'):
            if os.environ.get('DIA_REQUIRE_CAPTURED_FLOWS')=='1':
                raise RuntimeError('CAPTURED_FIXTURE_KEY_REQUIRED')
            raise unittest.SkipTest('Private capture key not configured')
        cls.fixture=load()

    def test_original_model_outputs_have_not_been_rewritten(self):
        for part in self.fixture['intakes']+self.fixture['investigations']:
            verify_responses(part)

    def test_actual_omitted_filters_are_rejected_before_admission(self):
        part=next(p for p in self.fixture['intakes'] if p['name']=='crk01-omitted-filters')
        proposals=[b['input']['proposal'] for r in part['responses'] for b in r['content']
                   if b.get('name')=='resolve_intake']
        self.assertTrue(proposals)
        for proposal in proposals:
            with self.assertRaisesRegex(ValueError,'EXPLICIT_FILTERS_DROPPED'):
                require_named_filters(Catalog(self.fixture['catalog']),part['ticket'],proposal)

    def test_actual_intake_with_retained_filters_is_not_rejected(self):
        part=next(p for p in self.fixture['intakes'] if p['name']=='crk01')
        proposals=[b['input']['proposal'] for r in part['responses'] for b in r['content']
                   if b.get('name')=='resolve_intake']
        self.assertTrue(proposals)
        for proposal in proposals:
            require_named_filters(Catalog(self.fixture['catalog']),part['ticket'],proposal)

    def test_recorded_investigator_loop_has_explicit_capture_limit(self):
        result=investigator(self.fixture['investigations'][0])
        self.assertEqual(result['provided_model_responses'],8)
        self.assertEqual(result['queries'],7)
        self.assertEqual(result['reviewer_responses'],1)
        self.assertFalse(result['byte_exact_replay'])
        self.assertEqual(result['status'],'UNRESOLVED')
        self.assertIn('EVALUATOR_UNKNOWN_CITED_EVIDENCE',result['result']['stop'])
        self.assertEqual(result['model_calls'],0)
        self.assertEqual(result['estate_reads'],0)

    def test_reply_after_finished_worker_reaches_a_new_running_worker(self):
        from copy import deepcopy
        from threading import Event
        import json,time
        from unittest.mock import Mock
        from test_demo_kit import DemoTests
        setup=DemoTests();setup.setUp();self.addCleanup(setup.doCleanups)
        pause=deepcopy(self.fixture['pause']);received=[];entered=Event();release=Event()
        self.addCleanup(release.set)
        setup.runner.reply=Mock(side_effect=AssertionError('STALE_MAILBOX_USED'))
        def run(request,*,case_id,emit):
            received.append((case_id,deepcopy(request)))
            if len(received)==1:
                emit({'phase':'Question','value':{**deepcopy(pause['question']),
                                                 'resume_key':'closed-recorded-mailbox'}})
            else:
                # Exercise the real cloud descriptor writer with the captured
                # continuation, rather than a permissive runner Mock alone.
                from investigator.adapters.demo_cloud_transport import CloudTransport
                session=Mock();session.request.return_value.status_code=201
                credential=Mock();credential.get_token.return_value.token='test-token'
                transport=CloudTransport(credential=credential,session=session,
                    job_resource='/subscriptions/1234/resourceGroups/test/providers/Microsoft.App/jobs/job-test',account='testaccount')
                transport.create_input(case_id,text=request['text'],
                    config_reference='sha256:'+'a'*64,continuation=request['_demo_continuation'])
                self.assertEqual(json.loads(session.request.call_args.kwargs['data'])['continuation'],
                                 request['_demo_continuation'])
                entered.set();release.wait(5)
            # No missing investigator response is invented. This only proves
            # dispatch liveness at the actual captured intake pause boundary.
            return {**deepcopy(pause),'logical_request_key':received[0][0]}
        setup.runner.run=run
        code,raw=setup.call('/v1/investigations',setup.submitted)
        self.assertEqual(code,202);path=json.loads(raw)['status_url']
        for _ in range(500):
            current=json.loads(setup.call(path)[1])
            if current['status']=='CLARIFYING' and not setup.service._active:break
            time.sleep(.01)
        self.assertFalse(setup.service._active)
        current=json.loads(setup.call(path)[1])
        self.assertEqual(current['status'],'CLARIFYING')
        reply=next(p['ticket'] for p in self.fixture['intakes'] if p['name']=='crk01')
        code,body=setup.call(path+'/replies',{'question_id':current['question']['id'],'answers':{},'text':reply})
        self.assertEqual(code,202,body.decode() if code!=202 else '')
        self.assertTrue(entered.wait(3))
        self.assertEqual(len(received),2)
        self.assertNotEqual(received[0][0],received[1][0])
        continuation=received[1][1]['_demo_continuation']
        self.assertEqual(continuation['request_key'],received[0][0])
        self.assertEqual(continuation['requests'],pause['ticket_request_budget']['used'])
        self.assertIn(reply,received[1][1]['text'])
        setup.runner.reply.assert_not_called()
        release.set()
        for _ in range(500):
            if not setup.service._active:break
            time.sleep(.01)
        self.assertFalse(setup.service._active)


if __name__=='__main__':unittest.main()
