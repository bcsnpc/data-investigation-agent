"""Parse and bind a bounded T-SQL SELECT; never execute unvalidated text.

SQLGlot owns syntax/CTE/alias qualification. An explicit AST allowlist is the
security boundary, not a keyword regex. Native SQL remains the calculation engine.
"""
from . import proposal_limits as limits

import re
from sqlglot import parse, exp
from sqlglot.errors import OptimizeError
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import traverse_scope

VERSION = 'bounded-tsql-v5'
NODES = set('Select From Table Identifier TableAlias Column Alias Star Where Group Having Order Ordered Limit Join With CTE Subquery Paren And Or Not EQ NEQ GT GTE LT LTE Is In Between Like ILike Add Sub Mul Div Mod Neg Literal Null Boolean Parameter Var Distinct Case If Cast TryCast DataType DataTypeParam Count Sum Avg Min Max Coalesce Nullif Abs Round Floor Ceil DateAdd DateDiff CurrentDate CurrentTimestamp Extract Window RowNumber Partition Offset Concat CurrentSchema'.split())
MAX_JOINS=4
MAX_SELECTS=8
NODES.update(('Upper','Lower','Trim','Left','Right','Length','Replace','Reverse','StrPosition'))
NODES.update(('JSONExtract','JSONExtractScalar','JSONPath','JSONPathRoot',
              'JSONPathKey','JSONPathSubscript','JSONPathWildcard'))


class QueryRejection(ValueError):
    def __init__(self, message, **feedback):
        super().__init__(message)
        self.feedback=feedback


def temporal_read(node, *, dialect='tsql'):
    from datetime import datetime
    if not isinstance(node.parent,exp.Table) or set(node.args)-{'this','kind','expression'}:return False
    kind=node.args.get('kind');value=node.args.get('expression')
    if dialect == 'spark' and node.args.get('this') == 'VERSION':
        return kind == 'AS OF' and isinstance(value, exp.Literal) and value.is_int and int(value.this) >= 0
    if node.args.get('this') != 'TIMESTAMP':return False
    if kind=='ALL':return value is None
    if kind == 'BETWEEN' and dialect == 'tsql':
        if not isinstance(value, exp.Tuple) or len(value.expressions) != 2:return False
        try:
            dates = [datetime.fromisoformat(v.this.replace('Z', '+00:00'))
                     for v in value.expressions if isinstance(v, exp.Literal) and v.is_string]
            return len(dates) == 2 and dates[0] <= dates[1]
        except (ValueError, TypeError):return False
    if kind!='AS OF':return False
    if isinstance(value,exp.Parameter):return isinstance(value.this,exp.Var)
    if not isinstance(value,exp.Literal)or not value.is_string:return False
    try:datetime.fromisoformat(value.this.replace('Z','+00:00'))
    except ValueError:return False
    return True


def capabilities():
    return {'tool':'bounded_sql','validator_version':VERSION,'mode':'READ_ONLY_SELECT',
            'supported_ast_nodes':sorted(NODES-{'Offset','Parameter'}),
            'max_joins':MAX_JOINS,'max_selects':MAX_SELECTS,'max_result_columns':16,'max_result_rows':250,
            'json_reads':{'functions':['JSON_VALUE','JSON_QUERY','ISJSON','OPENJSON'],
                          'table_shape':'CROSS APPLY with default key/value/type columns'},
            'prerequisites':['Approved USER_TABLE catalog','Retrieved exact source schemas','Isolated reader permission check'],
            'unsupported':['Views','Computed columns','External access','Recursive CTE','Writes'],
            'experiments':['Uniqueness and nulls','Composite grain','Functional dependency counterexamples',
                           'Join fanout and unmatched keys','Date ranges and observed freshness'],
            'limits':'TOP bounds output, not scan cost. A sample cannot prove global uniqueness or a business rule.'}


def json_read_nodes(tree):
    """The same narrow table-function shape is checked at compile and dispatch."""
    for node in tree.find_all(exp.OpenJSON):
        if node.expressions or not isinstance(node.parent,exp.Lateral):
            raise ValueError('OPENJSON default key/value/type columns required')
    laterals=list(tree.find_all(exp.Lateral))
    if laterals and all(isinstance(n.this,exp.OpenJSON) and n.args.get('cross_apply') is True
                        and not n.args.get('ordinality') and not n.args.get('view')
                        for n in laterals):
        return {'Lateral','OpenJSON'}
    return set()


def validate_ungrouped_projection(tree):
    """Catch mixed scalar/aggregate projections, not a replacement SQL engine."""
    for select in tree.find_all(exp.Select):
        if select.args.get('group') or any(n.find_ancestor(exp.Select) is select for n in select.find_all(exp.Window)):
            continue
        aggregates={id(n) for expression in select.expressions for n in expression.find_all(exp.AggFunc)
                    if n.find_ancestor(exp.Select) is select}
        if not aggregates:continue
        for expression in select.expressions:
            for column in expression.find_all(exp.Column):
                if column.find_ancestor(exp.Select) is not select:continue
                parent=column.parent;covered=False
                while parent is not None and parent is not select:
                    if id(parent) in aggregates:covered=True;break
                    parent=parent.parent
                if not covered:
                    raise ValueError('Aggregate SELECT without GROUP BY contains an unaggregated output column. Group that expression or aggregate the scalar summary field; no query executed.')


def compiled_identity(qualified):
    """Alpha-rename bound aliases; preserve every operator and expression.

    Scope binding comes from SQLGlot, not text substitution or equivalence rules.
    Source positions retain self-join roles. Output positions retain multiplicity.
    """
    tree=qualified.copy()
    scopes=list(traverse_scope(tree))
    ids={id(scope):i for i,scope in enumerate(scopes)}
    outputs={id(scope):{name:'read_column_'+str(i) for i,name in enumerate(scope.expression.named_selects)} for scope in scopes}
    aliases={id(scope):{name:'read_source_'+str(i) for i,name in enumerate(scope.sources)} for scope in scopes}
    # Resolve all original names before mutating source/output aliases.
    for scope in scopes:
        # SQLGlot excludes output-alias references from scope.columns. Bind
        # ORDER BY aliases separately before renaming projections.
        for column in scope.expression.find_all(exp.Column):
            if (column.find_ancestor(exp.Select) is scope.expression and not column.table
                    and column.name in outputs[id(scope)]):
                column.set('this',exp.to_identifier(outputs[id(scope)][column.name],quoted=True))
        for column in scope.columns:
            owner=scope
            while owner is not None and column.table not in owner.sources:
                owner=owner.parent
            if owner is None:continue
            source=owner.sources[column.table]
            if not isinstance(source,exp.Table):
                mapped=outputs[id(source)].get(column.name)
                if mapped:column.set('this',exp.to_identifier(mapped,quoted=True))
            column.set('table',exp.to_identifier(aliases[id(owner)][column.table],quoted=True))
    for scope in scopes:
        for name,(node,source) in scope.selected_sources.items():
            alias=aliases[id(scope)][name]
            if isinstance(node,exp.Table):
                if not isinstance(source,exp.Table):node.set('this',exp.to_identifier('read_cte_'+str(ids[id(source)]),quoted=True))
                node.set('alias',exp.TableAlias(this=exp.to_identifier(alias,quoted=True)))
            elif isinstance(node.parent,exp.Subquery):
                node.parent.set('alias',exp.TableAlias(this=exp.to_identifier(alias,quoted=True)))
        scope.expression.set('expressions',[
            exp.alias_(expression.unalias(),'read_column_'+str(i),quoted=True)
            for i,expression in enumerate(scope.expression.expressions)])
        if isinstance(scope.expression.parent,exp.CTE):
            scope.expression.parent.set('alias',exp.TableAlias(this=exp.to_identifier('read_cte_'+str(ids[id(scope)]),quoted=True)))
    return tree


def compile_query(query, objects, *, max_rows=limits.QUERY_ROWS, allow_views=False,
                  allow_computed=False,allow_set_operations=False,allow_temporal_all=False,allow_convert=False,
                  max_joins=MAX_JOINS,max_selects=MAX_SELECTS,literal_limit=200):
    if not isinstance(query,str) or not 1<=len(query)<=limits.QUERY_TEXT:raise ValueError('SQL text budget exceeded')
    if type(max_rows) is not int or not 1<=max_rows<=limits.QUERY_ROWS:raise ValueError('Invalid row budget')
    for name,value,upper in [('joins',max_joins,32),('selects',max_selects,32),('literal',literal_limit,4000)]:
        if type(value) is not int or not 1<=value<=upper:raise ValueError('Invalid SQL '+name+' bound')
    statements=parse(query,read='tsql')
    query_roots=(exp.Select,exp.Union,exp.Intersect,exp.Except) if allow_set_operations else (exp.Select,)
    if len(statements)!=1 or not isinstance(statements[0],query_roots):raise ValueError('One SELECT/CTE query required')
    tree=statements[0]
    if any(len(path.sql(dialect='tsql'))>literal_limit+2 for path in tree.find_all(exp.JSONPath)):
        raise ValueError('JSON path budget exceeded')
    # T-SQL N'...' is a data literal, not an executable function. Normalize
    # it into the existing bounded NVarChar parameter path before checking
    # nodes, lengths or parameter counts; never emit its text as SQL code.
    for literal in list(tree.find_all(exp.National)):
        if set(literal.args)!={'this'} or not isinstance(literal.this,str):
            raise ValueError('Unsupported national string literal')
        literal.replace(exp.Literal.string(literal.this))
    if len(list(tree.walk()))>1200:raise ValueError('SQL syntax budget exceeded')
    unsupported=sorted({type(n).__name__ for n in tree.walk()}-NODES)
    if allow_convert and 'Convert' in unsupported:unsupported.remove('Convert')
    if allow_set_operations:unsupported=[n for n in unsupported if n not in ('Union','Intersect','Except')]
    if allow_temporal_all and 'Version' in unsupported:
        if all(temporal_read(n) for n in tree.find_all(exp.Version)):unsupported.remove('Version')
    if allow_temporal_all and 'Tuple' in unsupported:
        if all(isinstance(n.parent, exp.Version) and temporal_read(n.parent)
               for n in tree.find_all(exp.Tuple)):unsupported.remove('Tuple')
    # OPENJSON reads only an expression bound to an approved source. Do not admit
    # other table functions, explicit WITH schemas or lateral operators.
    json_nodes=json_read_nodes(tree)
    unsupported=[n for n in unsupported if n not in json_nodes]
    # Explicit bounded read-only scalar primitives.
    # No arbitrary/user-defined function becomes executable through Anonymous.
    if 'Anonymous' in unsupported:
        functions=list(tree.find_all(exp.Anonymous))
        if all((n.name.upper() in ('DATALENGTH','ISJSON') and len(n.expressions)==1) or
               (n.name.upper()=='HASHBYTES' and len(n.expressions)==2 and
                isinstance(n.expressions[0],exp.Literal) and n.expressions[0].is_string and
                n.expressions[0].this=='SHA2_256') for n in functions):
            unsupported.remove('Anonymous')
    if 'Substring' in unsupported:unsupported.remove('Substring')
    if 'SHA2' in unsupported:
        if all(isinstance(n.args.get('length'),exp.Literal) and
               not n.args['length'].is_string and n.args['length'].this=='256'
               for n in tree.find_all(exp.SHA2)):
            unsupported.remove('SHA2')
    if unsupported:raise ValueError('Unsupported SQL syntax or function nodes: '+', '.join(unsupported[:8])+'. Remove these constructs or choose a supported diagnostic; no query executed.')
    if any(n.args.get('recursive') for n in tree.find_all(exp.With)):raise ValueError('Recursive CTE unsupported')
    joins=len(list(tree.find_all(exp.Join)));selects=len(list(tree.find_all(exp.Select)))
    if joins>max_joins or selects>max_selects:
        raise QueryRejection(f'Relational complexity budget exceeded: SELECT nodes {selects}/{max_selects}, joins {joins}/{max_joins}. Propose a smaller diagnostic; no query executed.',
                             reason_code='SQL_COMPLEXITY',measured={'selects':selects,'joins':joins},
                             caps={'selects':max_selects,'joins':max_joins})
    if any(n.args.get('offset') for n in tree.find_all(exp.Select)):raise ValueError('Offset is unsupported')
    if any(True for _ in tree.find_all(exp.Parameter)):raise ValueError('Use literal values; compiler parameterizes them')
    index={};schema={}
    for asset in objects:
        meta=asset['metadata'];key=(meta['schema_name'].casefold(),meta['name'].casefold())
        if key in index:raise ValueError('Ambiguous SQL catalog')
        index[key]=asset
        schema.setdefault(meta['schema_name'],{})[meta['name']]={c['name']:c['data_type'] for c in meta['columns'] if allow_computed or not c.get('computed_definition')}
    referenced=[];ambiguous=[]
    for scope in traverse_scope(tree):
        source_columns={}
        for name,source in scope.sources.items():
            if not isinstance(source,exp.Table):continue
            if source.catalog or not source.db or not isinstance(source.this,exp.Identifier):raise ValueError('Qualified approved schema/table required')
            asset=index.get((source.db.casefold(),source.name.casefold()))
            allowed_types={'USER_TABLE','VIEW'} if allow_views else {'USER_TABLE'}
            if asset is None or asset['metadata']['type_desc'] not in allowed_types:
                raise QueryRejection('SQL object unavailable or view dependencies not validated',
                                     reason_code='SQL_OBJECT_UNAVAILABLE',object_name=source.name,requested_schema=source.db)
            # Never allow hints, temporal/version modifiers or schema-qualified functions.
            fields={'this','db','catalog','alias'}|({'version'} if allow_temporal_all else set())
            if any(v for k,v in source.args.items() if k not in fields):raise ValueError('Unsupported table modifier')
            referenced.append(asset['id'])
            source_columns[name]={c['name'].casefold() for c in asset['metadata']['columns'] if allow_computed or not c.get('computed_definition')}
        for column in scope.columns:
            if column.table:continue
            aliases=[alias for alias,columns in source_columns.items() if column.name.casefold() in columns]
            if len(aliases)>1:
                hint=(column.name,tuple(aliases))
                if hint not in ambiguous:ambiguous.append(hint)
    if not referenced:raise ValueError('At least one approved source asset required')
    try:qualified=qualify(tree,dialect='tsql',schema=schema,validate_qualify_columns=True,identify=True)
    except OptimizeError as exc:
        if ambiguous:
            hints=[{'column':column,'candidate_aliases':list(aliases)} for column,aliases in ambiguous[:4]]
            raise ValueError('SQL binding rejected: ambiguous unqualified columns '+repr(hints)+
                             '. Choose the intended table alias in SELECT, GROUP BY and other references; the query was not executed.') from exc
        raise
    validate_ungrouped_projection(qualified)
    names=qualified.named_selects
    if not 1<=len(names)<=16 or len(set(n.casefold() for n in names))!=len(names) or any(not n or n=='*' or len(n)>128 for n in names):raise ValueError('Bounded uniquely named result columns required')
    # Outer TOP is a result limit, not a scan-cost guarantee. Reject caller TOP
    # modifiers; a smaller caller limit is preserved and labelled separately.
    limit=qualified.args.get('limit');requested=None
    if limit:
        value=limit.expression
        if not isinstance(value,exp.Literal) or not value.is_int or any(v for k,v in limit.args.items() if k!='expression'):
            raise ValueError('Constant TOP without modifiers required')
        requested=int(value.this)
        if requested<1:raise ValueError('Positive TOP required')
    effective=min(requested,max_rows+1) if requested else max_rows+1
    qualified.set('limit',exp.Limit(expression=exp.Literal.number(effective)))
    parameters=[];bindings={};literal_count=0
    for literal in list(qualified.find_all(exp.Literal)):
        # Structural integers in TOP/type precision are syntax, not data values.
        if isinstance(literal.parent,(exp.Limit,exp.DataTypeParam)) or (
                isinstance(literal.parent,exp.SHA2) and literal.arg_key=='length'):continue
        literal_count+=1
        if literal_count>60:raise ValueError('Parameter budget exceeded')
        if len(literal.this)>literal_limit:raise ValueError('Parameter value budget exceeded')
        # Repeated typed literals must bind identically, including in GROUP BY.
        # Keep text/integer/decimal distinct; do not normalize values or expressions.
        kind='text' if literal.is_string else 'decimal' if '.' in literal.this else 'integer'
        key=(kind,literal.this)
        if key not in bindings:
            bindings[key]='p'+str(len(parameters))
            parameters.append({'name':'@'+bindings[key],'value':literal.this})
        name=bindings[key]
        replacement=exp.Parameter(this=exp.Var(this=name))
        # NVarChar parameters preserve text; explicit casts preserve numeric
        # literal arithmetic instead of accidentally concatenating strings.
        if not literal.is_string:
            if not re.fullmatch(r'\d+(?:\.\d+)?',literal.this):raise ValueError('Unsupported numeric constant')
            replacement=exp.Cast(this=replacement,to=exp.DataType.build('DECIMAL(38,10)' if '.' in literal.this else 'BIGINT',dialect='tsql'))
        literal.replace(replacement)
    if len(parameters)>60:raise ValueError('Parameter budget exceeded')
    identity=compiled_identity(qualified)
    compiled_read=None if any(identity.find_all(exp.CurrentDate,exp.CurrentTimestamp)) else identity.sql(dialect='tsql',comments=False)
    return {'compiled_read':compiled_read,'query':qualified.sql(dialect='tsql',comments=False),'parameters':parameters,
            'asset_ids':sorted(set(referenced)),'result_columns':names,'max_rows':max_rows+1,
            'caller_limit':requested,'response_mode':'records','validator_version':VERSION,
            'limitation':'TOP limits results, not work scanned. Independent source read; no cross-system equivalence asserted.'}
