import unittest
from unittest.mock import Mock
from estate_gateway_probe import probe

TABLE={'id':'sql://example/db/object/1','metadata':{'schema_name':'src','name':'documents','type_desc':'USER_TABLE',
       'columns':[{'name':'document','data_type':'json'}]}}
CONFIG={'sql':{'auth':{'mode':'federated_reader'}}}

class ProbeTests(unittest.TestCase):
    def test_compiles_and_uses_reader_port_without_emitting_values(self):
        source=Mock(return_value={'read_only_verified':True,'rows':[{'value':'private-data-value'}]})
        request={'name':'document-read','surface':'source','asset_ids':[TABLE['id']],
                 'query':"SELECT JSON_VALUE(document,'$.name') AS value FROM src.documents"}
        result=probe(CONFIG,[TABLE],request,ports={'source':source},clock=Mock(side_effect=[0,2]))
        self.assertEqual(result['rows'],1);self.assertEqual(result['seconds'],2)
        self.assertNotIn('private-data-value',str(result));self.assertNotIn('query',result)
        self.assertEqual(source.call_args.args[1]['read_only_objects'],['src.documents'])
        self.assertTrue(source.call_args.args[1]['require_read_only'])
        self.assertEqual(source.call_args.args[1]['response_mode'],'records')
    def test_forbidden_query_stops_before_transport(self):
        source=Mock();request={'name':'read','surface':'source','asset_ids':[TABLE['id']],'query':'DELETE src.documents'}
        with self.assertRaises(ValueError):probe(CONFIG,[TABLE],request,ports={'source':source})
        source.assert_not_called()
    def test_unverified_read_or_legacy_identity_refuses(self):
        request={'name':'read','surface':'source','asset_ids':[TABLE['id']],'query':'SELECT document AS value FROM src.documents'}
        with self.assertRaisesRegex(ValueError,'READ_ONLY'):
            probe(CONFIG,[TABLE],request,ports={'source':Mock(return_value={'rows':[]})})
        with self.assertRaisesRegex(ValueError,'WORKER_READER'):
            probe({'sql':{'auth':{'mode':'cli'}}},[TABLE],request,ports={'source':Mock()})
    def test_fabric_and_dax_use_only_their_installed_ports(self):
        config={'fabric':{'workspace_id':'workspace','auth':{'mode':'federated_reader'},
                          'sql_reader':{'mode':'federated_reader'}}}
        sql=Mock(return_value={'read_only_verified':True,'rows':[]})
        request={'name':'silver-read','surface':'fabric_sql','asset_ids':[TABLE['id']],
                 'database':'endpoint','query':'SELECT document AS value FROM src.documents'}
        self.assertEqual(probe(config,[TABLE],request,ports={'fabric_sql':sql})['rows'],0)
        self.assertEqual(sql.call_args.args[1],'endpoint')
        table={'id':'semantic-table','kind':'SemanticTable','name':'Values','parent_id':'model'}
        dax=Mock(return_value={'results':[{'tables':[{'rows':[{'[Count]':1}]}]}]})
        request={'name':'model-read','surface':'dax','asset_ids':[table['id']],
                 'model_id':'model','query':"EVALUATE ROW(\"Count\",COUNTROWS('Values'))"}
        result=probe(config,[table],request,ports={'dax':dax})
        self.assertEqual(result['rows'],1);self.assertTrue(dax.call_args.args[1]['requires_native_reader'])

if __name__=='__main__':unittest.main()
