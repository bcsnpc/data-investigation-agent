import unittest
from unittest.mock import patch
from investigator.onboarding_graph_scope import plan


class GraphScopePlanTests(unittest.TestCase):
    def test_plan_uses_projected_ids_without_mutating_authority(self):
        graph={'estate':'example','identity':'reader','allowed_objects':['legacy']}
        with patch('investigator.onboarding_graph_scope.extract_partitioned',return_value=[{'nodes':[{'id':'new'},{'id':'new'}]}]):
            result=plan(graph,[])
        self.assertEqual(result['allowed_objects'],['new'])
        self.assertEqual((result['added'],result['retired']),(1,1))
        self.assertFalse(result['native_permissions_changed'])
        self.assertEqual(graph['allowed_objects'],['legacy'])

    def test_empty_projection_cannot_replace_scope(self):
        with patch('investigator.onboarding_graph_scope.extract_partitioned',return_value=[]):
            with self.assertRaisesRegex(ValueError,'GRAPH_SCOPE_MIGRATION_BOUND'):
                plan({'estate':'example','identity':'reader','allowed_objects':['legacy']},[])
