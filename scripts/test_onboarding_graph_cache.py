import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from investigator.onboarding_graph_cache import memoize


class PhaseCacheTests(unittest.TestCase):
    def graph(self):
        return SimpleNamespace(**{name:Mock(side_effect=lambda *a,**k:{'nodes':[{'id':a[0] if a else 'catalog'}]})
            for name in ('intake_catalog','native_index','path_to_source','calculation_path')})

    def test_expanding_one_path_does_not_mutate_the_cached_native_path(self):
        graph=self.graph();operation=graph.path_to_source;memoize(graph)
        first=graph.path_to_source('root');first['nodes'].append({'id':'local-expansion'})
        self.assertEqual(graph.path_to_source('root'),{'nodes':[{'id':'root'}]})
        self.assertEqual(operation.call_count,1)
        graph.path_to_source('other');self.assertEqual(operation.call_count,2)

    def test_a_new_phase_never_reuses_the_previous_graph_cache(self):
        first=self.graph();second=self.graph();op=second.intake_catalog
        memoize(first).intake_catalog();memoize(second).intake_catalog()
        op.assert_called_once()
