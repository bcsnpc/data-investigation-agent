"""Visual traversal through the same installed Factory and NativeCatalog as tickets."""
from copy import deepcopy
from .guided_intake import Catalog
from .investigative_queries import validate
from .onboarding_probes import table_query


def traverse(factory,native,manifest,probe,*,default_plan,read_reuse=None):
    catalog=Catalog(factory.graph.intake_catalog())
    visuals=[n for n in catalog.nodes.values() if n['kind'] in ('VISUAL','SLICER')]
    gaps=[];complete=0;checks=[];exceptions=[];probe_cache={}
    roles={row['asset_id']:row['role'] for row in manifest['layers']}
    assets=getattr(native,'assets',{}) if native is not None else {}
    def ancestors(identities):
        reached=set(identities);pending=list(reached)
        while pending:
            parent=assets.get(pending.pop(),{}).get('parent_id')
            if parent and parent not in reached:reached.add(parent);pending.append(parent)
        return reached
    def layer_for(identity):
        matches={roles[i] for i in ancestors({identity}) if i in roles}
        return next(iter(matches)) if len(matches)==1 else 'UNDECLARED'

    for visual in sorted(visuals,key=lambda n:n['id']):
        label=visual['id'];failed=False;probed_layers=set()
        try:
            if native is not None:
                native.opened.clear()
                factory.routes=deepcopy(factory.registry)
            # The native scope compiler must address saved report/page/visual/slicer filters.
            plan=default_plan(catalog,visual['id'])
            plans=plan if isinstance(plan,list) else [plan]
            if not plans:raise ValueError('TRAVERSAL_DEFAULT_PLANS_MISSING')
            for plan in plans:
                if plan.get('exception'):exceptions.append(plan['exception'])
                if plan.get('non_data'):continue
                reused=read_reuse(catalog,visual['id'],plan) if read_reuse else None
                if reused is not None:
                    from .adapters.onboarding_read_reuse import Proof
                    if not isinstance(reused,Proof) or reused.visual!=visual['id']:
                        raise ValueError('TRAVERSAL_READ_REUSE_PROOF_REQUIRED')
                path=factory.resolve_path(factory.target_path(plan['intake']))
                if path.get('truncated'):raise ValueError('TRAVERSAL_PATH_TRUNCATED')
                nodes={n['id'] for n in path['nodes']}
                routes=[i for i,r in factory.routes.items() if nodes.intersection(r['path_nodes'])]
                if not routes:raise ValueError('TRAVERSAL_QUERY_ROUTE_MISSING')
                reached={n.get('properties',{}).get('asset_id') for n in path['nodes']}
                # An estate may contain independent branches. A visual must
                # reach its actual source, not every unrelated declared layer.
                # Access to every configured layer is checked separately.
                declared_sources={row['asset_id']for row in manifest['layers']if row['role']=='APPLICATION'}
                source_routes=[i for i in routes if factory.routes[i].get('kind')=='SOURCE_SQL'
                               and (not declared_sources or declared_sources.intersection(
                                   ancestors(set(factory.routes[i].get('asset_ids',[]))|reached)))]
                source_nodes=[n for n in path['nodes'] if n.get('properties',{}).get('system_of_record')]
                literal_sources=[n for n in path['nodes'] if n.get('kind')=='SOURCE' and
                                 n.get('properties',{}).get('origin_kind') in ('NOTEBOOK_LITERAL','DAX_LITERAL') and
                                 n.get('provenance',{}).get('source')=='STATIC_DEFINITION']
                if literal_sources:
                    exceptions.append({'visual':label,'reason':'DECLARED_LITERAL_DEFINITION_ORIGIN',
                        'classification':'NON_BLOCKING','acceptance_reason':
                        'The retained definition declares a literal input. No upstream application copy or definition execution is claimed.'})
                if not source_routes and not source_nodes and not literal_sources:
                    gaps.append({'visual':label,'layer':'APPLICATION','reason':'TRAVERSAL_SOURCE_NOT_REACHED'});failed=True
                for identity in routes:
                    route=factory.prepare(identity,nodes)
                    if not route['objects']:raise ValueError('TRAVERSAL_EMPTY_QUERY_CATALOG')
                    if identity==plan['layer']:
                        bound=validate(plan['query'],route,rows=1)
                        if reused:
                            checks.append({'visual':label,'layer':'SEMANTIC','rows':None,
                                'scope':plan.get('probe_scope'),'validation':'allowed',
                                'execution':'REUSED_READABILITY_PROOF','receipt_hash':reused.receipt_hash,
                                'context_hash':reused.context_hash,'captured_visual':reused.captured_visual})
                            continue
                        key=(identity,repr(bound))
                        if key not in probe_cache:probe_cache[key]=probe(identity,bound,timeout_seconds=30)
                        result=probe_cache[key]
                        count=len(result.get('rows',[]))
                        checks.append({'visual':label,'layer':'SEMANTIC','rows':count,'scope':plan.get('probe_scope','SAVED_DEFAULT'),'validation':'allowed'})
                        if not count:exceptions.append({'visual':label,'layer':'SEMANTIC','reason':'BOUNDED_READ_ACCEPTED_EMPTY','classification':'NON_BLOCKING'})
                    else:
                        for obj in route['objects']:
                            meta=obj.get('metadata',{})
                            if 'schema_name' not in meta:continue
                            layer=layer_for(obj['id'])
                            # Access auditing checks every configured object. Qualification
                            # needs only one connectivity probe per known layer/visual.
                            layer_key=layer if layer!='UNDECLARED' else identity
                            if layer_key in probed_layers:continue
                            query=table_query(route,obj)
                            bound=validate(query,route,rows=1)
                            if reused:
                                probed_layers.add(layer_key)
                                checks.append({'visual':label,'layer':layer,'rows':None,
                                    'scope':'CONNECTIVITY_ONLY','validation':'allowed',
                                    'execution':'REUSED_READABILITY_PROOF','receipt_hash':reused.receipt_hash,
                                    'context_hash':reused.context_hash,'captured_visual':reused.captured_visual})
                                continue
                            key=(identity,repr(bound))
                            if key not in probe_cache:probe_cache[key]=probe(identity,bound,timeout_seconds=30)
                            result=probe_cache[key]
                            count=len(result.get('rows',[]));probed_layers.add(layer_key)
                            checks.append({'visual':label,'layer':layer_for(obj['id']),'rows':count,'scope':'CONNECTIVITY_ONLY','validation':'allowed'})
                            # This checks access, never claims a translated filter or aligned quantity.
                            # Missing cross-layer scope translation remains an explicit gap.
                            if not count:exceptions.append({'visual':label,'layer':layer_for(obj['id']),'reason':'BOUNDED_READ_ACCEPTED_EMPTY','classification':'NON_BLOCKING'})
                            if plan.get('scope_evidence',{}).get('restrictions'):
                                gaps.append({'visual':label,'layer':layer_for(obj['id']),'reason':'TRAVERSAL_LOWER_LAYER_DEFAULT_SCOPE_NOT_COMPILED'});failed=True
            if not failed:complete+=1
        except Exception as error:
            # Errors may contain sensitive endpoints/values. Keep a fixed code only.
            import re
            code=str(error)
            reason=code if re.fullmatch(r'[A-Z][A-Z0-9_]{1,100}',code) else 'TRAVERSAL_FAILED_'+type(error).__name__.upper()
            from .process_failure import capture
            failure={k:v for k,v in capture(error).items() if k in ('module','line','errno')}
            status=getattr(error,'code',getattr(error,'http_status',None))
            if type(status)is int and 100<=status<=599:failure['http_status']=status
            gaps.append({'visual':label,'layer':'TRAVERSAL','reason':reason,'failure':failure})
    return {'status':'PASS' if visuals and not gaps else 'FAIL',
            'exceptions':exceptions,'coverage':{'visuals':len(visuals),'fully_traversable':complete,'gaps':gaps},'probes':checks}
