"""Ordered, code-only estate qualification. Connector ports own native operations."""
from datetime import datetime,timezone
from .estate_graph_contract import digest

VERSION='estate-onboarding-v1'
STAGES=('config','gateway_routes','access','scan','traversal')


def pins(manifest,engine):
    return {'manifest_hash':digest(manifest),'engine_hash':engine}


def qualify(manifest,ports,*,engine):
    """Fail at the first stage. Never instantiate an investigator or a model client."""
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
            receipt['stages'].append({'stage':name,**result})
            if result['status']!='PASS':return receipt
        except Exception as error:
            # Native exceptions can contain endpoints, connection details or rows.
            codes={'INSTALLED_USAGE_ENVIRONMENT_NOT_FOUND','REPORTING_MIRROR_OPT_OUT_REQUIRES_UNTAPED_BUILD_CONTROL',
                   'EXISTING_SHARED_USAGE_PINS_REQUIRED','GRAPH_SHARED_USAGE_APPROVAL_PIN_DIFFERS',
                   'ONBOARDING_PHYSICAL_CAP_REACHED','NATIVE_ENDPOINT_METADATA_UNAVAILABLE',
                   'NATIVE_ENDPOINT_LEAVES_INSTALLED_READER','NATIVE_ENDPOINT_ABSENT_FROM_DISCOVERY',
                   'CANDIDATE_VISUAL_CALCULATION_NOT_UNIQUE','CANDIDATE_DECLARED_SCOPE_UNSUPPORTED'}
            reason=str(error) if str(error) in codes else 'ONBOARDING_'+name.upper()+'_FAILED'
            receipt['stages'].append({'stage':name,'status':'FAIL','reason':reason,'error_type':type(error).__name__})
            return receipt
    receipt['status']='READY'
    return receipt


def require_ready(manifest,receipt,*,engine,exceptions=()):
    if receipt.get('version')!=VERSION or receipt.get('pins')!=pins(manifest,engine):
        raise ValueError('LATEST_MATCHING_ONBOARDING_REQUIRED')
    stages=receipt.get('stages',[])
    if [s.get('stage') for s in stages]!=list(STAGES):raise ValueError('ONBOARDING_STAGES_INCOMPLETE')
    if any(s.get('status')!='PASS' for s in stages[:-1]):raise ValueError('ONBOARDING_PREREQUISITE_FAILED')
    coverage=receipt.get('coverage',{})
    if coverage.get('visuals',0)<=0:raise ValueError('ONBOARDING_VISUAL_COVERAGE_REQUIRED')
    if receipt.get('status')=='READY' and stages[-1].get('status')=='PASS' and coverage.get('fully_traversable')==coverage['visuals'] and not coverage.get('gaps'):return
    accepted={}
    for row in exceptions:
        if set(row)!={'visual','layer','reason','acceptance_reason'} or not isinstance(row['acceptance_reason'],str) or not row['acceptance_reason'].strip():
            raise ValueError('ONBOARDING_EXCEPTION_REASON_REQUIRED')
        accepted[(row['visual'],row['layer'],row['reason'])]=row['acceptance_reason']
    gaps=coverage.get('gaps',[])
    if not gaps or set(accepted)!={(g['visual'],g['layer'],g['reason']) for g in gaps}:
        raise ValueError('ONBOARDING_GAPS_NOT_EXPLICITLY_ACCEPTED')


def markdown(label,receipt):
    lines=['# '+label+' readiness','', 'Status: '+receipt['status'], '',
           'This is a code-only onboarding result. It is not a ticket answer.','',
           '| Stage | Result |','| --- | --- |']
    for row in receipt['stages']:lines.append('| '+row['stage']+' | '+row['status']+' |')
    c=receipt['coverage'];lines+=['',f"Fully traversable visuals: {c['fully_traversable']} / {c['visuals']}.",'']
    for g in c['gaps']:lines.append('- '+g['visual']+' / '+g['layer']+': '+g['reason'])
    lines+=['','Receipt pins: `'+digest(receipt['pins'])+'`.','']
    return '\n'.join(lines)


def engine_hash():
    """Pin the installed Python sources, without machine-specific absolute paths."""
    import hashlib
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    files=[root/'cloud_guided_investigator.py',root/'onboard_estate.py']
    files+=sorted((root/'investigator').rglob('*.py'))
    h=hashlib.sha256()
    for path in files:
        if not path.is_file():continue
        h.update(path.relative_to(root).as_posix().encode());h.update(path.read_bytes().replace(b'\r\n',b'\n'))
    return h.hexdigest()


def require_installed_ready(state,manifest):
    try:receipt=state.get('estate_onboarding',digest(manifest))['body']
    except KeyError as error:raise ValueError('LATEST_MATCHING_ONBOARDING_REQUIRED') from error
    require_ready(manifest,receipt,engine=engine_hash(),exceptions=manifest.get('onboarding_exceptions',()))
    return receipt
