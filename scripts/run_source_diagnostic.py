"""Explicit operator invocation of one metadata-bound source aggregate."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from investigator.onboarding import ModelStore
from investigator.source_diagnostics import run, snapshot
from investigator.source_scope import describe
from metadata_config import load_config, ROOT
from sql_connect_retry import read_with_retry
from sql_layer_policy import policy as layer_policy


class SourceReadError(RuntimeError):
    def __init__(self, number=None, kind=None, attempts=None, *, stage=None, guard=None):
        super().__init__('Source transport unavailable')
        self.error_number = number if type(number) is int else None
        self.error_kind = kind if kind in ('SqlException', 'InvalidOperationException', 'MethodException', 'ArgumentException') else 'TransportError'
        self.connection_attempts = attempts
        self.stage=stage if stage in ('setup','token','connect','query') else 'unknown'
        self.read_only_guard={}
        if isinstance(guard,dict) and guard.get('guard') in ('sql_database_permissions','sql_object_permissions'):
            self.read_only_guard['guard']=guard['guard']
            from investigator.adapters.sql_permission_sources import validate_result
            if 'sources' in guard:self.read_only_guard['sources']=validate_result(guard['sources'])
            count=guard.get('unexpected_permission_count')
            if type(count)is int and 0<=count<=10000:self.read_only_guard['unexpected_permission_count']=count
            from investigator.adapters.sql_guard_diagnostics import permission_label
            label=permission_label(guard.get('unexpected_permission'))
            if label is not None:self.read_only_guard['unexpected_permission']=label


class SourceReadTimeout(TimeoutError):
    def __init__(self, attempts):
        super().__init__('Source completion is uncertain')
        self.connection_attempts = attempts


def read_once(config, request):
    from investigator.adapters.sql_connections import for_request
    config = for_request(config, request)
    payload = {'server': config['sql']['server'], 'database': config['sql']['database'],
               'query': request.get('query',''), 'parameters': request.get('parameters',[])}
    managed = config['sql']['auth'].get('mode') in ('managed_identity','federated_reader','key_vault_user_cache')
    if managed:
        from investigator.adapters.vault_user_cache import credential
        payload['authentication'] = credential(config['sql']['auth'])
        command = [sys.executable, str(ROOT/'scripts/managed_sql_worker.py')]
    else:
        payload['credential_file'] = config['sql']['auth']['credential_file']
        command = ['powershell', '-NoProfile', '-NonInteractive', '-File', str(ROOT/'infra/scripts/Read-CatalogAggregate.ps1')]
    if request.get('control_mode')=='PREWARM':payload['control_mode']='PREWARM'
    if request.get('response_mode')=='records':
        payload.update(response_mode='records',max_rows=request['max_rows'],result_columns=request['result_columns'])
    if request.get('require_read_only'):
        payload.update(require_read_only=True,read_only_objects=request['read_only_objects'])
    from investigator.physical_reads import run as physical_run
    completed = physical_run(command,
        input=json.dumps(payload), capture_output=True, text=True, encoding='utf-8',
        timeout=layer_policy(config,request)['worker_timeout_seconds'])
    if len(completed.stdout) > (2*1024*1024 if request.get('response_mode')=='records' else 8192):
        raise RuntimeError('Source transport unavailable')
    result = json.loads(completed.stdout)
    if completed.returncode:
        return {'error':'SQL_READ_FAILED','stage':result.get('stage','unknown'),
                'sql_error_number':result.get('error_number'),'error_kind':result.get('error_kind'),
                'read_only_guard':result.get('read_only_guard')}
    return result


def transport(config, request):
    result=read_with_retry(lambda:read_once(config,request),serverless=layer_policy(config,request)['serverless'])
    if result.get('error') == 'SQL_READ_TIMEOUT' or (result.get('stage')=='query' and result.get('sql_error_number')==-2):
        raise SourceReadTimeout(result['connection_attempts'])
    if result.get('error'):
        raise SourceReadError(result.get('sql_error_number'),result.get('error_kind'),result['connection_attempts'],stage=result.get('stage'),guard=result.get('read_only_guard'))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--plan', type=Path)
    parser.add_argument('--catalog-model-id')
    parser.add_argument('--approve', action='store_true')
    args = parser.parse_args()
    config = load_config(args.config)
    store = ModelStore(args.database, config['storage']['database'], args.environment)
    if args.catalog_model_id:
        if args.plan:parser.error('Choose catalog discovery or a plan')
        model = store.get(args.catalog_model_id)
        objects, columns = snapshot(store, model, config)
        print(json.dumps({'model_id': model['id'], 'revision': model['revision'], 'context_id': model['context_id'],
              'objects': [{'id': a['id'], 'schema': a['metadata']['schema_name'], 'name': a['metadata']['name'],
                           'columns': [{'id': c['id'], 'name': c['metadata']['name'], 'type': c['metadata']['data_type'],
                                        'filter_capability':describe(c['metadata'])}
                                       for c in columns.values() if c['parent_id'] == a['id']]} for a in objects.values()]}))
    else:
        if not args.approve or not args.plan:parser.error('Explicit --plan and --approve required')
        plan = json.loads(args.plan.read_text(encoding='utf-8-sig'))
        result = run(store, plan, config, lambda request: transport(config, request))
        print(json.dumps(result))
        raise SystemExit(0 if result['status'] == 'COMPLETED' else 1)
