"""Generic fixes proved against a projected saved Practice failure; no live calls."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from investigator.guided_text_resolver import comparison_proposal
from investigator.conclusion_contract import validate
from investigator.ai_investigation import read_attempt_status
from investigator.terminal_findings import report

FIXTURE=Path(__file__).resolve().parent/'fixtures/demo-fixes-filtered-trace.json'

class DemoFixesTests(unittest.TestCase):
    def setUp(self):
        self.trace=json.loads(FIXTURE.read_bytes()) if FIXTURE.exists() else None

    @unittest.skipUnless(FIXTURE.exists(), 'Saved trace data is intentionally excluded from the public code-only image; exercised by the full-repository gate')
    def test_saved_correct_draft_no_longer_rejected_as_display_verification(self):
        f=self.trace;case={'intake':deepcopy(f['intake']),'context':f['context'],'queries':f['queries']}
        draft=deepcopy(f['draft']);draft['evidence_ids']=draft['checked']
        with self.assertRaisesRegex(ValueError,'PRIMARY_QUESTION_IS_DISPLAY_VERIFICATION'):validate(draft,case)
        source=case['intake']['source']
        case['intake']=comparison_proposal(source['text'],{'proposal':case['intake'],'figure_mentions':source['figure_mentions']})
        self.assertEqual(case['intake']['compared_with']['figure']['value'],'1420')
        self.assertEqual(validate(draft,case)['verdict_class'],'DEVIATION')
        self.assertEqual(f['intake']['compared_with']['kind'],'NOTHING')

    def test_generic_comparison_preserves_precision_and_does_not_bind_source(self):
        from test_round23_text_resolver import reference
        text='A card shows 37, but my worksheet has 30.'
        args={'proposal':{'compared_with':{'kind':'NOTHING'}},'figure_mentions':[{'role':'COMPARISON','reference':reference(text,'30')}]}
        p=comparison_proposal(text,args)
        self.assertEqual(p['compared_with']['kind'],'EXPECTED_NUMBER');self.assertNotIn('source',p['compared_with'])
        self.assertEqual(p['compared_with']['figure']['precision'],'EXACT')
        self.assertEqual(args['proposal']['compared_with']['kind'],'NOTHING')

    def test_existing_source_comparison_does_not_require_unstated_numeric_precision(self):
        from test_round23_text_resolver import reference
        text='Report 37, source around 30.'
        a={'proposal':{'compared_with':{'kind':'SOURCE_SYSTEM','source':'declared-source'}},'figure_mentions':[{'role':'COMPARISON','reference':reference(text,'around 30')}]}
        self.assertEqual(comparison_proposal(text,a),a['proposal'])

    def test_identifiers_dates_and_missing_comparison_do_not_invent_one(self):
        from test_round23_text_resolver import reference
        text='Record 91 on 2026-01-02 has 37 units.'
        a={'proposal':{'compared_with':{'kind':'NOTHING'}},'figure_mentions':[{'role':'IDENTIFIER','reference':reference(text,'91')}]}
        self.assertEqual(comparison_proposal(text,a)['compared_with']['kind'],'NOTHING')

    def test_competing_comparisons_require_mapping_not_arbitrary_selection(self):
        from test_round23_text_resolver import reference
        text='Report 37, worksheet 30, app 32.'
        a={'proposal':{'compared_with':{'kind':'NOTHING'}},'figure_mentions':[{'role':'COMPARISON','reference':reference(text,x)}for x in ('30','32')]}
        with self.assertRaisesRegex(ValueError,'COMPETING_COMPARISON'):comparison_proposal(text,a)

    @unittest.skipUnless(FIXTURE.exists(), 'Saved trace data is intentionally excluded from the public code-only image; exercised by the full-repository gate')
    def test_saved_timeout_has_later_success_visible_without_false_scope_equivalence(self):
        qs=self.trace['queries'];rows=read_attempt_status(qs);row=next(r for r in rows if r['failed_query_id']==qs[0]['id'])
        self.assertIn(qs[8]['id'],row['later_successful_query_ids'])
        self.assertEqual(row['replacement_query_ids'],[]) # different filters require scope proof
        later=deepcopy(qs[8]);later['signature']=qs[0]['signature']
        self.assertEqual(read_attempt_status([qs[0],later])[0]['status'],'RECOVERED_SAME_QUERY')
        self.assertEqual(qs[0]['status'],'ERROR')

    @unittest.skipUnless(FIXTURE.exists(), 'Saved trace data is intentionally excluded from the public code-only image; exercised by the full-repository gate')
    def test_saved_decisive_rows_are_not_lost_from_delivery(self):
        f=self.trace;before=deepcopy(f['queries']);r=report(outcome={'status':'ANSWERED'},queries=f['queries'],context=f['context'])
        for q in f['queries']:
            if q.get('status')!='SUCCEEDED':continue
            observation=next(o for layer in r['findings_per_layer']for o in layer['observations']if o['evidence_id']==q['id'])
            self.assertEqual(observation['rows_sample'],q['result']['rows'])
            self.assertEqual(observation['sample_only'],bool(q.get('truncated')))
        self.assertEqual(before,f['queries'])

if __name__=='__main__':unittest.main()
