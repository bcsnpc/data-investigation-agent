"""Explicit approved, single-query catalog diagnostic through native Power BI."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import Request, build_opener
import re
from urllib.error import HTTPError, URLError
from uuid import UUID

from investigator.onboarding import ModelStore
from investigator.native_diagnostics import run
from metadata_auth import FabricCliTokens, NoRedirect
from metadata_config import load_config, ROOT, worker_configuration
from investigator.native_identity import KEY, profile, make, require, allows


class NativeRejected(RuntimeError):
    """The service answered and refused the query: deterministic, not uncertain."""
    def __init__(self,http_status,service_error_code=None):
        super().__init__('Native service rejected the query')
        self.http_status=http_status if type(http_status) is int else None
        self.service_error_code=service_error_code if isinstance(service_error_code,str) else None


def worker_failure(exc):
    """Classify a worker failure. Only genuinely uncertain completion is reported
    as uncertain. A 4xx is an answer from the service, not a lost request; a 5xx
    or a transport-level failure may hide a query that ran, so it stays uncertain."""
    failure={'error':type(exc).__name__}
    if isinstance(exc,HTTPError):
        failure['http_status']=exc.code if type(exc.code) is int else None
        code=None
        try:
            body=json.loads(exc.read(20001)[:20000])
            code=(body.get('error') or {}).get('code')
        except Exception:
            pass
        if isinstance(code,str) and re.fullmatch(r'[A-Za-z0-9_.]{1,80}',code):
            failure['service_error_code']=code
        failure['completion_uncertain']=not (type(exc.code) is int and 400<=exc.code<500)
    else:
        failure['completion_uncertain']=isinstance(exc,(TimeoutError,URLError))
    diagnostic=getattr(exc,'native_diagnostic',None)
    if isinstance(diagnostic,dict):
        stage=diagnostic.get('stage')
        if stage in ('input','connection','query','not_recorded'):failure['native_stage']=stage
        codes=diagnostic.get('codes',[])
        if isinstance(codes,list):failure['native_codes']=[c for c in codes[:10] if isinstance(c,str) and re.fullmatch(r'AADSTS\d{5,6}|0x[0-9A-Fa-f]{8}',c)]
    return failure


def execute(request,tenant,reader=None,authentication=None,*,identity_observer=None,timeout_seconds=90,transport_config=None):
    if type(timeout_seconds) is not int or not 1<=timeout_seconds<=90:raise ValueError('Native query timeout bound')
    if identity_observer is not None and (reader is None or not callable(identity_observer)):
        raise ValueError('Native identity observer requires a bound reader')
    workspace=str(UUID(request['workspace']));model=str(UUID(request['native_model_id']))
    if reader is None:
        if (authentication or {}).get('mode')=='key_vault_user_cache':raise ValueError('Cached native reader identity required')
        if request.get('requires_native_reader'):raise ValueError('Discovered execution requires a read-only reader')
        token=FabricCliTokens(tenant).get_token('https://analysis.windows.net/powerbi/api/.default')
    else:
        profile(reader)
        if reader['tenant_id'] != tenant or not allows(reader,workspace,model):
            raise ValueError('Native reader target differs')
        if reader['mode']=='federated_reader':
            from investigator.adapters.vault_user_cache import credential, provider
            auth=credential(authentication or {})
            if auth['mode']!='federated_reader' or any(auth[k]!=reader[k] for k in ('tenant_id','principal_id')):
                raise ValueError('Federated reader credential binding differs')
            token=provider(auth).get_token('https://analysis.windows.net/powerbi/api/.default')
        elif reader['mode']=='managed_identity':
            from investigator.adapters.managed_identity import Tokens,validate
            credential=validate({k:authentication[k] for k in ('mode','tenant_id','client_id','principal_id')}) if authentication else None
            if credential is None or credential['principal_id']!=reader['principal_id'] or credential['tenant_id']!=tenant:
                raise ValueError('Managed identity reader credential binding differs')
            token=Tokens(credential).get_token('https://analysis.windows.net/powerbi/api/.default')
        elif (authentication or {}).get('mode') == 'key_vault_user_cache':
            from investigator.adapters.vault_user_cache import credential, Tokens, PBI
            auth = credential(authentication)
            if any(auth[k] != reader[k] for k in ('tenant_id','principal_id','account')):
                raise ValueError('Native cached reader binding differs')
            token = Tokens(auth).get_token(PBI)
        else:
            from connect_fixture_reader import application, token as reader_token
            token=reader_token(application(tenant),reader['account'],tenant,'https://analysis.windows.net/powerbi/api/.default')
        import base64
        part=token.split('.')[1]
        claims=json.loads(base64.urlsafe_b64decode(part+'='*(-len(part)%4)))
        if claims.get('oid') != reader['principal_id']:
            raise ValueError('Native reader principal differs')
        if transport_config is not None and (claims.get('tid') != tenant or claims.get('aud') not in
                ('https://analysis.windows.net/powerbi/api','00000009-0000-0000-c000-000000000000')):
            raise ValueError('XMLA reader tenant or audience differs')
        if identity_observer is not None:
            # Trusted deployment observer only. Never forward the bearer,
            # credential, roles, account claims or an arbitrary decoded object.
            observed={key:claims[key] for key in ('aud','tid','oid','appid','azp')
                      if isinstance(claims.get(key),str)}
            identity_observer(observed)
    if transport_config is not None:
        if reader is None:raise ValueError('XMLA queries require the native reader identity')
        from investigator.adapters.xmla_query import read
        decoded=read(transport_config,request,token,timeout_seconds=timeout_seconds)
        response=json.loads(decoded,parse_float=Decimal)
        evidence=make(response,request,reader)
        return decoded.rstrip()[:-1]+','+json.dumps(KEY)+':'+json.dumps(evidence)+'}'
    body={'queries':[{'query':request['query']}],'serializerSettings':{'includeNulls':True}}
    http=Request(f'https://api.powerbi.com/v1.0/myorg/groups/{workspace}/datasets/{model}/executeQueries',
                 data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    from investigator.live_gateway import open_http
    with open_http(build_opener(NoRedirect()),http,timeout=timeout_seconds) as response:
        raw=response.read(2*1024*1024+1)
    if len(raw)>2*1024*1024:raise ValueError('Native response exceeds budget')
    decoded=raw.decode('utf-8')
    if reader is not None:
        response=json.loads(decoded,parse_float=Decimal)
        evidence=make(response,request,reader)
        # Append only our metadata, preserving the provider's exact numeric JSON.
        decoded=decoded.rstrip()
        if not decoded.endswith('}'):raise ValueError('Expected native response object')
        decoded=decoded[:-1]+','+json.dumps(KEY)+':'+json.dumps(evidence)+'}'
    return decoded


def transport(config, request):
    """Trusted native worker, also used by the durable operator runtime."""
    if request['workspace'] != config['fabric']['workspace_id']:
        raise ValueError('Workspace differs')
    reader=config['fabric'].get('native_reader')
    if reader is not None:
        profile(reader)
        if not allows(reader,request['workspace'],request['native_model_id']):
            raise ValueError('Native model is outside reader allowlist')
    with tempfile.TemporaryDirectory() as directory:
        frozen=Path(directory)/'profile.json'
        frozen.write_text(json.dumps(worker_configuration(config,request)),encoding='utf-8')
        from investigator.tape_worker import run as worker_run
        p=worker_run([config['fabric']['auth']['python'],str(ROOT/'scripts/run_native_diagnostic.py'),
            '--config',str(frozen),'--transport-worker'],input=json.dumps(request),
            capture_output=True,text=True,encoding='utf-8',timeout=120)
    if p.returncode:
        try:failure=json.loads(p.stdout)
        except (ValueError,TypeError):failure={}
        if isinstance(failure,dict) and failure.get('completion_uncertain') is True:
            raise TimeoutError('Native completion is uncertain')
        if isinstance(failure,dict) and failure.get('error')=='HTTPError' and failure.get('completion_uncertain') is False:
            raise NativeRejected(failure.get('http_status'),failure.get('service_error_code'))
        raise RuntimeError('Native transport unavailable')
    response=json.loads(p.stdout,parse_float=Decimal)
    return require(response,request,reader) if reader is not None else response


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--database',type=Path)
    parser.add_argument('--environment')
    parser.add_argument('--plan',type=Path)
    parser.add_argument('--approve',action='store_true')
    parser.add_argument('--transport-worker',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args();config=load_config(args.config)
    if args.transport_worker:
        try:
            request=json.load(sys.stdin)
            if request['workspace']!=config['fabric']['workspace_id']:raise ValueError('Workspace differs')
            options={'transport_config':config['fabric']['dax_transport']} if 'dax_transport' in config['fabric'] else {}
            print(execute(request,config['fabric']['auth']['tenant_id'],config['fabric'].get('native_reader'),config['fabric']['auth'],**options))
        except Exception as exc:
            print(json.dumps(worker_failure(exc)));raise SystemExit(1)
    else:
        if not args.approve or not args.plan or not args.database or not args.environment:
            parser.error('Explicit --approve, --plan, --database and --environment required')
        plan=json.loads(args.plan.read_text(encoding='utf-8-sig'))
        store=ModelStore(args.database,config['storage']['database'],args.environment)
        if store.get(plan['model_id'])['workspace']!=config['fabric']['workspace_id']:parser.error('Workspace differs')
        result=run(store,plan,lambda request:transport(config,request));print(json.dumps(result))
        raise SystemExit(0 if result['status']=='COMPLETED' else 1)
