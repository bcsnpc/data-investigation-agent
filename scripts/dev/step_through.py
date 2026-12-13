"""Generate debugger choices and run the existing saved-response replay, offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
DEFAULT_INPUTS = ROOT / '.local/demo-kit/fixes/engine-replay-inputs'


def read_member(root, reference):
    path = (root / reference['path']).resolve()
    if not path.is_relative_to(root.resolve()) or path.stat().st_size > 128 * 1024 * 1024:
        raise ValueError('REPLAY_MEMBER_OUTSIDE_SELECTED_BUNDLE')
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != reference['sha256']:
        raise ValueError('REPLAY_MEMBER_HASH_DIFFERS')
    return path, json.loads(raw)


def estates(root=ROOT):
    """Only actual estate declarations, not examples or connector/schema files."""
    result = {}
    for path in sorted((root / 'config/estates').glob('*.json')):
        value = json.loads(path.read_bytes())
        if 'id' in value and 'mode' in value and 'layers' in value:
            result[value['id']] = value
    return result


def estate_for(item, configs):
    assets = {n.get('properties', {}).get('asset_id') for n in item['catalog']['nodes']}
    matches = [key for key, config in configs.items()
               if assets.intersection(obj for layer in config['layers'].values()
                                      for obj in layer.get('objects', []))]
    # This labels saved captures; it never selects an estate for a live ticket.
    return matches[0] if len(matches) == 1 else 'unverified estate'


def inventory(folder, configs):
    index = json.loads((folder / 'index.json').read_bytes())
    rows = []
    for reference in index['cases']:
        _, item = read_member(folder, reference)
        rows.append({'id': item['id'], 'estate': estate_for(item, configs), 'reference': reference})
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('REPLAY_DUPLICATE_RUN_ID')
    return rows


def launch_document(configs, runs, folder):
    live = [key for key, value in configs.items() if value.get('enabled') and value['mode'] == 'live']
    common = {'type': 'debugpy', 'request': 'launch', 'justMyCode': True,
        'python': '${workspaceFolder}/.local/llm-env/Scripts/python.exe',
        'program': '${workspaceFolder}/scripts/dev/step_through.py',
        'cwd': '${workspaceFolder}', 'console': 'integratedTerminal',
        'env': {'DIA_STEP_MODE': '1', 'DIA_LIVE_ACCESS_DISABLED': '1'}}
    return {'version': '0.2.0', 'configurations': [
        {**common, 'name': 'DIA: debug live ticket',
         'args': ['live', '--estate', '${input:estate}', '--ticket-text', '${input:ticketText}']},
        {**common, 'name': 'DIA: debug replay (no model calls)',
         'args': ['replay', '--inputs', folder, '--run-id', '${input:runId}']}],
        'inputs': [
            {'id': 'estate', 'type': 'pickString', 'description': 'Normal admission permits these estates; LOCAL LIVE IS BLOCKED pending approved authentication.', 'options': live},
            {'id': 'ticketText', 'type': 'promptString', 'description': 'Ticket text (local live remains blocked; no submission occurs)'},
            {'id': 'runId', 'type': 'pickString', 'description': 'Saved response replay: no live model or estate calls',
             'options': [{'label': r['estate'] + ' / ' + r['id'], 'value': r['id']} for r in runs]}]}


def run_replay(folder, selected):
    from demo_saved_replay import replay
    from investigator.admission_policy import replay as admit_replay
    from investigator.worker_console import ConsoleSteps
    configs = estates()
    runs = inventory(folder, configs)
    admit_replay(selected_run_id=selected, available_runs={r['id'] for r in runs})
    entry = next(r for r in runs if r['id'] == selected)
    path, item = read_member(folder, entry['reference'])
    console = ConsoleSteps(selected)
    console.estate = entry['estate']
    console.emit('run_start')
    events = []
    def record(event):
        events.append(event.get('event'))
        console.observe('guided-case-event', event)
    def model_observer(request, position):
        # Do not print request contents: only mark consumption of a saved reply.
        tools = {t['name'] for t in request['tools']}
        role = 'evaluator' if tools == {'evaluate_delivery'} else 'repair' if tools == {'repair_delivery'} else 'investigator'
        console.emit('role_start', role=role)
    os.environ['DIA_LIVE_ACCESS_DISABLED'] = '1'
    with patch.object(socket.socket, 'connect', side_effect=RuntimeError('OFFLINE_REPLAY_NETWORK_FORBIDDEN')), \
         patch.object(socket.socket, 'connect_ex', side_effect=RuntimeError('OFFLINE_REPLAY_NETWORK_FORBIDDEN')):
        result = replay(path, outcome_override=item['outcome'], records_override=item['records'],
                        catalog_override=item['catalog'], observe=model_observer, event_observer=record)
    console.emit('run_end', status=result['status'])
    report = {**result, 'estate': entry['estate'], 'model_calls': 0, 'estate_reads': 0,
              'events_observed': sorted({x for x in events if x}),
              'coverage': 'Saved intake, lineage and triage initialize the actual Investigator loop. Saved model replies and query results replace external calls. No new AI evaluator judgement.'}
    target = ROOT / '.local/step-through/replay-result.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2), encoding='utf8')
    print(json.dumps({k: report[k] for k in ('case', 'estate', 'status', 'before', 'after', 'model_calls', 'estate_reads')}))
    return 0 if result['status'] == 'REPLAY_FINISHED' and result['before'] == result['after'] else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'replay', 'live'))
    parser.add_argument('--inputs', type=Path, default=DEFAULT_INPUTS)
    parser.add_argument('--run-id')
    parser.add_argument('--estate')
    parser.add_argument('--ticket-text')
    args = parser.parse_args(argv)
    if args.command == 'live':
        print('Local live debugging is blocked: cloud managed identity cannot be used from this laptop. See docs/demo/local-auth-proposal.md. No ticket submitted.')
        return 2
    if args.command == 'replay':
        return run_replay(args.inputs.resolve(), args.run_id)
    configs = estates()
    runs = inventory(args.inputs.resolve(), configs)
    folder = Path(os.path.relpath(args.inputs.absolute(), ROOT)).as_posix()
    document = launch_document(configs, runs, folder)
    destination = ROOT / '.vscode/launch.json'
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(document, indent=2) + '\n', encoding='utf8')
    print(json.dumps({'live_config_accepts': [k for k,v in configs.items() if v.get('enabled') and v['mode']=='live'],
                      'local_live': 'blocked', 'replay_estates': sorted({r['estate'] for r in runs}), 'saved_runs': len(runs)}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
