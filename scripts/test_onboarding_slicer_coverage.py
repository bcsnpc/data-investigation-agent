import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from investigator.estate_graph_api import GraphAPI


class SlicerCoverageTests(unittest.TestCase):
    def test_onboarding_includes_controls_without_changing_live_intake_default(self):
        nodes=[{'id':key,'kind':kind,'label':key,'owner':'owner','properties':{}}
               for key,kind in [('page','PAGE'),('slicer','SLICER')]]
        graph=GraphAPI.__new__(GraphAPI)
        graph.allowed={'page','slicer'};graph.estate='example';graph.identity='reader';graph.at='2026-12-13T00:00:00Z'
        graph.gateway=SimpleNamespace(graph_objects=Mock())
        graph.repository=SimpleNamespace(path_records=Mock(return_value={'nodes':nodes,'edges':[
            {'source':'page','target':'slicer','kind':'CONTAINS'}],'truncated':False}))
        self.assertEqual([n['id'] for n in graph.intake_catalog()['nodes']],['page'])
        result=graph.intake_catalog(include_slicers=True)
        self.assertEqual([n['id'] for n in result['nodes']],['page','slicer'])
        self.assertEqual(len(result['edges']),1)
