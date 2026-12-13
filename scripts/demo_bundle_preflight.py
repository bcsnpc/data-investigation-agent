"""Zero-intake validation of the immutable bundle used by a pinned worker.

Uses the worker's own schema loaders. No credentials, estate reads, model calls,
budget mutations or ticket handlers are invoked by validation.
"""
import base64
import hashlib
import json
import time
from pathlib import Path
import zlib


def validate_materialized(config, blueprint, estate, root):
    from investigator.estate_manifest import load
    from investigator.estate_config import validate
    validate(estate)
    # Mirror the existing admission rule before a deployment can be promoted.
    observation=config.get("platform_cost_observation")
    if observation is not None and time.time()-float(observation["observed_at"])>86400:
        raise ValueError("RUNNER_PLATFORM_COST_OBSERVATION_STALE")
    root=Path(root).resolve()
    def local(path):
        if not isinstance(path,str) or not path.startswith('/inputs/'):
            raise ValueError('PREFLIGHT_INPUT_PATH_REQUIRED')
        target=(root/path.removeprefix('/inputs/')).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            raise ValueError('PREFLIGHT_INPUT_PATH_INVALID')
        return target
    selected=local(config['manifest']);load(selected)
    manifests=[]
    for path in sorted(root.rglob('*.json')):
        value=json.loads(path.read_bytes())
        if isinstance(value,dict) and value.get('version') in ('estate-manifest-v1','estate-config/1'):
            load(path)
            manifests.append(hashlib.sha256(path.read_bytes()).hexdigest())
    references=[]
    def check(value):
        if isinstance(value,dict):
            if isinstance(value.get('path'),str) and value['path'].startswith('/inputs/') and 'sha256' in value:
                actual=hashlib.sha256(local(value['path']).read_bytes()).hexdigest()
                if actual!=value['sha256']:raise ValueError('PREFLIGHT_REFERENCE_HASH_DIFFERS')
                references.append(actual)
            for child in value.values():check(child)
        elif isinstance(value,list):
            for child in value:check(child)
    # The launcher replaces the ticket reference with each submitted descriptor.
    # Dry mode has no ticket; all immutable deployment references are checked.
    check({k:v for k,v in blueprint['spec'].items() if k!='ticket'})
    return {'status':'CONFIG_VALIDATED_NO_INTAKE','bundle_sha256':blueprint['archive']['sha256'],
            'estate_sha256':hashlib.sha256(json.dumps(estate,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            'selected_manifest_sha256':hashlib.sha256(selected.read_bytes()).hexdigest(),
            'manifest_sha256s':manifests,'reference_count':len(references),
            'ticket_runs':0,'ai_calls':0,'estate_reads':0}


def bootstrap(base, blueprint, estate, validation_source):
    """Replace the sole ticket entry with config validation and an early exit."""
    marker="try:result=run(config,next(iter(config['checks'])))"
    if base.count(marker)!=1:raise ValueError('PREFLIGHT_ENTRY_NOT_UNIQUE')
    packed=base64.b64encode(zlib.compress(json.dumps({'blueprint':blueprint,'estate':estate},sort_keys=True).encode(),9)).decode()
    prefix=base.split(marker)[0]
    return prefix + (
        '\nfrom cloud_stage_worker import transport,extract\n'
        'download,_=transport(config["capture"])\n'
        'inputs=json.loads(zlib.decompress(base64.b64decode('+repr(packed)+')))\n'
        'archive=inputs["blueprint"]["archive"]\n'
        'raw_archive=download(archive["url"],archive["compressed_limit"])\n'
        'assert len(raw_archive)<=archive["compressed_limit"]\n'
        'extract(raw_archive,Path("/inputs"),expected=archive["sha256"],expanded_limit=archive["expanded_limit"])\n'
        'validator={}\nexec('+repr(validation_source)+',validator)\n'
        'result=validator["validate_materialized"](config,inputs["blueprint"],inputs["estate"],"/inputs")\n'
        'result["image_source"]=json.loads(Path("/app/image-source-manifest.json").read_bytes())["engine_revision"]\n'
        'result["config_sha256"]=expected\n'
        'from investigator.run_capture import blob_sink\n'
        'blob_sink(config["capture"])(config["run_id"]+"/run-record.json",canonical(result))\n'
        'print(json.dumps(result),flush=True)\nraise SystemExit(0)\n')


def require_receipt(receipt, *, blueprint, estate, image, native_execution):
    """Promotion fails closed unless the exact bundle passed in the exact image."""
    properties=native_execution['properties']
    containers=properties.get('template',{}).get('containers',[])
    estate_sha=hashlib.sha256(json.dumps(estate,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if (properties.get('status')!='Succeeded' or len(containers)!=1 or containers[0].get('image')!=image
            or receipt.get('status')!='CONFIG_VALIDATED_NO_INTAKE'
            or receipt.get('bundle_sha256')!=blueprint['archive']['sha256']
            or receipt.get('estate_sha256')!=estate_sha
            or any(receipt.get(key)!=0 for key in ('ticket_runs','ai_calls','estate_reads'))):
        raise ValueError('STAGING_WORKER_PREFLIGHT_NOT_PROVEN')
    return True
