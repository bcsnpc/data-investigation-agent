"""Small initial name index; full catalog lookup remains available on demand."""
from copy import deepcopy


def filter_columns(catalog,text):
    """Native semantic names for filter extraction; no query rows or values."""
    from .intake_candidates import explicit_names
    explicit=explicit_names(catalog,text)
    prefixes=set()
    if explicit.get('report'):
        for page in catalog.pages(explicit['report']):
            for visual in catalog.visuals(explicit['report'],page['id']):
                for measure in visual.get('measures',[]):
                    asset=catalog.nodes[measure['id']].get('properties',{}).get('asset_id','')
                    if '/table/' in asset:prefixes.add(asset.split('/table/',1)[0]+'/')
    result=[]
    for node in catalog.nodes.values():
        props=node.get('properties',{})
        if node.get('kind') not in ('COLUMN','CALCULATED_COLUMN') or props.get('native_kind')!='SemanticColumn' or props.get('hidden'):
            continue
        if prefixes and not any(props.get('asset_id','').startswith(p) for p in prefixes):continue
        parents=[catalog.nodes[e['source']] for e in catalog.edges
            if e['target']==node['id'] and e['source'] in catalog.nodes and e['kind']=='CONTAINS']
        result.append({'id':node['id'],'name':node['label'],
                       'table':next((p['label'] for p in parents if p['kind']=='TABLE'),None),
                       'slicer_bindings':deepcopy(props.get('filter_bindings',[]))})
    return result


def project(catalog,text):
    from .intake_candidates import explicit_names
    explicit=explicit_names(catalog,text)
    reports=([{'id':explicit['report']}]if explicit.get('report')else catalog.report_matches(text))
    selected={r['id']for r in reports[:3]}|set(explicit.values())
    for report in reports[:3]:
        pages=catalog.pages(report['id'])
        if explicit.get('page'):pages=[p for p in pages if p['id']==explicit['page']]
        for page in pages:
            selected.add(page['id'])
            visuals=catalog.visuals(report['id'],page['id'])
            if explicit.get('visual'):visuals=[v for v in visuals if v['id']==explicit['visual']]
            for visual in visuals:
                selected.add(visual['id']);selected.update(m['id']for m in visual.get('measures',[]))
    for kind in ('MEASURE','TABLE','PIPELINE','COPY_ACTIVITY','NOTEBOOK'):
        selected.update(r['id']for r in catalog.ranked(text,kind)[:3]if r['score']>=.86)
    selected.update(r['id']for r in catalog.sources())
    nodes=[{k:deepcopy(n[k])for k in ('id','kind','label','enrichment')if k in n}
           for n in catalog.nodes.values()if n['id']in selected]
    return {'candidate_names':nodes,'filter_columns':filter_columns(catalog,text),'containment':[deepcopy(e)for e in catalog.edges if e['source']in selected and e['target']in selected],
        'report_index':catalog.reports(),'candidate_reports_exhaustive':len(reports)<=3,
        'lookup':'Use lookup_intake_catalog for full retained names/containment. Shortlists never prove uniqueness.'}
