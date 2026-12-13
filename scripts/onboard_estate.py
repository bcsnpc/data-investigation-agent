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
    parser.add_argument('--output',required=True)
    parser.add_argument('--publish-readiness',action='store_true')
    args=parser.parse_args(argv)
    manifest=load(args.manifest)
    spec=json.loads(Path(args.spec).read_text(encoding='utf-8-sig'))
    retained=json.loads(Path(args.assets).read_text(encoding='utf-8-sig'))
    assets=retained['assets'] if isinstance(retained,dict) else retained
    from investigator.shared_state import configured_state
    from investigator.live_gateway import current
    from investigator.adapters.onboarding_microsoft import MicrosoftOnboarding
    implementations={a['implementation'] for a in manifest['adapters']}
    ports={'microsoft':MicrosoftOnboarding}
    if len(implementations)!=1 or not implementations<=ports.keys():raise ValueError('ONBOARDING_ADAPTER_NOT_INSTALLED')
    scan=json.loads(Path(args.scan_config).read_text(encoding='utf-8-sig')) if args.scan_config else None
    adapter=ports[next(iter(implementations))](manifest,spec,assets,state=configured_state(),gateway=current(),scan_config=scan)
    from investigator.build_phase import operating_mode
    with operating_mode(category='SCAN'):
        try:result=qualify(manifest,adapter,engine=engine_hash())
        finally:adapter.close()
    output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    output.with_suffix('.md').write_text(markdown('Estate',result),encoding='utf-8')
    if args.publish_readiness:
        from investigator.estate_onboarding import require_ready
        require_ready(manifest,result,engine=engine_hash(),exceptions=manifest.get('onboarding_exceptions',()))
        state=configured_state();key=digest(manifest)
        try:revision=state.get('estate_onboarding',key)['revision']
        except KeyError:revision=0
        state.put('estate_onboarding',key,result,revision=revision)
    print(json.dumps({'status':result['status'],'stages':[{k:r[k] for k in ('stage','status')} for r in result['stages']],'coverage':result['coverage']}))
    return 0 if result['status']=='READY' else 2

if __name__=='__main__':raise SystemExit(main())
