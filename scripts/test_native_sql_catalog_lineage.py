import hashlib
import json
import unittest
from investigator.adapters.estate_graph_static import extract_partitioned
from investigator.adapters.sql_catalog_aliases import roots
from investigator.adapters.graph_copy_bindings import resolve


def asset(identity,kind,parent,name,metadata):
    return dict(id=identity,kind=kind,parent_id=parent,name=name,metadata=metadata)


class NativeSqlLineageTests(unittest.TestCase):
    def test_native_module_table_dependencies_do_not_claim_execution_or_columns(self):
        serving='sql://host/serving';raw='sql://host/raw'
        target=serving+'/object/one';source=raw+'/object/two'
        values=[asset(serving,'SqlDatabase',None,'serving',{}),asset(raw,'SqlDatabase',None,'raw',{}),
            asset(target,'SqlObject',serving,'dbo.ResultRows',{'schema_name':'dbo','name':'ResultRows','type_desc':'USER_TABLE'}),
            asset(source,'SqlObject',raw,'dbo.SourceRows',{'schema_name':'dbo','name':'SourceRows','type_desc':'USER_TABLE'}),
            asset(serving+'/module/load','NativeSqlModuleMetadata',serving,'load.sql',{'content':
                'CREATE PROCEDURE dbo.LoadRows AS BEGIN DELETE FROM dbo.ResultRows; INSERT INTO dbo.ResultRows SELECT s.id FROM (SELECT * FROM raw.dbo.SourceRows) s; END;'})]
        def sink(raw):return {'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'uri':'offline://definition'}
        parts=extract_partitioned('synthetic',values,sink,observed_at='2026-01-01T00:00:00Z')
        nodes={n['id']:n for p in parts for n in p['nodes']};edges=[e for p in parts for e in p['edges']]
        steps=[n for n in nodes.values()if n['properties'].get('basis')=='RETAINED_NATIVE_INSERT_SELECT']
        self.assertEqual(len(steps),1);step=steps[0]
        self.assertFalse(step['properties']['execution_established'])
        self.assertEqual(step['properties']['column_mapping'],'NOT_ESTABLISHED')
        upstream=[nodes[e['target']]['properties'].get('asset_id')for e in edges if e['source']==step['id']and e['kind']=='COMPUTED_FROM']
        self.assertEqual(upstream,[source])
        values[-1]['metadata']['content']='CREATE PROCEDURE dbo.LoadRows AS INSERT INTO dbo.ResultRows SELECT id FROM Unknown;'
        parts=extract_partitioned('synthetic',values,sink,observed_at='2026-01-01T00:00:00Z')
        self.assertFalse(any(n['properties'].get('basis')=='RETAINED_NATIVE_INSERT_SELECT'for p in parts for n in p['nodes']))
        local=serving+'/object/three'
        values.append(asset(local,'SqlObject',serving,'dbo.SourceRows',{'schema_name':'dbo','name':'SourceRows','type_desc':'USER_TABLE'}))
        values[4]['metadata']['content']='CREATE PROCEDURE dbo.LoadRows AS INSERT INTO dbo.ResultRows SELECT id FROM SourceRows;'
        parts=extract_partitioned('synthetic',values,sink,observed_at='2026-01-01T00:00:00Z')
        self.assertTrue(any(n['properties'].get('basis')=='RETAINED_NATIVE_INSERT_SELECT'for p in parts for n in p['nodes']))
        values.append(asset(serving+'/object/four','SqlObject',serving,'other.SourceRows',{'schema_name':'other','name':'SourceRows','type_desc':'USER_TABLE'}))
        parts=extract_partitioned('synthetic',values,sink,observed_at='2026-01-01T00:00:00Z')
        self.assertFalse(any(n['properties'].get('basis')=='RETAINED_NATIVE_INSERT_SELECT'for p in parts for n in p['nodes']))

    def test_copy_to_sql_inventory_requires_native_catalog_endpoint_observation(self):
        native='fabric://workspace/warehouse';database='sql://host/Catalog';source_db='sql://source/App'
        output=database+'/object/one';source=source_db+'/object/two'
        values=[asset(native,'Warehouse','fabric://workspace','Catalog',{'id':'warehouse','workspaceId':'workspace','type':'Warehouse','displayName':'Catalog','properties':{'connectionString':'host'}}),
            asset(database,'SqlDatabase',None,'Catalog',{'reader':{'server':'host','database':'Catalog','provenance':'TRANSPORT_PERMISSION_CHECK'}}),
            asset(output,'SqlObject',database,'dbo.ResultRows',{'name':'ResultRows','schema_name':'dbo'}),
            asset(source,'SqlObject',source_db,'app.SourceRows',{'name':'SourceRows','schema_name':'app'}),
            asset('connection','SourceConnection',None,'Source',{'id':'connection-id','connectionDetails':{'type':'SQL','path':'source;App'}})]
        index={a['id']:a for a in values}
        props={'source':{'datasetSettings':{'externalReferences':{'connection':'connection-id'},'typeProperties':{'schema':'app','table':'SourceRows'}}},
               'sink':{'datasetSettings':{'linkedService':{'properties':{'typeProperties':{'workspaceId':'workspace','artifactId':'warehouse'}}},'typeProperties':{'schema':'dbo','table':'ResultRows'}}}}
        self.assertEqual(roots(index,native),{database})
        self.assertEqual(resolve(index,props)['destination_asset'],output)
        index[native]['metadata']['properties']['connectionString']='different-host'
        self.assertEqual(roots(index,native),set());self.assertIsNone(resolve(index,props))


if __name__=='__main__':unittest.main()
