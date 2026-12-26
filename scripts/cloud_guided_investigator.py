"""Installed cloud entry point for IntakeRequest/1 and AI-authored queries."""
import json
import time
from copy import deepcopy
from pathlib import Path
from datetime import datetime,timezone
from cloud_investigator import reference,PathCollector


def model_budget_purpose(step):
    """A nested smoke keeps the trusted runner's accounting purpose."""
    from investigator.reasoning_budget import PURPOSE
    return 'SMOKE' if PURPOSE.get()=='SMOKE' else step


def intake_question_outcome(text, mapped, *, resolution, step_costs, cost,physical_requests=0):
    """Keep the original text bound even when no intake has been admitted."""
    from investigator.terminal_findings import attach
    question=mapped.get('question')
    sentence=(question.get('text') or question.get('question')) if isinstance(question,dict) else question
    value=attach({'status':'NEEDS_INPUT','business':sentence or 'A named choice is needed before investigation.'},
                 candidates=mapped.get('candidate_checks',()))
    business=value['business']
    return {'status':'NEEDS_INPUT','ticket':{'text':text},'business':business,'investigation_report':value.get('investigation_report',{}),
            'outputs':{'business':business,'technical':json.dumps(mapped)},
            'intake':mapped,**({'question':deepcopy(question)} if isinstance(question,dict) else {}),'intake_resolution':resolution,'ai_step_costs':step_costs,
            'cost':cost,'physical_requests':physical_requests}


def metadata_tokens(configuration):
    """Use the full installed auth declaration, never its display profile."""
    from investigator.adapters.vault_user_cache import credential,provider
    return provider(credential(configuration['fabric']['auth']))


def split_ticket_attachment(submitted):
    """Detach only the pinned metadata, never image bytes or a new target."""
    if isinstance(submitted, dict) and set(submitted) == {'text', 'screenshot'}:
        from jsonschema import Draft202012Validator
        from investigator.guided_intake import SCHEMA
        Draft202012Validator(SCHEMA['properties']['screenshot']).validate(submitted['screenshot'])
        return {'text': submitted['text']}, submitted['screenshot']
    return submitted, None


def specification(options):
    if not isinstance(options,dict) or not {'spec'}<=set(options)<={'spec','ticket'}:
        raise ValueError('GUIDED_RUNNER_OPTIONS')
    value=json.loads(reference(options['spec'],maximum=500000).read_bytes())
    required={'version','ticket','assets','graph','reasoning','max_requests'}
    if not isinstance(value,dict) or not required<=set(value)<=required|{'collector','screenshots','diagnostic_budget','diagnostic_prompt_cache','ai_routing','intake_cascade','intake_strategy','investigator_cascade','regression_flags','continuation'} or value['version']!='guided-investigation/1':
        raise ValueError('GUIDED_RUNNER_SPECIFICATION')
    if 'continuation' in value:
        from investigator.ticket_continuation import validate
        validate(value['continuation'])
    from investigator.regression_features import validate as validate_features
    validate_features(value.get('regression_flags',{}))
    if 'intake_cascade' in value and type(value['intake_cascade'])is not bool:raise ValueError('INTAKE_CASCADE_BOOLEAN_REQUIRED')
    if value.get('intake_strategy','investigator') not in ('investigator','configured','cascade'):raise ValueError('INTAKE_STRATEGY_CONFIGURATION')
    if 'investigator_cascade' in value and type(value['investigator_cascade'])is not bool:raise ValueError('INVESTIGATOR_CASCADE_BOOLEAN_REQUIRED')
    if type(value['max_requests']) is not int or not 1<=value['max_requests']<=100:
        raise ValueError('GUIDED_PHYSICAL_REQUEST_BOUND')
    graph=value['graph']
    if set(graph)!={'estate','identity','allowed_objects'} or not isinstance(graph['allowed_objects'],list):
        raise ValueError('GUIDED_GRAPH_SCOPE')
    reason=value['reasoning']
    from investigator.adapters.provider_runtime import validate
    validate(reason)
    if 'diagnostic_budget' in value and value['diagnostic_budget']!={'label':'UNSCORED_STATIC_DIAGNOSTIC','actual_usage_limit_microdollars':3000000}:
        raise ValueError('GUIDED_OWNER_DIAGNOSTIC_BUDGET_REQUIRED')
    if 'diagnostic_prompt_cache'in value and value['diagnostic_prompt_cache']is not True:
        raise ValueError('GUIDED_OWNER_DIAGNOSTIC_CACHE_REQUIRED')
    if 'ticket' in options:value['ticket']=options['ticket']
    return value


def execute(plan,context):
    from investigator.normal_audit import normal_context
    from investigator.build_phase import operating_mode
    from investigator.run_timing import GuidedTiming
    with operating_mode(category='INVESTIGATION'),normal_context(context,plan.get('run_id','guided')) as audit:
        timed=GuidedTiming(audit)
        return timed.finish(run(plan,timed))


def run(plan,context):
    from investigator.regression_features import configured
    spec=specification(plan['options'])
    with configured(spec.get('regression_flags',{})):
        return _run(plan,context)


def _run(plan,context):
    from investigator.regression_features import snapshot
    from investigator.shared_state import configured_state
    from investigator.estate_manifest import load
    from investigator.adapters.estate_installation import configuration
    from investigator.estate_graph_api import GraphAPI
    from investigator.estate_graph_repository import GraphRepository
    from investigator.live_gateway import current
    from investigator.facts_ledger import FactLedger
    from investigator.physical_reads import guard_scope,scope
    from investigator.guided_cases import Cases
    from investigator.guided_intake import Catalog
    from investigator.guided_text_resolver import Resolver
    from investigator.guided_investigator_installation import Factory
    from investigator.guided_live_facts import PathFacts
    from investigator.adapters.ai_native_catalog import NativeCatalog
    from investigator.adapters.investigative_native import NativeQueries
    from investigator.adapters.provider_runtime import client as provider_client
    from investigator.reasoning_budget import RateCard,TicketBudget
    from investigator.provider_dev_budget import budget_types
    from scan_estate_graph import Meter
    from investigator.usage_governance import UsageHold
    from investigator.round23_calendar import require_live_window
    require_live_window()
    started=time.monotonic();phases=[]
    spec=specification(plan['options']);manifest=load(plan['manifest'])
    from investigator.ticket_continuation import Clock
    continuation=spec.get('continuation')
    ticket_clock=Clock(used=continuation['elapsed_seconds'] if continuation else 0)
    ticket_clock.check()
    config=configuration(manifest)
    state=configured_state()
    if state is None or state.backend!='postgresql':raise ValueError('GUIDED_SHARED_STATE_REQUIRED')
    from investigator.installed_usage_preflight import require_policy
    require_policy(state,manifest)
    from investigator.estate_onboarding import require_installed_ready
    from investigator.ticket_setup_cache import require as require_setup,install as install_setup,NeedsRescan,MESSAGE as rescan_message
    from investigator.process_tape import ACTIVE as active_tape
    legacy_replay=bool(active_tape.get() is not None and active_tape.get().replaying)
    readiness=None
    if not legacy_replay:
        try:
            readiness=require_installed_ready(state,manifest,spec=spec)
            require_setup((readiness or {}).get('ticket_setup'),
                          graph_hash=(readiness or {}).get('runtime_pins',{}).get('graph_snapshot_hash'))
        except (NeedsRescan,ValueError) as error:
            if not isinstance(error,NeedsRescan) and str(error) not in (
                'LATEST_MATCHING_ONBOARDING_REQUIRED','LATEST_RUNTIME_ONBOARDING_REQUIRED',
                'ONBOARDING_STAGES_INCOMPLETE','ONBOARDING_PREREQUISITE_FAILED'):
                raise
            result={'status':'BLOCKED','business':rescan_message,
                    'stop':'ESTATE_RESCAN_REQUIRED','physical_requests':0,
                    'outputs':{'business':rescan_message,'technical':'ESTATE_RESCAN_REQUIRED'}}
            context.record('guided-investigator-result',result)
            return result
    if manifest.get('recording',{}).get('tape_class','EXACT')!='EXACT':
        raise ValueError('GUIDED_PROJECTED_STORAGE_NOT_INSTALLED_NO_RAW_FALLBACK')
    root=Path(context.root);root.mkdir(parents=True,exist_ok=True)
    ai_usage=[]
    def record(value):
        if value.get('event')=='AI_NORMALIZED_USAGE':ai_usage.append(value)
        reference=context.record('guided-case-event',value)
        if __import__('os').environ.get('DIA_DEMO_PROGRESS') == '1':
            from investigator.demo_runner import trace_events
            for event in trace_events(value):
                context.progress({'demo_event': event})
        return reference
    from investigator.ai_cost_report import summarize as step_costs
    intake_resolution=None
    graph_spec=spec['graph']
    from investigator.worker_observation import record as observe,span
    observe(record,'WORKER_CONTEXT',estate=graph_spec['estate'],layers=[{'id':r['id'],'role':r['role'],'asset_id':r['asset_id']} for r in manifest['layers']])
    graph=GraphAPI(GraphRepository(state),current(),identity=graph_spec['identity'],estate=graph_spec['estate'],
                   allowed_objects=graph_spec['allowed_objects'],max_nodes=200,max_edges=500,max_bytes=256000)
    from investigator.slim_recording import CONFIG_ENV,validate
    import os
    storage=validate(json.loads(Path(os.environ[CONFIG_ENV]).read_bytes()))
    from investigator.adapters.blob_artifacts import recording_stores
    from investigator.graph_definitions import DefinitionSink
    files,_=recording_stores(storage)
    graph.definition_reader=DefinitionSink(files,storage['account_url']+'/snapshots',recording_class='EXACT',scratch=root).read
    submitted=json.loads(reference(spec['ticket'],maximum=250000).read_bytes())
    if __import__('os').environ.get('DIA_DEMO_PROGRESS') == '1':
        context.progress({'demo_event':{'phase':'Ticket'}})
    # Transport-only attachment envelope: resolution still uses the existing
    # intake route, then its existing screenshot reader receives the pinned hash.
    submitted, screenshot_attachment = split_ticket_attachment(submitted)
    retained=json.loads(reference(spec['assets'],maximum=64*1024*1024).read_bytes())
    assets=retained['assets'] if isinstance(retained,dict) else retained
    if isinstance(retained,dict):assets=[*assets,*retained.get('native_relation_witnesses',[])]
    if isinstance(retained,dict) and retained.get('graph'):
        from investigator.adapters.estate_graph_static import retained_native_relation_assets
        extra=retained_native_relation_assets(retained,observed_at=retained.get('created'))
        known={a['id'] for a in assets};assets=[*assets,*[a for a in extra if a['id'] not in known]]
    catalog=Catalog.from_graph(graph)
    from investigator.planner_recording import _safe
    catalog_snapshot=catalog.snapshot()
    _safe(json.dumps(catalog_snapshot,sort_keys=True,separators=(',',':')).encode())
    record({'event':'GUIDED_INTAKE_CATALOG','catalog':catalog_snapshot,
            'scope':'ALREADY_ADMITTED_METADATA_ONLY_NO_ADDITIONAL_ESTATE_READ'})
    # Only names/containment cross the catalog boundary. Raw definitions are
    # obtained for the actual selected path, not the historical catalog.
    collector=None;collector_config=None
    if 'collector' in spec:
        collector_config=json.loads(reference(spec['collector'],maximum=500000).read_bytes())
        collector=PathCollector(collector_config,state,
                                graph_spec['allowed_objects'],record)
    def ai_configuration(step):
        if 'ai_routing' not in spec:return spec['reasoning']
        if step in ('SCREENSHOT','SUMMARY','EVALUATOR'):
            from investigator.adapters.provider_runtime import auxiliary_selection
            return auxiliary_selection(spec['ai_routing'],tenant=graph_spec['estate'],step=step)
        if step=='INTAKE':
            from investigator.adapters.provider_runtime import intake_selection
            return intake_selection(spec['ai_routing'],tenant=graph_spec['estate'],
                strategy=spec.get('intake_strategy','cascade' if spec.get('intake_cascade') else 'investigator'))
        from investigator.adapters.provider_runtime import select
        return select(spec['ai_routing'],tenant=graph_spec['estate'],step=step)
    record({'event':'REGRESSION_FEATURE_CONFIGURATION','flags':snapshot()})
    investigator_configuration = ai_configuration('INVESTIGATOR')
    _,rate_type=budget_types(investigator_configuration)
    rate=rate_type(model=investigator_configuration['model'],**investigator_configuration['rate_card'])
    budgets={}
    def budget(case_id,step='INVESTIGATOR'):
        selected=ai_configuration(step)
        key=(case_id,step,selected.get('provider','anthropic'),selected['model'])
        if key not in budgets:
            budget_type,rate_type=budget_types(selected)
            budgets[key]=budget_type(state,case_id=case_id,owner=selected['worker_identity'],
                rate=rate_type(model=selected['model'],**selected['rate_card']),
                provider=selected.get('provider','anthropic'),purpose=model_budget_purpose(step),
                actual_usage_limit=spec.get('diagnostic_budget',{}).get('actual_usage_limit_microdollars',3000000))
        return budgets[key]
    def model(case_id,step='INVESTIGATOR'):
        selected_budget=budget(case_id,step)
        if continuation:setattr(selected_budget,'strict_ticket_limit',True)
        client=provider_client(ai_configuration(step),budget=selected_budget,record=record,
                      diagnostic_prompt_cache=spec.get('diagnostic_prompt_cache',True))
        class TimedModel:
            def __getattr__(self,name):return getattr(client,name)
            def complete(self,*args,**kwargs):
                ticket_clock.check()
                return client.complete(*args,**kwargs)
        return TimedModel()
    request_key=plan.get('run_id',getattr(context,'run_id',root.name))
    from investigator.ticket_continuation import Session
    session=None if legacy_replay else Session(state,estate=graph_spec['estate'],request_key=request_key,continuation=continuation)
    if session:
        request_key=session.request_key
        session.clock=ticket_clock
    from investigator.estate_graph_contract import digest
    case_id='guided:'+digest([graph_spec['estate'],request_key])
    finish_ticket=lambda output,requests=None:session.finish(output,requests) if session else output
    pending_intake = None
    pending_inventory = None
    initial_intake_queries=[]
    candidate_binding=None
    operational_admission = None
    prior_case=session.checkpoint_case() if session else None
    if prior_case:
        submitted={'intake':deepcopy(prior_case['intake']),'source':deepcopy(prior_case['source'])}
    if set(submitted)=={'text'} and screenshot_attachment is None:
        from investigator.operational_intake import admit as admit_operational
        admission = admit_operational(submitted, {'candidates': list(catalog.nodes.values())})
        if admission['status'] == 'READY':operational_admission = admission
    with span(record,'intake_resolution',estate=graph_spec['estate']):
        if set(submitted)=={'text'} and operational_admission is None:
            if spec.get('intake_strategy','cascade' if spec.get('intake_cascade') else 'investigator')=='cascade':
                from investigator.intake_cascade import Cascade
                mapped=Cascade(catalog=catalog,first_model=model(case_id,'INTAKE'),
                    fallback_model=lambda:model(case_id,'INTAKE_FALLBACK'),record=record).resolve(submitted['text'])
            else:mapped=Resolver(catalog=catalog,model=model(case_id,'INTAKE'),record=record).resolve(submitted['text'])
            intake_resolution=mapped.get('intake_cascade')
            record({'event':'GUIDED_INTAKE_ADMISSION','status':mapped['status'],
                    'resolution':intake_resolution,'confidence':mapped.get('resolution_confidence')})
            if mapped['status']!='READY':
                if not legacy_replay:
                    return finish_ticket(intake_question_outcome(submitted['text'],mapped,resolution=intake_resolution,
                        step_costs=step_costs(ai_usage),cost=budget(case_id).status()))
                from investigator.intake_candidates import enumerate_targets,explicit_names
                from investigator.guided_intake import VERSION,SCHEMA
                proposal={key:value for key,value in (mapped.get('prefilled')or{}).items()if key in SCHEMA['properties']}
                # An unsuccessful extraction is not authority for a numeric fact.
                # Preserve the text for investigation; only checked provenance can
                # supply the structured primary value used to select a candidate.
                if not mapped.get('source'):
                    proposal={key:value for key,value in proposal.items()if key=='issue_type'}
                if mapped.get('code')=='AMBIGUOUS_PRIMARY_FIGURE':proposal.pop('reported_figure',None)
                explicit=explicit_names(catalog,submitted['text'])
                proposal.update(version=VERSION,description=submitted['text'])
                if screenshot_attachment is not None: proposal['screenshot'] = screenshot_attachment
                proposal.setdefault('issue_type','SOMETHING_ELSE')
                proposal.setdefault('compared_with',{'kind':'NOTHING'})
                pending_inventory=enumerate_targets(catalog,text=submitted['text'],proposal=proposal,explicit=explicit,native_assets=assets)
                if not pending_inventory['candidates']:
                    return intake_question_outcome(submitted['text'],mapped,resolution=intake_resolution,
                        step_costs=step_costs(ai_usage),cost=budget(case_id).status())
                # Keep only actual named selections on the common intake. Each
                # plausible candidate retains its own complete native address.
                common={key:value for key,value in proposal.items()if key not in ('report','page','visual','measure','table')}
                common.update(explicit)
                pending_intake={**mapped,'candidate_common_intake':common}
            else:
                submitted={'intake':mapped['intake'],'source':mapped['source']}
                if screenshot_attachment is not None: submitted['intake']['screenshot'] = screenshot_attachment
    with span(record,'post_intake_setup',estate=graph_spec['estate']):
        if pending_intake is None and operational_admission is None and (not isinstance(submitted,dict) or not {'intake'}<=set(submitted)<={'intake','source'}):
            raise ValueError('GUIDED_TICKET_ENVELOPE')
        if __import__('os').environ.get('DIA_DEMO_PROGRESS') == '1':
            selected = submitted.get('intake') or {}
            record({'event': 'DEMO_INTAKE', 'intake': selected,
                    'target_names': {key: catalog.nodes[identity]['label'] for key, identity in selected.items()
                                     if key in ('report', 'page', 'visual', 'measure', 'table') and identity in catalog.nodes}})
        meter=Meter(state,{'environment':manifest['environment']},spec['max_requests'],reporting_mirror=False,enforce_limit=True)
        from investigator.ticket_request_budget import TicketRequests,SETUP_LIMIT
        setup_meter=None if legacy_replay else Meter(state,{'environment':manifest['environment']},SETUP_LIMIT,reporting_mirror=False,enforce_limit=True)
        requests=None if legacy_replay else TicketRequests(meter,spec['max_requests'],setup_meter=setup_meter,record=record,
            initial_used=continuation['requests'] if continuation else None,check=ticket_clock.check)
        def physical(kind,call):
            if meter.used>=spec['max_requests']:raise UsageHold('GUIDED_PHYSICAL_CAP_REACHED')
            return meter(call)
        def metered(call):
            if requests:return requests.physical('metadata_read',call)
            with scope(physical):return physical('guided-native',call)
        def sql_read(settings,database,request):
            from fabric_sql_surface import read
            operation=lambda:read(settings,database,request)
            return requests.sql(operation) if requests else metered(operation)
        from metadata_auth import MetadataHttp
        metadata_identity=metadata_tokens(config)
        http=MetadataHttp(metadata_identity,meter=metered)
        evidence_meter=lambda call:requests.evidence(call) if requests else metered(call)
        evidence_http=MetadataHttp(metadata_identity,meter=evidence_meter)
        endpoint_cache={}
        def endpoint(container):
            if container['id'] not in endpoint_cache:
                workspace,item=container['id'].removeprefix('fabric://').split('/')
                plural='lakehouses' if container['kind']=='Lakehouse' else 'warehouses'
                response=http('workspaces/'+workspace+'/'+plural+'/'+item)
                if response['status_code']!=200:raise ValueError('NATIVE_ENDPOINT_METADATA_UNAVAILABLE')
                endpoint_cache[container['id']]=response['text']
                record({'event':'NATIVE_ENDPOINT_METADATA','asset_id':container['id'],'response':response})
            return endpoint_cache[container['id']]
        from run_source_diagnostic import transport as source_transport
        native_catalog=NativeCatalog.from_graph(graph,assets=assets,configuration=config,
                                      endpoint=endpoint,sql_read=sql_read,record=record,
                                      source_read=lambda settings,q:requests.sql(lambda:source_transport(settings,q)) if requests else metered(lambda:source_transport(settings,q)))
        if requests:
            install_setup(native_catalog,readiness['ticket_setup'],graph_hash=readiness['runtime_pins']['graph_snapshot_hash'])
            record({'event':'TICKET_SETUP_CACHE','graph_hash':readiness['ticket_setup']['graph_hash'],
                    'observed_at':readiness['ticket_setup']['observed_at'],
                    'freshness_seconds':readiness['ticket_setup']['freshness_seconds']})
        native=NativeQueries(native_catalog.routes)
        from investigator.adapters.guided_security import Security
        security=Security(assets=assets,nodes=list(native_catalog.graph_nodes.values()),http=evidence_http)
        def execute_native(layer,bound,**kwargs):
            operation=lambda:native(layer,bound,**kwargs)
            return requests.query(native.routes[layer]['kind'],operation) if requests else metered(operation)
        # Factory updates this installed registry after a native schema lookup.
        execute_native.routes=native.routes
        ledger=FactLedger(state);fact_ports={}
        def triage(path,identity):
            port=PathFacts(ledger=ledger,estate=graph_spec['estate'],path=path,
                collector=history_reader.top_up if history_reader else collector,save=record)
            fact_ports[identity]=port
            return port
        history_reader=None
        if collector_config:
            from investigator.guided_runtime_reads import SubjectHistory
            from investigator.adapters.scanner_refresh import RefreshHttp
            retained_history=DefinitionSink(files,storage['account_url']+'/snapshots',recording_class='EXACT',scratch=root)
            def history_sql(route,request):
                settings=collector_config.get('sql_configs',{}).get(route.get('reader'))
                if settings is None:raise ValueError('FACT_DECLARED_SQL_READER_ABSENT')
                if settings['fabric']['sql_reader']['server']!=route['connection']:raise ValueError('FACT_SQL_DECLARED_CONNECTION_DIFFERS')
                if requests:
                    from fabric_sql_surface import read
                    return requests.query('FABRIC_SQL',lambda:read(settings,route['database'],request))
                return sql_read(settings,route['database'],request)
            refresh_http=(RefreshHttp(collector_config['refresh_authentication'],collector_config['subjects'],meter=evidence_meter)
                if 'refresh_authentication' in collector_config else None)
            history_reader=SubjectHistory(subjects=collector_config['subjects'],allowed=graph.allowed,
                http=evidence_http,retain=retained_history,sql=history_sql,refresh_http=refresh_http,
                now=lambda:datetime.now(timezone.utc).isoformat(),ledger=ledger,estate=graph_spec['estate'])
        def history(node,kinds):
            if history_reader:return history_reader(node,kinds)
            return next(iter(fact_ports.values())).history(node,kinds)
        if operational_admission is not None:
            from investigator.operational_fastpath import run as operational_run
            def operational_history(node, kinds):
                if history_reader:return history_reader(node, kinds)
                return {'status': 'UNAVAILABLE', 'reason': 'Native subject history is not configured.', 'facts': []}
            try:
                result = operational_run(operational_admission, operational_history, record=record,
                    history_for_selector=(lambda node,kinds,selector,text:history_reader(node,kinds,selector=selector,text=text))if history_reader else None)
                from investigator.delivery_evaluator import evaluate_native
                result=evaluate_native(model(case_id,'EVALUATOR'),submitted,result)
                record({'event':'DELIVERY_EVALUATION','route':'NATIVE_OPERATIONAL','evaluations':result['delivery_evaluations']})
                result.update(ticket=submitted, physical_requests=meter.used+(setup_meter.used if setup_meter else 0),
                              ai_step_costs=step_costs(ai_usage),cost=budget(case_id).status(),
                              timing={'wall_seconds':time.monotonic()-started},
                              outputs={'business':result['business'],'technical':json.dumps(result.get('technical',result.get('history',{})))})
                result=finish_ticket(result,requests)
                context.record('guided-investigator-result',result)
                return result
            finally:
                meter.close()
                if setup_meter:setup_meter.close()
        def screenshot_reader(case_id,checksum):
            with span(record,'screenshot_read',estate=graph_spec['estate']):
                if checksum not in spec.get('screenshots',{}):raise ValueError('SCREENSHOT_ATTACHMENT_NOT_INSTALLED')
                image=reference(spec['screenshots'][checksum],maximum=1024*1024).read_bytes()
                if __import__('hashlib').sha256(image).hexdigest()!=checksum:raise ValueError('SCREENSHOT_ATTACHMENT_HASH_DIFFERS')
                return image
        def check_candidate_origin(origin,intake,actual_catalog):
            from investigator.guided_intake_candidates import check_origin
            return check_origin(origin,intake,actual_catalog,candidate_binding)
        def begin_case():
            if requests:
                from investigator.ticket_setup_cache import before_investigation
                before_investigation(native_catalog)
            native_catalog.opened.clear()
        factory=Factory(state=state,graph=graph,routes=native_catalog.routes,native=execute_native,
            confirm_target=__import__('investigator.ticket_target_confirmation',fromlist=['confirm']).confirm if requests else None,
            intake_queries=lambda case:initial_intake_queries if candidate_binding and any(case['intake'].get(k)and case['intake'][k]==candidate_binding['intake'].get(k)for k in ('measure','report','table'))else[],
            intake_origin_checker=check_candidate_origin,
            context_for=native_catalog.context,candidate_query_for=native_catalog.candidate_query,triage_for=triage,model_for=model,
            model_for_step=model,
            investigator_cascade=spec.get('investigator_cascade',False),
            prepare_route=native_catalog.prepare,begin_case=begin_case,candidate_details=native_catalog.candidate_details,
            screenshot_reader=screenshot_reader,
            security_definitions=security,
            declared_continuations=native_catalog.declared_continuations,
            associated_nodes=native_catalog.associated_nodes,
            definition_for=native_catalog.definition,
            reserve=lambda *_:None,persist=lambda _,event:record(event),
            job_runs=lambda node:history(node,{'JOB_RUN','RUN_HISTORY','SCHEDULE','TABLE_LOAD'}),
            refresh_history=lambda node:history(node,{'REFRESH_RUN','REFRESH_STATE','SCHEDULE','RUN_HISTORY'}))
        if pending_intake is not None:
            submitted={'intake':pending_intake['candidate_common_intake'],
                       'source':pending_intake.get('source',{'kind':'UNRESOLVED_TEXT','text':submitted['text']})}
    phases.append({'phase':'startup-and-intake','seconds':time.monotonic()-started})
    try:
        with guard_scope(record):
            cases=Cases(state=state,graph=graph,estate=graph_spec['estate'],engine_factory=factory)
            investigated=time.monotonic()
            with span(record,'case_admission',estate=graph_spec['estate']):
                if pending_inventory:
                    queued=cases.submit_candidates(request_key=request_key,intake=submitted['intake'],
                        inventory=pending_inventory,source=submitted['source'])
                elif session:
                    result=session.dispatch(cases,submitted)
                    queued={'id':result['id']}
                else:queued=cases.submit({'request_key':request_key,**submitted})
            if not session or pending_inventory:result=cases.run(queued['id'])
            phases.append({'phase':'triage-and-investigation','seconds':time.monotonic()-investigated})
        outcome=result['outcome']
        if __import__('os').environ.get('DIA_DEMO_PROGRESS') == '1' and outcome.get('status') == 'NEEDS_INPUT':
            from investigator.demo_pause import wait,resume
            engine=getattr(factory,'last_engine',None)
            if engine is not None and outcome.get('question'):
                wait_started=ticket_clock.clock()
                answer=wait(state,queued['id'],outcome['question'],lambda event:context.progress({'demo_event':event}))
                ticket_clock.exclude_wait(wait_started)
                if answer is not None:
                    outcome=resume(state,cases,queued['id'],engine,answer)
        if 'investigation_report'not in outcome:
            from investigator.terminal_findings import attach
            saved=outcome.get('case',{})
            outcome=attach(outcome,queries=saved.get('queries',[])if isinstance(saved,dict)else[],
                           context=saved.get('context',{})if isinstance(saved,dict)else{})
            outcome.setdefault('handoff',{})['investigation_report']=outcome.get('investigation_report',{})
        if candidate_binding and isinstance(outcome.get('business'),str):
            outcome['business']='Assumption: '+candidate_binding['resolution_assumption']+' '+outcome['business']
        output={**outcome,'ticket':submitted['intake'],'case_id':queued['id'],
                'intake_resolution':intake_resolution,'ai_step_costs':step_costs(ai_usage),
                'physical_requests':meter.used+(setup_meter.used if setup_meter else 0),
                **({'ticket_request_budget':requests.snapshot()} if requests else {}),
                'budget_before':meter.before,'budget_after':meter.usage.snapshot(),
                'cost':budget(case_id).status(),'timing':{**outcome.get('timing',{}),'wall_seconds':time.monotonic()-started,'phases':phases},
                'outputs':{'business':outcome['business'],'technical':json.dumps(outcome.get('technical',outcome.get('handoff',{})),ensure_ascii=False)}}
        output=finish_ticket(output,requests)
        context.record('guided-investigator-result',output)
        return output
    finally:
        meter.close()
        if setup_meter:setup_meter.close()
