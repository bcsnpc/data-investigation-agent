"""Local demo presentation over the existing case API and installed run harness.

The browser never receives the backend bearer token. No engine, provider or native
query route is implemented here. Live execution is an injected, qualified runner.
"""
from .admission_policy import deployment_limits
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
from threading import Thread, Event, Timer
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
    from .demo_projection import presentation
    return dict(verdict=badge, raw_verdict=conclusion, layer_trace=layer_trace, display=presentation(body),
                explanation=body.get('business') or body.get('outputs', {}).get('business') or body.get('explanation', ''),
                evidence=evidence, handoff=body.get('technical') or body.get('outputs', {}).get('technical') or body.get('handoff', ''),
                wall_seconds=body.get('timing', {}).get('wall_seconds'), cost=body.get('cost'), model_calls=body.get('model_calls'),
                cost_is_cumulative=body.get('cost_is_cumulative',False),
                source_capture_seal=outcome.get('capture_seal'), status=body.get('status'))


class DemoService(Service):
    def get(self, identity, principal, allowed):
        case=super().get(identity,principal,allowed)
        if not case.get('display'):
            retained=getattr(self,'presentations',{}).get(identity)
            if retained is not None:case['display']=deepcopy(retained)
        if (case.get('askback_v4') and case.get('status')=='CLARIFYING' and not case.get('worker_resume_key')
                and not case.get('saved_input_required')
                and not case.get('answering_timeout') and time.time()-case.get('question_at',time.time())>=1800):
            fields=case['question']['fields']
            if fields and all(f['choices'] for f in fields):
                case['answering_timeout']=True;self._write(identity,case)
                answers={f['field']:f['choices'][0]['id'] for f in fields}
                assumed='No answer arrived within 30 minutes. Continuing with the first ranked recorded candidate: '+ '; '.join(f['choices'][0]['name'] for f in fields)+'. This is an assumption.'
                from .demo_projection import event
                case.setdefault('progress',[]).append(event({'phase':'Assumption','value':assumed}))
                self._write(identity,case)
                self.reply(identity,{'question_id':case['question']['id'],'answers':answers,'text':assumed},principal,allowed)
                case=super().get(identity,principal,allowed)
        return case

    def _ask(self, case, question):
        """Names/choices are catalog or engine evidence, not browser assertions."""
        if not isinstance(question, dict) or not question.get('text'):
            raise RequestError('CLARIFICATION_QUESTION_REQUIRED')
        fields = []
        for field in question.get('fields', []):
            if field.get('field') not in ('report', 'page', 'visual', 'choice','measure','filter_field'): continue
            choices = [{'id': str(c['id']), 'name': str(c['name']), **({'detail':str(c['detail'])} if c.get('detail') else {})} for c in field.get('choices', [])
                       if isinstance(c, dict) and c.get('id') and c.get('name')]
            if choices: fields.append({'field': field['field'], 'choices': choices})
        case['question'] = {'id': uuid4().hex, 'text': question['text'], 'fields': fields}
        case['question_at'] = time.time()
        case['askback_v4'] = True
        if question.get('resume_key'): case['worker_resume_key'] = question['resume_key']
        case['status'] = 'CLARIFYING'
        case.setdefault('conversation', []).append({'role': 'assistant', 'text': question['text']})
        case.pop('result', None)
        self._write(case['id'], case)
        if not case.get('worker_resume_key'):
            def expire():
                try:
                    with self.lock:self.get(case['id'],case['requester'],list(self.estates))
                except Exception:
                    # Do not bypass failed budget or safety admission on a timer.
                    pass
            timer=Timer(1800,expire);timer.daemon=True;timer.start()

    def _continue(self, case):
        checker = getattr(self.live_runner, 'clarify', None)
        try: question = checker(case['request']) if checker and not case.get('answered_once') else None
        except ValueError as error: raise RequestError(str(error)) from None
        if question:
            with self.lock: self._ask(case, question)
            return
        attempts=case.get('attempts', [])
        cumulative=[a['result']['cost']['charged_microdollars'] for a in attempts
            if a.get('result',{}).get('cost_is_cumulative') and a.get('result',{}).get('cost')]
        spent = max(cumulative) if cumulative else sum((a.get('result', {}).get('cost') or {}).get('charged_microdollars', 0) for a in attempts)
        from .admission_policy import deployment_limits
        limit = deployment_limits('demo').per_ticket_microdollars
        if spent >= limit: raise RequestError('CASE_ACTUAL_COST_LIMIT_REACHED')
        if case.get('continuation_source'):
            from .ticket_continuation import from_capture
            try:
                case['continuation']=from_capture(case['continuation_source'],
                    request_key=case['logical_request_key'],answer=case.pop('continuation_answer'))
            except (ValueError,KeyError) as error:raise RequestError(str(error)) from None
        check_budget = getattr(self.live_runner, 'validate_remaining', None)
        if spent and callable(check_budget) and not case.get('continuation'):
            raise RequestError('TICKET_CONTINUATION_CAPTURE_REQUIRED')
        try:
            if check_budget: check_budget(limit - spent)
        except ValueError as error: raise RequestError(str(error)) from None
        execution_id = uuid4().hex
        try: admission = self.live_runner.admit(case['request'], case_id=execution_id)
        except ValueError as error: raise RequestError(str(error)) from None
        case.update(status='RUNNING', admission=admission)
        case.pop('question', None)
        case.setdefault('attempts', []).append({'execution_id': execution_id, 'status': 'RUNNING'})
        case['remaining_microdollars'] = limit - spent
        with self.lock: self._write(case['id'], case)
        Thread(target=self._run, args=(case, execution_id), daemon=True).start()

    def reply(self, identity, submitted, principal, allowed):
        with self.lock:
            case = self.get(identity, principal, allowed)
            if case['status'] != 'CLARIFYING': raise RequestError('CASE_NOT_WAITING_FOR_REPLY')
            question = case['question']
            if not isinstance(submitted, dict) or not {'question_id', 'answers'} <= set(submitted) <= {'question_id', 'answers', 'text'}:
                raise RequestError('QUESTION_ID_AND_ANSWERS_REQUIRED')
            if submitted['question_id'] != question['id']: raise RequestError('STALE_QUESTION')
            answers = submitted['answers']
            if not isinstance(answers, dict) or not set(answers) <= {f['field'] for f in question['fields']}:
                raise RequestError('ANSWER_EACH_REQUESTED_FIELD')
            reply_text = submitted.get('text', '')
            if not isinstance(reply_text, str) or len(reply_text) > 2000:
                raise RequestError('REPLY_TEXT_BOUND')
            from .planner_recording import _safe
            try:_safe(reply_text.encode())
            except ValueError:raise RequestError('REPLY_SECRET_PROTECTION') from None
            if not reply_text.strip() and set(answers) != {f['field'] for f in question['fields']}: raise RequestError('ANSWER_EACH_REQUESTED_FIELD')
            if not question['fields'] and not reply_text.strip(): raise RequestError('REPLY_REQUIRED')
            selected = {}
            for field in question['fields']:
                if field['field'] not in answers: continue
                choices = [c for c in field['choices'] if c['id'] == answers[field['field']]]
                if len(choices) != 1: raise RequestError('ANSWER_OUTSIDE_OFFERED_CHOICES')
                selected[field['field']] = choices[0]['name']
            case['request'].update({k:v for k,v in selected.items() if k in ('report','page','visual')})
            if reply_text.strip():
                case['request']['text'] += '\n\nUser reply: ' + reply_text.strip()
                if len(case['request']['text']) > 100000: raise RequestError('TICKET_TEXT_BOUND')
            case['conversation'].append({'role': 'user', 'text': '; '.join(k + ': ' + v for k, v in selected.items()) or reply_text.strip()})
            case['answered_once'] = True
            case['continuation_answer']=reply_text.strip() or '; '.join(k+': '+v for k,v in selected.items())
            case.pop('saved_input_required',None)
            if case.get('worker_resume_key'):
                responder = getattr(self.live_runner,'reply',None)
                if not callable(responder): raise RequestError('WORKER_RESUME_NOT_INSTALLED')
                case['status']='RESUMING'; case.pop('question',None)
                self._write(identity,case)
                active=self._active.get(identity)
                if active is not None:
                    active.update({k:deepcopy(case[k]) for k in ('request','conversation','answered_once','status')})
                    active.pop('question',None)
                try:responder(case['worker_resume_key'], reply_text.strip() or '; '.join(selected.values()))
                except Exception:
                    case.update(status='CLARIFYING',question=question)
                    if active is not None:active.update(status='CLARIFYING',question=question)
                    self._write(identity,case)
                    raise
                return identity
            # Serialize retries/replies: a duplicate POST must never launch twice.
            case['status'] = 'RESUMING'
            self._write(identity, case)
            try: self._continue(case)
            except Exception:
                case['status'] = 'CLARIFYING'; self._write(identity, case)
                raise
        return identity

    def _write(self, name, value):
        path = self.root / (name + '.json')
        if re.fullmatch('[0-9a-f]{32}', name) and path.exists():
            retained = json.loads(path.read_bytes()).get('events', [])
            value['events'] = retained + [e for e in value.get('events', []) if e not in retained]
        super()._write(name, value)

    def __init__(self, *, root, estates, recordings, live_runner=None, authorized_demo_estates=()):
        super().__init__(root=root, estates=estates, engine=ReplayEngine(recordings))
        self.live_runner = live_runner
        self._active = {}
        self.presentations = {}
        self.live_enabled = live_runner is not None
        self.mode = 'LIVE_AND_REPLAY' if self.live_enabled else 'REPLAY'
        from .investigation_api import signature
        self.recorded_progress = {signature(row['request']): row.get('progress', []) for row in recordings}
        self.recorded_display = {signature(row['request']): row.get('display') for row in recordings}

    def submit(self, submitted, principal, allowed):
        value = request(submitted)
        value.setdefault('mode', 'live')
        if value.get('mode', 'live') == 'replay':
            identity = super().submit(value, principal, allowed)
            from .investigation_api import signature
            with self.lock:
                case = self.get(identity, principal, allowed)
                case['progress'] = deepcopy(self.recorded_progress.get(signature(value), []))
                case['display'] = deepcopy(self.recorded_display.get(signature(value)))
                self._write(identity, case)
            return identity
        if principal != value['requester']: raise PermissionError('REQUESTER_MISMATCH')
        if value['estate_id'] not in allowed or value['estate_id'] not in self.estates:
            raise PermissionError('ESTATE_NOT_AUTHORIZED')
        from .admission_policy import normal
        try: normal(authorized=True, estate=self.estates[value['estate_id']], budget_available=True)
        except ValueError as error: raise RequestError(str(error)) from None
        if not self.live_enabled: raise RequestError('LIVE_NOT_INSTALLED')
        identity = uuid4().hex
        case = dict(id=identity, estate_id=value['estate_id'], requester=principal, status='RUNNING',
                    mode='LIVE', request=value, progress=[], events=[],
                    conversation=[{'role': 'user', 'text': value['text']}],
                    started_at=datetime.now(timezone.utc).isoformat())
        # Admission (including the shared budget and round cap) precedes any worker.
        with self.lock: self._write(identity, case)
        try: self._continue(case)
        except Exception:
            case.update(status='FAILED', error='ADMISSION_REFUSED')
            with self.lock: self._write(identity, case)
            raise
        return identity

    def _run(self, case, execution_id=None):
        started = time.monotonic()
        with self.lock:self._active[case['id']]=case
        done = Event()
        def emit(event):
            # The runner projects trace events; raw auth/config/prompts never enter here.
            from .demo_projection import event as project_event
            clean = project_event({k: deepcopy(event[k]) for k in ('phase', 'label', 'evidence_id', 'layer', 'value', 'query', 'at', 'layer_name', 'object', 'duration_seconds', 'error_class', 'retry_planned', 'evidence_ids', 'definition', 'graph', 'detail') if k in event})
            with self.lock:
                if clean.get('graph'):
                    from .demo_projection import estate_graph
                    clean['graph']=estate_graph(clean['graph'],self.estates[case['estate_id']])
                    case['display_layer_map']=clean['graph'].get('layers',{})
                if clean.get('layer') in case.get('display_layer_map',{}):clean['layer_name']=case['display_layer_map'][clean['layer']]
                if clean.get('phase')=='Question': self._ask(case,clean['value'])
                if clean.get('phase')=='Assumption':
                    case['status']='RUNNING';case.pop('question',None)
                    case['conversation'].append({'role':'assistant','text':clean.get('value','')})
                case['progress'].append(clean)
                case['elapsed_seconds'] = round(time.monotonic() - started, 2)
                self._write(case['id'], case)
        def heartbeat():
            while not done.wait(5):
                if not done.is_set():emit({'phase':'Heartbeat'})
        Thread(target=heartbeat, daemon=True).start()
        try:
            run_request = {**case['request'], '_demo_remaining_microdollars': case.get('remaining_microdollars', deployment_limits('demo').per_ticket_microdollars)}
            if case.get('continuation'):run_request['_demo_continuation']=deepcopy(case['continuation'])
            run_request['_log_channel']=case.get('log_channel','not_recorded')
            raw = self.live_runner.run(run_request, case_id=execution_id or case['id'], emit=emit)
            body = raw.get('result', raw)
            if body.get('status') == 'NEEDS_INPUT':
                if body.get('logical_request_key'):
                    case['logical_request_key']=body['logical_request_key']
                    case['continuation_source']={k:deepcopy(body[k]) for k in
                        ('status','question','intake','ticket_request_budget','physical_requests','timing') if k in body}
                question = body.get('question') or body.get('intake', {}).get('question')
                if isinstance(question, dict):
                    projected=present(raw)
                    projected['cost_is_cumulative']=body.get('cost_is_cumulative',False)
                    case['attempts'][-1].update(status='CLARIFYING', result=projected)
                    case['saved_input_required']=True
                    with self.lock: self._ask(case, question)
                    return
            result = present(raw)
            from .demo_projection import estate_graph
            result['display']['graph']=estate_graph(result['display']['graph'],self.estates[case['estate_id']])
            if getattr(self.live_runner,'image_tag',None):result['display']['image_tag']=self.live_runner.image_tag
            mapping=result['display']['graph'].get('layers',{})
            for q in result['display']['queries']:
                if q.get('native_layer') in mapping:q['layer']=mapping[q['native_layer']]
            status = 'INTERRUPTED' if result.get('status') in ('INTERRUPTED', 'FAILED', 'HELD') else 'COMPLETED'
            case.update(status=status, result=result)
            case['attempts'][-1].update(status=status, result=deepcopy(result))
            charges=[(a.get('result', {}).get('cost') or {}).get('charged_microdollars', 0) for a in case['attempts']]
            result['conversation_cost_microdollars'] = max(charges) if result.get('cost_is_cumulative') else sum(charges)
            case['conversation'].append({'role': 'assistant', 'text': result['explanation']})
            # Recording is the exact projected result plus the authentic progress log.
            recording = dict(request={**case['request'], 'mode': 'replay'}, result=result,
                             progress=deepcopy(case['progress']), live_case_id=case['id'])
            encoded = json.dumps(recording, sort_keys=True).encode()
            recording['sha256'] = hashlib.sha256(encoded).hexdigest()
            self._write('recording-' + case['id'], recording)
        except Exception as error:
            # Never leak the provider exception, command environment or credential.
            before_start=type(error).__name__=='BeforeStartError'
            case.update(status='FAILED', error=type(error).__name__, result={'status': 'FAILED', 'verdict': 'Failed to start' if before_start else 'Run failed',
                        'explanation': ('The investigation could not start. No worker was launched and no answer was produced. The launch error has been retained for diagnosis.' if before_start else
                                        'The investigation did not finish. This is a run failure, not an answer to your question. Its capture has been retained for diagnosis.'), 'evidence': []})
        finally:
            done.set()
            case['elapsed_seconds'] = round(time.monotonic() - started, 2)
            with self.lock: self._write(case['id'], case)
            with self.lock:
                if self._active.get(case['id']) is case:self._active.pop(case['id'],None)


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
        if path == '/v1/session':
            path='/v1/health';env=dict(env,PATH_INFO=path)
        if path.startswith('/v1/'):
            if env.get('REQUEST_METHOD') == 'POST' and env.get('HTTP_X_DIA_DEMO') != '1':
                start('403 Forbidden', [('Content-Type', 'application/json')]); return [b'{"error":"SAME_ORIGIN_HEADER_REQUIRED"}']
            env = dict(env, HTTP_AUTHORIZATION='Bearer ' + auth._token)
            display_name = getattr(auth, 'display_name', None)
            if not display_name: return api(env, start)
            if env.get('REQUEST_METHOD') == 'POST' and path == '/v1/investigations':
                from .investigation_api import MAX_BODY
                try:
                    length=int(env.get('CONTENT_LENGTH','0'))
                    if not 0 < length <= MAX_BODY: raise ValueError()
                    submitted=json.loads(env['wsgi.input'].read(length))
                    submitted['requester']=auth.principal
                    payload=json.dumps(submitted).encode('utf8')
                except (ValueError,TypeError):
                    start('400 Bad Request',[('Content-Type','application/json')]);return [b'{"error":"INVALID_REQUEST"}']
                env.update({'wsgi.input':io.BytesIO(payload),'CONTENT_LENGTH':str(len(payload))})
            response=[]
            raw=b''.join(api(env,lambda status,headers:response.append((status,headers))))
            from .demo_cloud_auth import display_people
            body=display_people(json.loads(raw),legacy_name=display_name)
            if path=='/v1/health':
                body['principal']=display_name
                body['initials']=''.join(word[0].upper() for word in display_name.split()[:2])
            raw=json.dumps(body,ensure_ascii=False).encode('utf8')
            status,headers=response[0]
            start(status,[(k,v) for k,v in headers if k.lower()!='content-length']+[('Content-Length',str(len(raw)))])
            return [raw]
        allowed = {'/run-trace.html': ('run-trace.html','text/html'), '/run-trace.js': ('run-trace.js','text/javascript'), '/run-trace.css': ('run-trace.css','text/css'), '/behind-scenes.html': ('behind-scenes.html','text/html'), '/inspector.js': ('inspector.js','text/javascript'), '/inspector.css': ('inspector.css','text/css'), '/estate-routing.js': ('estate-routing.js', 'text/javascript'), '/': ('index.html', 'text/html'), '/demo.js': ('demo.js', 'text/javascript'), '/demo.css': ('demo.css', 'text/css'), '/v4.js': ('v4.js', 'text/javascript')}
        font = re.fullmatch(r'/fonts/([a-z-]+-\d+\.(?:ttf|woff2))', path)
        if env.get('REQUEST_METHOD') != 'GET' or path not in (*allowed, '/tickets.json') and not font:
            start('404 Not Found', [('Content-Type', 'text/plain')]); return [b'Not found']
        if font:
            target = assets / 'fonts' / font[1]
            if not target.is_file():
                start('404 Not Found', [('Content-Type','text/plain')]); return [b'Not found']
            raw, kind = target.read_bytes(), 'font/woff2' if font[1].endswith('.woff2') else 'font/ttf'
        elif path == '/tickets.json':
            from .investigation_api import signature
            saved = {v:k for k,v in service.engine.saved_runs.items()}
            raw, kind = json.dumps([{**t,'saved_run_id':saved.get(signature(t['request']))} for t in tickets]).encode(), 'application/json'
        else:
            name, kind = allowed[path]; raw = (assets / name).read_bytes()
        start('200 OK', [('Content-Type', kind + '; charset=utf-8'), ('Content-Length', str(len(raw))),
            ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff'),
            ('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")])
        return [raw]
    return app
