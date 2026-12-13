"""Demo adapter for the existing AzureCLIUser/RunHarness, not a second engine."""
from pathlib import Path
from threading import RLock
import json
import time
from .investigator_harness import RunHarness, CaseLog
from .demo_service import present


def trace_events(value):
    """Project actual retained facts, never invented progress or model prose."""
    if not isinstance(value, dict): return []
    if 'demo_event' in value: return [value['demo_event']]
    events = []
    event = value.get('event', '')
    if event in ('REASONING_REQUEST', 'REASONING_RESPONSE'):
        from .estate_graph_contract import digest
        events.append(dict(phase='Planning started' if event == 'REASONING_REQUEST' else 'Planning finished',
                           event_key=digest(value.get('reservation'))))
    if event == 'DEMO_PATH':
        from .demo_projection import graph
        events.append(dict(phase='Path', graph=graph(value['context'])))
    if event == 'DEMO_EVIDENCE_READ':
        from .demo_projection import definitions
        for definition in definitions({'evidence': {value['evidence_id']: value['evidence']},
                                       'context':{'path':{'nodes':value.get('definition_spans',[])}}}):
            events.append(dict(phase='Definition', evidence_id=definition['id'], definition=definition))
        evidence = value['evidence']
        if evidence.get('tool') == 'submit_finding':
            answer = evidence.get('result', {})
            cited = answer.get('technical', {}).get('evidence_ids', [])
            if cited and answer.get('business'):
                events.append(dict(phase='Finding', value=answer['business'].split('\n')[0], evidence_ids=cited))
    if event == 'QUERY_DISPATCH':
        row = value['query']
        events.append(dict(phase='Query started', layer=row.get('layer'), query=row.get('executed_text') or row.get('text'),
                           evidence_id=row.get('id'), detail=row, at=row.get('time')))
    if event == 'DEMO_INTAKE':
        intake = value.get('intake') or {}
        events.append(dict(phase='Understand', label='Extracted ticket fields',
                           value={k: intake[k] for k in ('details', 'reported_figure', 'compared_with', 'issue_type') if k in intake}))
        if value.get('target_names'):
            events.append(dict(phase='Pick target', label='Admitted native names', value=value['target_names']))
    if event == 'QUERY_RESULT':
        row = value['query']
        events.append(dict(phase='Query', label=row.get('purpose', 'Read-only check'), evidence_id=row.get('id'),
                           layer=row.get('layer'), value=row.get('result', {}).get('rows'), query=row.get('executed_text') or row.get('text'),
                           duration_seconds=row.get('duration_seconds'), error_class=row.get('error_type'), detail=row, at=row.get('time')))
    if event == 'DELIVERY_EVALUATION_CLASSIFIED':
        events.append(dict(phase='Checks', label='Delivery checks recorded', value={k: value[k] for k in ('approved', 'blocking_failures', 'advisory_failures','checks') if k in value}))
    if event in ('GUIDED_INTAKE_RESULT', 'INTAKE_RESULT', 'GUIDED_INTAKE_ADMITTED', 'GUIDED_INTAKE_ADMISSION'):
        events.append(dict(phase='Understand', label='Intake result', value=value.get('result', value.get('intake'))))
    case = value.get('case', value.get('case_file', {}))
    context = case.get('context', {})
    if context.get('target'):
        events.append(dict(phase='Pick target', label='Resolved target', value=context['target']))
    for row in case.get('queries', []):
        events.append(dict(phase='Query', label=row.get('purpose', 'Read-only check'), evidence_id=row.get('id'),
                           layer=row.get('layer'), value=row.get('result', {}).get('rows'), query=row.get('text'), at=row.get('time')))
    if case.get('checks'):
        events.append(dict(phase='Checks', label='Recorded checks', value=case['checks']))
    if value.get('conclusion'):
        c = value['conclusion']
        events.append(dict(phase='Verdict', label=str(c.get('verdict_class', 'UNRESOLVED') if isinstance(c, dict) else c)))
    return events


class HarnessRunner:
    """Installation callbacks prepare native runner plans and read shared ledgers.

    prepare(request, case_id) returns (AzureCLIUser, harness_ticket).
    budget() returns cumulative Anthropic microdollars INCLUDING pending holds.
    progress(user, run) returns captured records; it must never query estate data.
    """
    def __init__(self, *, root, prepare, budget, round_start, admit, progress):
        self.root = Path(root); self.root.mkdir(parents=True, exist_ok=True)
        self.prepare, self.budget, self.round_start = prepare, budget, round_start
        self.admission, self.progress = admit, progress
        from .admission_policy import deployment_limits
        self.limits = deployment_limits('demo')
        self.lock = RLock()
        path = self.root / 'admissions.json'
        self.claims = json.loads(path.read_bytes()) if path.exists() else {}

    def admit(self, value, *, case_id):
        with self.lock:
            if self.claims: raise ValueError('DEMO_RUN_ACTIVE_OR_UNCERTAIN_RECONCILE_FIRST')
            spent = self.budget() - self.round_start
            pending = sum(self.claims.values())
            # Existing $3 actual-use stop can be crossed by the final in-flight
            # call. Hold $4 conservatively; do not raise the worker's $3 stop.
            if spent >= self.limits.stop_microdollars or spent + pending + self.limits.forecast_microdollars > self.limits.stop_microdollars:
                raise ValueError('DEMO_ADMISSION_STOP')
            receipt = self.admission(value)
            self.claims[case_id] = self.limits.forecast_microdollars
            self._claims()
            return dict(round_spend_microdollars=spent, forecast_microdollars=self.limits.forecast_microdollars, shared=receipt)

    def _claims(self):
        # Never auto-release these on a restart; reconcile against the shared ledger.
        path = self.root / 'admissions.json'
        temp = path.with_suffix('.tmp')
        temp.write_text(json.dumps(self.claims), encoding='utf8'); temp.replace(path)

    def run(self, request, *, case_id, emit):
        path = self.root / (case_id + '.jsonl')
        log = CaseLog(path)
        user, ticket = self.prepare(request, case_id)
        original_poll = user.poll
        seen = set()
        def publish(records):
            for record in records:
                for event in trace_events(record):
                    key = json.dumps([event.get('phase'),event['evidence_id']] if event.get('evidence_id') else event, sort_keys=True, default=str)
                    if key not in seen: emit(event); seen.add(key)
        def poll(run):
            state = original_poll(run)
            try: publish(self.progress(user, run))
            except Exception as error:
                # A presentation fetch cannot cancel or duplicate a running case.
                log.append('PROGRESS_UNAVAILABLE', {'error_type': type(error).__name__})
            return state
        user.poll = poll
        before = self.budget()
        try:
            result = RunHarness(user, log, admit=lambda _: {'demo_api_case': case_id}).run(ticket, poll_seconds=2)
            publish([result.get('result', result)])
            return result
        finally:
            # Capture the measured ledger delta even for an interrupted/failing run.
            after = self.budget()
            (self.root / (case_id + '-cost.json')).write_text(json.dumps(dict(
                case_id=case_id, before_microdollars=before, after_microdollars=after,
                cost_microdollars=after-before, basis='shared Anthropic ledger delta; serial demo execution',
                round_spend_microdollars=after-self.round_start)), encoding='utf8')
            with self.lock:
                terminal = any(e['event'] == 'OUTCOME' for e in log.events)
                if terminal: self.claims.pop(case_id, None)
                self._claims()
