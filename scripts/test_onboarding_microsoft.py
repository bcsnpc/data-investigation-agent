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
    def test_database_layer_uses_only_its_declared_table_route(self):
        from types import SimpleNamespace
        table={'id':'table','metadata':{'schema_name':'dbo','name':'Entries','type_desc':'USER_TABLE','columns':[{'name':'id','data_type':'int'}]}}
        route={'container':'database','asset_ids':['table'],'objects':[table],'dialect':'T-SQL'}
        ports=MicrosoftOnboarding({'layers':[{'asset_id':'database','role':'APPLICATION'}]}, {}, [],state=None,gateway=None)
        ports.native=SimpleNamespace(routes={'route':route},object_nodes=lambda identity:{identity})
        ports.factory=SimpleNamespace(prepare=lambda identity,nodes:route)
        ports.reader=lambda *args,**kwargs:{'rows':[{'id':'private-row-value'}]}
        result=ports.access()
        self.assertEqual(result,{'status':'PASS','checks':[{'layer':'APPLICATION','rows':1}]})
        self.assertNotIn('private-row-value',str(result))

    def test_no_scan_configuration_cannot_relabel_old_inventory_as_fresh(self):
        ports=MicrosoftOnboarding({}, {}, [],state=None,gateway=None)
        self.assertEqual(ports.scan(),{'status':'FAIL','reason':'FRESH_SCAN_CONFIGURATION_REQUIRED'})

if __name__=='__main__':unittest.main()
