"""Ticket-only input preparation for the existing pinned job launcher."""
from ..admission_policy import deployment_limits
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from ..demo_cloud_inputs import canonical, ticket_files
from .demo_cloud_launcher import descriptor_bootstrap, user


def packaging_selftest():
    """Exercise lazy capture validation in the curated image without I/O."""
    from demo_native_installation import rebind_capture
    account='https://testaccount.blob.core.windows.net'
    policy={'identities':{'worker':{'runner_captures':[{'account_url':account,
        'prefix':'old','run_id':'a'*32,'max_bytes':1024}]}}}
    checked=rebind_capture(policy,account_url=account,old_prefix='old',
        new_prefix='demo-kit/runner',run_id='a'*32)
    assert checked['identities']['worker']['runner_captures'][0]['prefix']=='demo-kit/runner'


def prepare(request, identity, *, blueprint, runner_config, transport, root,
            bootstrap, materializer_source, image, control=lambda row:None):
    from demo_native_installation import rebind_capture, check_frozen_case_budget
    from ..demo_conversation import worker_text
    check_frozen_case_budget(request.get('_demo_remaining_microdollars', deployment_limits('demo').per_ticket_microdollars))
    if request.get('_demo_remaining_microdollars',deployment_limits('demo').per_ticket_microdollars)<deployment_limits('demo').per_ticket_microdollars and not request.get('_demo_continuation'):
        raise ValueError('TICKET_CONTINUATION_REQUIRED_FOR_REMAINING_BUDGET')
    if '@sha256:' not in image: raise ValueError('QUALIFIED_IMAGE_DIGEST_REQUIRED')
    descriptor={'text':worker_text(request), 'config_reference':'sha256:'+hashlib.sha256(canonical(blueprint)).hexdigest()}
    if request.get('_demo_continuation'):
        from ..ticket_continuation import validate
        descriptor['continuation'] = validate(request['_demo_continuation'])
    if request.get('screenshot'):descriptor['screenshot']=request['screenshot']
    files=ticket_files(descriptor, blueprint)
    cfg=deepcopy(runner_config);old=cfg['run_id'];cfg['run_id']=identity;cfg['image']=image
    # ManagedIdentityCommands consumes this fixed command marker in-process.
    # Do not carry the laptop's Windows Python executable into Linux validation.
    cfg.setdefault('deployment',{})['cli']=['az']
    old_prefix=cfg['capture']['prefix'];cfg['capture']['prefix']='demo-kit/runner'
    archive_url=cfg['input']['url'];channel=cfg['capture']['channel']
    source_policy=json.loads(cfg['environment']['DIA_PLATFORM_GATEWAY_POLICY'])
    archive_slots=[i for i,g in enumerate(source_policy['identities'][channel].get('http',[]))
                   if g.get('method')=='GET' and g.get('url')==archive_url]
    if len(archive_slots)!=1:raise ValueError('IMMUTABLE_ARCHIVE_EXACT_READ_REQUIRED')
    if blueprint['archive']['url']!=archive_url:raise ValueError('ARCHIVE_BINDING_DIFFERS')
    env=json.loads(json.dumps(cfg['environment']).replace(old, identity))
    rebound_policy=json.loads(env['DIA_PLATFORM_GATEWAY_POLICY'])
    # The archive can contain the previous execution ID in its immutable URL.
    # Rebind capture destinations, but retain this exact existing input grant.
    rebound_policy['identities'][channel]['http'][archive_slots[0]]['url']=archive_url
    policy=rebind_capture(rebound_policy,
        account_url=cfg['capture']['account_url'], old_prefix=old_prefix,
        new_prefix=cfg['capture']['prefix'], run_id=identity)
    grants=policy['identities'][channel].get('http',[])
    original=[g for g in grants if g.get('method')=='GET' and g.get('url')==cfg['input']['url']]
    if len(original)!=1:raise ValueError('IMMUTABLE_ARCHIVE_EXACT_READ_REQUIRED')
    # Retain the original archive grant and add only the exact new descriptor URL.
    uploaded=transport.create_input(identity, **descriptor)
    grants.append({**deepcopy(original[0]),'url':uploaded['url']})
    env['DIA_PLATFORM_GATEWAY_POLICY']=json.dumps(policy,sort_keys=True)
    env['DIA_DEMO_PROGRESS']='1'
    if request.get('_log_channel') in ('portal','teams','servicenow'):
        env['DIA_LOG_CHANNEL']=request['_log_channel']
    cfg['environment']=env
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
