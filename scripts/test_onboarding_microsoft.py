import unittest
from investigator.adapters.onboarding_microsoft import MicrosoftOnboarding


class Gateway:
    def __init__(self):self.seen=[]
    def http(self,identity,method,url,body=None):
        self.seen.append((method,url))
        if url.endswith('refreshes?$top=20'):raise ValueError('missing exact route')


class MicrosoftStageTests(unittest.TestCase):
    def test_bounded_history_route_is_checked_before_access(self):
        gateway=Gateway();ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=gateway,http_identity='reader',collector={'subjects':{'model-node':{'kind':'MODEL','workspace':'workspace','item':'model'}}})
        routes=ports.history_routes()
        self.assertTrue(any(url.endswith('refreshes?$top=20') for _,url,_ in routes))
        self.assertEqual(len(routes),3)
        # The route inventory comes from configured native fact subjects, not every retained item.
        ports.collector=None
        self.assertEqual(ports.history_routes(),[])
    def test_no_scan_configuration_cannot_relabel_old_inventory_as_fresh(self):
        ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=None)
        self.assertEqual(ports.scan(),{'status':'FAIL','reason':'FRESH_SCAN_CONFIGURATION_REQUIRED'})

if __name__=='__main__':unittest.main()
