"""Zero-generation demo preflight over pinned saved traces and estate metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import socket
from unittest.mock import patch


def run(folder):
    root = Path(folder).resolve()
    index = json.loads((root / 'index.json').read_bytes())
    def read(reference):
        path = (root / reference['path']).resolve()
        if not path.is_relative_to(root) or path.stat().st_size > 128 * 1024 * 1024:
            raise ValueError('PREFLIGHT_INPUT_BOUND')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != reference['sha256']:
            raise ValueError('PREFLIGHT_INPUT_HASH_DIFFERS')
        return path, json.loads(raw)
    from demo_saved_replay import replay
    from investigator.estate_config import command as estate_validate
    rows, configs = [], []
    if not 1 <= len(index['cases']) <= 12: raise ValueError('PREFLIGHT_CASE_COUNT')
    with patch.object(socket.socket, 'connect', side_effect=RuntimeError('OFFLINE_PREFLIGHT_NETWORK_FORBIDDEN')):
        for reference in index['cases']:
            path, item = read(reference)
            result = replay(path, outcome_override=item['outcome'], records_override=item['records'], catalog_override=item['catalog'])
            rows.append(dict(case=item['id'], replay=result, passed=result['status']=='REPLAY_FINISHED'
                             and result['before']==result['after']
                             and result.get('bounded_same_saved_format_reply_reuses',0)==0))
            del item
            __import__('gc').collect()
        for configuration in index['configurations']:
            path, _ = read(configuration['config'])
            bundle, _ = read(configuration['discovery'])
            code = estate_validate(['validate', str(path), '--discovery', str(bundle),
                                   '--discovery-sha256', configuration['discovery']['sha256']])
            configs.append(dict(estate=configuration['id'], exit_code=code, passed=code==0))
    return dict(status='PASS' if all(r['passed'] for r in rows+configs) else 'NOT_READY',
                cases=rows, configurations=configs, estate_reads=0, live_model_calls=0,
                replay_adapter='byte-identical existing saved-response harness; no new decisions')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args=parser.parse_args(); result=run(args.inputs)
    args.output.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps({'status':result['status'],'live_model_calls':0,'estate_reads':0}))
    return 0 if result['status']=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
