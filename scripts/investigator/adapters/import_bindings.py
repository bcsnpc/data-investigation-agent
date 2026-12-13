"""Literal Import partition bindings. Unknown M stays unresolved; no label search."""
import re
from ..estate_graph_contract import digest


NAME=r'[A-Za-z_][A-Za-z0-9_]*'
STRING=r'"((?:[^"\r\n]|"")*)"'


def literal_source(expression):
    if isinstance(expression,list):expression='\n'.join(expression)
    if not isinstance(expression,str) or len(expression)>100000:return None
    # Two direct let assignments only: a native connection and its exact navigation.
    pattern=(r'\s*let\s+('+NAME+r')\s*=\s*Sql\.Database\(\s*'+STRING+r'\s*,\s*'+STRING+
             r'\s*\)\s*,\s*('+NAME+r')\s*=\s*\1\s*\{\s*\[\s*Schema\s*=\s*'+STRING+
             r'\s*,\s*Item\s*=\s*'+STRING+r'\s*\]\s*\}\s*\[Data\]\s+in\s+\4\s*')
    m=re.fullmatch(pattern,expression)
    if not m:return None
    return dict(server=m[2].replace('""','"'),database=m[3].replace('""','"'),schema=m[5].replace('""','"'),table=m[6].replace('""','"'))


def bridges(assets,nodes,path,configuration):
    index={a['id']:a for a in assets};by_asset={}
    for node in nodes:by_asset.setdefault(node.get('properties',{}).get('asset_id'),[]).append(node['id'])
    reached={n.get('properties',{}).get('asset_id') for n in path['nodes']};result=[]
    for identity in reached:
        table=index.get(identity,{})
        if table.get('kind')!='SemanticTable':continue
        parts=table.get('metadata',{}).get('partitions',[])
        if len(parts)!=1 or str(parts[0].get('mode','')).casefold()!='import':continue
        source=parts[0].get('source',{})
        if source.get('type')!='m':continue
        literal=literal_source(source.get('expression'))
        parameter_definition=None
        if not literal:
            definitions=[a for a in assets if a['kind']=='DefinitionPart'and a.get('parent_id')==table['parent_id']and a['name']=='model.bim']
            if len(definitions)!=1:continue
            import json
            try:expressions=json.loads(definitions[0]['metadata']['content'])['model'].get('expressions',[])
            except (ValueError,KeyError,TypeError):continue
            from .literal_m_connection import navigation
            literal=navigation(expressions,source.get('expression'))
            if not literal:continue
            parameter_definition={'asset':definitions[0]['id'],'content_hash':definitions[0]['content_hash'],
                                  'parameters':literal['parameters']}
        roots=set();proofs=[]
        expected='sql://'+literal['server']+'/'+literal['database']
        from .sql_connections import entries,root
        exact=any(root(connection)==expected for connection in entries(configuration).values())
        if index.get(expected,{}).get('kind')=='SqlDatabase' and exact:
            roots.add(expected);proofs.append({'basis':'EXACT_SQL_DATABASE_ADDRESS','asset':expected})
        workspace=table['parent_id'].rsplit('/',1)[0]
        if configuration.get('fabric',{}).get('sql_reader',{}).get('server')==literal['server']:
            endpoints=[a for a in assets if a['kind'] in ('Warehouse','SQLEndpoint') and a.get('parent_id')==workspace and (a['name']==literal['database'] or a['id']==workspace+'/'+literal['database'])]
            if len(endpoints)==1:
                endpoint=endpoints[0]
                if endpoint['kind']=='Warehouse':roots.add(endpoint['id']);proofs.append({'basis':'EXACT_NATIVE_WAREHOUSE','asset':endpoint['id']})
                for witness in assets:
                    relation=witness.get('metadata',{}).get('relation',{})
                    target=index.get(relation.get('target'),{})
                    if witness['kind']=='NativeItemRelationMetadata' and witness.get('parent_id')==table['parent_id'] and relation.get('source')==endpoint['id'] and relation.get('relation')=='NATIVE_CASCADEDELETE' and relation.get('provenance')=='DISCOVERED' and target.get('kind')=='Lakehouse' and target.get('parent_id')==workspace and any(e.get('scope')==table['parent_id'] and e.get('source_api')=='fabric_item_relations_beta' for e in relation.get('evidence',[])):
                        roots.add(target['id']);proofs.append({'basis':'EXACT_NATIVE_ENDPOINT_RELATION','asset':witness['id']})
        if len(roots)!=1:continue
        root=next(iter(roots));matches=[]
        from .literal_m_connection import warehouse_sql_catalogs
        aliases,alias_proofs=warehouse_sql_catalogs(index,root,literal['server'],configuration)
        physical_roots={root,*aliases};proofs.extend(alias_proofs)
        if parameter_definition:proofs.append({'basis':'LITERAL_M_PARAMETERS',**parameter_definition})
        for a in assets:
            if a.get('parent_id')not in physical_roots or a['kind'] not in ('SqlObject','WarehouseTable','LakehouseTable'):continue
            meta=a.get('metadata',{});name=meta.get('name',a.get('name',''));schema=meta.get('schema_name','dbo')
            if '.' in name:schema,name=name.split('.',1)
            if schema==literal['schema'] and name==literal['table']:matches.append(a)
        if len(matches)!=1 or not by_asset.get(matches[0]['id']):continue
        physical=matches[0];bindings=[]
        for column in assets:
            if column['kind']!='SemanticColumn' or column.get('parent_id')!=identity or column.get('metadata',{}).get('expression'):continue
            name=column.get('metadata',{}).get('sourceColumn')
            targets=[a for a in assets if a.get('parent_id')==physical['id'] and a['kind'] in ('SqlColumn','WarehouseColumn','LakehouseColumn') and a['name']==name]
            if name and len(targets)==1:bindings.append({'semantic_column':column['id'],'physical_column':targets[0]['id'],'basis':'EXACT_IMPORT_SOURCE_COLUMN'})
        result.append({'confidence':'DECLARED','semantic_table':identity,'physical_table':physical['id'],
            'graph_nodes':by_asset[physical['id']],'column_bindings':bindings,'partition_source':source,
            'partition_hash':digest(parts[0]),'native_ownership':proofs,
            'qualification':'Literal Import declaration only. Filter equivalence, freshness and value agreement are not certified.'})
    return result
