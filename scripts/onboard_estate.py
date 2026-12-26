"""Code-only onboarding CLI. Must run under the existing installed reader identity."""
import argparse,json
from pathlib import Path
from investigator.estate_manifest import load
from investigator.estate_onboarding import qualify,markdown,engine_hash
from investigator.estate_graph_contract import digest


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',required=True)
    parser.add_argument('--spec',required=True,help='Installed runtime metadata spec; no ticket is read.')
    parser.add_argument('--assets',required=True)
    parser.add_argument('--scan-config')
    parser.add_argument('--scan-run',help='Fresh execution receipt from the existing approved native scan job.')
    parser.add_argument('--workspace-permissions',help='Fresh native IAM observation from the existing authorized operator; no investigator elevation.')
    parser.add_argument('--readability-cache',help='Captured native qualification receipts and their retained metadata/config contexts. Only matching readability is reused, never result values.')
    parser.add_argument('--setup-readiness-cache',help='Fresh same-engine qualification receipt. Exact runtime pins and original observation age are required; no native rights are granted.')
    parser.add_argument('--setup-schema-cache',help='Fresh graph/reader-bound ticket setup schema only. Original observation age is preserved. Access checks still run; this never reuses access or qualifies an old engine.')
    parser.add_argument('--max-requests',type=int,default=100,help='Code-only onboarding request bound, 1 to 1000; shared SCAN limits also apply.')
    parser.add_argument('--output',required=True)
    parser.add_argument('--initialize-retained-catalog',action='store_true',help='Register/reproject the supplied trusted installation metadata before a first native scan; not fresh collection evidence.')
    parser.add_argument('--publish-readiness',action='store_true')
    parser.add_argument('--enable-config',help='Write mode=live only after qualification succeeds.')
    args=parser.parse_args(argv)
    if not 1<=args.max_requests<=1000:raise ValueError('ONBOARDING_PHYSICAL_REQUEST_BOUND')
    manifest=load(args.manifest)
    spec=json.loads(Path(args.spec).read_text(encoding='utf-8-sig'))
    retained=json.loads(Path(args.assets).read_text(encoding='utf-8-sig'))
    from investigator.onboarding_metadata import assets as retained_assets
    assets=retained_assets(retained)
    from investigator.shared_state import configured_state
    from investigator.live_gateway import current
    from investigator.adapters.onboarding_microsoft import MicrosoftOnboarding
    implementations={a['implementation'] for a in manifest['adapters']}
    ports={'microsoft':MicrosoftOnboarding}
    if len(implementations)!=1 or not implementations<=ports.keys():raise ValueError('ONBOARDING_ADAPTER_NOT_INSTALLED')
    scan=json.loads(Path(args.scan_config).read_text(encoding='utf-8-sig')) if args.scan_config else None
    collector=None
    if spec.get('collector'):
        reference=spec['collector'];path=reference['path'] if isinstance(reference,dict) else reference
        raw=Path(path).read_bytes()
        if isinstance(reference,dict) and reference.get('sha256'):
            import hashlib
            if hashlib.sha256(raw).hexdigest()!=reference['sha256']:raise ValueError('ONBOARDING_COLLECTOR_HASH_DIFFERS')
        collector=json.loads(raw)
    workspace_permissions=json.loads(Path(args.workspace_permissions).read_text(encoding='utf-8-sig')) if args.workspace_permissions else None
    reuse=None
    if args.readability_cache:
        raw=Path(args.readability_cache).read_bytes()
        if len(raw)>64*1024*1024:raise ValueError('ONBOARDING_READ_REUSE_BYTE_BOUND')
        cache=json.loads(raw)
        if (set(cache)!={'version','entries'} or cache['version']!='onboarding-readability-cache/1' or
                not isinstance(cache['entries'],list) or not 1<=len(cache['entries'])<=16):
            raise ValueError('ONBOARDING_READ_REUSE_SHAPE')
        reuse=cache['entries']
    setup_readiness=None
    setup_schema_cache=None
    if args.setup_schema_cache:
        raw=Path(args.setup_schema_cache).read_bytes()
        if len(raw)>64*1024*1024:raise ValueError('SETUP_SCHEMA_CACHE_BYTE_BOUND')
        setup_schema_cache=json.loads(raw)
    if args.setup_readiness_cache:
        raw=Path(args.setup_readiness_cache).read_bytes()
        if len(raw)>64*1024*1024:raise ValueError('SETUP_READINESS_CACHE_BYTE_BOUND')
        setup_readiness=json.loads(raw)
    adapter=ports[next(iter(implementations))](manifest,{**spec,'max_requests':args.max_requests},assets,state=configured_state(),gateway=current(),scan_config=scan,collector=collector,scan_run=args.scan_run,workspace_permissions=workspace_permissions,read_reuse_entries=reuse,ticket_limit=spec['max_requests'],setup_readiness=setup_readiness,setup_schema_cache=setup_schema_cache)
    from investigator.build_phase import operating_mode
    with operating_mode(category='SCAN'):
        try:
            initialization=adapter.initialize_catalog() if args.initialize_retained_catalog else None
            result=qualify(manifest,adapter,engine=engine_hash())
            if initialization and initialization.get('classification')=='NON_BLOCKING':result.setdefault('exceptions',[]).append({'stage':'scan',**initialization})
        finally:adapter.close()
    from investigator.estate_onboarding import require_ready,runtime_inputs
    accepted=False
    try:
        require_ready(manifest,result,engine=engine_hash(),exceptions=manifest.get('onboarding_exceptions',()))
        if result.get('runtime_pins')!=runtime_inputs(configured_state(),manifest,spec,current()):
            raise ValueError('LATEST_RUNTIME_ONBOARDING_REQUIRED')
        accepted=True
        if result['status']!='READY':result['status']='READY_WITH_ACCEPTED_EXCEPTIONS'
    except ValueError as error:
        if result['status']=='READY':
            result['status']='NOT_READY'
            result['acceptance_error']=str(error)
    output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    output.with_suffix('.md').write_text(markdown('Estate',result),encoding='utf-8')
    if args.publish_readiness:
        # A failed authoritative attempt invalidates the previous ready receipt too.
        from investigator.estate_onboarding import readiness_key
        state=configured_state();key=readiness_key(manifest,engine=engine_hash(),runtime_pins=result.get('runtime_pins',{}))
        try:revision=state.get('estate_onboarding',key)['revision']
        except KeyError:revision=None
        state.put('estate_onboarding',key,result,revision=revision)
    if args.enable_config:
        if not accepted:raise ValueError('ESTATE_CANNOT_ENABLE_BEFORE_READY')
        if not args.publish_readiness:raise ValueError('ESTATE_ENABLE_REQUIRES_PUBLISHED_READINESS')
        path=Path(args.enable_config);value=json.loads(path.read_text(encoding='utf-8-sig'))
        if value.get('version')!='estate-config/1' or value.get('id')!=spec['graph']['estate']:
            raise ValueError('ESTATE_ENABLE_CONFIG_IDENTITY_DIFFERS')
        value['mode']='live';path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'stages':[{k:r[k] for k in ('stage','status')} for r in result['stages']],'coverage':result['coverage']}))
    return 0 if accepted else 2

if __name__=='__main__':raise SystemExit(main())
