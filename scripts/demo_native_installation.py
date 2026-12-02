"""Operator-installed demo adapter; delegates to proven Azure run and file transport.

No API key, SQL password, identity change, alternative engine or grading material.
Installation paths and the qualified image digest live in a private local manifest.
"""
from copy import deepcopy
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import subprocess
import time
import re
from urllib.parse import quote
import xml.etree.ElementTree as ET
import zipfile
from investigator.demo_runner import HarnessRunner
from investigator.investigator_harness import AzureCLIUser
from investigator.process_tape import bytes_of
from investigator.planner_recording import _safe
from investigator.provider_budget import report
from investigator.build_phase import shared_physical_rows, physical_status


def rebind_capture(policy, *, account_url, old_prefix, new_prefix, run_id):
    """Move exactly one existing capture binding to this demo's private prefix."""
    from investigator.adapters.runner_blobs import declaration
    value = deepcopy(policy)
    matches = []
    for actor in value['identities'].values():
        for grant in actor.get('runner_captures', []):
            if (grant['account_url'] == account_url and grant['prefix'] == old_prefix
                    and grant['run_id'] == run_id):
                matches.append(grant)
    if len(matches) != 1: raise ValueError('DEMO_EXACT_CAPTURE_BINDING_REQUIRED')
    matches[0]['prefix'] = new_prefix
    declaration(matches[0])
    return value


def control_command(command, cli, resource):
    """Same proven ARM GET spelling; never convert or retry a start POST."""
    if command[:len(cli)] != cli: return command
    args = command[len(cli):]
    url = None
    if args[:3] == ['containerapp', 'job', 'show'] and '--ids' in args and args[args.index('--ids')+1] == resource:
        url = 'https://management.azure.com' + resource + '?api-version=2025-01-01'
    elif args[:4] == ['containerapp', 'job', 'execution', 'show'] and '--job-execution-name' in args:
        name = args[args.index('--job-execution-name')+1]
        def option(*names):
            return next((args[args.index(key)+1] for key in names if key in args), None)
        if (option('-g', '--resource-group') == resource.split('/')[4]
                and option('-n', '--name') == resource.rsplit('/', 1)[-1]
                and re.fullmatch(re.escape(resource.rsplit('/', 1)[-1]) + '-[a-z0-9-]+', name)):
            url = 'https://management.azure.com' + resource + '/executions/' + name + '?api-version=2025-01-01'
    return cli + ['rest', '--method', 'get', '--url', url, '--output', 'json', '--only-show-errors'] if url else command


def check_frozen_case_budget(remaining):
    """The pinned worker accepts only its default $3 allowance, not a new cap."""
    if type(remaining) is not int or not 0 < remaining <= 3000000:
        raise ValueError('DEMO_REMAINING_COST_BOUND')
    if remaining != 3000000:
        raise ValueError('DEMO_FROZEN_WORKER_CANNOT_RESUME_WITH_REDUCED_BUDGET')


def frozen_budget_spec(spec, remaining):
    check_frozen_case_budget(remaining)
    # Preserve the installed spec byte-for-byte in this area. An absent diagnostic
    # override already means $3; adding a partial override breaks the worker schema.
    value = deepcopy(spec)
    expected = {'label': 'UNSCORED_STATIC_DIAGNOSTIC', 'actual_usage_limit_microdollars': 3000000}
    if 'diagnostic_budget' in value and value['diagnostic_budget'] != expected:
        raise ValueError('GUIDED_OWNER_DIAGNOSTIC_BUDGET_REQUIRED')
    return value


def install(manifest):
    settings = manifest['native']
    root = Path(manifest['cases']).parent / 'native'
    root.mkdir(parents=True, exist_ok=True)
    state = runpy.run_path(settings['state_factory'])['state']
    cli = settings['cli']
    image = settings['image']
    if '@sha256:' not in image: raise ValueError('QUALIFIED_IMAGE_DIGEST_REQUIRED')
    # The existing proven transport moves identical runner configuration to files.
    spec = importlib.util.spec_from_file_location('existing_demo_transport', settings['file_transport'])
    transport = importlib.util.module_from_spec(spec); spec.loader.exec_module(transport)
    transport.OUT = root
    metadata = root / 'round-start.json'

    def budget():
        # Lifetime account sum is informational here: subtract the round start.
        # This keeps the *round* counter monotonic across the December reset.
        from investigator.anthropic_credit import pending_exposure
        with state.transaction(_read_only=True) as db:
            names = state.sql(db, 'SELECT identity FROM state_accounts WHERE identity LIKE ?', ('model-microdollars:%',)).fetchall()
            return sum(int(state._totals(db, row[0])['charged']) + pending_exposure(state, db, row[0]) for row in names)
    if not metadata.exists():
        metadata.write_text(json.dumps(dict(anthropic_start=budget(), at=time.time())), encoding='utf8')
    start = json.loads(metadata.read_bytes())['anthropic_start']

    def admit(value):
        from datetime import datetime
        if time.time() < datetime.fromisoformat(settings['not_before_utc'].replace('Z', '+00:00')).timestamp():
            raise ValueError('DATABASE_ALLOWANCE_WAIT_UNTIL_2026_12_01_0005_UTC')
        if settings['cash_available_at_round_start_microdollars'] - (budget()-start) < 12000000:
            raise ValueError('DEMO_CASH_PROTECTS_8USD_PLUS_4USD_FORECAST')
        # Retain the existing shared dollars, $8 protection, estate and disk checks.
        from investigator.disk_hygiene import require_laptop_headroom
        disk = require_laptop_headroom()
        ai = report(state, time.time())['providers']['anthropic']
        if ai['ceiling_microdollars'] - ai['committed_microdollars'] < 12000000:
            raise ValueError('DEMO_SHARED_CAP_PROTECTS_8USD_PLUS_4USD_FORECAST')
        with state.transaction(_read_only=True) as db:
            physical = physical_status(*shared_physical_rows(state, db, time.time()), time.time())
        if physical['limits']['INVESTIGATION'] - physical['used']['INVESTIGATION'] < 80:
            raise ValueError('DEMO_SHARED_PHYSICAL_HEADROOM')
        source = settings['estates'].get(value['estate_id'])
        if source is None: raise ValueError('DEMO_ESTATE_NOT_INSTALLED')
        if value['estate_id'] == 'healthnet' and value['text'] not in source['already_graded_texts']:
            raise ValueError('HEALTHNET_ONLY_ALREADY_GRADED_TICKETS')
        return dict(disk=disk, physical=physical, anthropic_headroom=ai['ceiling_microdollars']-ai['committed_microdollars'])

    def execute(command, **kwargs):
        if 'scripts/dia.py' in ' '.join(command).replace('\\', '/') and command[-2:] == ['--runtime', 'azure']:
            from investigator.unified_runner import load, azure_launch
            config = load(command[command.index('--estate') + 1])
            def transported(args, **options):
                return transport.execute(control_command(args, cli, config['deployment']['resource_id']), **options)
            v = azure_launch(config, command[3], execute=transported)
            return subprocess.CompletedProcess(command, 0, json.dumps(v), '')
        resource = settings['estates'][next(iter(settings['estates']))]['runner']
        resource = json.loads(Path(resource).read_bytes())['deployment']['resource_id']
        return subprocess.run(control_command(command, cli, resource), **kwargs)

    def prepare(value, identity):
        source = settings['estates'][value['estate_id']]
        folder = root / identity; folder.mkdir(exist_ok=False)
        inputs = folder / 'inputs'; inputs.mkdir()
        # Only shared definitions and the submitted ticket enter this archive.
        for name in source['shared_files']:
            path = Path(source['inputs']) / name
            if Path(name).name != name: raise ValueError('DEMO_SHARED_PATH')
            (inputs / name).write_bytes(path.read_bytes())
        cfg = json.loads(Path(source['runner']).read_bytes())
        # Refresh this through the existing read-only Cost Management query.
        cfg['platform_cost_observation'] = json.loads(Path(settings['platform_cost_receipt']).read_bytes())['observation']
        selected = next((t for t in manifest['tickets'] if t['request']['estate_id'] == value['estate_id'] and t['request']['text'] == value['text']), None)
        model_spec = json.loads(Path(source.get('ticket_specs', {}).get(value['text'], source['spec'])).read_bytes())
        model_spec = frozen_budget_spec(model_spec, value.get('_demo_remaining_microdollars', 3000000))
        if selected and selected.get('saved_intake'):
            ticket = {'intake': deepcopy(selected['saved_intake'])}
        else:
            from investigator.demo_conversation import worker_text
            ticket = {'text': worker_text(value)}
        if value.get('screenshot'):
            raw = base64.b64decode(value['screenshot'], validate=True)
            checksum = hashlib.sha256(raw).hexdigest()
            (inputs / 'screenshot.png').write_bytes(raw)
            model_spec['screenshots'] = {checksum: {'path': '/inputs/screenshot.png', 'sha256': checksum}}
            if 'intake' in ticket: ticket['intake']['screenshot'] = {'sha256': checksum, 'field_names': []}
            else: ticket['screenshot'] = {'sha256': checksum, 'field_names': []}
        (inputs / 'demo-ticket.json').write_bytes(bytes_of(ticket))
        model_spec['ticket'] = dict(path='/inputs/demo-ticket.json', sha256=hashlib.sha256(bytes_of(ticket)).hexdigest())
        (inputs / 'demo-spec.json').write_bytes(bytes_of(model_spec))
        archive = folder / 'input.zip'
        with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
            for path in sorted(inputs.iterdir()): z.write(path, path.name)
        raw = archive.read_bytes(); sha = hashlib.sha256(raw).hexdigest()
        blob = 'demo-kit/inputs/' + identity + '.zip'
        url = cfg['capture']['account_url'] + '/captures/' + blob
        upload = subprocess.run(cli + ['storage', 'blob', 'upload', '--account-name', settings['storage_account'],
            '--container-name', 'captures', '--name', blob, '--file', str(archive), '--auth-mode', 'login',
            '--content-md5', base64.b64encode(hashlib.md5(raw).digest()).decode(), '--only-show-errors', '-o', 'none'],
            capture_output=True, text=True, timeout=180)
        if upload.returncode: raise RuntimeError('DEMO_INPUT_UPLOAD_FAILED')
        old = cfg['run_id']; cfg['run_id'] = identity; cfg['image'] = image
        old_prefix = cfg['capture']['prefix']
        cfg['capture']['prefix'] = 'demo-kit/runner'
        env = json.loads(json.dumps(cfg['environment']).replace(old, identity))
        policy = rebind_capture(json.loads(env['DIA_PLATFORM_GATEWAY_POLICY']),
            account_url=cfg['capture']['account_url'], old_prefix=old_prefix,
            new_prefix=cfg['capture']['prefix'], run_id=identity)
        for actor in policy['identities'].values():
            for grant in actor.get('http', []):
                if grant.get('method') == 'GET' and grant.get('url') == cfg['input']['url']: grant['url'] = url
        env['DIA_PLATFORM_GATEWAY_POLICY'] = json.dumps(policy, sort_keys=True)
        env['DIA_DEMO_PROGRESS'] = '1'
        cfg['environment'] = env
        cfg['checks'] = {'demo': dict(kind='guided-investigation', options={'spec': dict(path='/inputs/demo-spec.json', sha256=hashlib.sha256(bytes_of(model_spec)).hexdigest())})}
        cfg['input'] = dict(url=url, sha256=sha, directory='/inputs', compressed_limit=len(raw)+1024,
                            expanded_limit=sum(p.stat().st_size for p in inputs.iterdir())+4096)
        _safe(bytes_of(cfg))
        path = folder / 'runner.json'; path.write_bytes(bytes_of(cfg))
        def control(event):
            raw = bytes_of(event); _safe(raw)
            with (folder / 'control.jsonl').open('ab') as stream: stream.write(raw + b'\n')
        return AzureCLIUser(path, execute=execute, control=control), dict(id=identity, target='demo', **ticket)

    seen = {}
    def progress(user, run):
        base = user.config['capture']['account_url'] + '/captures/'
        prefix = user.config['capture']['prefix'].strip('/') + '/' + run['run_id'] + '/'
        document = ET.fromstring(user.fetch(base + '?restype=container&comp=list&prefix=' + quote(prefix, safe='')))
        records = []
        fetched = seen.setdefault(run['run_id'], set())
        from investigator.run_capture import record_value
        for blob in document.findall('./Blobs/Blob'):
            name = blob.findtext('Name')
            if name in fetched or not name.endswith('-progress.json'): continue
            raw = user.fetch(base + quote(name, safe='/'))
            saved = record_value(raw)
            if 'demo_event' in saved:
                # Projected capture events are wrapped for the same trace projector.
                records.append({'demo_event': saved['demo_event']})
            fetched.add(name)
        return records
    runner = HarnessRunner(root=root, prepare=prepare, budget=budget, round_start=start, admit=admit, progress=progress)
    from investigator.demo_pause import send
    runner.reply = lambda key,text:send(state,key,text)
    runner.image_tag = settings.get('image_tag')
    from investigator.demo_conversation import CatalogQuestions, asset_catalog
    catalogs = {}
    for estate, source in settings['estates'].items():
        spec = json.loads(Path(source['spec']).read_bytes())
        ref = spec['assets']
        path = Path(source['inputs']) / Path(ref['path']).name
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != ref['sha256']: raise ValueError('DEMO_CATALOG_HASH_DIFFERS')
        retained = json.loads(raw)
        catalogs[estate] = asset_catalog(retained['assets'] if isinstance(retained, dict) else retained)
    questions = CatalogQuestions(catalogs)
    def clarify(value):
        if any(t.get('saved_intake') and t['request']['text'] == value['text'] and t['request']['estate_id'] == value['estate_id'] for t in manifest['tickets']): return None
        return questions(value)
    runner.clarify = clarify
    runner.validate_remaining = check_frozen_case_budget
    return runner
