import copy
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from .builder import Scan, build, main, render, resolve_hint
from .inference import STATUS, attach_inferences, validate_inferences
from .test_builder import fixture


def inference_fixture():
    doc = fixture()
    visual = next(x for x in doc['assets'] if x['id'] == 'visual/a')
    visual['metadata']['visual']['visualType'] = 'tableEx'
    visual['metadata']['visual']['query']['queryState']['Values']['projections'].append({
        'displayName': 'Total', 'field': {'Measure': {
            'Expression': {'SourceRef': {'Entity': 'people'}}, 'Property': 'Total'}}})
    proposals = {'scan_fingerprint': Scan(doc).fingerprint,
                 'drafting_mode': 'assistant_metadata_only', 'spend_usd': 0,
                 'entries': [{'word': 'Coordinator', 'target_id': 'model/t/name',
                              'page_id': 'page/a', 'visual_id': 'visual/a',
                              'measure_id': 'model/t/total',
                              'reason': 'A possible role word in this report context, not a recorded caption.'}]}
    return doc, proposals


class InferenceTests(unittest.TestCase):
    def setUp(self):
        self.doc, self.proposals = inference_fixture()

    def test_keeps_context_as_inference_never_as_cited_pass(self):
        kept, rejected = validate_inferences(self.doc, self.proposals)
        self.assertEqual(len(kept), 1)
        self.assertFalse(rejected)
        self.assertEqual(kept[0]['status'], STATUS)
        self.assertFalse(kept[0]['counts_as_cited_pass'])
        self.assertFalse(kept[0]['use']['evidence'])
        self.assertTrue(all(Scan(self.doc).verify_citation(c) for c in kept[0]['citations']))
        self.assertEqual(kept[0]['context']['page'], 'First')
        self.assertEqual(kept[0]['context']['measure'], 'Total')

    def test_inference_never_enters_cited_resolver_or_mapping_checks(self):
        cited = build(self.doc, 'example')
        with tempfile.TemporaryDirectory() as folder:
            combined = attach_inferences(self.doc, cited, self.proposals, Path(folder))
            self.assertEqual(cited['entries'], combined['entries'])
            self.assertEqual(cited['mapping_checks'], combined['mapping_checks'])
            self.assertFalse(resolve_hint(combined['entries'], 'Coordinator', report='Example report', page='First'))
            page = render([combined])
            self.assertIn('inferred, needs confirmation', page)
            self.assertIn('Context citations, not proof of synonym', page)

    def test_wrong_page_wrong_binding_and_fake_measure_are_rejected(self):
        for key, value in [('page_id', 'page/b'), ('target_id', 'model/t/amount'), ('measure_id', 'fake')]:
            proposals = copy.deepcopy(self.proposals);proposals['entries'][0][key] = value
            kept, rejected = validate_inferences(self.doc, proposals)
            self.assertFalse(kept)
            self.assertTrue(rejected)

    def test_wrong_fingerprint_and_invalid_spend_are_rejected(self):
        for key, value in [('scan_fingerprint', 'wrong'), ('spend_usd', 8.01), ('spend_usd', -1),
                           ('spend_usd', float('nan'))]:
            proposals = copy.deepcopy(self.proposals);proposals[key] = value
            self.assertFalse(validate_inferences(self.doc, proposals)[0])

    def test_cited_word_cannot_be_relabelled_inferred(self):
        proposals = copy.deepcopy(self.proposals);proposals['entries'][0]['word'] = 'Person name'
        self.assertFalse(validate_inferences(self.doc, proposals)[0])

    def test_inference_version_does_not_rewrite_cited_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cited = build(self.doc, 'example')
            attach_inferences(self.doc, cited, self.proposals, root)
            p = next(root.glob('example/*/inferences/*.json'))
            saved = json.loads(p.read_text())
            self.assertEqual(saved['status'], STATUS)
            self.assertIn('reproduces', saved['future_use_rule'])
            self.assertFalse(list(root.glob('example/*/glossary.v1.json')))

    def test_cli_checks_total_spend_across_estates_before_writing_output(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder);source = root / 'scan.json';source.write_text(json.dumps(self.doc))
            specs = []
            for label, amount in [('first', 5), ('second', 4)]:
                draft = copy.deepcopy(self.proposals);draft['spend_usd'] = amount
                p = root / (label + '.json');p.write_text(json.dumps(draft))
                specs.extend(['--estate', label + '=' + str(source), '--inferences', label + '=' + str(p)])
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(specs + ['--output', str(root / 'out')])
            self.assertFalse((root / 'out').exists())


if __name__ == '__main__':
    unittest.main()
