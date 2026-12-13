import json
import unittest
from investigator.adapters.literal_m_connection import connection,navigation,warehouse_sql_catalogs
from investigator.adapters.import_bindings import bridges


class LiteralConnectionTests(unittest.TestCase):
    def parameters(self):
        return [{'name':'Host','kind':'m','expression':'"host" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'},
                {'name':'Catalog','kind':'m','expression':'"native"'},
                {'name':'Source','kind':'m','expression':'Sql.Database(Host,Catalog,[CreateNavigationProperties=false])'}]

    def test_parameter_literals_and_navigation_are_resolved_without_execution(self):
        values=self.parameters()
        self.assertEqual(connection(values,'Source'),{'server':'host','database':'native','parameters':['Catalog','Host']})
        raw='let S=Sql.Database(Host,Catalog), R=S{[Schema="dbo",Item="Entries"]}[Data] in R'
        self.assertEqual(navigation(values,raw)['table'],'Entries')
        self.assertEqual(connection([{'name':'Source','expression':'let S=Sql.Database("h","d") in S'}],'Source')['server'],'h')

    def test_unknown_dynamic_duplicate_and_cyclic_parameters_are_refused(self):
        for raw in ('Missing','Host','Web.Contents("https://example.invalid")'):
            values=self.parameters();values[0]['expression']=raw
            self.assertIsNone(connection(values,'Source'))
        values=self.parameters();values.append(values[0])
        self.assertIsNone(connection(values,'Source'))
        values=self.parameters();values[-1]['expression']='Sql.Database(Host,Catalog,[Query="SELECT 1"])'
        self.assertIsNone(connection(values,'Source'))

    def test_parameterized_import_joins_only_exact_native_catalog_and_installed_address(self):
        def asset(key,kind,parent,name,metadata):
            return dict(id=key,kind=kind,parent_id=parent,name=name,metadata=metadata,content_hash='a'*64)
        workspace='fabric://workspace';model=workspace+'/model';table=model+'/table/Entries'
        warehouse=workspace+'/native';database='sql://host/Catalog';physical=database+'/object/one'
        raw='let S=Sql.Database(Host,Catalog), R=S{[Schema="dbo",Item="Entries"]}[Data] in R'
        assets=[asset(warehouse,'Warehouse',workspace,'Catalog',{}),asset(database,'SqlDatabase',None,'Catalog',{}),
                asset(physical,'SqlObject',database,'dbo.Entries',{'schema_name':'dbo','name':'Entries'}),
                asset(table,'SemanticTable',model,'Entries',{'partitions':[{'mode':'import','source':{'type':'m','expression':raw}}]}),
                asset(model+'/part/bim','DefinitionPart',model,'model.bim',{'content':json.dumps({'model':{'expressions':self.parameters()}})})]
        nodes=[{'id':'physical','properties':{'asset_id':physical}},{'id':'semantic','properties':{'asset_id':table}}]
        config={'fabric':{'sql_reader':{'server':'host'}},'sql_connections':{'warehouse':{'server':'host','database':'Catalog'}}}
        value=bridges(assets,nodes,{'nodes':[nodes[1]]},config)
        self.assertEqual(value[0]['physical_table'],physical)
        self.assertIn('LITERAL_M_PARAMETERS',[p['basis']for p in value[0]['native_ownership']])
        config['sql_connections']['warehouse']['server']='different-host'
        self.assertEqual(bridges(assets,nodes,{'nodes':[nodes[1]]},config),[])

    def test_duplicate_native_catalog_names_cannot_select_an_alias(self):
        values={key:{'id':key,'kind':'Warehouse','parent_id':'workspace','name':'Catalog','content_hash':'a'*64}
                for key in ('one','two')}
        self.assertEqual(warehouse_sql_catalogs(values,'one','host',{}),(set(),[]))


if __name__=='__main__':unittest.main()
