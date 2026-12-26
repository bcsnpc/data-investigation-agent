"""Compile candidate quantities from retained native definitions, never values.

Reuses the declared-context compiler, including page, visual and saved slicer
restrictions. Unknown interactive state or an unaddressed matrix is not an
unfiltered fallback.
"""
from copy import deepcopy
import json
import re
from urllib.parse import unquote
from ..estate_graph_contract import digest


class FilterColumnNeedsInput(ValueError):
    def __init__(self,field,choices):
        super().__init__('CANDIDATE_FILTER_COLUMN_AMBIGUOUS' if choices else 'CANDIDATE_FILTER_COLUMN_NOT_BOUND')
        self.field,self.choices=field,choices


def column_labels(column):
    """Only aliases actually retained in the semantic definition."""
    labels={column['name']}
    metadata=column.get('metadata',{})
    for key in ('displayName','display_name','caption','synonyms'):
        value=metadata.get(key)
        if isinstance(value,str):labels.add(value)
        elif isinstance(value,list):labels.update(v for v in value if isinstance(v,str))
    return {v.casefold() for v in labels if v}


def translated_labels(model,column,tables):
    """Culture captions and accepted linguistic terms keep explicit bindings."""
    from ..model_context import assets
    result=set()
    for part in assets(model['context']):
        if part['kind']!='DefinitionPart' or part['name']!='model.bim':continue
        definition=json.loads(part.get('metadata',{}).get('content','{}')).get('model',{})
        for culture in definition.get('cultures',[]):
            linguistic=culture.get('linguisticMetadata',{})
            if isinstance(linguistic,dict):
                linguistic=(linguistic.get('content',linguistic) if str(linguistic.get('contentType','json')).casefold()=='json' else {})
            if isinstance(linguistic,str):
                try:linguistic=json.loads(linguistic)
                except json.JSONDecodeError:linguistic={}
            if isinstance(linguistic,dict):
                entities=linguistic.get('Entities',{})
                for entity in entities.values() if isinstance(entities,dict) else ():
                    if not isinstance(entity,dict) or entity.get('State') in ('Deleted','Suggested'):continue
                    declared=entity.get('Definition',{})
                    binding=entity.get('Binding',declared.get('Binding',{}) if isinstance(declared,dict) else {})
                    if binding!={'ConceptualEntity':tables.get(column.get('parent_id')),
                                 'ConceptualProperty':column['name']}:continue
                    declared_terms=entity.get('Terms',[])
                    for terms in declared_terms if isinstance(declared_terms,list) else ():
                        if not isinstance(terms,dict):continue
                        for term,properties in terms.items():
                            if isinstance(properties,dict) and properties.get('State') not in ('Deleted','Suggested'):
                                result.add(term.casefold())
            for translation in culture.get('translations',[]):
                obj=translation.get('object',{})
                if (obj.get('table')==tables.get(column.get('parent_id')) and obj.get('column')==column['name']
                        and translation.get('property')=='Caption' and isinstance(translation.get('value'),str)):
                    result.add(translation['value'].casefold())
    return result


def filter_column(model,field,target):
    """Bind a ticket label to the selected page's native slicer or exact column.

    Values are never translated or looked up. An ambiguous label stays a choice;
    same-named fact columns or slicers on other pages cannot replace it.
    """
    from .report_predicates import member
    from ..model_context import assets
    columns=[a for a in assets(model['context']) if a['kind']=='SemanticColumn']
    direct=[a for a in columns if a['id']==field]
    if len(direct)==1:return direct[0]['id']
    tables={a['id']:a['name'] for a in assets(model['context']) if a['kind']=='SemanticTable'}
    named=[];labels=[]
    for report in model['context']['reports']:
        parts=report['report_definitions']
        chosen=next((p for p in parts if p['id']==target),None)
        if not chosen:continue
        page=chosen['name'].split('/visuals/',1)[0]+'/visuals/'
        for part in parts:
            if not part['name'].startswith(page) or not part['name'].endswith('/visual.json'):continue
            doc=json.loads(part['metadata']['content']);visual=doc.get('visual',{})
            title=visual.get('visualContainerObjects',doc.get('visualContainerObjects',{})).get('title',[])
            label=next((t.get('properties',{}).get('text',{}).get('expr',{}).get('Literal',{}).get('Value','').strip("'") for t in title),'')
            states=visual.get('query',{}).get('queryState',{})
            projections=[p for state in states.values() if isinstance(state,dict)
                         for p in state.get('projections',[])]
            for projection in projections:
                try:column=member(model,projection['field'],'Column')
                except (ValueError,KeyError):continue
                aliases=column_labels(column)|translated_labels(model,column,tables)
                aliases.update(str(projection[k]).casefold() for k in ('displayName','caption')
                               if isinstance(projection.get(k),str))
                slicer=visual.get('visualType')=='slicer' and len(projections)==1
                if slicer and label:aliases.add(label.casefold())
                labels.append((label,column))
                words=lambda value:set(re.findall(r'\w+',value.replace('_',' ').casefold()))
                if field.casefold() in aliases or (slicer and words(field) and words(field)<=words(label)):
                    named.append(column)
    if not named:
        named=[a for a in columns if not a.get('metadata',{}).get('isHidden') and
               field.casefold() in column_labels(a)|translated_labels(model,a,tables)|{(tables.get(a['parent_id'],'')+'.'+a['name']).casefold()}]
    unique={a['id']:a for a in named}
    if len(unique)==1:return next(iter(unique))
    candidates=unique or {a['id']:a for _,a in labels}
    choices=[{'id':a['id'],'name':tables.get(a['parent_id'],'')+'.'+a['name']} for a in candidates.values()]
    raise FilterColumnNeedsInput(field,choices)


def compile_scope(model, measure_id, target_id, filters=(), *, total=False, ticket_scope=False):
    from . import report_predicates as predicates
    from .report_cells import roles, addresses
    from .ticket_scope_filters import compose
    report=next((r for r in model['context']['reports']
                 if any(p['id']==target_id for p in r['report_definitions'])),None)
    if report is None:raise ValueError('CANDIDATE_VISUAL_DEFINITION_ABSENT')
    declaration=predicates._extract(model,measure_id,{'report_binding':{'report_id':report['report']['id']}},target_id,
                                   ticket_scope=ticket_scope)
    if any(e['disposition']=='UNSUPPORTED'for e in declaration['inventory']['entries']):
        raise ValueError('CANDIDATE_DECLARED_SCOPE_UNSUPPORTED')
    restrictions=compose([*declaration['restrictions'],*filters])
    document=predicates._document(model,target_id)
    columns,_=roles(model,document)
    mode='TOTAL'if columns and total else'KEYED'if columns else'UNGROUPED'
    scope={'target_visual':{'target_id':target_id,'measure_id':measure_id,'mode':mode},
           'filters':[{'column_id':r['field_id'],'operator':r['operator'].lower(),'values':r['values']}for r in restrictions]}
    cells=addresses(model,document,target_id,measure_id,scope)
    if len(cells)!=1:raise ValueError('CANDIDATE_CELL_NOT_UNIQUE')
    return {'query':predicates.quantity_query(model,measure_id,restrictions),
            'scope_evidence':{'kind':'RETAINED_DECLARED_CONTEXT_NOT_INTERACTIVE_STATE',
                 'inventory':declaration['inventory'],'restrictions':restrictions,
                 'cell':cells[0],'definition_evidence':declaration['evidence']}}


def plan(native,catalog,target,proposal,*,measure_id=None,total=False):
    """Resolve native addresses and compile exactly one candidate context."""
    from .estate_graph_static import StaticGraph
    from types import SimpleNamespace
    node=catalog.nodes[target];kind=node['kind'];details=proposal.get('details')or{}
    if any(details.get(k)for k in ('record','users','roles')):
        raise ValueError('CANDIDATE_STATED_SCOPE_NOT_COMPILED')
    relative=any(isinstance(f.get('value'),dict) and 'relative_date' in f['value'] for f in details.get('filters',[]))
    if re.search(r'\b(?:clicked|bookmark|highlighted|selected row)\b',proposal.get('description',''),re.I):
        raise ValueError('CANDIDATE_INTERACTIVE_OR_RELATIVE_SCOPE_UNESTABLISHED')
    if not (relative or details.get('date_range')) and re.search(r'\b(?:yesterday|last week|last month|this month)\b',proposal.get('description',''),re.I):
        raise ValueError('CANDIDATE_RELATIVE_DATE_REQUIRES_EXACT_DATES_OR_SAVED_ANCHOR')
    reports=catalog.reports_for(target)
    if kind=='REPORT':reports=[{'id':target}]
    if len(reports)!=1:raise ValueError('CANDIDATE_REPORT_PARENT_NOT_UNIQUE')
    report_node=reports[0]['id'];report_id=catalog.nodes[report_node].get('properties',{}).get('asset_id')
    if report_id not in native.assets:raise ValueError('CANDIDATE_NATIVE_REPORT_ABSENT')
    model_id=StaticGraph.model_for_report(SimpleNamespace(assets=native.assets),report_id)
    if not model_id:raise ValueError('CANDIDATE_EXPLICIT_MODEL_BINDING_ABSENT')
    routes=[k for k,r in native.routes.items()if r['dialect']=='DAX'and r['container']==model_id]
    if len(routes)!=1:raise ValueError('CANDIDATE_MODEL_ROUTE_NOT_UNIQUE')
    pages=([{'id':target}]if kind=='PAGE'else
           [{'id':proposal['page']}]if proposal.get('page')else catalog.pages(report_node))
    if kind=='VISUAL':
        pages=[p for p in catalog.pages(report_node)if any(v['id']==target for v in catalog.visuals(report_node,p['id']))]
    visuals=[(p['id'],v)for p in pages for v in catalog.visuals(report_node,p['id'])if kind!='VISUAL'or v['id']==target]
    named=details.get('measure')or proposal.get('measure')
    if named in catalog.nodes:named=catalog.nodes[named]['label']
    metrics={r['id']for r in catalog.measure_matches(proposal.get('description',''))}
    if measure_id is not None:
        if catalog.nodes.get(measure_id,{}).get('kind')!='MEASURE':raise ValueError('CANDIDATE_EXPLICIT_MEASURE_NOT_IN_CATALOG')
        metrics={measure_id}
    possibilities=[(p,v,m)for p,v in visuals for m in v.get('measures',[])
                   if m['id']in metrics and (not named or m['name'].casefold()==str(named).casefold())]
    if len(possibilities)!=1:raise ValueError('CANDIDATE_VISUAL_CALCULATION_NOT_UNIQUE')
    page,visual,measure=possibilities[0]
    measure_id=catalog.nodes[measure['id']].get('properties',{}).get('asset_id')
    visual_asset=catalog.nodes[visual['id']].get('properties',{}).get('asset_id','')
    if '/visual/'not in visual_asset:raise ValueError('CANDIDATE_NATIVE_VISUAL_ADDRESS_ABSENT')
    path=unquote(visual_asset.split('/visual/',1)[1])
    parts=[a for a in native.assets.values()if a['kind']=='DefinitionPart'and a['parent_id']==report_id]
    targets=[a for a in parts if a['name']==path]
    if len(targets)!=1:raise ValueError('CANDIDATE_EXACT_DEFINITION_PART_ABSENT')
    selected={model_id}
    while True:
        children={a['id']for a in native.assets.values()if a['parent_id']in selected}
        if children<=selected:break
        selected|=children
    assets=[native.assets[i]for i in sorted(selected)]
    context={'model_assets':assets,'reports':[{'report':native.assets[report_id],'model_id':model_id,
        'binding_status':'RESOLVED_EXPLICIT_ID','gaps':[],'report_definitions':parts}]}
    context_id=digest(context);context['id']=context_id
    workspace,model=model_id.removeprefix('fabric://').split('/')
    pinned={'id':model_id,'workspace':workspace,'native_id':model,'revision':0,'context_id':context_id,'context':context}
    filters=[]
    for f in details.get('filters',[]):
        column=catalog.nodes.get(f['field'],{}).get('properties',{}).get('asset_id',f['field'])
        column=filter_column(pinned,column,targets[0]['id'])
        from .ticket_scope_filters import predicate
        filters.append(predicate(column,f['value'],calendar=(
            next(a for a in assets if a['id']==column).get('metadata',{}).get('dataType','').lower() in ('date','datetime'))))
    if details.get('date_range'):
        from .ticket_scope_filters import date_column,predicate
        filters.append(predicate(date_column(pinned,targets[0]['id']),details['date_range'],calendar=True))
    if details.get('approximate_date'):
        from datetime import date
        from .ticket_scope_filters import date_column,predicate
        try:day=date.fromisoformat(details['approximate_date']).isoformat()
        except ValueError:raise ValueError('CANDIDATE_RELATIVE_DATE_REQUIRES_EXACT_DATES_OR_SAVED_ANCHOR') from None
        filters.append(predicate(date_column(pinned,targets[0]['id']),{'from':day,'to':day},calendar=True))
    compiled=compile_scope(pinned,measure_id,targets[0]['id'],filters,
                           total=total or bool(re.search(r'\b(?:grand total|total row|total cell|matrix total)\b',proposal.get('description',''),re.I)),
                           ticket_scope='filters' in details)
    # Route preparation needs the compiled measure and predicate members, not
    # the visual's graph ID. Bind against the same model, then expose only
    # graph nodes belonging to those exact native references.
    from ..query_dax import compile_query
    bound=compile_query(compiled['query'],native.routes[routes[0]]['objects'],max_rows=250)
    reference_nodes=sorted({n for asset in bound['asset_ids'] for n in native.object_nodes(asset)})
    if not reference_nodes:raise ValueError('CANDIDATE_COMPILED_REFERENCES_NOT_IN_GRAPH')
    intake={k:deepcopy(v)for k,v in proposal.items()if k not in ('table','measure','report','page','visual')}
    intake.update(report=report_node,page=page,visual=visual['id'])
    return {**compiled,'layer':routes[0],'reference_nodes':reference_nodes,'intake':intake,
            'scope':'EXACT_RETAINED_REPORT_PAGE_VISUAL_SLICER_AND_STATED_FILTERS'}
