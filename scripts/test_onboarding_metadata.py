import unittest
from unittest.mock import patch
from investigator.onboarding_metadata import assets


class RetainedMetadataTests(unittest.TestCase):
    def test_native_witnesses_survive_loading_without_duplication(self):
        witness={'id':'native-relation','kind':'NativeItemRelationMetadata'}
        retained={'assets':[{'id':'model','kind':'SemanticModel'}],
                  'native_relation_witnesses':[witness],'graph':{'edges':[]}}
        with patch('investigator.adapters.estate_graph_static.retained_native_relation_assets',return_value=[witness]):
            result=assets(retained)
        self.assertEqual([a['id'] for a in result],['model','native-relation'])
        self.assertEqual(len(retained['assets']),1)
