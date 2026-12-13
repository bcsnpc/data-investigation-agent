"""Table dependencies of retained native INSERT SELECT declarations.

No procedure is executed. These edges establish neither execution nor column
mapping, filter equivalence, snapshot alignment or the cause of a discrepancy.
"""
import sqlglot
from sqlglot import exp


def attach(graph):
    assets=graph.assets
    def resolve(database,table,default_schema):
        if not isinstance(table,exp.Table):return None
        schema_name=table.db or default_schema
        if not schema_name or table.catalog and not table.db:return None
        root=database
        if table.catalog:
            if not database.startswith('sql://'):return None
            server=database.removeprefix('sql://').split('/',1)[0]
            root='sql://'+server+'/'+table.catalog
            if assets.get(root,{}).get('kind')!='SqlDatabase':return None
        matches=[]
        for asset in assets.values():
            if asset['kind']!='SqlObject'or asset.get('parent_id')!=root:continue
            meta=asset.get('metadata',{})
            if meta.get('type_desc')not in (None,'USER_TABLE','VIEW'):continue
            name=meta.get('name',asset['name']);schema=meta.get('schema_name')
            if '.'in name:schema,name=name.split('.',1)
            if name==table.name and asset['id']in graph.by_asset:
                if not table.db and schema!=schema_name:return None
                if schema==schema_name:matches.append(asset['id'])
        return matches[0]if len(matches)==1 else None
    for asset in assets.values():
        if asset['kind']!='NativeSqlModuleMetadata':continue
        database=asset.get('parent_id');content=asset.get('metadata',{}).get('content')
        if assets.get(database,{}).get('kind')!='SqlDatabase'or not isinstance(content,str)or len(content)>100000:continue
        try:trees=sqlglot.parse(content,read='tsql')
        except (sqlglot.errors.ParseError,sqlglot.errors.TokenError):continue
        if len(trees)!=1 or not isinstance(trees[0],exp.Create)or trees[0].kind!='PROCEDURE':continue
        module=trees[0]
        if not isinstance(module.this,exp.StoredProcedure)or module.this.expressions:continue
        declaration=module.this.this
        if not isinstance(declaration,exp.Table)or not declaration.db or declaration.catalog:continue
        for number,insert in enumerate(module.find_all(exp.Insert)):
            target=insert.this.this if isinstance(insert.this,exp.Schema)else insert.this
            output=resolve(database,target,declaration.db);query=insert.expression
            if output is None or not isinstance(query,exp.Select):continue
            # Dynamic SQL and CTE/name resolution need a separate interpreter.
            if query.args.get('with_')or query.find(exp.Command):continue
            tables=list(query.find_all(exp.Table))
            inputs=[resolve(database,table,declaration.db)for table in tables]
            if not inputs or any(value is None for value in inputs):continue
            expression=insert.sql(dialect='tsql')
            if len(expression.encode())>16000:continue
            proof=graph.proof(asset,content,span={'kind':'TEXT','start':0,'end':len(content)})
            step=graph.add('QUERY_STEP','Native INSERT SELECT declaration',[asset['id'],'insert',number],proof,
                {'language':'TSQL','expression':expression,
                 'basis':'RETAINED_NATIVE_INSERT_SELECT','execution_established':False,
                 'column_mapping':'NOT_ESTABLISHED'})
            graph.link('DERIVED_IN_STEP',graph.by_asset[output],step,proof,
                       properties={'execution_established':False})
            for source in sorted(set(inputs)):
                graph.link('COMPUTED_FROM',step,graph.by_asset[source],proof,
                           properties={'execution_established':False,'column_mapping':'NOT_ESTABLISHED'})
