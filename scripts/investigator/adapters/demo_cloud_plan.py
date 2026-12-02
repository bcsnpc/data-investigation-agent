"""Ticket-only input preparation for the existing pinned job launcher."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from ..demo_cloud_inputs import canonical, ticket_files
from .demo_cloud_launcher import descriptor_bootstrap, user


def prepare(request, identity, *, blueprint, runner_config, transport, root,
            bootstrap, materializer_source, image, control=lambda row:None):
    from demo_native_installation import rebind_capture, check_frozen_case_budget
    from ..demo_conversation import worker_text
    check_frozen_case_budget(request.get('_demo_remaining_microdollars', 3000000))
    if '@sha256:' not in image: raise ValueError('QUALIFIED_IMAGE_DIGEST_REQUIRED')
    descriptor={'text':worker_text(request), 'config_reference':'sha256:'+hashlib.sha256(canonical(blueprint)).hexdigest()}
    if request.get('screenshot'):descriptor['screenshot']=request['screenshot']
    files=ticket_files(descriptor, blueprint)
    uploaded=transport.create_input(identity, **descriptor)
    cfg=deepcopy(runner_config);old=cfg['run_id'];cfg['run_id']=identity;cfg['image']=image
    old_prefix=cfg['capture']['prefix'];cfg['capture']['prefix']='demo-kit/runner'
    env=json.loads(json.dumps(cfg['environment']).replace(old, identity))
    policy=rebind_capture(json.loads(env['DIA_PLATFORM_GATEWAY_POLICY']),
        account_url=cfg['capture']['account_url'], old_prefix=old_prefix,
        new_prefix=cfg['capture']['prefix'], run_id=identity)
    channel=cfg['capture']['channel'];grants=policy['identities'][channel].get('http',[])
    original=[g for g in grants if g.get('method')=='GET' and g.get('url')==cfg['input']['url']]
    if len(original)!=1:raise ValueError('IMMUTABLE_ARCHIVE_EXACT_READ_REQUIRED')
    # Retain the original archive grant and add only the exact new descriptor URL.
    if blueprint['archive']['url']!=cfg['input']['url']:raise ValueError('ARCHIVE_BINDING_DIFFERS')
    grants.append({**deepcopy(original[0]),'url':uploaded['url']})
    env['DIA_PLATFORM_GATEWAY_POLICY']=json.dumps(policy,sort_keys=True)
    env['DIA_DEMO_PROGRESS']='1';cfg['environment']=env
    cfg['checks']={'demo':{'kind':'guided-investigation','options':{'spec':{'path':'/inputs/demo-spec.json','sha256':hashlib.sha256(files['demo-spec.json']).hexdigest()}}}}
    # This declares the exact download for preflight. The file transport consumes
    # the descriptor before the unchanged engine runs, without treating it as ZIP.
    cfg['input']={'url':uploaded['url'],'sha256':uploaded['sha256'],'directory':'/inputs',
                  'compressed_limit':uploaded['size']+1,'expanded_limit':blueprint['archive']['expanded_limit']}
    folder=Path(root)/identity;folder.mkdir(parents=True,exist_ok=False)
    path=folder/'runner.json';path.write_bytes(canonical(cfg))
    entry=descriptor_bootstrap(bootstrap,blueprint,uploaded,materializer_source)
    native=user(path,transport,entry,control=control)
    return native, {'id':identity,'target':'demo',**json.loads(files['demo-ticket.json'])}
