import hashlib
import unittest
from investigator.demo_cloud_inputs import canonical,ticket_files


class InputTests(unittest.TestCase):
    def setUp(self):
        self.blueprint={'spec':{'ticket':{'path':'old','sha256':'old'},'model':'unchanged'},'archive':{'sha256':'a'*64}}
        self.descriptor={'text':'My number differs','config_reference':'sha256:'+hashlib.sha256(canonical(self.blueprint)).hexdigest()}

    def test_only_ticket_binding_changes_spec(self):
        files=ticket_files(self.descriptor,self.blueprint)
        import json
        spec=json.loads(files['demo-spec.json'])
        self.assertEqual(spec['model'],'unchanged')
        self.assertEqual(spec['ticket']['sha256'],hashlib.sha256(files['demo-ticket.json']).hexdigest())
        self.assertEqual(self.blueprint['spec']['ticket']['path'],'old')

    def test_browser_cannot_supply_catalog_or_spec(self):
        with self.assertRaises(ValueError):ticket_files({**self.descriptor,'spec':{}},self.blueprint)
        with self.assertRaises(ValueError):ticket_files({**self.descriptor,'config_reference':'sha256:'+'b'*64},self.blueprint)

    def test_saved_intake_only_for_exact_qualified_question(self):
        import json
        self.blueprint.update(qualified_text='Approved example',saved_intake={'report':'recorded report'})
        self.descriptor['config_reference']='sha256:'+hashlib.sha256(canonical(self.blueprint)).hexdigest()
        self.assertIn('text',json.loads(ticket_files(self.descriptor,self.blueprint)['demo-ticket.json']))
        self.descriptor['text']='Approved example'
        self.assertEqual(json.loads(ticket_files(self.descriptor,self.blueprint)['demo-ticket.json'])['intake'],{'report':'recorded report'})


if __name__=='__main__':unittest.main()
