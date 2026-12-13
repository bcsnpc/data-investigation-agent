"""Allowlisted stdout projection of existing capture events, never an evidence sink.

Only validated query text and allowlisted metadata are copied; never result rows,
prompts, responses or arbitrary diagnostic prose.
Logging failures cannot affect an investigation. Sequence numbers order concurrent
events; the platform replica name identifies the execution outside this payload.
"""
import json
import os
import inspect
import re
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone
from threading import RLock, get_ident

_active_console = None


def source_site():
    """Find the emitting application frame, without exporting its local path.

    Walk frames rather than inspect.stack(): do not load source or retain frame
    locals (which can contain credentials). Capture/callback plumbing is skipped.
    """
    root=Path(__file__).resolve().parents[2]
    frame=inspect.currentframe()
    fallback=None
    try:
        frame=frame.f_back
        while frame is not None:
            name=frame.f_code.co_name
            filename=frame.f_code.co_filename
            if not filename.startswith('<'):
                path=Path(filename).resolve()
                if path.is_relative_to(root):
                    relative=path.relative_to(root).as_posix()
                    if relative.startswith('scripts/'):
                        candidate=relative+':'+name
                        if fallback is None:fallback=candidate
                        plumbing=(name in ('record','save','observe','<lambda>','__enter__','__exit__') or
                                  relative.endswith('/worker_observation.py') or
                                  relative.endswith('/worker_console.py') and name in ('emit','_observe','_failed_calls'))
                        if not plumbing:return candidate
            frame=frame.f_back
        return fallback
    finally:
        del frame


def console_for_run(run_id):
    """Bootstrap and durable capture share one sequence and one stdout hook."""
    global _active_console
    if _active_console is None or _active_console.run_id != run_id:
        _active_console=ConsoleSteps(run_id)
    return _active_console


@contextmanager
def bootstrap_stage(config):
    from .worker_observation import span
    console=console_for_run(config['run_id'])
    channel=config.get('environment',{}).get('DIA_LOG_CHANNEL')
    if channel in ('portal','teams','servicenow'):console.channel=channel
    console.observe('status',{'status':'STARTED'})
    try:
        with span(lambda event:console.observe('guided-case-event',event),'bundle_materialization_preflight'):
            yield
    except BaseException as error:
        console.observe('status',{'status':'FAILED','error_type':type(error).__name__})
        raise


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
        channel=os.environ.get('DIA_LOG_CHANNEL')
        if channel in ('portal','teams','servicenow'):self.channel=channel
        self.estate=None
        self.layer_roots={}
        self.turn=None
        self.ended = False
        self.start_logged = False
        self.verdict_logged = False
        self.roles = {}
        self.calls = {}
        self.retained = []

    def emit(self, event, **fields):
        try:
            from .planner_recording import _safe
            with self.lock:
                self.sequence += 1
                row = dict(schema='dia-worker-step-v1', timestamp=datetime.now(timezone.utc).isoformat(),
                           sequence=self.sequence, run_id=self.run_id, ticket_id=self.ticket_id,
                           channel=self.channel, event=event, code=source_site(), **fields)
                raw = json.dumps(row, allow_nan=False, separators=(',', ':'))
                _safe(raw.encode())
                self.retained.append(row)
                print(raw, file=self.stream or sys.stdout, flush=True)
                from .step_mode import panel
                panel(row, stream=self.stream)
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
            if not self.start_logged:
                self.start_logged=True
                try:
                    from .source_revision import committed_revision
                    commit=committed_revision()
                except Exception:commit=None
                self.emit('run_start',commit=commit)
        elif ((kind == 'status' and v.get('status') == 'FAILED') or kind == 'worker-completed') and not self.ended:
            self.ended = True
            self.emit('run_end', status=v['status'], duration_seconds=max(0, self.clock()-self.started),
                      error_class=label(v.get('error_type')))
        elif kind in ('step-start', 'step-result'):
            self.emit('step_start' if kind == 'step-start' else 'step_end', step=label(v.get('name')),
                      status=label(v.get('status')),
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
            if event == 'WORKER_CONTEXT':
                self.estate=label(v.get('estate'))
                roles=dict(PRESENTATION='report',SEMANTIC='semantic',SERVING='gold',REFINED='silver',LANDING='bronze',APPLICATION='source')
                for layer in v.get('layers',[]):
                    asset=layer.get('asset_id','')
                    root=asset.split('/table/')[0].split('/object/')[0]
                    if root and layer.get('role') in roles:self.layer_roots[root]=roles[layer['role']]
            elif event in ('WORKER_STAGE_START','WORKER_STAGE_END'):
                self.emit('stage_start' if event.endswith('START') else 'stage_end',
                          step=label(v.get('step')),estate=label(v.get('estate')) or self.estate,
                          status=label(v.get('status')),duration_seconds=number(v.get('duration_seconds')))
            elif event in ('WORKER_TURN_START','WORKER_TURN_END'):
                self.turn=number(v.get('turn'))
                self.emit('turn_start' if event.endswith('START') else 'turn_end',role='investigator',turn=self.turn,
                          tools=[label(x) for x in v.get('tools',[]) if label(x)],
                          status=label(v.get('status')),duration_seconds=number(v.get('duration_seconds')))
            elif event == 'WORKER_LINEAGE':
                self.emit('lineage',estate=label(v.get('estate')) or self.estate,
                          objects=number(v.get('objects')),duration_seconds=number(v.get('duration_seconds')))
            elif event == 'WORKER_REPAIR':
                self.emit('repair',role='repair',turn=self.turn,attempt=number(v.get('attempt')),action=label(v.get('action')))
            elif event == 'WORKER_CHECK':
                self.emit('check',role=role(v.get('role')) if v.get('role') else 'delivery',turn=self.turn,check=label(v.get('check')),name=label(v.get('check')),
                          status='PASS' if v.get('passed') is True else 'FAIL',reason=label(v.get('reason')))
            elif event == 'WORKER_QUERY':
                allowed=v.get('validation')=='allowed'
                targets=[label(x) for x in v.get('target_objects',[]) if label(x)]
                layers={value for root,value in self.layer_roots.items() if any(t==root or t.startswith(root+'/') for t in targets)}
                layer=next(iter(layers)) if len(layers)==1 else None
                names=[label(x) for x in v.get('target_names',[]) if label(x)]
                fields=dict(role='investigator',turn=self.turn,estate=self.estate,
                    language=v.get('language') if v.get('language') in ('SQL','DAX') else 'other',
                    target=', '.join(names or targets) or None,target_objects=targets,layer=layer,route=label(v.get('layer')),
                    validation='allowed' if allowed else 'rejected',reason=label(v.get('reason')),
                    status=label(v.get('status')),row_cap=number(v.get('row_cap')),rows=number(v.get('rows')),
                    evidence_id=label(v.get('evidence_id')),duration_seconds=number(v.get('duration_seconds')),
                    cached=v.get('cached') is True)
                text=v.get('query_text')
                if allowed and isinstance(text,str):
                    from .planner_recording import _safe
                    # Inspect the entire text before truncation; withhold unsafe
                    # text without losing the query metadata event.
                    try:
                        _safe(text.encode())
                        if not re.search(r'(?i)(https?://|password|pwd\s*=|secret|bearer|accountkey|sk-ant-|eyJ|connection\s*string)',text):
                            fields['query_text']=text[:2000]
                    except Exception:pass
                self.emit('query',**fields)
                if fields['evidence_id'] and fields['rows'] is not None:
                    columns=[c.get('name') if isinstance(c,dict) else c for c in v.get('columns',[])]
                    self.emit('evidence',turn=self.turn,evidence_id=fields['evidence_id'],query_id=fields['evidence_id'],
                              rows=fields['rows'],columns=[label(c) for c in columns if label(c)])
            elif event == 'WORKER_MODEL_START':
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
                        self.emit('check', role='evaluator',turn=self.turn,check=label(name),name=label(name),status='PASS' if check.get('passed') is True else 'FAIL', passed=check.get('passed') if type(check.get('passed')) is bool else None,
                                  reason=label(check.get('failure_kind')) or ('check_passed' if check.get('passed') is True else 'check_not_satisfied'),
                                  severity=label(check.get('severity')))

    def _failed_calls(self, thread):
        for identity,(started,meta,owner) in list(self.calls.items()):
            if owner==thread:
                self.calls.pop(identity)
                self.emit('model_end',call_id=identity,**meta,status='FAILED_OR_USAGE_UNKNOWN',
                          duration_seconds=max(0,self.clock()-started),input_tokens=None,output_tokens=None)
