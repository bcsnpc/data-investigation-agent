"""Saved native traces only: no provider, gateway or estate access."""
import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import unittest
from investigator.delivery_coverage import canonical_selected_target, candidate_resolution
from investigator.delivery_references import reformat
from investigator.conclusion_contract import validate
from investigator.grounded_answers import finding
from investigator.delivery_repair_context import repair_context, protect_target_repair, pending_handoff
from investigator.ai_investigation import Investigator

FIXTURE = Path(__file__).parent / 'fixtures/saved-delivery-target-traces.json'


def replay(item, draft):
    case = item['case']
    value, _ = reformat(draft, queries=case['queries'], evidence=case['evidence'],
                        layers=case['context']['layers'], nodes=case['context']['path']['nodes'])
    value, _ = canonical_selected_target(value, case)
    resolution = candidate_resolution(value, case)
    conclusion = validate(value, case)
    answer = finding(value, case)
    return value, resolution, conclusion, answer


class SavedTargetDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.saved = json.loads(FIXTURE.read_text(encoding='utf8'))
        self.portal = self.saved['portal']

    def test_both_original_portal_drafts_pass_code_without_rewriting_cause(self):
        for draft in self.portal['drafts']:
            value, resolution, conclusion, answer = replay(self.portal, draft)
            self.assertEqual(resolution['basis'], 'EXPLICIT_TARGET_CITED_NATIVE_RECREATION')
            self.assertEqual(conclusion['verdict_class'], 'DEVIATION')
            self.assertEqual(value['cause'], draft['cause'])
            self.assertEqual(value['direct_answer'], draft['direct_answer'])
            self.assertIn(draft['cause'], answer['business'])

    def test_servicenow_existing_check_and_answer_unchanged(self):
        for draft in self.saved['servicenow']['drafts'][-1:]:
            value, resolution, conclusion, _ = replay(self.saved['servicenow'], draft)
            self.assertNotIn('basis', resolution)
            self.assertEqual(conclusion['verdict_class'], 'DEVIATION')
            self.assertEqual(value['cause'], draft['cause'])
            self.assertEqual(value['direct_answer'], draft['direct_answer'])

    def refusal(self, mutate):
        item = deepcopy(self.portal)
        mutate(item['case'])
        with self.assertRaises(ValueError):
            replay(item, item['drafts'][0])

    def test_scope_changes_refuse_reuse(self):
        for details in ({'filters': [{'field': 'region', 'value': 'West'}]},
                        {'date_range': ['2026-01-01', '2026-01-02']},
                        {'record': 'different'}, {'users': ['another user']}):
            with self.subTest(details=details):
                self.refusal(lambda c: c['intake']['details'].update(details))
        self.refusal(lambda c: c['intake'].update(description='The total differs.'))
        self.refusal(lambda c: c['intake'].update(description='No filters applied. Use yesterday.'))
        self.refusal(lambda c: c['context']['explicit_target'].update(report='other-report'))
        self.refusal(lambda c: c['intake'].update(page='other-page'))
        self.refusal(lambda c: c['intake']['details'].update(measure='other-measure'))

    def test_native_filtered_query_and_wrong_measure_refuse_reuse(self):
        def change(c, text):
            for q in c['queries']:
                if q.get('purpose') == 'recreate':q['text'] = text
        self.refusal(lambda c: change(c, 'EVALUATE ROW("x",CALCULATE([other]))'))
        self.refusal(lambda c: change(c, 'EVALUATE ROW("x",[other])'))

    def test_retained_filter_or_missing_definition_refuses_reuse(self):
        def filtered(c):
            for a in c['context']['retained_native_definitions']:
                if a.get('name', '').endswith('/page.json'):
                    d = json.loads(a['metadata']['content'])
                    d['filterConfig'] = {'filters': [{'unsupported': True}]}
                    a['metadata']['content'] = json.dumps(d)
        self.refusal(filtered)
        self.refusal(lambda c: c['context'].update(retained_native_definitions=[]))

    def test_unread_failed_truncated_uncited_or_ambiguous_never_reused(self):
        self.refusal(lambda c: c['context']['candidate_inventory'].update(exhaustive=False))
        self.refusal(lambda c: c['context']['candidate_inventory']['candidates'].append(
            {**c['context']['candidate_inventory']['candidates'][0], 'id': 'another'}))
        self.refusal(lambda c: c.update(queries=[]))
        for key, value in [('status', 'ERROR'), ('truncated', True), ('asset_ids', [])]:
            with self.subTest(key=key):
                self.refusal(lambda c: [q.update({key: value}) for q in c['queries']])
        item = deepcopy(self.portal)
        item['drafts'][0]['evidence_ids'] = []
        with self.assertRaises(ValueError):replay(item, item['drafts'][0])

    def test_target_repair_keeps_portal_cause_and_citations(self):
        draft = self.portal['drafts'][0]
        previous = repair_context(draft, 'CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION')
        corrected = deepcopy(draft)
        corrected['selected_target'] = self.portal['case']['intake']['visual']
        protect_target_repair(corrected, previous)
        for key, value in [('cause', 'Not established'), ('evidence_ids', [])]:
            changed = {**corrected, key: value}
            with self.assertRaisesRegex(ValueError, 'PRESERVE_CAUSE_AND_CITATIONS'):
                protect_target_repair(changed, previous)
        self.assertEqual(previous['draft'], draft)

    def test_rejection_checkpoint_and_fallback_retain_original_not_weaker_draft(self):
        draft = self.portal['drafts'][0]
        engine = Investigator.__new__(Investigator)
        engine.state = {}
        engine.queries = SimpleNamespace(records=self.portal['case']['queries'])
        engine.record_delivery_rejection('CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION', draft=draft)
        engine.record_delivery_rejection('TARGET_REPAIR_MUST_PRESERVE_CAUSE_AND_CITATIONS',
                                         draft={**draft, 'cause': 'Not established'})
        fallback = pending_handoff({'status': 'UNRESOLVED', 'stop': 'TOOL_OR_TIME_LIMIT'},
                                   engine.state['rejected_delivery'])
        self.assertEqual(fallback['rejected_delivery']['draft'], draft)
        self.assertFalse(fallback['rejected_delivery']['validated'])
        self.assertIn('CHECK_TARGET_CANDIDATES', fallback['stop'])
        self.assertNotIn('TOOL_OR_TIME_LIMIT', fallback['stop'])
        self.assertEqual(pending_handoff({'status': 'ANSWERED'}, engine.state['rejected_delivery']),
                         {'status': 'ANSWERED'})

    def test_real_finish_retains_rejected_portal_draft_after_fallback_check(self):
        from unittest.mock import patch
        case = deepcopy(self.portal['case'])
        draft = deepcopy(self.portal['drafts'][0])
        engine = Investigator.__new__(Investigator)
        engine.context = case['context']
        engine.model_seconds = 0
        engine.queries = SimpleNamespace(records=case['queries'], layers=case['context']['layers'])
        engine.state = {'outcome': {'status': 'UNRESOLVED', 'business': 'Generic handoff',
                                   'stop': 'TOOL_OR_TIME_LIMIT'},
                        'model_calls': 0, 'tools_used': 20,
                        'rejected_delivery': repair_context(draft, 'CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION')}
        engine.case_view = lambda: deepcopy(case)
        engine.save = lambda: None
        def reject(_):
            raise ValueError('DELIVERY_EVALUATOR_REJECTED: draft lacked the cause')
        engine.evaluate_draft = reject
        with patch('investigator.ai_investigation.enabled', return_value=True):
            result = engine.finish()
        self.assertEqual(result['status'], 'UNRESOLVED')
        self.assertEqual(result['handoff']['rejected_delivery']['draft']['cause'], draft['cause'])
        self.assertEqual(result['handoff']['rejected_delivery']['draft']['evidence_ids'], draft['evidence_ids'])
        self.assertIn('original cause', result['business'])
        self.assertIn('CHECK_TARGET_CANDIDATES', result['business'])
        self.assertFalse(result['rejected_delivery']['validated'])
