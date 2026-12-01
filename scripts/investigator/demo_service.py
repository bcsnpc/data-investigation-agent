"""Local demo presentation over the existing case API and installed run harness.

The browser never receives the backend bearer token. No engine, provider or native
query route is implemented here. Live execution is an injected, qualified runner.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
from threading import Thread
import time
from .investigation_api import Service, ReplayEngine, request, RequestError, create_app
from .process_tape import uuid4


def scalar_metric(row, layers):
    """Compare integer sums across aliases, only for unfiltered single-table reads."""
    try:
        import sqlglot
        from sqlglot import exp
        node = sqlglot.parse_one(row['text'], read='tsql')
        if (not isinstance(node, exp.Select) or len(node.expressions) != 1
                or any(node.args.get(k) for k in ('where', 'group', 'having', 'joins', 'distinct'))
                or len(list(node.find_all(exp.Table))) != 1 or list(node.find_all(exp.Subquery))):
            return None
        value = node.expressions[0].unalias()
        if not isinstance(value, exp.Sum): return None
        column = value.this
        if isinstance(column, exp.Cast):
            if column.args['to'].sql().upper() != 'BIGINT': return None
            column = column.this
        if not isinstance(column, exp.Column): return None
        objects = layers.get(row.get('layer'), {}).get('objects', [])
        selected = [o for o in objects if o.get('id') in row.get('asset_ids', [])]
        types = {str(c.get('data_type', '')).lower() for o in selected
                 for c in o.get('metadata', {}).get('columns', [])
                 if c.get('name', '').lower() == column.name.lower()}
        if not types or not types <= {'tinyint', 'smallint', 'int', 'integer', 'bigint'}: return None
        return ('unfiltered-integer-sum', column.name.lower())
    except Exception:
        return None


def present(outcome):
    """Only allowlisted delivered fields cross the UI boundary; never prompts/config."""
    body = outcome.get('result', outcome)
    queries = body.get('case', {}).get('queries', [])
    layers = body.get('case', {}).get('context', {}).get('layers', {})
    delivery = body.get('delivery') or {}
    conclusion = body.get('conclusion') or delivery.get('verdict') or body.get('verdict') or 'UNRESOLVED'
    if isinstance(conclusion, dict): conclusion = conclusion.get('verdict_class', 'UNRESOLVED')
    normalized = str(conclusion).upper().replace('_', ' ')
    badge = ('Deviation' if normalized in ('DEVIATION', 'TRANSFORMATION LOGIC') else
             'As designed' if normalized == 'AS DESIGNED' else 'Unresolved')
    evidence = []
    for row in queries:
        item = {k: deepcopy(row.get(k)) for k in ('id', 'layer', 'text', 'status', 'result', 'duration_seconds')}
        item['layer'] = layers.get(row.get('layer'), {}).get('label', row.get('layer'))
        evidence.append(item)
    layer_trace = []
    context = body.get('case', {}).get('context', {})
    source = context.get('system_of_record') or {}
    source_layer = source.get('layer') if all(source.get(k) is True for k in ('admitted_in_case', 'declared', 'reachable')) else None
    reference = {}; keys = {}
    for item, row in zip(evidence, queries):
        rows = (row.get('result') or {}).get('rows', [])
        if row.get('purpose') not in ('recreate', 'compare') or len(rows) != 1 or not isinstance(rows[0], dict) or len(rows[0]) != 1: continue
        metric, number = next(iter(rows[0].items()))
        from decimal import Decimal, InvalidOperation
        try:
            parsed = Decimal(str(number))
            if not parsed.is_finite(): continue
        except InvalidOperation: continue
        key = scalar_metric(row, layers) or ('named-output', metric)
        keys[row['id']] = key
        if row.get('layer') == source_layer: reference[key] = parsed
        layer_trace.append(dict(layer=item['layer'], metric=metric, value=number, changed=False, evidence_id=row['id']))
    for point in layer_trace:
        key = keys[point['evidence_id']]
        point['changed'] = badge == 'Deviation' and key in reference and Decimal(str(point['value'])) != reference[key]
    return dict(verdict=badge, raw_verdict=conclusion, layer_trace=layer_trace,
                explanation=body.get('business') or body.get('outputs', {}).get('business') or body.get('explanation', ''),
                evidence=evidence, handoff=body.get('technical') or body.get('outputs', {}).get('technical') or body.get('handoff', ''),
                wall_seconds=body.get('timing', {}).get('wall_seconds'), cost=body.get('cost'), model_calls=body.get('model_calls'),
                source_capture_seal=outcome.get('capture_seal'), status=body.get('status'))


class DemoService(Service):
    def _write(self, name, value):
        path = self.root / (name + '.json')
        if re.fullmatch('[0-9a-f]{32}', name) and path.exists():
            retained = json.loads(path.read_bytes()).get('events', [])
            value['events'] = retained + [e for e in value.get('events', []) if e not in retained]
        super()._write(name, value)

    def __init__(self, *, root, estates, recordings, live_runner=None, authorized_demo_estates=()):
        super().__init__(root=root, estates=estates, engine=ReplayEngine(recordings))
        self.live_runner = live_runner
        self.live_enabled = live_runner is not None
        self.mode = 'LIVE_AND_REPLAY' if self.live_enabled else 'REPLAY'
        for key in authorized_demo_estates:
            if key not in self.estates: raise ValueError('UNKNOWN_DEMO_ESTATE')
            # Explicit operator demo admission; original installation config stays sealed.
            self.estates[key]['enabled'] = True
        from .investigation_api import signature
        self.recorded_progress = {signature(row['request']): row.get('progress', []) for row in recordings}

    def submit(self, submitted, principal, allowed):
        value = request(submitted)
        if value.get('mode', 'replay') == 'replay':
            identity = super().submit(value, principal, allowed)
            from .investigation_api import signature
            with self.lock:
                case = self.get(identity, principal, allowed)
                case['progress'] = deepcopy(self.recorded_progress.get(signature(value), []))
                self._write(identity, case)
            return identity
        if principal != value['requester']: raise PermissionError('REQUESTER_MISMATCH')
        if value['estate_id'] not in allowed or value['estate_id'] not in self.estates:
            raise PermissionError('ESTATE_NOT_AUTHORIZED')
        if not self.estates[value['estate_id']]['enabled']: raise RequestError('ESTATE_DISABLED')
        if not self.live_enabled: raise RequestError('LIVE_NOT_INSTALLED')
        identity = uuid4().hex
        case = dict(id=identity, estate_id=value['estate_id'], requester=principal, status='RUNNING',
                    mode='LIVE', request=value, progress=[], events=[],
                    started_at=datetime.now(timezone.utc).isoformat())
        # Admission (including the shared budget and round cap) precedes any worker.
        try: admission = self.live_runner.admit(value, case_id=identity)
        except ValueError as error:
            from .planner_recording import _safe
            _safe(str(error).encode())
            raise RequestError(str(error)) from None
        case['admission'] = admission
        with self.lock: self._write(identity, case)
        Thread(target=self._run, args=(case,), daemon=True).start()
        return identity

    def _run(self, case):
        started = time.monotonic()
        def emit(event):
            # The runner projects trace events; raw auth/config/prompts never enter here.
            clean = {k: deepcopy(event[k]) for k in ('phase', 'label', 'evidence_id', 'layer', 'value', 'query', 'at') if k in event}
            with self.lock:
                case['progress'].append(clean)
                case['elapsed_seconds'] = round(time.monotonic() - started, 2)
                self._write(case['id'], case)
        try:
            raw = self.live_runner.run(case['request'], case_id=case['id'], emit=emit)
            result = present(raw)
            case.update(status='COMPLETED', result=result)
            # Recording is the exact projected result plus the authentic progress log.
            recording = dict(request={**case['request'], 'mode': 'replay'}, result=result,
                             progress=deepcopy(case['progress']), live_case_id=case['id'])
            encoded = json.dumps(recording, sort_keys=True).encode()
            recording['sha256'] = hashlib.sha256(encoded).hexdigest()
            self._write('recording-' + case['id'], recording)
        except Exception as error:
            # Never leak the provider exception, command environment or credential.
            case.update(status='FAILED', error=type(error).__name__, result={'status': 'FAILED', 'verdict': 'Unresolved',
                        'explanation': 'The run did not finish. Its private capture is retained; use a labelled replay.', 'evidence': []})
        finally:
            case['elapsed_seconds'] = round(time.monotonic() - started, 2)
            with self.lock: self._write(case['id'], case)


def browser_app(service, auth, *, port, assets, tickets):
    """Same-origin facade injects server-held auth into the existing four endpoints."""
    api = create_app(service, auth, port=port)
    assets = Path(assets)
    def app(env, start):
        host = env.get('HTTP_HOST', '')
        origin = env.get('HTTP_ORIGIN', '')
        if host not in (f'localhost:{port}', f'127.0.0.1:{port}') or origin not in ('', 'http://' + host):
            raw = b'Local same-origin requests only'
            start('403 Forbidden', [('Content-Type', 'text/plain'), ('Content-Length', str(len(raw)))])
            return [raw]
        path = env.get('PATH_INFO', '')
        if path.startswith('/v1/'):
            if env.get('REQUEST_METHOD') == 'POST' and env.get('HTTP_X_DIA_DEMO') != '1':
                start('403 Forbidden', [('Content-Type', 'application/json')]); return [b'{"error":"SAME_ORIGIN_HEADER_REQUIRED"}']
            env = dict(env, HTTP_AUTHORIZATION='Bearer ' + auth._token)
            return api(env, start)
        allowed = {'/': ('index.html', 'text/html'), '/demo.js': ('demo.js', 'text/javascript'), '/demo.css': ('demo.css', 'text/css')}
        if env.get('REQUEST_METHOD') != 'GET' or path not in (*allowed, '/tickets.json'):
            start('404 Not Found', [('Content-Type', 'text/plain')]); return [b'Not found']
        if path == '/tickets.json': raw, kind = json.dumps(tickets).encode(), 'application/json'
        else:
            name, kind = allowed[path]; raw = (assets / name).read_bytes()
        start('200 OK', [('Content-Type', kind + '; charset=utf-8'), ('Content-Length', str(len(raw))),
            ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff'),
            ('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")])
        return [raw]
    return app
