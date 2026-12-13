"""Connectivity qualification of native visual bindings, never ticket quantities.

Reproduction restrictions remain the ticket compiler's responsibility. A saved
scope limitation is an explicit exception; it never turns a probe into evidence
for a user's filtered number.
"""
import json
from .estate_graph_contract import digest


def plans(native,catalog,target):
    from .adapters.estate_graph_static import StaticGraph
    from .adapters.report_predicates import member
    from .query_dax import compile_query
    from types import SimpleNamespace
    reports=catalog.reports_for(target)
    if len(reports)!=1:raise ValueError('ONBOARDING_VISUAL_REPORT_NOT_UNIQUE')
    report_node=reports[0]['id'];report_id=catalog.nodes[report_node]['properties']['asset_id']
    asset_id=catalog.nodes[target]['properties']['asset_id']
    from urllib.parse import unquote
    path=unquote(asset_id.split('/visual/',1)[1])
    parts=[a for a in native.assets.values() if a['kind']=='DefinitionPart' and a['parent_id']==report_id]
    part=next((a for a in parts if a['name']==path),None)
    if part is None:raise ValueError('ONBOARDING_VISUAL_DEFINITION_MISSING')
    doc=json.loads(part['metadata']['content']);visual=doc.get('visual',{})
    if visual.get('visualType') in ('textbox','shape','image','actionButton') and not visual.get('query'):
        return [{'non_data':True,'exception':{'visual':target,'reason':'STATIC_PRESENTATION_VISUAL','classification':'NON_BLOCKING','acceptance_reason':'Native definition has no data binding; no source layer is required.'}}]
    model_id=StaticGraph.model_for_report(SimpleNamespace(assets=native.assets),report_id)
    if not model_id:raise ValueError('CANDIDATE_EXPLICIT_MODEL_BINDING_ABSENT')
    selected={model_id}
    while True:
        children={a['id'] for a in native.assets.values() if a['parent_id'] in selected}
        if children<=selected:break
        selected|=children
    context={'model_assets':[native.assets[i] for i in sorted(selected)]}
    fields=[]
    for state in visual.get('query',{}).get('queryState',{}).values():
        for projection in state.get('projections',[]):
            field=projection.get('field',{})
            if set(field) not in ({'Column'},{'Measure'}):raise ValueError('ONBOARDING_PROJECTION_NOT_RESOLVED')
            fields.append(member({'context':context},field,next(iter(field))))
    if not fields:raise ValueError('ONBOARDING_DATA_VISUAL_BINDINGS_MISSING')
    routes=[i for i,r in native.routes.items() if r['dialect']=='DAX' and r['container']==model_id]
    if len(routes)!=1:raise ValueError('CANDIDATE_MODEL_ROUTE_NOT_UNIQUE')
    route=native.routes[routes[0]]
    fields=list({a['id']:a for a in fields}.values())
    columns=[];measures=[]
    for index,asset in enumerate(fields):
        if asset['kind']=='Measure':
            measures += ['"probe'+str(index)+'"','['+asset['name'].replace(']',']]')+']']
        else:
            table=native.assets[asset['parent_id']]['name']
            columns.append("'"+table.replace("'","''")+"'["+asset['name'].replace(']',']]')+']')
    if columns:
        expression='SUMMARIZECOLUMNS('+','.join(columns+measures)+')'
        query='EVALUATE TOPN(1,'+expression+','+','.join(c+',ASC' for c in columns)+')'
    else:
        query='EVALUATE ROW('+','.join(measures)+')'
    bound=compile_query(query,route['objects'],max_rows=1)
    references=sorted({n for aid in bound['asset_ids'] for n in native.object_nodes(aid)})
    if not references:raise ValueError('CANDIDATE_COMPILED_REFERENCES_NOT_IN_GRAPH')
    if any(not native.object_nodes(asset['id']) for asset in fields):
        raise ValueError('ONBOARDING_BINDING_NOT_IN_GRAPH')
    return [{'layer':routes[0],'query':query,'reference_nodes':references,'intake':{'visual':target},
        'probe_scope':'CONNECTIVITY_ONLY','scope_evidence':{},'exception':{'visual':target,'reason':'CONNECTIVITY_NOT_FILTER_REPRODUCTION','classification':'NON_BLOCKING',
        'acceptance_reason':'Validated all bound projections together and layer access; this code-only probe is not a reconstruction of a ticket or live filter state.'}}]
