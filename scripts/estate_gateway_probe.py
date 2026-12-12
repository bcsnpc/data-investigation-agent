"""Operator-only reader probes. No intake, investigation, case or AI provider."""
import argparse
import json
from pathlib import Path
import re
from time import monotonic


def probe(config, assets, request, *, ports=None, clock=monotonic):
    required={'name','surface','query','asset_ids'}
    if not isinstance(request,dict) or not required<=set(request)<=required|{'database','model_id'}:
        raise ValueError('PROBE_REQUEST_SHAPE')
    if request['surface'] not in ('source','fabric_sql','dax'):
        raise ValueError('PROBE_SURFACE')
    if not isinstance(request['name'],str) or not re.fullmatch('[a-z][a-z0-9-]{0,79}',request['name']):
        raise ValueError('PROBE_NAME')
    selected=[asset for asset in assets if asset['id'] in request['asset_ids']]
    if not selected or {asset['id'] for asset in selected}!=set(request['asset_ids']):
        raise ValueError('PROBE_OBJECT_OUTSIDE_CATALOG')
    surface=request['surface'];started=clock()
    if ports is None:
        from run_source_diagnostic import transport as source
        from run_native_diagnostic import transport as dax
        from fabric_sql_surface import read as fabric_sql
        ports={'source':source,'fabric_sql':fabric_sql,'dax':dax}
    if surface=='dax':
        if config['fabric']['auth'].get('mode') not in ('federated_reader','managed_identity'):
            raise ValueError('PROBE_WORKER_READER_REQUIRED')
        from investigator.query_dax import compile_query
        bound=compile_query(request['query'],selected,max_rows=250)
        payload={**bound,'workspace':config['fabric']['workspace_id'],'native_model_id':request['model_id'],
                 'requires_native_reader':True}
        response=ports['dax'](config,payload)
        rows=response['results'][0]['tables'][0].get('rows',[])
    else:
        from investigator.query_sql import compile_query
        bound=compile_query(request['query'],selected,max_rows=250)
        objects=[asset['metadata']['schema_name']+'.'+asset['metadata']['name'] for asset in selected]
        payload={**bound,'require_read_only':True,'read_only_objects':objects}
        if surface=='source':payload['response_mode']='records'
        auth=config['sql']['auth'] if surface=='source' else config['fabric']['sql_reader']
        if auth.get('mode') not in ('federated_reader','managed_identity'):
            raise ValueError('PROBE_WORKER_READER_REQUIRED')
        response=(ports['source'](config,payload) if surface=='source'
                  else ports['fabric_sql'](config,request['database'],payload))
        if response.get('read_only_verified') is not True:raise ValueError('PROBE_READ_ONLY_NOT_VERIFIED')
        rows=response['rows']
    if not isinstance(rows,list) or len(rows)>bound['max_rows']:raise ValueError('PROBE_RESULT_BOUND')
    return {'name':request['name'],'surface':surface,'rows':len(rows),
            'seconds':round(clock()-started,3),'row_cap':bound['max_rows'],
            'status':'PASS','reader_transport':'installed','gateway':'existing'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('manifest','catalog','probes','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--approve',action='store_true');args=parser.parse_args()
    if not args.approve:parser.error('Explicit operator --approve is required')
    from investigator.estate_manifest import load
    from investigator.adapters.estate_installation import configuration
    from investigator.live_gateway import current
    config=configuration(load(args.manifest));current()
    assets=json.loads(args.catalog.read_bytes())['assets'];requests=json.loads(args.probes.read_bytes())
    if not isinstance(requests,list) or not 1<=len(requests)<=8:raise ValueError('PROBE_BATCH_BOUND')
    results=[probe(config,assets,value) for value in requests]
    args.output.write_text(json.dumps({'version':1,'ai_calls':0,'investigations':0,'probes':results},indent=2),encoding='utf8')
    print(json.dumps({'ai_calls':0,'investigations':0,'probes':results}))

if __name__=='__main__':main()
