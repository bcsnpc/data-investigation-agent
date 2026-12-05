"""Allowlisted stdout projection of existing capture events, never an evidence sink.

No query text, rows, prompts, responses or arbitrary diagnostic prose are copied.
Logging failures cannot affect an investigation. Sequence numbers order concurrent
events; the platform replica name identifies the execution outside this payload.
"""
import json
import re
import sys
import time
from datetime import datetime, timezone
from threading import RLock, get_ident


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.:/ -]{1,180}', value):
        return None
    if re.search(r'(?i)(https?://|password|pwd=|secret|bearer|accountkey|sk-ant-|eyJ)', value):
        return None
    return value


def number(value):
    return value if type(value) in (int, float) and 0 <= value < 10**12 else None


def role(value):
    v = str(value).upper()
    for name in ('REPAIR', 'SCREENSHOT', 'INTAKE', 'EVALUATOR', 'SUMMARY', 'INVESTIGATOR'):
        if name in v:
            return name.lower()
    return 'unknown'


class ConsoleSteps:
    def __init__(self, run_id, *, stream=None, clock=time.monotonic):
        self.run_id = label(run_id)
        self.stream = stream
        self.clock = clock
        self.started = clock()
        self.sequence = 0
        self.lock = RLock()
        self.ticket_id = label(run_id)
        self.channel = 'not_recorded'
        self.ended = False
        self.verdict_logged = False
        self.roles = {}
        self.calls = {}

    def emit(self, event, **fields):
        try:
            from .planner_recording import _safe
            with self.lock:
                self.sequence += 1
                row = dict(schema='dia-worker-step-v1', timestamp=datetime.now(timezone.utc).isoformat(),
                           sequence=self.sequence, run_id=self.run_id, ticket_id=self.ticket_id,
                           channel=self.channel, event=event, **fields)
                raw = json.dumps(row, allow_nan=False, separators=(',', ':'))
                _safe(raw.encode())
                print(raw, file=self.stream or sys.stdout, flush=True)
        except Exception:
            # Never print the rejected content or replace a business exception.
            pass

    def observe(self, kind, value):
        try:
            with self.lock:self._observe(kind, value)
        except Exception:
            pass

    def _observe(self, kind, v):
        if not isinstance(v, dict):
            return
        if kind == 'status' and v.get('status') == 'STARTED':
            self.emit('run_start')
        elif ((kind == 'status' and v.get('status') == 'FAILED') or kind == 'worker-completed') and not self.ended:
            self.ended = True
            self.emit('run_end', status=v['status'], duration_seconds=max(0, self.clock()-self.started),
                      error_class=label(v.get('error_type')))
        elif kind in ('step-start', 'step-result'):
            self.emit('step_start' if kind == 'step-start' else 'step_end', step=label(v.get('name')),
                      duration_seconds=number(v.get('wall_seconds', v.get('observed_wall_seconds'))))
        elif kind in ('guided-investigator-result', 'result'):
            report = v.get('investigation_report') or {}
            conclusion = v.get('conclusion') or {}
            verdict = v.get('verdict') or (conclusion.get('verdict_class') if isinstance(conclusion, dict) else None) or report.get('verdict')
            if verdict in ('DEVIATION', 'AS_DESIGNED', 'AS DESIGNED', 'UNRESOLVED') and not self.verdict_logged:
                self.verdict_logged = True
                self.emit('verdict', verdict=verdict)
        elif kind == 'guided-case-event':
            event = v.get('event')
            if event == 'WORKER_MODEL_START':
                self.roles[get_ident()] = dict(role=role(v.get('role')), provider=label(v.get('provider')), model=label(v.get('model')))
                self.emit('role_start', **self.roles[get_ident()])
            elif event == 'REASONING_REQUEST':
                identity=label(str(v.get('reservation')))
                meta=dict(self.roles.get(get_ident(),{'role':'unknown','provider':None,'model':None}))
                self.calls[identity]=(self.clock(),meta,get_ident())
                self.emit('model_start',call_id=identity,**meta)
            elif event == 'REASONING_RESPONSE':
                identity=label(str(v.get('reservation')))
                call=self.calls.pop(identity,None)
                if call:
                    started,meta,_=call
                    usage=v.get('usage') or (v.get('body') or {}).get('usage') or {}
                    # Only counters are copied from the private provider event.
                    input_tokens=number(usage.get('input_tokens',usage.get('prompt_tokens')))
                    if input_tokens is not None and meta.get('provider')=='anthropic':
                        input_tokens+=sum(number(usage.get(k)) or 0 for k in ('cache_read_input_tokens','cache_creation_input_tokens'))
                    self.emit('model_end',call_id=identity,**meta,status='COMPLETED',
                              duration_seconds=max(0,self.clock()-started),input_tokens=input_tokens,
                              output_tokens=number(usage.get('output_tokens',usage.get('completion_tokens'))))
            elif event == 'REASONING_TRANSIENT':
                self._failed_calls(get_ident())
            elif event == 'WORKER_MODEL_END':
                fields = dict(role=role(v.get('role')), provider=label(v.get('provider')), model=label(v.get('model')),
                              duration_seconds=number(v.get('duration_seconds')), status=label(v.get('status')),
                              input_tokens=number(v.get('input_tokens')), output_tokens=number(v.get('output_tokens')))
                self._failed_calls(get_ident())
                self.emit('role_end', role=fields['role'], duration_seconds=fields['duration_seconds'], status=fields['status'])
                self.roles.pop(get_ident(),None)
            elif event == 'WORKER_TURN':
                self.emit('investigator_turn', turn=number(v.get('turn')), case_id=label(v.get('case_id')))
            elif event == 'WORKER_QUERY_REFUSAL':
                self.emit('query_end', language=v.get('language') if v.get('language') in ('SQL','DAX') else None,
                          layer=label(v.get('layer')), validation='rejected', reason=label(v.get('reason')),
                          row_count=None, evidence_id=None, target_objects=[])
            elif event in ('QUERY_DISPATCH', 'QUERY_RESULT'):
                q = v.get('query') or {}
                rejected = q.get('native_dispatched') is False
                self.emit('query_start' if event == 'QUERY_DISPATCH' else 'query_end',
                          language='DAX' if re.match(r'^\s*(EVALUATE|DEFINE)\b',str(q.get('text','')),re.I) else 'SQL',
                          target_objects=[label(x) for x in q.get('asset_ids', []) if label(x)],
                          layer=label(q.get('layer')), evidence_id=label(q.get('id')),
                          validation='rejected' if rejected else 'allowed',
                          reason=label(q.get('failure_class')) or label(q.get('error_type')),
                          status=label(q.get('status')), row_count=number(q.get('row_count')),
                          duration_seconds=number(q.get('duration_seconds')))
            elif event == 'DELIVERY_EVALUATION_CLASSIFIED':
                for name, check in (v.get('checks') or {}).items():
                    if isinstance(check, dict):
                        self.emit('evaluator_check', check=label(name), passed=check.get('passed') if type(check.get('passed')) is bool else None,
                                  reason=label(check.get('failure_kind')) or ('check_passed' if check.get('passed') is True else 'check_not_satisfied'),
                                  severity=label(check.get('severity')))

    def _failed_calls(self, thread):
        for identity,(started,meta,owner) in list(self.calls.items()):
            if owner==thread:
                self.calls.pop(identity)
                self.emit('model_end',call_id=identity,**meta,status='FAILED_OR_USAGE_UNKNOWN',
                          duration_seconds=max(0,self.clock()-started),input_tokens=None,output_tokens=None)
