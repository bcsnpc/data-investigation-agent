import unittest
from investigator.adapters.onboarding_microsoft import MicrosoftOnboarding


class Gateway:
    def __init__(self):self.seen=[]
    def http(self,identity,method,url,body=None):
        self.seen.append((method,url))
        if url.endswith('refreshes?$top=20'):raise ValueError('missing exact route')


class MicrosoftStageTests(unittest.TestCase):
    def test_bounded_history_route_is_checked_before_access(self):
        gateway=Gateway();ports=MicrosoftOnboarding({}, {'graph':{'identity':'reader'}},
            [{'id':'fabric://workspace/model','kind':'SemanticModel'}],state=None,gateway=gateway)
        result=ports.gateway_routes()
        self.assertEqual(result['status'],'FAIL')
        self.assertTrue(any(url.endswith('refreshes?$top=20') for _,url in gateway.seen))
        self.assertEqual(len(result['missing']),1)
        self.assertNotIn('https:',str(result))
    def test_no_scan_configuration_cannot_relabel_old_inventory_as_fresh(self):
        ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=None)
        self.assertEqual(ports.scan(),{'status':'FAIL','reason':'FRESH_SCAN_CONFIGURATION_REQUIRED'})

if __name__=='__main__':unittest.main()
