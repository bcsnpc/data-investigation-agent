from copy import deepcopy
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock
from investigator.guided_intake import Catalog
from investigator.onboarding_intake import check
from investigator.demo_service import DemoService
from investigator.guided_intake import prefill
from investigator.intake_span_references import tokens
from test_round23_intake_queries import graph


class PageScopedTests(unittest.TestCase):
    def test_portal_image_contains_question_restore_and_choice_changes(self):
        root=Path(__file__).resolve().parents[1]
        docker=(root/'infra/servicenow/web-overlay/Dockerfile').read_text()
        workflow=(root/'.github/workflows/servicenow-images.yml').read_text()
        for name in ('demo_cloud_installation.py','demo_service.py','demo_cloud_runs.py','demo.css','v4.js'):
            self.assertIn(name,docker)
            self.assertIn(name.removesuffix('.py'),workflow)
        for name in ('demo_cloud_transport','demo_cloud_service','demo_cloud_stop','demo_admission_reporting'):
            self.assertIn(name+'.py',docker)
            self.assertIn(name,workflow)
    def catalog(self, same_page=False):
        raw=graph()
        raw['nodes']=[n for n in raw['nodes'] if n['id'] not in ('other','otherpage','othercard')]
        raw['edges']=[e for e in raw['edges'] if e['source'] not in ('other','otherpage','othercard') and e['target'] not in ('other','otherpage','othercard')]
        raw['nodes'] += [{'id':'second','kind':'PAGE','label':'Second'}, {'id':'copy','kind':'VISUAL','label':'Card'}]
        raw['edges'] += [{'source':'report','target':'second','kind':'CONTAINS'},
                         {'source':'page' if same_page else 'second','target':'copy','kind':'CONTAINS'},
                         {'source':'copy','target':'measure','kind':'COMPUTED_FROM'}]
        return Catalog(raw)

    def test_repeated_title_on_other_page_resolves_each_exact_address(self):
        value=check(self.catalog())
        self.assertEqual(value['status'],'PASS',value)
        self.assertEqual(value['resolved'],2)
        self.assertEqual(value['physical_requests'],0)
        self.assertEqual(value['model_calls'],0)

    def test_ambiguous_title_within_page_requires_choice(self):
        value=check(self.catalog(True))
        self.assertEqual(value['resolved'],0)
        self.assertTrue(all(r['status']=='NEEDS_INPUT' for r in value['results']))

    def test_title_without_page_does_not_pick_a_repeated_address(self):
        from test_round23_intake_queries import request
        text='In Report, Card is different.'
        proposal=request();proposal.pop('page');proposal.pop('reported_figure')
        ts=tokens(text);ref=[t['id'] for t in ts if text[t['start']:t['end']]=='Card']
        value=prefill(text,proposal,self.catalog(),provenance={'visual':[ref[0],ref[0]]})
        self.assertEqual(value['status'],'NEEDS_INPUT')

    def test_visual_title_containing_another_page_name_keeps_explicit_page(self):
        catalog=self.catalog()
        catalog.nodes['copy']['label']='Page detail'
        self.assertEqual(check(catalog)['status'],'PASS')

    def test_missing_visible_title_is_reported_instead_of_naming_native_id(self):
        catalog=self.catalog();catalog.nodes['copy']['label']='abcd'*8
        result=check(catalog)
        missing=next(r for r in result['results'] if r['visual']=='copy')
        self.assertEqual(missing['status'],'NEEDS_INPUT')
        self.assertEqual(missing['reason'],'VISUAL_TITLE_NOT_RECORDED')

    def test_every_question_choice_survives_projection(self):
        service=DemoService.__new__(DemoService);service._write=Mock()
        case={'id':'a'*32,'conversation':[],'saved_input_required':True}
        choices=[{'id':str(i),'name':f'Choice {i}'}for i in range(30)]
        service._ask(case,{'text':'Choose the visual','fields':[{'field':'visual','choices':choices}]})
        self.assertEqual(case['question']['fields'][0]['choices'],choices)
        self.assertEqual(case['status'],'CLARIFYING')


if __name__=='__main__':unittest.main()
