"""Small catalog-bound access probes. Never construct a ticket calculation."""


def table_query(route,obj):
    if route['dialect']=='DAX':
        columns=[a for a in route['objects'] if a.get('kind')=='SemanticColumn' and a.get('parent_id')==obj['id']]
        if not columns:raise ValueError('ONBOARDING_PROBE_COLUMN_REQUIRED')
        table="'"+obj['name'].replace("'","''")+"'"
        column='['+columns[0]['name'].replace(']',']]')+']'
        return 'EVALUATE TOPN(1,SELECTCOLUMNS('+table+',"probe",'+table+column+'))'
    meta=obj['metadata'];columns=meta.get('columns',[])
    if not columns:raise ValueError('ONBOARDING_PROBE_COLUMN_REQUIRED')
    quote=lambda value:'['+value.replace(']',']]')+']'
    return 'SELECT TOP 1 '+quote(columns[0]['name'])+' FROM '+quote(meta['schema_name'])+'.'+quote(meta['name'])
