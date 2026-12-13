import unittest
from investigator.adapters.import_bindings import literal_source,bridges
from investigator.onboarding_probes import table_query
from investigator.investigative_queries import validate


class ImportTests(unittest.TestCase):
    def expression(self,server='server'):
        return 'let Source = Sql.Database("'+server+'", "database"), Navigation = Source{[Schema="dbo", Item="Entries"]}[Data] in Navigation'
    def test_direct_import_uses_literal_database_and_object_not_display_names(self):
        model='fabric://workspace/model';semantic=model+'/table/ModelEntries';physical='sql://server/database/object/1'
        assets=[{'id':semantic,'kind':'SemanticTable','parent_id':model,'name':'ModelEntries','metadata':{'partitions':[{'mode':'import','source':{'type':'m','expression':self.expression()}}]}},
                {'id':'sql://server/database','kind':'SqlDatabase','name':'Database'},
                {'id':physical,'kind':'SqlObject','parent_id':'sql://server/database','name':'dbo.Entries','metadata':{'schema_name':'dbo','name':'Entries'}}]
        nodes=[{'id':'physical','properties':{'asset_id':physical}}];path={'nodes':[{'properties':{'asset_id':semantic}}]}
        result=bridges(assets,nodes,path,{'sql':{'server':'server','database':'database'}})
        self.assertEqual(result[0]['physical_table'],physical)
        self.assertEqual(bridges(assets,nodes,path,{'sql':{'server':'other','database':'database'}}),[])
    def test_dynamic_or_transformed_m_is_not_guessed(self):
        self.assertIsNotNone(literal_source(self.expression()))
        for expression in ['let Source = Sql.Database(serverParameter,"database") in Source',self.expression()+' // hidden suffix',self.expression().replace('in Navigation','in Table.SelectRows(Navigation, each true)')]:
            self.assertIsNone(literal_source(expression))
    def test_small_sql_probe_is_compiled_and_does_not_select_large_payload(self):
        obj={'id':'table','metadata':{'schema_name':'dbo','name':'Entries','type_desc':'USER_TABLE','columns':[{'name':'entry_id','data_type':'int'},{'name':'payload','data_type':'nvarchar'}]}}
        route={'dialect':'T-SQL','objects':[obj]};text=table_query(route,obj)
        self.assertNotIn('*',text);self.assertNotIn('payload',text)
        self.assertEqual(validate(text,route,rows=1)['asset_ids'],['table'])
    def test_no_column_metadata_is_a_gap(self):
        with self.assertRaisesRegex(ValueError,'COLUMN_REQUIRED'):
            table_query({'dialect':'T-SQL'},{'id':'table','metadata':{}})

if __name__=='__main__':unittest.main()
