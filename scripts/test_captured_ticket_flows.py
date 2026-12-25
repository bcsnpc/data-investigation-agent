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

    def test_all_four_cancelled_captures_remain_original_pauses(self):
        self.assertEqual(len(self.fixture['paused_runs']),4)
        for part in self.fixture['paused_runs']:
            verify_responses(part)
            self.assertEqual(part['outcome']['status'],'NEEDS_INPUT')
            self.assertTrue(part['source_result_sha256'])

    def test_recorded_direct_ticket_reaches_its_retained_final_verdict(self):
        from copy import deepcopy
        import json,time
        from test_demo_kit import DemoTests
        setup=DemoTests();setup.setUp();self.addCleanup(setup.doCleanups)
        body=deepcopy(self.fixture['direct_outcome'])
        observed=[]
        def run(*args,**kwargs):
            observed.append(investigator(self.fixture['investigations'][0]))
            self.assertEqual(observed[-1]['status'],body['status'])
            return deepcopy(body)
        setup.runner.run=run
        code,raw=setup.call('/v1/investigations',setup.submitted)
        self.assertEqual(code,202);path=json.loads(raw)['status_url']
        for _ in range(1000):
            case=json.loads(setup.call(path)[1])
            if case['status']=='COMPLETED':break
            time.sleep(.01)
        self.assertEqual(case['status'],'COMPLETED')
        self.assertNotIn('question',case)
        result=json.loads(setup.call(path+'/result')[1])
        self.assertTrue(result['explanation'])
        self.assertEqual(result['status'],body['status'])
        self.assertEqual(len(observed),1)
        self.assertEqual(observed[0]['model_calls'],0)

    def test_cancelling_each_captured_pause_clears_exact_local_and_durable_claim(self):
        from copy import deepcopy
        from threading import RLock
        from types import SimpleNamespace
        from unittest.mock import Mock
        from tempfile import TemporaryDirectory
        from investigator.demo_cloud_runs import CloudHarnessRunner
        from investigator.demo_cloud_stop import stop,poll
        for part in self.fixture['paused_runs']:
            with self.subTest(source=part['source_result_sha256']),TemporaryDirectory()as root:
                identity=__import__('hashlib').sha256(part['run_id'].encode()).hexdigest()[:32]
                attempt=__import__('hashlib').sha256(part['source_result_sha256'].encode()).hexdigest()[:32]
                raw=deepcopy(part['outcome']);q=raw.get('question')or raw['intake']['question']
                case={'id':identity,'mode':'LIVE','estate_id':'offline','status':'CLARIFYING',
                      'question':deepcopy(q),'attempts':[{'execution_id':attempt}],
                      'result':{'cost':deepcopy(raw['cost'])}}
                records={'admission':{'case_id':attempt},'ui:'+identity:case,
                         attempt:{'execution_name':'recorded-execution'}}
                controls=Mock();controls.get.side_effect=lambda k:records[k]
                controls.stop_intent.side_effect=lambda k,v:records.setdefault('stop:'+k,deepcopy(v))
                def release(k):
                    if records.get('admission',{}).get('case_id')==k:records.pop('admission')
                controls.release.side_effect=release
                runner=CloudHarnessRunner(controls=controls,root=root,prepare=Mock(),budget=lambda:0,
                    round_start=0,admit=lambda _: {},progress=Mock())
                runner.claims={attempt:raw['cost']['charged_microdollars']};runner.owned_case=attempt
                service=SimpleNamespace(root=__import__('pathlib').Path(root),lock=RLock(),history=Mock(),
                    controls=controls,live_runner=runner,stop_transport=Mock(),_write=Mock())
                service.history.get.return_value={'estate':'offline','status':'CLARIFYING'}
                service.stop_transport.status.return_value={'properties':{'status':'Failed'}}
                stop(service,identity,'owner',{'offline'})
                self.assertNotIn('admission',records);self.assertEqual(runner.claims,{})
                value=poll(service,identity,records['stop:'+identity])
                self.assertEqual(value['status'],'INTERRUPTED');self.assertNotIn('question',value)
                self.assertEqual(value['result']['cost'],raw['cost'])
                service.stop_transport.stop.assert_not_called();runner.prepare.assert_not_called()

    def test_four_recorded_replies_reach_investigator_boundary_with_original_authority(self):
        for part in self.fixture['paused_runs']:
            with self.subTest(source=part['source_result_sha256']):self._recorded_pause_handoff(part)

    def _recorded_pause_handoff(self,part):
        from copy import deepcopy
        from pathlib import Path
        from threading import Event
        from types import SimpleNamespace
        from unittest.mock import Mock
        import json,time
        from test_demo_kit import DemoTests
        from investigator.shared_state import SharedState
        from investigator.ticket_continuation import Session,from_capture
        from investigator.ticket_request_budget import TicketRequests
        from investigator.reasoning_budget import TicketBudget
        from investigator.build_phase import MODEL_MICRODOLLARS
        from investigator.guided_cases import Cases
        from investigator.estate_graph_contract import digest
        from investigator.adapters.demo_cloud_transport import CloudTransport
        from investigator.admission_policy import deployment_limits
        setup=DemoTests();setup.setUp();self.addCleanup(setup.doCleanups)
        raw=deepcopy(part['outcome']);question=raw.get('question')or raw['intake']['question']
        candidate=deepcopy(raw['ticket'] if 'version'in raw['ticket'] else raw['intake']['prefilled'])
        catalog=Catalog(part['catalog']);answers={}
        for field in question.get('fields',[]):
            choices=field.get('choices',[])
            if not choices:continue
            target=candidate.get(field['field'])
            choice=next((v for v in choices if v['id']==target),None)
            if choice is None:
                label=catalog.nodes[target]['label']
                choice=next(v for v in choices if v['id']in catalog.nodes and catalog.nodes[v['id']]['label']==label)
            answers[field['field']]=choice['id'];candidate[field['field']]=choice['id']
        # The test input is a user's explicit selection from recorded metadata,
        # never an invented model completion or an asserted investigation answer.
        reply='; '.join(k+': '+catalog.nodes[candidate[k]]['label'] for k in ('report','page','visual'))
        expected=from_capture(raw,request_key=raw.get('logical_request_key',part['run_id']),answer=reply)
        state=SharedState.offline(Path(setup.tmp.name)/'ledger.sqlite');state.migrate()
        clock=[0.0];original=Session(state,estate=self.fixture['estate'],request_key=expected['request_key'],clock=lambda:clock[0])
        clock[0]=expected['elapsed_seconds']
        request_limit=raw.get('ticket_request_budget',{}).get('limits',{}).get('investigation',40)
        meter=TicketRequests(Mock(side_effect=AssertionError('NATIVE_QUERY_FORBIDDEN')),request_limit,initial_used=expected['requests'])
        raw=original.finish(deepcopy(raw),meter)
        account=raw['cost']['month_account'];charge=raw['cost']['charged_microdollars']
        with state.transaction()as db:
            state.sql(db,'INSERT INTO state_accounts VALUES(?,?,?,?,?,?)',(account,'MICRODOLLARS',MODEL_MICRODOLLARS,0,0,0))
        state.reserve(account,'captured-charge','captured-worker',charge,detail={'case_id':original.case_id})
        state.settle(account,'captured-charge','captured-worker',charge)
        ledger_before=state.snapshot(account)
        if raw.get('case_id'):
            state.put(Cases.namespace,original.case_id,{'id':original.case_id,'estate':self.fixture['estate'],
                'status':'NEEDS_INPUT','intake':deepcopy(candidate),'source':{'kind':'FORM'},'outcome':deepcopy(raw)})
        entered=Event();release=Event();errors=[];seen=[];self.addCleanup(release.set)
        setup.runner.reply=Mock(side_effect=AssertionError('CLOSED_MAILBOX_FORBIDDEN'))
        def run(request,*,case_id,emit):
            if not seen:
                seen.append(case_id);return deepcopy(raw)
            try:
                self.assertNotEqual(case_id,seen[0])
                self.assertEqual(request['_demo_remaining_microdollars'],deployment_limits('demo').per_ticket_microdollars-charge)
                continuation=request['_demo_continuation']
                transport=CloudTransport(credential=Mock(),session=Mock(),
                    job_resource='/subscriptions/1234/resourceGroups/test/providers/Microsoft.App/jobs/job-test',account='testaccount')
                transport.credential.get_token.return_value.token='test-token';transport.session.request.return_value.status_code=201
                transport.create_input(case_id,text=request['text'],config_reference='sha256:'+'a'*64,continuation=continuation)
                resumed=Session(state,estate=self.fixture['estate'],request_key=case_id,continuation=continuation,clock=lambda:clock[0])
                self.assertEqual(resumed.case_id,original.case_id)
                self.assertEqual(resumed.request_key,original.request_key)
                self.assertEqual(continuation['requests'],expected['requests'])
                self.assertEqual(continuation['elapsed_seconds'],expected['elapsed_seconds'])
                budget=TicketBudget(state,case_id=resumed.case_id,owner='resumed-worker',rate=Mock())
                with state.transaction()as db:self.assertEqual(int(budget._charged(db,account)),charge)
                def investigator_boundary(case):
                    self.assertEqual(case['id'],original.case_id)
                    self.assertEqual(case['intake']['visual'],candidate['visual'])
                    self.assertEqual(case['intake']['page'],candidate['page'])
                    self.assertEqual(state.snapshot(account),ledger_before)
                    entered.set();release.wait(5)
                    return SimpleNamespace(run=lambda:{'status':'INTERRUPTED','business':'Offline stub: stopped at investigator boundary.'})
                graph=SimpleNamespace(intake_catalog=lambda:deepcopy(part['catalog']))
                cases=Cases(state=state,graph=graph,estate=self.fixture['estate'],engine_factory=investigator_boundary)
                result=resumed.dispatch(cases,{'intake':deepcopy(candidate)})
                if not entered.is_set():raise AssertionError('INVESTIGATOR_NOT_REACHED:'+str(result.get('status')))
            except Exception as error:errors.append(error);entered.set()
            return {'status':'INTERRUPTED','business':'Offline stub: stopped at investigator boundary.'}
        setup.runner.run=run
        code,body=setup.call('/v1/investigations',setup.submitted);self.assertEqual(code,202)
        path=json.loads(body)['status_url']
        for _ in range(1000):
            current=json.loads(setup.call(path)[1])
            if current['status']=='CLARIFYING' and not setup.service._active:break
            time.sleep(.01)
        self.assertEqual(current['status'],'CLARIFYING')
        expected_choices=sum(len(v.get('choices',[]))for v in question.get('fields',[]))
        self.assertEqual(sum(len(v['choices'])for v in current['question']['fields']),expected_choices)
        original_id=current['case_id']
        code,body=setup.call(path+'/replies',{'question_id':current['question']['id'],'answers':answers,'text':reply})
        self.assertEqual(code,202,body.decode());self.assertTrue(entered.wait(5))
        if errors:raise errors[0]
        self.assertEqual(json.loads(setup.call(path)[1])['case_id'],original_id)
        setup.runner.reply.assert_not_called();self.assertEqual(state.snapshot(account),ledger_before)
        release.set()
        for _ in range(1000):
            if not setup.service._active:break
            time.sleep(.01)
        self.assertFalse(setup.service._active)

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
