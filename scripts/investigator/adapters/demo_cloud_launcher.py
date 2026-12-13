"""Managed-identity execution of the existing CLI-shaped runner transport port."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit, parse_qs
import zlib


def file_template(template, bootstrap):
    """Same compressed, hash-checked file transport as the qualified local path."""
    bootstrap_bytes=bootstrap.encode('utf8')
    if len(bootstrap_bytes)>4000000:raise ValueError('FILE_BOOTSTRAP_ARGUMENT_BOUND')
    value = copy.deepcopy(template)
    if len(value.get('containers', [])) != 1: raise ValueError('SINGLE_WORKER_REQUIRED')
    container = value['containers'][0]
    env = {v['name']:v['value'] for v in container['env'] if 'value' in v}
    raw = env['DIA_RUNNER_ESTATE_JSON'].encode('utf8')
    sha = hashlib.sha256(raw).hexdigest()
    encoded = base64.b64encode(zlib.compress(raw,9)).decode('ascii')
    if len(encoded) >= 1000000: raise ValueError('FILE_CONFIG_BOUND')
    if zlib.decompress(base64.b64decode(encoded)) != raw: raise ValueError('FILE_CONFIG_ROUNDTRIP')
    container['command'] = ['python','-c',bootstrap]
    container['args'] = []
    container['env'] = [v for v in container['env'] if v['name'] not in ('DIA_RUNNER_ESTATE_JSON','DIA_PLATFORM_GATEWAY_POLICY')]
    container['env'] += [{'name':'DIA_HEALTHNET_FILE_CONFIG_PARTS','value':str((len(encoded)+59999)//60000)},
                         {'name':'DIA_HEALTHNET_CONFIG_SHA256','value':sha},
                         {'name':'DIA_HEALTHNET_STARTUP_ONLY','value':'0'}]
    container['env'] += [dict(name='DIA_HEALTHNET_FILE_CONFIG_'+str(i//60000),value=encoded[i:i+60000]) for i in range(0,len(encoded),60000)]
    if len(bootstrap_bytes)>=120000:
        # Transport the identical startup program in bounded chunks, just like
        # the existing config. No engine code, input or permissions change.
        packed=base64.b64encode(zlib.compress(bootstrap_bytes,9)).decode('ascii')
        if len(packed)>1000000:raise ValueError('FILE_BOOTSTRAP_ARGUMENT_BOUND')
        prefix='DIA_WEB_BOOTSTRAP_'
        if any(v['name'].startswith(prefix) for v in container['env']):raise ValueError('BOOTSTRAP_ENV_COLLISION')
        container['env'] += [dict(name=prefix+str(i//60000),value=packed[i:i+60000]) for i in range(0,len(packed),60000)]
        count=(len(packed)+59999)//60000
        digest=hashlib.sha256(bootstrap_bytes).hexdigest()
        loader=("import os,base64,zlib,hashlib; "
                "b=zlib.decompress(base64.b64decode(''.join(os.environ.pop('DIA_WEB_BOOTSTRAP_'+str(i)) for i in range("+str(count)+")))); "
                "assert hashlib.sha256(b).hexdigest()=="+repr(digest)+"; "
                "exec(compile(b,'<verified-bootstrap>','exec'))")
        container['command']=['python','-c',loader]
    if max(len(v.get('value','')) for v in container['env']) >= 120000: raise ValueError('FILE_ENVIRONMENT_BOUND')
    return value, dict(config_sha256=sha, original_bytes=len(raw), compressed_characters=len(encoded),
                       roundtrip_identical=True, image=container['image'], image_unchanged=True, run_id=json.loads(raw).get('run_id'))


def descriptor_bootstrap(base, blueprint, descriptor, materializer_source):
    """Materialize approved ticket-only input, then invoke the same runner.

    The descriptor and immutable blueprint are bound by hashes. Native archive
    bytes and all engine code remain unchanged.
    """
    from ..demo_cloud_inputs import canonical
    encoded = base64.b64encode(zlib.compress(canonical(blueprint), 9)).decode('ascii')
    sha = hashlib.sha256(canonical(blueprint)).hexdigest()
    if descriptor.get('size', 0) > 13000000: raise ValueError('TICKET_DESCRIPTOR_BOUND')
    original = "try:result=run(config,next(iter(config['checks'])))"
    if base.count(original) != 1: raise ValueError('BOOTSTRAP_ENTRY_NOT_UNIQUE')
    prelude = (
        '\nfrom cloud_stage_worker import transport,extract\n'
        'download,_=transport(config["capture"])\n'
        'blueprint_raw=zlib.decompress(base64.b64decode('+repr(encoded)+'))\n'
        'assert hashlib.sha256(blueprint_raw).hexdigest()=='+repr(sha)+'\n'
        'materializer={}\nexec('+repr(materializer_source)+',materializer)\n'
        'descriptor_raw=download('+repr(descriptor['url'])+','+str(descriptor['size']+1)+')\n'
        'materializer["materialize"](descriptor_raw,json.loads(blueprint_raw),descriptor_sha256='+repr(descriptor['sha256'])+',download=download,extract=extract,root="/inputs")\n'
        'config.pop("input",None)\n'
    )
    instrumented='\nfrom investigator.worker_console import bootstrap_stage\nwith bootstrap_stage(config):\n'+''.join('    '+line+'\n' for line in prelude.splitlines() if line.strip())
    return base.replace(original, instrumented+original)


class BeforeStartError(RuntimeError):
    """The transport has not attempted the Azure start POST."""


class ManagedIdentityCommands:
    """No subprocess or az login: exact allowed control commands become ARM calls."""
    def __init__(self, transport, bootstrap, *, record=lambda value:None):
        self.transport, self.bootstrap, self.record = transport, bootstrap, record
        self.start_attempted = False

    def __call__(self, args, **kwargs):
        def option(name): return args[args.index(name)+1]
        if 'scripts/dia.py' in ' '.join(args).replace('\\','/') and args[-2:] == ['--runtime','azure']:
            from ..unified_runner import load, azure_launch
            config = load(option('--estate'))
            result = azure_launch(config,args[3],execute=self)
        elif 'containerapp' in args:
            tail = args[args.index('containerapp'):]
            if tail[:3] == ['containerapp','job','show'] and option('--ids') == self.transport.job:
                result = self.transport.job_definition()
            elif tail[:4] == ['containerapp','job','execution','show'] and option('-n') == self.transport.job.rsplit('/',1)[-1]:
                result = self.transport.status(option('--job-execution-name'))
            elif (tail[:4] == ['containerapp','job','execution','list']
                  and option('--resource-group') == self.transport.job.split('/')[4]
                  and option('--subscription') == self.transport.job.split('/')[2]):
                result = self.transport.executions(option('--name'))
            else: raise ValueError('CLOUD_CONTROL_OPERATION_NOT_APPROVED')
        elif 'rest' in args and option('--method').lower() == 'post':
            target = urlsplit(option('--url'))
            if target.scheme!='https' or target.netloc!='management.azure.com' or target.path != self.transport.job+'/start':
                raise ValueError('CLOUD_JOB_SCOPE_REFUSED')
            template = json.loads(Path(option('--body').removeprefix('@')).read_bytes())
            template, proof = file_template(template,self.bootstrap)
            self.record(proof)
            self.start_attempted = True  # Set BEFORE dispatch: a timeout remains uncertain.
            result = self.transport.start(template)
            self.record({'kind':'CLOUD_JOB_STARTED','execution_name':result.get('name'),
                         'run_id':proof['run_id'],'image':proof['image']})
        else: raise ValueError('CLOUD_CONTROL_OPERATION_NOT_APPROVED')
        return subprocess.CompletedProcess(args,0,json.dumps(result),'')

    def fetch(self,url):
        parts = urlsplit(url)
        if parts.scheme != 'https' or parts.netloc != self.transport.account + '.blob.core.windows.net' or parts.fragment:
            raise ValueError('CLOUD_CAPTURE_HOST_REFUSED')
        if parts.path.rstrip('/') == '/captures' and parts.query:
            values = parse_qs(parts.query, strict_parsing=True)
            if set(values) != {'restype','comp','prefix'} or values['restype'] != ['container'] or values['comp'] != ['list'] or len(values['prefix']) != 1:
                raise ValueError('CLOUD_CAPTURE_LIST_REFUSED')
            return self.transport.list_captures(values['prefix'][0])
        if not parts.path.startswith('/captures/') or parts.query:
            raise ValueError('CLOUD_CAPTURE_HOST_REFUSED')
        return self.transport.capture(parts.path[len('/captures/'):])



def user(runner, transport, bootstrap, *, control=lambda value:None):
    from .investigator_harness_user import AzureCLIUser
    commands = ManagedIdentityCommands(transport,bootstrap,record=control)
    result = AzureCLIUser(runner,execute=commands,fetch=commands.fetch,control=control)
    original_submit = result.submit
    def submit(ticket):
        try:return original_submit(ticket)
        except Exception as error:
            if not commands.start_attempted:
                raise BeforeStartError(str(error)) from error
            raise
    result.submit = submit
    original_poll = result.poll
    def poll(run):
        state=original_poll(run)
        # Azure can briefly report Unknown immediately after accepting a start.
        # Only explicit terminal states permit the harness to fetch an outcome.
        if state.get('status') not in ('Succeeded','Completed','Failed','Stopped','Cancelled','Canceled'):
            state={**state,'native_status':state.get('status'),'status':'Running'}
        return state
    result.poll = poll
    return result
