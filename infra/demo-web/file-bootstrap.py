import sys,os,json,zlib,base64,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'/app/scripts')
raw=zlib.decompress(base64.b64decode(''.join(os.environ.pop('DIA_HEALTHNET_FILE_CONFIG_'+str(i))for i in range(int(os.environ.pop('DIA_HEALTHNET_FILE_CONFIG_PARTS'))))))
expected=os.environ.pop('DIA_HEALTHNET_CONFIG_SHA256');assert hashlib.sha256(raw).hexdigest()==expected
path=Path('/work/runner-estate.json');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);assert hashlib.sha256(path.read_bytes()).hexdigest()==expected
from investigator.unified_runner import load,run
from cloud_stage_environment import install
config=load(path);env=dict(config.get('environment',{}));install(environment=env)
policy_original=json.loads(config['environment']['DIA_PLATFORM_GATEWAY_POLICY']);policy_file=json.loads(Path(env['DIA_GATEWAY_POLICY']).read_bytes());assert policy_file==policy_original
canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode()
assert hashlib.sha256(canonical(policy_file)).hexdigest()==hashlib.sha256(canonical(policy_original)).hexdigest()
for key,value in env.items():
 if key not in ('DIA_PLATFORM_GATEWAY_POLICY','DIA_RUNNER_ESTATE_JSON'):os.environ[key]=value
assert max(len(str(k))+len(str(v))for k,v in os.environ.items())<120000
if os.environ.pop('DIA_HEALTHNET_STARTUP_ONLY','0')=='1':
 child=subprocess.check_output([sys.executable,'-c','print("CHILD_PYTHON_STARTED")'],text=True,timeout=15).strip();assert child=='CHILD_PYTHON_STARTED'
 result=dict(status='PYTHON_AND_CHILD_STARTED',config_sha256=expected,file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),gateway_canonical_sha256=hashlib.sha256(canonical(policy_file)).hexdigest(),gateway_unchanged=True,image_source=json.loads(Path('/app/image-source-manifest.json').read_bytes())['engine_revision'],engine_entry='unified_runner.load and cloud_stage_environment.install; no ticket handler invoked',ticket_runs=0,ai_calls=0,estate_reads=0)
 from investigator.run_capture import blob_sink
 blob_sink(config['capture'])(config['run_id']+'/run-record.json',canonical(result));print(json.dumps(result),flush=True);raise SystemExit(0)
try:result=run(config,next(iter(config['checks'])))
except Exception as error:
 print(json.dumps(dict(status='FAILED',error_type=type(error).__name__)),flush=True);raise SystemExit(1)
print(json.dumps({k:result[k]for k in('run_id','status','exit_code','exit_reason')}),flush=True)
raise SystemExit(result['exit_code'])
