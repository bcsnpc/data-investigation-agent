"""Assemble guided cases from trusted installed ports, never ticket callbacks.

The installation owns graph-to-native route bindings, schemas, model/key/budget
factories and read-only collectors. A case only contributes IntakeRequest/1.
"""

from copy import deepcopy
from .ai_investigation import Investigator
from .investigative_queries import Queries
from .investigation_read_tools import ReadTools
from .investigator_checkpoint import SharedStore
from .planner_recording import _safe
from .estate_graph_contract import canonical,digest


class Factory:
    def __init__(self,*,state,graph,routes,native,context_for,triage_for,model_for,
                 reserve,persist,job_runs,refresh_history,security_definitions=None,
                 checkpoint_for=None,prepare_route=None,begin_case=None,candidate_details=None,screenshot_reader=None,declared_continuations=None,associated_nodes=None,definition_for=None,model_for_step=None,investigator_cascade=False,intake_queries=None,intake_origin_checker=None,candidate_query_for=None,confirm_target=None):
        self.state,self.graph,self.routes=state,graph,deepcopy(routes)
        self.native,self.context_for,self.triage_for,self.model_for=native,context_for,triage_for,model_for
        self.reserve,self.persist=reserve,persist
        self.prepare_route=prepare_route;self.begin_case=begin_case;self.candidate_details=candidate_details
        self.registry=deepcopy(routes)
        self.screenshot_reader=screenshot_reader
        self.model_for_step=model_for_step
        self.investigator_cascade=investigator_cascade
        self.intake_queries=intake_queries or (lambda case:[])
        self.intake_origin_checker=intake_origin_checker
        self.candidate_query_for=candidate_query_for
        self.confirm_target=confirm_target
        self.declared_continuations=declared_continuations
        self.associated_nodes=associated_nodes
        self.definition_for=definition_for
        self.job_runs,self.refresh_history,self.security=job_runs,refresh_history,security_definitions
        self.checkpoint_for=checkpoint_for or (lambda case_id:SharedStore(state,'ai-query:'+case_id,resume=True))
        for route in self.routes.values():
            if not route.get('path_nodes') or not set(route['path_nodes'])<=graph.allowed:
                raise ValueError('NATIVE_ROUTE_BINDING_OUTSIDE_ADMITTED_GRAPH')

    def check_text_origin(self,origin,intake,catalog):
        if self.intake_origin_checker:return self.intake_origin_checker(origin,intake,catalog)
        from .guided_text_resolver import Resolver
        return Resolver(catalog=catalog,model=None,record=lambda _:None).check(origin['text'],
            {'proposal':intake,'provenance':origin['provenance'],'figure_mentions':origin['figure_mentions']})

    def check_form_intake(self,request,catalog):
        from .form_candidate_admission import check
        from .guided_intake_candidates import probe_target
        def probe(target,proposal,queries):
            return probe_target(self,catalog,target,proposal,self.native,
                lambda event:self.persist('form-check:'+digest(request),event),queries)
        return check(request,catalog,probe=probe)

    def prepare(self, identity, nodes=None):
        if self.prepare_route:
            route=self.prepare_route(identity,nodes)
            if route['path_nodes']!=self.routes[identity]['path_nodes'] or set(route['asset_ids'])!=set(self.routes[identity]['asset_ids']):
                raise ValueError('NATIVE_SCHEMA_PREPARATION_CHANGED_BINDING')
            self.routes[identity]=deepcopy(route)
            if hasattr(self.native,'routes'):self.native.routes[identity]=deepcopy(route)
        return self.routes[identity]

    def prepare_declared_source_comparison(self,path,context,available,layers):
        """Activate an existing exact comparator, never invent a lineage edge."""
        source=context.get('system_of_record')
        if not isinstance(source,dict) or source.get('declared') is not True:return None
        source['admitted_in_case']=False
        if source.get('reachable') is not True:return None
        identity,asset=source.get('layer'),source.get('asset_id')
        def unavailable(reason):
            source.update(reachable=False,admission_reason=reason)
            if not isinstance(context.get('warnings'),list):context['warnings']=[]
            context['warnings'].append('Declared source comparison unavailable: '+reason)
        route=self.routes.get(identity)
        if not route or asset not in route.get('asset_ids',[]):
            unavailable('EXACT_REGISTERED_SOURCE_BINDING_MISSING');return None
        if identity in layers and any(a.get('id')==asset for a in layers[identity].get('objects',[])):
            source['admitted_in_case']=True;return None
        candidates=[n for n in self.graph.intake_catalog()['nodes']
                    if n.get('kind')in ('TABLE','VIEW') and isinstance(n.get('properties'),dict)
                    and n['properties'].get('asset_id')==asset]
        if len(candidates)!=1 or candidates[0]['id']not in self.graph.allowed or candidates[0]['id']not in route['path_nodes']:
            unavailable('EXACT_ADMITTED_SOURCE_NODE_NOT_UNIQUE');return None
        node=candidates[0]
        prepared=self.prepare(identity,{n['id']for n in path['nodes']}|{node['id']})
        if not any(a.get('id')==asset for a in prepared['objects']):
            unavailable('EXACT_SOURCE_SCHEMA_NOT_PREPARED');return None
        material={'dialect':prepared['dialect'],'objects':deepcopy(prepared['objects']),'label':prepared['label'],
                  **({'endpoint_evidence':deepcopy(prepared['endpoint_evidence'])}if prepared.get('endpoint_evidence')else{})}
        available[identity]=deepcopy(material);layers[identity]=deepcopy(material)
        source['admitted_in_case']=True
        context.setdefault('declared_source_comparisons',[]).append({'node':node['id'],'asset_id':asset,
            'layer':identity,'basis':'EXACT_INSTALLATION_SOURCE_AND_EXISTING_NATIVE_ROUTE',
            'lineage_established':False,'quantity_read_performed_by_activation':False})
        return deepcopy(node)

    def attach_native_ancestors(self,path):
        extra=self.associated_nodes(path) if self.associated_nodes else []
        if extra and not {n['id'] for n in extra}<=self.graph.allowed:raise ValueError('NATIVE_ANCESTOR_OUTSIDE_ADMITTED_GRAPH')
        existing={n['id']:n for n in path['nodes']};existing.update({n['id']:n for n in extra})
        return {**path,'nodes':list(existing.values())}

    def target_path(self, intake):
        catalog=self.graph.intake_catalog()
        def associated(path):
            # Workspace/definition ownership is not a report-to-model binding.
            return self.attach_native_ancestors(path)
        if intake.get('table') or intake.get('measure'):
            return associated(self.graph.path_to_source(intake.get('table') or intake['measure']))
        if intake.get('visual'):return associated(self.graph.path_to_source(intake['visual']))
        # A named measure is its own target. Do not resend every sibling
        # visual's calculation path merely because the visual is optional.
        from .guided_intake import Catalog
        choices=Catalog(catalog)
        pages=[{'id':intake['page']}] if intake.get('page') else choices.pages(intake['report'])
        visuals=[v for page in pages for v in choices.visuals(intake['report'],page['id'])]
        ranked=choices.ranked(intake.get('description',''),'VISUAL',within={v['id'] for v in visuals})
        named_visuals={v['id'] for v in ranked if v['confidence'] in ('NAMED','NORMALIZED')}
        if named_visuals:visuals=[v for v in visuals if v['id'] in named_visuals]
        # A report-only question is not authority to prepare every model/table.
        # Keep a bounded shortlist; truncation is explicit and forbids uniqueness.
        measures={m['id'] for visual in visuals for m in visual.get('measures',[])}
        named=[r for r in choices.ranked(intake.get('description',''),'MEASURE',within=measures) if r['confidence']=='NAMED']
        if len(named)==1:
            path=self.graph.path_to_source(named[0]['id'])
            path['target_selection']='Unique explicitly named measure within selected report/page; no visual selected or visual-specific restriction inferred.'
            path['resolved_measure']=named[0]
            return associated(path)
        # A record ticket can explicitly name a physical object without
        # naming a visual. Resolve that literal against installed routes;
        # do not expand every visual in its report or silently choose one.
        # Identical qualified names on multiple layers remain candidates.
        import re
        # A comparison or background mention in prose is not a new target.
        # Only the form's explicit record subject can narrow a report this way.
        words=canonical((intake.get('details') or {}).get('record',''))
        roots=set()
        for route in self.routes.values():
            for obj in route['objects']:
                metadata=obj.get('metadata',{});name=metadata.get('name');schema=metadata.get('schema_name')
                if not name or not schema:continue
                literal=schema+'.'+name
                if not re.search(r'(?<![\w.])'+re.escape(literal)+r'(?![\w.])',words,re.I):continue
                roots.update(n['id'] for n in catalog['nodes']
                    if n.get('kind') in ('TABLE','VIEW') and n.get('properties',{}).get('asset_id')==obj['id'])
        if roots:
            selected={intake['report'],intake.get('page')}
            nodes={n['id']:n for n in catalog['nodes'] if n['id'] in selected};edges={};stops=[];unavailable={};truncated=False
            for root in sorted(roots):
                part=self.graph.path_to_source(root)
                nodes.update({n['id']:n for n in part['nodes']})
                edges.update({e.get('id') or digest(e):e for e in part['edges']})
                stops.extend(part.get('stops',[]));unavailable.update(part.get('unavailable_owners',{}))
                truncated=truncated or part.get('truncated',False)
            return associated({'nodes':list(nodes.values()),'edges':list(edges.values()),'stops':stops,
                'unavailable_owners':unavailable,'truncated':truncated,
                'target_selection':'Explicit qualified objects named by the ticket, matched to installed catalog routes. All matching candidates retained; no visual selected.'})
        from .guided_intake import Catalog
        choices=Catalog(catalog)
        pages=[{'id':intake['page']}] if intake.get('page') else choices.pages(intake['report'])
        visuals=[v for page in pages for v in choices.visuals(intake['report'],page['id'])]
        if named_visuals:visuals=[v for v in visuals if v['id'] in named_visuals]
        candidate_total=len(visuals);visuals=visuals[:3]
        nodes={n['id']:deepcopy(n) for n in catalog['nodes'] if n['id'] in {intake['report'],*[p['id'] for p in pages]}}
        edges={};stops=[];unavailable={};truncated=False
        for visual in visuals:
            part=self.graph.path_to_source(visual['id'])
            nodes.update({n['id']:n for n in part['nodes']})
            for edge in part['edges']:edges[edge.get('id') or digest(edge)]=edge
            stops.extend(part.get('stops',[]));unavailable.update(part.get('unavailable_owners',{}))
            truncated=truncated or part.get('truncated',False)
        for edge in catalog['edges']:
            if edge['source'] in nodes and edge['target'] in nodes:edges[edge.get('id') or digest(edge)]=edge
        return associated({'nodes':list(nodes.values()),'edges':list(edges.values()),'stops':stops,
                'unavailable_owners':unavailable,'truncated':truncated,
                'candidate_count':candidate_total,'candidate_paths_exhaustive':candidate_total<=3,
                'target_selection':'Report/page resolved; visual remains optional; at most three candidate paths. No replacement visual is selected; incomplete checks cannot establish uniqueness.'})

    def resolve_path(self,path):
        path=self.attach_native_ancestors(deepcopy(path))
        if not self.declared_continuations:return path
        nodes={n['id']:n for n in path['nodes']}
        def retained_edge(edge):
            return deepcopy(edge)if edge.get('id')else{**deepcopy(edge),'id':'derived:'+digest(edge),'id_basis':'DERIVED_PROJECTED_EDGE_CONTENT'}
        edges={value['id']:value for edge in path.get('edges',[])for value in [retained_edge(edge)]}
        bridges={digest(b):b for b in path.get('declared_route_bridges',[])}
        visited=set();catalog={n['id']:n for n in self.graph.intake_catalog()['nodes']}
        while True:
            current={**path,'nodes':list(nodes.values()),'edges':list(edges.values())}
            declarations=self.declared_continuations(current)
            # A stored column's literal native parent can have the missing
            # producer edges. Walk that parent too; ownership is not name matching.
            roots=[n['id']for n in nodes.values()if n.get('kind')in ('TABLE','VIEW')and n['id']not in visited]
            for bridge in declarations:
                bridges[digest(bridge)]=bridge
                roots.extend(root for root in bridge['graph_nodes'] if root not in visited)
            roots=list(dict.fromkeys(roots))
            if not roots:break
            for root in roots:
                if root not in self.graph.allowed:raise ValueError('DECLARED_BRIDGE_OUTSIDE_ADMITTED_GRAPH')
                visited.add(root);kind=catalog.get(root,nodes.get(root,{})).get('kind')
                extra=(self.graph.calculation_path(root) if kind in ('PIPELINE','COPY_ACTIVITY','NOTEBOOK','QUERY_STEP','PROCEDURE',None)else self.graph.path_to_source(root))
                extra=self.attach_native_ancestors(extra)
                nodes.update({n['id']:n for n in extra['nodes']})
                edges.update({value['id']:value for edge in extra.get('edges',[])for value in [retained_edge(edge)]})
        return {**path,'nodes':list(nodes.values()),'edges':list(edges.values()),'declared_route_bridges':list(bridges.values())}

    def setup(self,case):
        """The real ticket setup path, callable without a model or data query."""
        from time import monotonic
        route_started=monotonic()
        from .worker_observation import span,record
        observe=lambda event:self.persist(case['id'],event)
        with span(observe,'lineage_load',estate=case['estate']):
            if self.begin_case:self.begin_case()
            self.routes=deepcopy(self.registry)
            intake=deepcopy(case['intake'])
            inventory=case.get('candidate_inventory')
            if inventory:
                paths=[self.target_path(candidate['intake'])for candidate in inventory['candidates']]
                nodes={node['id']:node for part in paths for node in part['nodes']}
                edges={edge.get('id')or digest(edge):edge for part in paths for edge in part['edges']}
                path={'nodes':list(nodes.values()),'edges':list(edges.values()),
                      'stops':[stop for part in paths for stop in part.get('stops',[])],
                      'target_selection':'Unselected plausible candidates; preserve each retained scope separately.'}
            else:path=self.target_path(intake)
            # Catalog containment projections need not carry persisted edge IDs.
            # Give those edges a local identity without rewriting retained graph
            # records or losing them from later case-file/handoff composition.
            path={**path,'edges':[deepcopy(e) if e.get('id') else
                {**deepcopy(e),'id':'derived:'+digest(e),'id_basis':'DERIVED_PROJECTED_EDGE_CONTENT'} for e in path['edges']]}
            path=self.resolve_path(path)
        record(observe,'WORKER_LINEAGE',estate=case['estate'],objects=len(path['nodes']),duration_seconds=max(0,monotonic()-route_started))
        nodes={n['id'] for n in path['nodes']}
        with span(observe,'schema_context_and_triage',estate=case['estate']):
            routes={i:r for i,r in self.routes.items() if nodes.intersection(r['path_nodes'])}
            for identity in routes:self.prepare(identity,nodes)
            available={i:{'dialect':r['dialect'],'objects':deepcopy(r['objects']),'label':r['label'],
                          **({'endpoint_evidence':deepcopy(r['endpoint_evidence'])} if r.get('endpoint_evidence') else {})}
                       for i,r in self.routes.items()}
            layers={i:available[i] for i in routes}
            context=deepcopy(self.context_for(path,intake))
            comparison_node=self.prepare_declared_source_comparison(path,context,available,layers)
            # A context builder cannot replace the selected target/path/intake.
            context.update(intake=intake,path=deepcopy(path),layers=deepcopy(layers))
            context['conclusion_contract']='question-first-v1'
            context['explicit_target']={field:deepcopy(intake[field]) for field in
                ('report','page','visual','measure','table') if intake.get(field)}
            if self.confirm_target:
                confirmed=self.confirm_target(self,case)
                if confirmed:context['target_confirmation']=confirmed
            if inventory:context['candidate_inventory']=deepcopy(inventory)
            from .query_context import sheet
            context['query_dialect_sheets']={i:{k:v for k,v in sheet(layer).items() if True}for i,layer in layers.items()}
            context['route_registry_hash']=digest(self.routes)
            from .facts_ledger import FactLedger
            scope={k:intake[k] for k in ('report','page','visual','table','measure','details') if k in intake}
            context['engineer_scope']=scope
            context['engineer_replies']=FactLedger(self.state).engineer_replies_for_path(case['estate'],sorted(nodes),scope)
            _safe(canonical(context).encode())
            save=lambda event:self.persist(case['id'],event)
            initial_queries=deepcopy([*self.intake_queries(case),*case.get('intake_queries',[])])
            if case.get('form_candidate_checks'):context['form_candidate_checks']=deepcopy(case['form_candidate_checks'])
            if initial_queries:
                context['intake_candidate_query_evidence']=deepcopy(initial_queries)
                context['candidate_layer_labels']={q['layer']:self.routes[q['layer']]['label']for q in initial_queries if q['layer']in self.routes}
                context['intake_candidate_scope_note']='These preliminary quantities resolved a target. Alternative targets are not upstream layers or causal explanations for the selected measure.'
                _safe(canonical(context).encode())
            queries=Queries(layers,execute=self.native,reserve=lambda layer,key:self.reserve(case['id'],layer,key),save=save,
                            available_layers=available,restored=initial_queries)
            if context.get('target_confirmation'):queries.scope_context=context
            def expand(extra):
                extra.update(self.resolve_path(extra))
                ids={n['id'] for n in extra['nodes']}
                selected=[i for i,r in self.routes.items() if ids.intersection(r['path_nodes'])]
                for identity in selected:
                    prepared=self.prepare(identity,ids)
                    queries.available_layers[identity]={'dialect':prepared['dialect'],'objects':deepcopy(prepared['objects']),'label':prepared['label'],
                        **({'endpoint_evidence':deepcopy(prepared['endpoint_evidence'])} if prepared.get('endpoint_evidence') else {})}
                    if identity in queries.layers:queries.layers[identity]=deepcopy(queries.available_layers[identity])
                return queries.activate(selected)
            read_tools=ReadTools(graph=self.graph,path=path,queries=queries,intake=intake,
                                job_runs=self.job_runs,refresh_history=self.refresh_history,security_definitions=self.security,
                                definition_reader=self.definition_for,
                                candidates=(self.candidate_details(self.graph.intake_catalog()) if self.candidate_details else self.graph.intake_catalog()),expand=expand)
            if comparison_node is not None:
                read_tools.nodes[comparison_node['id']]=deepcopy(comparison_node)
                read_tools.visible.add(comparison_node['id'])
            read_tools.target_inventory=deepcopy(inventory) if inventory else None
            context['phase_timings']={'route_schema_seconds':max(0,monotonic()-route_started)}
        return dict(context=context,queries=queries,read_tools=read_tools,intake=intake,
                    initial_queries=initial_queries,save=save,path=path)

    def __call__(self,case):
        self.last_engine=None
        from time import monotonic
        from .ticket_target_confirmation import TargetNeedsInput,TargetSetupBlocked
        from .ticket_setup_cache import NeedsRescan
        try:prepared=self.setup(case)
        except (TargetNeedsInput,TargetSetupBlocked,NeedsRescan) as question:return question
        context,queries,read_tools,intake,initial_queries,save,path=(prepared[k]for k in
            ('context','queries','read_tools','intake','initial_queries','save','path'))
        triage_started=monotonic()
        saved_checkpoint=self.checkpoint_for(case['id']).load() if case.get('resume_checkpoint') else None
        retained=({'context':saved_checkpoint.get('resume_context'),'triage':saved_checkpoint.get('resume_triage')}
                  if saved_checkpoint else {})
        if retained:
            if not isinstance(retained.get('context'),dict) or not isinstance(retained.get('triage'),dict):
                raise ValueError('RESUME_CONTEXT_NOT_RETAINED')
            context=deepcopy(retained['context'])
            triage=deepcopy(retained['triage'])
            if context.get('target_confirmation'):queries.scope_context=context
        else:triage=self.triage_for(path,case['id']).run()
        if not retained:context['phase_timings']['triage_seconds']=max(0,monotonic()-triage_started)
        model=self.model_for(case['id'])
        if __import__('os').environ.get('DIA_DEMO_PROGRESS') == '1':
            save({'event':'DEMO_PATH','context':{k:deepcopy(context[k]) for k in ('path','layers','system_of_record') if k in context}})
        def registry():
            tools=read_tools.registry()
            if intake.get('screenshot') and self.screenshot_reader:
                from .screenshot_record_lookup import ScreenshotLookup
                from .adapters.screenshot_assistance import Assistance
                from .guided_intake import Catalog
                from .ai_investigation import schema
                screenshot_model=self.model_for_step(case['id'],'SCREENSHOT') if self.model_for_step else model
                assistance=Assistance(screenshot_model,lambda:{**context,'layers':deepcopy(queries.layers)})
                lookup=ScreenshotLookup(catalog=Catalog.from_graph(self.graph),queries=queries,
                    extract=assistance.extract,plan=assistance.plan,audit=save)
                def resolve(_):
                    image=self.screenshot_reader(case['id'],intake['screenshot']['sha256'])
                    if __import__('hashlib').sha256(image).hexdigest()!=intake['screenshot']['sha256']:
                        raise ValueError('SCREENSHOT_ATTACHMENT_HASH_DIFFERS')
                    return lookup.resolve(image,intake)
                tools['lookup_screenshot']={'description':'Resolve the attached screenshot to an actual native key; image stays within this case. Queries and vision share this case budget.',
                                            'schema':schema({}),'run':resolve}
            return tools
        engine=Investigator(queries=queries,model=model,read_tools=registry,
              evaluator_model=self.model_for_step(case['id'],'EVALUATOR') if self.model_for_step else model,
            checkpoint=self.checkpoint_for(case['id']),case_id=case['id'],context=context,triage=triage,initial_tools_used=len(initial_queries))
        self.last_engine=engine
        if self.investigator_cascade:
            if not self.model_for_step:raise ValueError('INVESTIGATOR_FALLBACK_CONFIGURATION_REQUIRED')
            from .investigation_cascade import Cascade
            return Cascade(engine,lambda:self.model_for_step(case['id'],'INVESTIGATOR_FALLBACK'))
        return engine
