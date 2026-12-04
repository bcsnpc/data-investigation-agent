"""Stage only the web facade, existing launcher/readers and their common helpers."""
import argparse
import importlib
import json
from pathlib import Path
import shutil
import sys

SEEDS = (
 'demo_cloud_web','demo_cloud_installation','demo_native_installation',
 'investigator.estate_config','investigator.demo_projection','investigator.demo_conversation',
 'investigator.unified_runner','investigator.adapters.runner_deployment','investigator.adapters.runner_schedule',
 'investigator.postgres_connection','investigator.anthropic_credit','investigator.provider_tape_contract',
 'investigator.disk_hygiene','investigator.shared_usage','investigator.usage_governance',
 'investigator.model_spend','investigator.shared_writer_lease','investigator.demo_cloud_replies','investigator.demo_cloud_stop',
 'investigator.adapters.blob_artifacts','investigator.admission_policy','investigator.demo_service_identity','investigator.demo_teams_identity',
 'investigator.demo_report_routing',
)
FORBIDDEN = {'agent_loop.py','adaptive_runtime.py','cloud_guided_investigator.py','cloud_investigator.py',
             'runtime.py','workspace.py','ledger_investigator.py','agent_session.py'}


def presentation_estate(value):
    """Validate the real installation before projecting only portal metadata.

    The original worker bundle remains separate and hash-pinned. The portal has
    no native connector and never executes this presentation registry.
    """
    from copy import deepcopy
    from investigator.estate_config import validate
    checked=validate(value)
    result=deepcopy(checked)
    result['enabled']=False;result['installation']=None
    for connector in result['connectors']:connector['enabled']=False
    return validate(result)


def stage(output):
    root=Path(__file__).resolve().parents[1];output=Path(output).resolve()
    if output.exists() and any(output.iterdir()):raise ValueError('WEB_CONTEXT_MUST_BE_EMPTY')
    for name in SEEDS:importlib.import_module(name)
    files=set()
    for module in tuple(sys.modules.values()):
        path=getattr(module,'__file__',None)
        if not path:continue
        path=Path(path).resolve()
        if path.is_relative_to(root/'scripts') and path.suffix=='.py' and not path.name.startswith('test_') and path.name!=Path(__file__).name:
            files.add(path.relative_to(root))
    if any(path.name in FORBIDDEN for path in files):raise ValueError('ENGINE_IMPLEMENTATION_IN_WEB_CONTEXT')
    files.add(Path('config/deployment/admission.json'))
    files.update(Path('scripts')/p for p in ('investigator/build_phase_policy.json',))
    files.update(p.relative_to(root) for p in (root/'apps/demo-kit').rglob('*') if p.is_file())
    files.update(Path('infra/demo-web')/p for p in ('Dockerfile','requirements.txt','file-bootstrap.py'))
    output.mkdir(parents=True,exist_ok=True)
    for relative in sorted(files):
        target=output/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/relative,target)
    (output/'web-files.json').write_text(json.dumps(sorted(str(p).replace('\\','/') for p in files),indent=2)+'\n')
    return len(files)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    print('Web files staged:',stage(parser.parse_args().output))
