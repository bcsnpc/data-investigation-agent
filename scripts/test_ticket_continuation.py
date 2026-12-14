"""Offline limits and explicit-resume regressions. No credentials or native calls."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
from investigator.ticket_continuation import Clock,from_capture,validate
from investigator.ticket_request_budget import TicketRequests
from investigator.usage_governance import UsageHold
from investigator.estate_graph_contract import digest


class ContinuationTests(unittest.TestCase):
    def body(self):
        return {'status':'NEEDS_INPUT','question':{'text':'Which page?','fields':[]},
                'ticket_request_budget':{'used':{'setup':3,'investigation':9}},
                'timing':{'active_ticket_seconds':125},'physical_requests':12}

    def test_capture_retains_every_counter_and_binds_exact_question(self):
        body=self.body();before=deepcopy(body)
        value=from_capture(body,request_key='original-run',answer='The overview page')
        self.assertEqual(body,before)
        self.assertEqual(value['request_key'],'original-run')
        self.assertEqual(value['requests'],{'setup':3,'investigation':9})
        self.assertEqual(value['elapsed_seconds'],125)
        self.assertEqual(value['question_hash'],digest(body['question']))

    def test_unknown_consumption_is_not_a_fresh_allowance(self):
        for missing in ('timing','ticket_request_budget'):
            body=self.body();body.pop(missing)
            with self.assertRaises(ValueError):from_capture(body,request_key='old',answer='Reply')
        body=self.body();body['status']='ANSWERED'
        with self.assertRaises(ValueError):from_capture(body,request_key='old',answer='Reply')

    def test_legacy_zero_query_intake_uses_recorded_timestamps(self):
        body={'status':'NEEDS_INPUT','intake':{'question':{'text':'Which report?'}},'physical_requests':0,
            'timing':{'timestamps':{'guided_started_at_utc':'2026-11-01T00:00:00Z',
                                  'answer_completed_at_utc':'2026-11-01T00:00:20Z'}}}
        value=from_capture(body,request_key='old',answer='Report')
        self.assertEqual(value['elapsed_seconds'],20)
        self.assertEqual(value['requests'],{'setup':0,'investigation':0})

    def test_new_meter_cannot_reset_old_request_usage(self):
        native=Mock(side_effect=lambda operation:operation())
        used={'setup':2,'investigation':39}
        requests=TicketRequests(native,40,setup_meter=native,initial_used=used)
        self.assertEqual(requests.query('DAX',lambda:'recorded result'),'recorded result')
        with self.assertRaises(UsageHold):requests.query('DAX',lambda:None)
        self.assertEqual(native.call_count,1)
        self.assertEqual(requests.snapshot()['used'],{'setup':2,'investigation':40})
        self.assertEqual(used['investigation'],39)

    def test_waiting_does_not_reset_or_consume_active_time(self):
        now=[0];clock=Clock(used=850,clock=lambda:now[0])
        now[0]=10;clock.check();wait_started=now[0]
        now[0]=3610;clock.exclude_wait(wait_started)
        self.assertEqual(clock.elapsed(),860)
        now[0]+=40
        with self.assertRaises(UsageHold):clock.check()

    def test_invalid_or_raised_counter_is_refused(self):
        value=from_capture(self.body(),request_key='run',answer='Reply')
        for change in ({'elapsed_seconds':float('nan')},{'requests':{'setup':0,'investigation':-1}},
                       {'request_key':'../outside'},{'answer':''}):
            with self.assertRaises(ValueError):validate({**value,**change})
        with self.assertRaises(ValueError):TicketRequests(Mock(),40,initial_used={'setup':0,'investigation':41})

    def test_reply_reuses_case_identity_and_cas_rejects_duplicate(self):
        from investigator.guided_cases import Cases
        from investigator.shared_state import SharedState,StateConflict
        from test_round23_intake_queries import graph,request
        with TemporaryDirectory() as folder:
            state=SharedState.offline(Path(folder)/'state.sqlite');state.migrate()
            q={'text':'Which selection?','fields':[]}
            engine=Mock();engine.run.side_effect=[{'status':'NEEDS_INPUT','business':'Choose','question':q},
                                                {'status':'ANSWERED','business':'The retained answer.'}]
            factory=Mock(return_value=engine)
            cases=Cases(state=state,graph=SimpleNamespace(intake_catalog=graph),estate='synthetic',engine_factory=factory)
            case=cases.submit({'request_key':'original','intake':request()})
            first=cases.run(case['id']);self.assertEqual(first['status'],'NEEDS_INPUT')
            final=cases.resume(case['id'],intake=request(),source=None,answer='Selection',question_hash=digest(q))
            self.assertEqual(final['id'],case['id']);self.assertEqual(final['status'],'ANSWERED')
            self.assertEqual(len(state.list(Cases.namespace)),1)
            with self.assertRaises(StateConflict):cases.resume(case['id'],intake=request(),source=None,answer='Selection',question_hash=digest(q))


if __name__=='__main__':unittest.main()
