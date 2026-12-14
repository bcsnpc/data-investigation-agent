"""Conversation tests use a synthetic catalog and mocked runner; $0, no estate."""
from copy import deepcopy
import json
from pathlib import Path
import time
import unittest
from unittest.mock import patch
import test_demo_kit as demo_tests
from investigator.demo_conversation import CatalogQuestions, asset_catalog, worker_text


def catalog():
    return [dict(id=r, parent=None, kind='report', name='Inventory Health ' + r) for r in ('abcdef', 'fedcba')] + [
        dict(id=r+'-p', parent=r, kind='page', name='Inventory Health') for r in ('abcdef', 'fedcba')] + [
        dict(id=r+'-v', parent=r+'-p', kind='visual', name='Movement Units') for r in ('abcdef', 'fedcba')]


class PortalTests(unittest.TestCase):
    call = demo_tests.DemoTests.call
    def setUp(self):
        demo_tests.DemoTests.setUp(self)
        self.runner.clarify = CatalogQuestions({'draft': catalog()})
        self.submitted['text'] = 'In Inventory Health, Movement Units shows 1659. Why?'

    def start(self):
        code, raw = self.call('/v1/investigations', self.submitted)
        self.assertEqual(code, 202)
        path = json.loads(raw)['status_url']
        return path, json.loads(self.call(path)[1])

    def test_question_waits_without_runner_or_admission_and_reply_continues_same_case(self):
        with patch.object(self.runner, 'admit', wraps=self.runner.admit) as admit:
            path, state = self.start()
            self.assertEqual(state['status'], 'CLARIFYING')
            self.assertEqual(self.runner.calls, []); admit.assert_not_called()
            choices = state['question']['fields'][0]['choices']
            self.assertEqual({c['name'] for c in choices}, {'Inventory Health abcdef', 'Inventory Health fedcba'})
            reply = dict(question_id=state['question']['id'], answers={'report': choices[0]['id']})
            code, raw = self.call(path+'/replies', reply)
            self.assertEqual(code, 202); self.assertEqual(json.loads(raw)['status_url'], path)
            for _ in range(100):
                final = json.loads(self.call(path)[1])
                if final['status'] != 'RUNNING': break
                time.sleep(.01)
            self.assertEqual(final['status'], 'COMPLETED'); self.assertEqual(len(self.runner.calls), 1)
            self.assertEqual(self.runner.calls[0]['report'], choices[0]['name'])
            self.assertEqual([m['role'] for m in final['conversation']], ['user','assistant','user','assistant'])
            self.assertEqual(self.call(path+'/replies', reply)[0], 400)
            self.assertEqual(len(self.runner.calls), 1)

    def test_stale_forged_cross_origin_or_unknown_answers_do_not_run(self):
        path, state = self.start(); q = state['question']
        for reply in [dict(question_id='stale', answers={}), dict(question_id=q['id'], answers={'report':'invented'}),
                      dict(question_id=q['id'], answers={'report':q['fields'][0]['choices'][0]['id']}, requester='other')]:
            self.assertEqual(self.call(path+'/replies', reply)[0], 400)
        reply = dict(question_id=q['id'], answers={'report':q['fields'][0]['choices'][0]['id']})
        self.assertEqual(self.call(path+'/replies', reply, HTTP_X_DIA_DEMO='')[0], 403)
        self.assertEqual(self.runner.calls, [])

    def test_filter_choice_is_carried_into_worker_text(self):
        self.runner.clarify=lambda _: {'text':'Which column does Area mean?',
            'fields':[{'field':'filter_field','choices':[{'id':'bound-column','name':'Customers.Region'}]}]}
        path,state=self.start()
        self.assertEqual(self.call(path+'/replies',{'question_id':state['question']['id'],
            'answers':{'filter_field':'bound-column'}})[0],202)
        for _ in range(100):
            if json.loads(self.call(path)[1])['status']=='COMPLETED':break
            time.sleep(.01)
        self.assertIn('filter_field: Customers.Region',worker_text(self.runner.calls[0]))

    def test_expired_question_never_selects_first_choice(self):
        path,state=self.start()
        with patch('investigator.demo_service.time.time',return_value=time.time()+3600):
            again=json.loads(self.call(path)[1])
        self.assertEqual(again['status'],'CLARIFYING')
        self.assertEqual(again['question']['id'],state['question']['id'])
        self.assertEqual(self.runner.calls,[])

    def test_waiting_question_survives_service_restart(self):
        path, state = self.start()
        with patch('investigator.estate_config.validate', side_effect=deepcopy):
            from investigator.demo_service import DemoService
            restored = DemoService(root=self.tmp.name, estates=self.service.estates, recordings=[], live_runner=self.runner)
        saved = restored.get(state['case_id'], 'demo-presenter', ['draft'])
        self.assertEqual(saved['question'], state['question']); self.assertEqual(saved['status'],'CLARIFYING')
        self.assertEqual(self.runner.calls, [])

    def test_exact_native_report_name_never_asks_or_picks_another_copy(self):
        check = self.runner.clarify
        value = {**self.submitted, 'text':'In Inventory Health abcdef, Movement Units shows 1659.'}
        self.assertIsNone(check(value))
        with self.assertRaises(ValueError): check({**value,'report':'Invented'})
        value['report']='Inventory Health abcdef'
        text=worker_text(value)
        self.assertTrue(text.startswith(value['text'])); self.assertIn('User-confirmed selection: report: Inventory Health abcdef',text)

    def test_invalid_explicit_selection_returns_client_error(self):
        self.submitted['report'] = 'Invented'
        self.assertEqual(self.call('/v1/investigations', self.submitted)[0], 400)
        self.assertEqual(self.runner.calls, [])

    def test_interrupted_run_remains_interrupted(self):
        self.runner.clarify = lambda _: None
        self.runner.run = lambda *a, **k: {'status': 'INTERRUPTED', 'business': 'The read budget was reached.'}
        path, state = self.start()
        for _ in range(100):
            state = json.loads(self.call(path)[1])
            if state['status'] != 'RUNNING': break
            time.sleep(.01)
        self.assertEqual(state['status'], 'INTERRUPTED')
        self.assertEqual(json.loads(self.call(path+'/result')[1])['status'], 'INTERRUPTED')

    def test_static_visuals_are_not_question_choices(self):
        rows=asset_catalog([{'id':'title','kind':'ReportVisual','name':'title','metadata':{'visual':{'visualType':'textbox'}}}])
        self.assertEqual(rows,[])

    def test_unrecorded_remaining_budget_refuses_before_admission(self):
        from demo_native_installation import check_frozen_case_budget
        self.runner.clarify = lambda _: None
        self.runner.validate_remaining = check_frozen_case_budget
        self.runner.run = lambda *a, **k: {'status':'NEEDS_INPUT','question':{'text':'Which dates?','fields':[]},'cost':{'charged_microdollars':400000}}
        path, state = self.start()
        for _ in range(100):
            state=json.loads(self.call(path)[1])
            if state['status']!='RUNNING': break
            time.sleep(.01)
        self.assertEqual(state['status'],'CLARIFYING')
        with patch.object(self.runner,'admit',wraps=self.runner.admit) as admit:
            code,body=self.call(path+'/replies',dict(question_id=state['question']['id'],answers={},text='September'))
            self.assertEqual(code,400);self.assertIn('CONTINUATION_CAPTURE_REQUIRED',body.decode())
            admit.assert_not_called()

    def test_engine_question_and_reply_keep_cost_cap_across_attempts(self):
        self.runner.clarify=lambda _:None
        original=self.runner.run
        def run(request, **kwargs):
            if 'User reply:' not in request['text']:
                self.runner.calls.append(request)
                return {'status':'NEEDS_INPUT','question':{'text':'Which date range?', 'fields':[]},
                        'cost':{'charged_microdollars':400000},'business':'Which date range?'}
            self.assertEqual(request['_demo_remaining_microdollars'],2600000)
            return original(request, **kwargs)
        self.runner.run=run
        path, state = self.start()
        for _ in range(100):
            state=json.loads(self.call(path)[1])
            if state['status']!='RUNNING':break
            time.sleep(.01)
        self.assertEqual(state['status'],'CLARIFYING')
        reply=dict(question_id=state['question']['id'],answers={},text='10 to 14 September 2026')
        self.assertEqual(self.call(path+'/replies',reply)[0],202)
        for _ in range(100):
            state=json.loads(self.call(path)[1])
            if state['status']!='RUNNING':break
            time.sleep(.01)
        self.assertEqual(state['status'],'COMPLETED')
        result=json.loads(self.call(path+'/result')[1]);self.assertEqual(result['conversation_cost_microdollars'],400000)


if __name__ == '__main__': unittest.main()
