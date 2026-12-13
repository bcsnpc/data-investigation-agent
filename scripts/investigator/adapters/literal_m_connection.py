"""Resolve a small, non-executing subset of M connection declarations."""
import re

NAME=r'[A-Za-z_][A-Za-z_0-9]*'
STRING=r'"(?:[^"\r\n]|"")*"'


def connection(expressions, name):
    """Accept literals, literal parameter references and Sql.Database only.

    This does not evaluate M, open a connection or accept native query options.
    Unknown syntax, duplicate names and cycles remain unresolved.
    """
    if not isinstance(name,str) or not isinstance(expressions,list) or len(expressions)>1000:return None
    by_name={}
    for value in expressions:
        if not isinstance(value,dict)or not isinstance(value.get('name'),str):return None
        key=value.get('name')
        if key in by_name:return None
        by_name[key]=value
    used=[]
    def text(value):
        value='\n'.join(value) if isinstance(value,list) and all(isinstance(x,str)for x in value)else value
        return value if isinstance(value,str) and len(value)<=100000 else None
    def literal(token,stack):
        token=token.strip()
        if re.fullmatch(STRING,token):return token[1:-1].replace('""','"')
        if not re.fullmatch(NAME,token) or token in stack or len(stack)>20:return None
        value=by_name.get(token,{})
        if value.get('kind','m')!='m':return None
        raw=text(value.get('expression'))
        if raw is None:return None
        # Power Query parameter annotations are data, never executable M.
        annotation=r'\s+meta\s*\[\s*(?:IsParameterQuery\s*=\s*true|Type\s*=\s*"Text"|IsParameterQueryRequired\s*=\s*(?:true|false))(?:\s*,\s*(?:IsParameterQuery\s*=\s*true|Type\s*=\s*"Text"|IsParameterQueryRequired\s*=\s*(?:true|false)))*\s*\]\s*'
        raw=re.sub(annotation,'',raw).strip()
        result=literal(raw,stack|{token})
        if result is not None:used.append(token)
        return result
    expression=by_name.get(name,{})
    if expression.get('kind','m')!='m':return None
    raw=text(expression.get('expression'))
    if raw is None:return None
    alias=re.fullmatch(r'\s*let\s+('+NAME+r')\s*=\s*(.*?)\s+in\s+\1\s*',raw,re.S)
    if alias:raw=alias[2]
    argument='(?:'+STRING+'|'+NAME+')'
    match=re.fullmatch(r'\s*Sql\.Database\(\s*('+argument+r')\s*,\s*('+argument+r')\s*(?:,\s*\[\s*CreateNavigationProperties\s*=\s*false\s*\])?\s*\)\s*',raw)
    if not match:return None
    server=literal(match[1],{name});database=literal(match[2],{name})
    if not server or not database:return None
    return {'server':server,'database':database,'parameters':sorted(set(used))}


def navigation(expressions, raw):
    """Two-step SQL navigation, with the same literal-only parameter rules."""
    if not isinstance(expressions,list)or any(not isinstance(e,dict)for e in expressions):return None
    if isinstance(raw,list)and all(isinstance(s,str)for s in raw):raw='\n'.join(raw)
    if not isinstance(raw,str) or len(raw)>100000:return None
    pattern=(r'\s*let\s+('+NAME+r')\s*=\s*(Sql\.Database\([^\r\n]+?\))\s*,\s*('
             +NAME+r')\s*=\s*\1\s*\{\s*\[\s*Schema\s*=\s*('+STRING+
             r')\s*,\s*Item\s*=\s*('+STRING+r')\s*\]\s*\}\s*\[Data\]\s+in\s+\3\s*')
    match=re.fullmatch(pattern,raw)
    if not match:return None
    if any(e.get('name')=='_partition_connection'for e in expressions):return None
    value=connection([*expressions,{'name':'_partition_connection','kind':'m','expression':match[2]}],
                     '_partition_connection')
    if not value:return None
    return {**value,'schema':match[4][1:-1].replace('""','"'),'table':match[5][1:-1].replace('""','"')}


def warehouse_sql_catalogs(index, root, server, configuration):
    """Exact immutable native item -> native catalog name -> installed SQL URI."""
    container=index.get(root,{})
    if container.get('kind')!='Warehouse':return set(),[]
    siblings=[a for a in index.values()if a['kind']=='Warehouse'
              and a.get('parent_id')==container.get('parent_id')and a['name']==container['name']]
    if len(siblings)!=1:return set(),[]
    from .sql_connections import entries,root as sql_root
    roots=set();proof=[]
    for configured in entries(configuration).values():
        if configured['server']!=server or configured['database']!=container['name']:continue
        address=sql_root(configured);database=index.get(address,{})
        if database.get('kind')!='SqlDatabase':continue
        roots.add(address)
        proof.append({'basis':'EXACT_NATIVE_WAREHOUSE_SQL_CATALOG','warehouse_asset':root,
            'warehouse_hash':container['content_hash'],'sql_database_asset':address,
            'sql_database_hash':database['content_hash']})
    return roots,proof
