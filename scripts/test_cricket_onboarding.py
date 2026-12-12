"""The unfinished estate cannot accidentally become an admitted installation."""
import json,re,unittest
from pathlib import Path

PATH=Path(__file__).resolve().parents[1]/'config/estates/cricket.json'

class CricketOnboardingTests(unittest.TestCase):
    def test_unbound_installation_stays_disabled(self):
        value=json.loads(PATH.read_text())
        self.assertEqual(value['mode'],'disabled');self.assertFalse(value['enabled'])
        self.assertEqual(value['status'],'DRAFT');self.assertIsNone(value['installation'])
        self.assertTrue(all(not row['enabled'] for row in value['connectors']))
    def test_config_has_no_answers_or_credential_values(self):
        value=json.loads(PATH.read_text());forbidden={'fixture_states','expected_answer','expected_answers',
            'arithmetic','verdict','ticket_text','sealed_ticket_id','password','client_secret',
            'access_token','refresh_token','api_key','secret_value','connection_string'}
        def walk(item):
            if isinstance(item,dict):
                self.assertFalse(forbidden.intersection(item))
                for child in item.values():walk(child)
            elif isinstance(item,list):
                for child in item:walk(child)
        walk(value)
        text=PATH.read_text()
        self.assertIsNone(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',text))
        self.assertTrue(all(v.startswith('runtime:') for v in value['references'].values()))
        self.assertTrue(all(v['tenant'].startswith('runtime:') for v in value['identities'].values()))

if __name__=='__main__':unittest.main()
