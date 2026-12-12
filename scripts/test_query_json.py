"""Read-only JSON expressions retain the ordinary SQL binding and gateway gates."""
import unittest
from sqlglot.errors import OptimizeError, ParseError
from investigator.query_sql import compile_query
from investigator.live_gateway import validate_sql,GatewayDenied

OBJECTS=[{'id':'sql://example/documents/object/1','metadata':{
    'schema_name':'src','name':'documents','type_desc':'USER_TABLE','columns':[
        {'name':'document_id','data_type':'varchar'}, {'name':'document','data_type':'json'}]}}]

class JsonQueryTests(unittest.TestCase):
    def test_scalar_json_functions_and_native_type(self):
        for expression in ("JSON_VALUE(d.document,'$.info.name')",
                           "JSON_QUERY(d.document,'$.items')",'ISJSON(d.document)',
                           'CAST(d.document AS json)'):
            with self.subTest(expression=expression):
                result=compile_query('SELECT '+expression+' AS value FROM src.documents d',OBJECTS)
                self.assertEqual(result['asset_ids'],[OBJECTS[0]['id']])
                self.assertEqual(result['max_rows'],251)
                self.assertIn('TOP 251',result['query'])
                self.assertEqual(validate_sql(result['query'],{('src','documents')}),{('src','documents')})

    def test_nested_openjson_binds_to_the_approved_document(self):
        result=compile_query("SELECT d.document_id, j.[key] AS item_key, j.value AS item_value "
                             "FROM src.documents d CROSS APPLY OPENJSON(d.document,'$.items') j",OBJECTS)
        self.assertEqual(result['asset_ids'],[OBJECTS[0]['id']])
        self.assertIn('OPENJSON',result['query'])
        self.assertEqual(result['max_rows'],251)
        nested=compile_query("SELECT d.document_id, JSON_VALUE(i.value,'$.amount') AS amount "
                             "FROM src.documents d CROSS APPLY OPENJSON(d.document,'$.groups') g "
                             "CROSS APPLY OPENJSON(g.value,'$.items') i",OBJECTS)
        self.assertEqual(nested['asset_ids'],[OBJECTS[0]['id']])
        self.assertEqual(validate_sql(nested['query'],{('src','documents')}),{('src','documents')})

    def test_gateway_independently_rejects_other_functions_and_objects(self):
        for query in ("SELECT JSON_MODIFY(document,'$.x','y') FROM src.documents",
                      "SELECT ISJSON(document,'OBJECT') FROM src.documents",
                      "SELECT j.value FROM src.documents d CROSS APPLY unknown(d.document) j",
                      "SELECT JSON_VALUE(document,'$.x') FROM src.other",
                      "SELECT JSON_VALUE(document,'$.x') FROM src.documents; DELETE src.documents"):
            with self.subTest(query=query),self.assertRaises(GatewayDenied):
                validate_sql(query,{('src','documents')})

    def test_json_does_not_loosen_sources_writes_or_functions(self):
        for sql in ("SELECT JSON_VALUE(document,'$.name') AS name FROM src.other",
                    "SELECT JSON_VALUE(document,'$.name') AS name FROM src.documents; DELETE src.documents",
                    "SELECT dangerous(document) AS value FROM src.documents",
                    "SELECT * FROM OPENROWSET(BULK 'https://example.test/file',SINGLE_CLOB) x",
                    "UPDATE src.documents SET document='{}'",
                    "SELECT JSON_MODIFY(document,'$.name','x') AS value FROM src.documents",
                    "SELECT j.value FROM src.documents d CROSS APPLY unknown_function(d.document) j"):
            with self.subTest(sql=sql),self.assertRaises((ValueError,ParseError)):
                compile_query(sql,OBJECTS)

    def test_json_does_not_loosen_limits_or_column_binding(self):
        with self.assertRaisesRegex(ValueError,'JSON path budget'):
            compile_query("SELECT JSON_VALUE(document,'$."+'x'*201+"') AS value FROM src.documents",OBJECTS)
        with self.assertRaises(OptimizeError):
            compile_query("SELECT JSON_VALUE(missing,'$.name') AS value FROM src.documents",OBJECTS)
        self.assertIn('TOP 3',compile_query("SELECT TOP(3) JSON_VALUE(document,'$.name') AS value FROM src.documents",OBJECTS)['query'])
        self.assertIn('TOP 251',compile_query("SELECT TOP(9999) JSON_VALUE(document,'$.name') AS value FROM src.documents",OBJECTS)['query'])

if __name__=='__main__':unittest.main()
