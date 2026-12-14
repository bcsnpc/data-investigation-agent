"""Ordered, code-only estate qualification. Connector ports own native operations."""
from datetime import datetime,timezone
from .estate_graph_contract import digest

VERSION='estate-onboarding-v1'
STAGES=('config','gateway_routes','access','scan','traversal','ticket_budget','ticket_flow')


def pins(manifest,engine):
    return {'manifest_hash':digest(manifest),'engine_hash':engine}


def require_ticket_flow(result):
    expected={'direct','ask_back','explicit_scope'}
    scenarios=result.get('scenarios',[])
    if (result.get('live_ai_calls')!=0 or result.get('estate_reads')!=0
            or len(scenarios)!=3 or {r.get('scenario') for r in scenarios}!=expected
            or any(r.get('status')!='PASS' or r.get('portal_final')!='COMPLETED'
                   or r.get('same_logical_run') is not True or r.get('same_case') is not True
                   or r.get('model_tokens_carried') is not True for r in scenarios)):
        raise ValueError('OFFLINE_TICKET_FLOW_PROOF_REQUIRED')


def qualify(manifest,ports,*,engine):
    """Fail at the first stage. Ticket flow uses only recorded, offline ports."""
    receipt={'version':VERSION,'pins':pins(manifest,engine),'created':datetime.now(timezone.utc).isoformat(),
             'status':'NOT_READY','stages':[], 'coverage':{'visuals':0,'fully_traversable':0,'gaps':[]}}
    for name in STAGES:
        try:
            result=getattr(ports,name)()
            if not isinstance(result,dict) or result.get('status') not in ('PASS','FAIL'):
                raise ValueError('ONBOARDING_STAGE_RECEIPT_REQUIRED')
            if name=='traversal':
                coverage=result.get('coverage')
                if not isinstance(coverage,dict) or type(coverage.get('visuals')) is not int or coverage['visuals']<=0:
                    raise ValueError('ONBOARDING_VISUAL_COVERAGE_REQUIRED')
                if not 0<=coverage.get('fully_traversable',-1)<=coverage['visuals']:raise ValueError('ONBOARDING_COVERAGE_INVALID')
                receipt['coverage']=coverage
                if coverage['fully_traversable']!=coverage['visuals'] or coverage.get('gaps'):
                    result['status']='FAIL'
            if name=='ticket_budget' and result.get('status')=='PASS':
                from .ticket_setup_cache import require
                setup=result.pop('setup_cache')
                require(setup,graph_hash=receipt.get('runtime_pins',{}).get('graph_snapshot_hash'))
                receipt['ticket_setup']=setup
            if name=='ticket_flow' and result.get('status')=='PASS':require_ticket_flow(result)
            if name in ('config','scan') and result['status']=='PASS' and hasattr(ports,'readiness_pins'):
                receipt['runtime_pins']=ports.readiness_pins()
            receipt['stages'].append({'stage':name,**result})
            receipt.setdefault('exceptions',[]).extend({'stage':name,**e} for e in result.get('exceptions',[]))
            if result['status']!='PASS':return receipt
        except Exception as error:
            # Native exceptions can contain endpoints, connection details or rows.
            codes={'INSTALLED_USAGE_ENVIRONMENT_NOT_FOUND','REPORTING_MIRROR_OPT_OUT_REQUIRES_UNTAPED_BUILD_CONTROL',
                   'EXISTING_SHARED_USAGE_PINS_REQUIRED','GRAPH_SHARED_USAGE_APPROVAL_PIN_DIFFERS',
                   'ONBOARDING_PHYSICAL_CAP_REACHED','NATIVE_ENDPOINT_METADATA_UNAVAILABLE',
                   'NATIVE_ENDPOINT_LEAVES_INSTALLED_READER','NATIVE_ENDPOINT_ABSENT_FROM_DISCOVERY',
                   'CANDIDATE_VISUAL_CALCULATION_NOT_UNIQUE','CANDIDATE_DECLARED_SCOPE_UNSUPPORTED'}
            codes.update({'MONTHLY_REQUEST_POLICY_NOT_PROVISIONED','AUTHORITATIVE_RESTORATION_RESET_NOT_APPLIED',
                          'AUTHORITATIVE_MONTHLY_PHYSICAL_SCAN_EXHAUSTED','MONTHLY_PLATFORM_EXHAUSTED',
                          'MONTHLY_PHYSICAL_SCAN_EXHAUSTED',
                          'Daily usage limit','Estate manifest round physical allowance exhausted; restoration capacity reserved'})
            reason=str(error) if str(error) in codes else 'ONBOARDING_'+name.upper()+'_FAILED'
            from .process_failure import capture
            location={k:v for k,v in capture(error).items() if k in ('module','line','errno')}
            receipt['stages'].append({'stage':name,'status':'FAIL','reason':reason,'error_type':type(error).__name__,'failure':location})
            if type(error).__name__=='UsageHold' and hasattr(ports,'budget_status'):
                try:receipt['budget_status']=ports.budget_status()
                except Exception:receipt['budget_status_unavailable']=True
            return receipt
    receipt['status']='READY'
    return receipt


def require_ready(manifest,receipt,*,engine,exceptions=()):
    if receipt.get('version')!=VERSION or receipt.get('pins')!=pins(manifest,engine):
        raise ValueError('LATEST_MATCHING_ONBOARDING_REQUIRED')
    if receipt.get('status') not in ('READY','NOT_READY','READY_WITH_ACCEPTED_EXCEPTIONS'):
        raise ValueError('ONBOARDING_STATUS_INVALID')
    stages=receipt.get('stages',[])
    if [s.get('stage') for s in stages]!=list(STAGES):raise ValueError('ONBOARDING_STAGES_INCOMPLETE')
    if any(s.get('status')!='PASS' for s in stages if s['stage']!='traversal'):raise ValueError('ONBOARDING_PREREQUISITE_FAILED')
    require_ticket_flow(next(s for s in stages if s['stage']=='ticket_flow'))
    coverage=receipt.get('coverage',{})
    if coverage.get('visuals',0)<=0:raise ValueError('ONBOARDING_VISUAL_COVERAGE_REQUIRED')
    if receipt.get('status')=='READY' and all(s.get('status')=='PASS' for s in stages) and coverage.get('fully_traversable')==coverage['visuals'] and not coverage.get('gaps'):return
    accepted={}
    for row in exceptions:
        if set(row)!={'visual','layer','reason','acceptance_reason'} or not isinstance(row['acceptance_reason'],str) or not row['acceptance_reason'].strip():
            raise ValueError('ONBOARDING_EXCEPTION_REASON_REQUIRED')
        accepted[(row['visual'],row['layer'],row['reason'])]=row['acceptance_reason']
    gaps=coverage.get('gaps',[])
    if len({g['visual'] for g in gaps})!=coverage['visuals']-coverage.get('fully_traversable',0):
        raise ValueError('ONBOARDING_COVERAGE_ACCOUNTING_DIFFERS')
    # Audit hygiene is recorded outside coverage gaps. A missing source/read
    # path cannot be made ready by a deployment exception.
    raise ValueError('ONBOARDING_BLOCKING_GAPS_REMAIN')


def markdown(label,receipt):
    lines=['# '+label+' readiness','', 'Status: '+receipt['status'], '',
           'This is a code-only onboarding result. It is not a ticket answer.','',
           '| Stage | Result | Reason |','| --- | --- | --- |']
    stages={row['stage']:row for row in receipt['stages']}
    for name in STAGES:
        row=stages.get(name,{'status':'NOT_RUN','reason':'An earlier prerequisite failed.'})
        lines.append('| '+name+' | '+row['status']+' | '+row.get('reason','')+' |')
    c=receipt['coverage']
    if 'traversal' not in stages:lines+=['','Visual coverage: not measured. Traversal did not run.','']
    else:lines+=['',f"Fully traversable visuals: {c['fully_traversable']} / {c['visuals']}.",'']
    for g in c['gaps']:lines.append('- '+g['visual']+' / '+g['layer']+': '+g['reason'])
    intake=stages.get('scan',{}).get('intake_check')
    if intake:
        lines+=['','## Page-scoped intake (code only)','',
                f"Resolved {intake['resolved']} / {intake['checked']} data visuals; zero model calls and native data queries."]
        for row in intake['results']:
            if row['status']!='PASS':
                lines.append('- '+row['report']+' / '+row['page']+' / '+row['visual']+': '+str(row['reason']))
    ticket=stages.get('ticket_budget',{})
    if ticket.get('samples'):
        lines+=['','## Ticket setup budget','','| Visual | Setup requests | Setup limit | Investigation requests used | Investigation allowance left |','| --- | ---: | ---: | ---: | ---: |']
        for sample in ticket['samples']:
            lines.append('| '+sample['visual']+' | '+str(sample['setup_used'])+' | '+str(sample['setup_limit'])+' | '+str(sample['investigation_used'])+' | '+str(sample['investigation_remaining'])+' |')
        lines+=['','Schema/endpoint cache observation: '+receipt['ticket_setup']['observed_at']+
                '; freshness window: '+str(receipt['ticket_setup']['freshness_seconds'])+' seconds. '+
                'The cache is bound to the exact graph and reader/routes. Native SELECT permission guards remain current and use the separate setup allowance.']
    flow=stages.get('ticket_flow',{})
    if flow.get('scenarios'):
        lines+=['','## Offline portal and worker lifecycle','',
                'Recorded model/native responses only; zero live AI calls and estate reads.','',
                '| Scenario | Result | Same logical run |','| --- | --- | --- |']
        for scenario in flow['scenarios']:
            lines.append('| '+scenario['scenario']+' | '+scenario['status']+' | '+str(scenario['same_logical_run'])+' |')
    transports=stages.get('config',{}).get('model_transports',[])
    if transports:
        import json
        lines+=['','## Semantic query transport','',
                'Missing native connection metadata is unverified. Proposed bindings require owner approval; onboarding never applies them.','']
        for transport in transports:
            lines.append('- `'+transport['model']+'`: '+transport['status']+' ('+transport['transport']+').')
            if transport.get('proposal'):
                lines+=['','```json',json.dumps(transport['proposal'],sort_keys=True,indent=2),'```','']
    audits=stages.get('access',{}).get('permission_inventory',{}).get('audits',[])
    if audits:
        def cell(value):return str(value).replace('|','\\|').replace('\n',' ').replace('\r',' ')
        lines+=['','## SQL permission sources','','These are own-session native permission observations. Unknown provenance is not a read-only pass.','',
                '| Database | Object or scope | Permission | Source |','| --- | --- | --- | --- |']
        for audit in audits:
            result=audit['permission_audit'];findings=result.get('findings',[])
            if not findings:
                lines.append('| '+cell(audit.get('database','not recorded'))+' | — | '+cell(result['status'])+' | '+cell(result.get('reason','Native own-session permission audit'))+' |')
            for finding in findings:
                origins=finding.get('sources',[])
                source='; '.join(str(s.get('kind','not recorded'))+': '+str(s.get('principal_name','not recorded'))+
                    ' / '+str(s.get('permission_name','fixed database role'))+' / '+str(s.get('scope_name','database role membership')) for s in origins)
                lines.append('| '+' | '.join(cell(x) for x in (audit.get('database','not recorded'),finding.get('scope_name','not recorded'),
                    finding.get('permission_name','not recorded'),source or 'UNVERIFIED — no matching native grant source'))+' |')
    if receipt.get('exceptions'):
        lines+=['','## Accepted non-blocking exceptions','']
        for e in receipt['exceptions']:
            lines.append('- '+str(e.get('stage',''))+' / '+str(e.get('visual',e.get('database',e.get('owner','audit'))))+': '+str(e.get('reason','not recorded'))+'; '+str(e.get('acceptance_reason','Audit hygiene; successful reads and source traversal remain required.')))
    lines+=['','Receipt pins: `'+digest(receipt['pins'])+'`.','']
    return '\n'.join(lines)


def engine_hash():
    """Pin the installed Python sources, without machine-specific absolute paths."""
    import hashlib
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    files=[root/'cloud_guided_investigator.py',root/'onboard_estate.py',root/'investigator/build_phase_policy.json']
    files+=sorted((root/'investigator').rglob('*.py'))
    h=hashlib.sha256()
    for path in files:
        if not path.is_file():continue
        h.update(path.relative_to(root).as_posix().encode());h.update(path.read_bytes().replace(b'\r\n',b'\n'))
    return h.hexdigest()


def runtime_inputs(state,manifest,spec,gateway):
    rights={}
    for identity,permissions in gateway.policy.get('identities',{}).items():
        if permissions.get('role')=='model':continue
        rights[identity]={k:v for k,v in permissions.items() if k in ('role','sql','native_controls','graph','platform_cas','platform_databases')}
        rights[identity]['http']=[v for v in permissions.get('http',[]) if v.get('purpose')!='platform_blob']
    try:graph_hash=digest(state.get('graph_asset_catalog',spec['graph']['estate'])['body'])
    except KeyError:graph_hash=None  # Pre-scan only; never sufficient to activate an estate.
    return {'usage_policy_hash':digest(state.get('usage_policy',manifest['environment'])['body']),
            'route_policy_hash':digest(rights),'graph_scope_hash':digest(spec['graph']),
            'graph_snapshot_hash':graph_hash,
            'assets_reference_hash':digest(spec['assets']),
            'collector_reference_hash':digest(spec.get('collector'))}


def readiness_key(manifest,*,engine,runtime_pins):
    """Stage independent runtime contexts without replacing a live receipt."""
    return digest({'pins':pins(manifest,engine),'runtime_pins':runtime_pins})


def require_installed_ready(state,manifest,*,spec):
    try:state.get('graph_asset_catalog',spec['graph']['estate'])
    except KeyError as error:raise ValueError('LATEST_RUNTIME_ONBOARDING_REQUIRED') from error
    from .live_gateway import current
    runtime=runtime_inputs(state,manifest,spec,current())
    if not runtime.get('graph_snapshot_hash'):raise ValueError('LATEST_RUNTIME_ONBOARDING_REQUIRED')
    engine=engine_hash()
    key=readiness_key(manifest,engine=engine,runtime_pins=runtime)
    try:receipt=state.get('estate_onboarding',key)['body']
    except KeyError as error:raise ValueError('LATEST_MATCHING_ONBOARDING_REQUIRED') from error
    require_ready(manifest,receipt,engine=engine,exceptions=manifest.get('onboarding_exceptions',()))
    if not receipt.get('runtime_pins',{}).get('graph_snapshot_hash'):
        raise ValueError('LATEST_RUNTIME_ONBOARDING_REQUIRED')
    if receipt.get('runtime_pins')!=runtime:
        raise ValueError('LATEST_RUNTIME_ONBOARDING_REQUIRED')
    return receipt
