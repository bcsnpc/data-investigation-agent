"""Server-owned continuation metadata for one logical ticket, not a new budget.

The transport execution can change after a container exits. The logical request
key, model-ledger account, query counters and active-work clock do not change.
Only the installed portal constructs this envelope from a sealed capture.
"""
from copy import deepcopy
import math
import re
from time import monotonic
from .usage_governance import UsageHold


def validate(value):
    if not isinstance(value, dict) or set(value) != {
            'request_key', 'requests', 'elapsed_seconds', 'answer', 'question_hash'}:
        raise ValueError('TICKET_CONTINUATION_FIELDS')
    if not isinstance(value['request_key'], str) or not re.fullmatch(r'[A-Za-z0-9-]{1,100}', value['request_key']):
        raise ValueError('TICKET_CONTINUATION_IDENTITY')
    if not isinstance(value['question_hash'], str) or not re.fullmatch('[0-9a-f]{64}', value['question_hash']):
        raise ValueError('TICKET_CONTINUATION_QUESTION')
    if not isinstance(value['answer'], str) or not 0 < len(value['answer']) <= 4000:
        raise ValueError('TICKET_CONTINUATION_ANSWER')
    elapsed = value['elapsed_seconds']
    if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0:
        raise ValueError('TICKET_CONTINUATION_CLOCK')
    requests = value['requests']
    if not isinstance(requests, dict) or set(requests) != {'setup', 'investigation'}:
        raise ValueError('TICKET_CONTINUATION_REQUESTS')
    if any(type(v) is not int or v < 0 for v in requests.values()):
        raise ValueError('TICKET_CONTINUATION_REQUESTS')
    return deepcopy(value)


def from_capture(body, *, request_key, answer):
    """Build only from a verified NEEDS_INPUT outcome; fail closed on unknown use."""
    from .estate_graph_contract import digest
    if body.get('status') != 'NEEDS_INPUT':
        raise ValueError('TICKET_NOT_WAITING_FOR_INPUT')
    question = body.get('question') or body.get('intake', {}).get('question')
    if not isinstance(question, dict):
        raise ValueError('TICKET_SAVED_QUESTION_REQUIRED')
    snapshot = body.get('ticket_request_budget')
    physical = body.get('physical_requests')
    if snapshot:
        used = snapshot['used']
    elif physical == 0:
        used = {'setup': 0, 'investigation': 0}
    else:
        raise ValueError('TICKET_REMAINING_REQUESTS_NOT_RECORDED')
    timing=body.get('timing', {})
    elapsed = timing.get('active_ticket_seconds',timing.get('wall_seconds'))
    if elapsed is None:
        from datetime import datetime
        stamps=timing.get('timestamps',{})
        first,last=stamps.get('guided_started_at_utc'),stamps.get('answer_completed_at_utc')
        if first and last:
            elapsed=(datetime.fromisoformat(last.replace('Z','+00:00'))-datetime.fromisoformat(first.replace('Z','+00:00'))).total_seconds()
    if elapsed is None:
        raise ValueError('TICKET_REMAINING_TIME_NOT_RECORDED')
    return validate(dict(request_key=request_key, requests=used,
        elapsed_seconds=elapsed, answer=answer, question_hash=digest(question)))


class Clock:
    """Count active worker time only; time waiting for a person is not work."""
    def __init__(self, *, used=0, clock=monotonic):
        from inspect import signature
        from .ai_investigation import Investigator
        self.limit = signature(Investigator).parameters['deadline_seconds'].default
        self.clock, self.started, self.used = clock, clock(), used

    def elapsed(self):
        return self.used + max(0, self.clock() - self.started)

    def exclude_wait(self, started):
        self.started += max(0,self.clock()-started)

    def check(self):
        if self.elapsed() >= self.limit:
            raise UsageHold('TICKET_ACTIVE_TIME_EXHAUSTED')


class Session:
    """The shared cloud and offline worker lifecycle for a logical ticket."""
    namespace='ticket_continuation_pauses_v1'

    def __init__(self,state,*,estate,request_key,continuation=None,clock=monotonic):
        from .estate_graph_contract import digest
        self.state,self.continuation=state,validate(continuation) if continuation else None
        self.request_key=self.continuation['request_key'] if self.continuation else request_key
        self.case_id='guided:'+digest([estate,self.request_key])
        self.clock=Clock(used=self.continuation['elapsed_seconds'] if self.continuation else 0,clock=clock)
        self.clock.check()
        try:self.pause=state.get(self.namespace,self.case_id)
        except KeyError:self.pause=None
        if self.continuation:
            if self.pause:
                old=self.pause['body']
                if (old.get('status')!='NEEDS_INPUT' or old.get('question_hash')!=self.continuation['question_hash']
                        or old.get('requests')!=self.continuation['requests']
                        or old.get('elapsed_seconds')!=self.continuation['elapsed_seconds']):
                    raise ValueError('TICKET_CONTINUATION_PAUSE_CHANGED')
            self.pause=state.put(self.namespace,self.case_id,{'status':'RESUMING',
                'question_hash':self.continuation['question_hash']},revision=self.pause['revision'] if self.pause else None)

    def checkpoint_case(self):
        from .guided_cases import Cases
        from .investigator_checkpoint import SharedStore
        if not self.continuation:return None
        try:case=self.state.get(Cases.namespace,self.case_id)['body']
        except KeyError:return None
        checkpoint=SharedStore(self.state,'ai-query:'+self.case_id,resume=True).load()
        return case if checkpoint else None

    def dispatch(self,cases,submitted):
        if self.continuation:
            try:prior=cases.poll(self.case_id)
            except KeyError:prior=None
            if prior:
                return cases.resume(self.case_id,intake=submitted['intake'],source=submitted.get('source'),
                    answer=self.continuation['answer'],question_hash=self.continuation['question_hash'])
        queued=cases.submit({'request_key':self.request_key,**submitted})
        return cases.run(queued['id'])

    def finish(self,output,requests=None):
        from .estate_graph_contract import digest
        elapsed=self.clock.elapsed()
        output.setdefault('timing',{})['active_ticket_seconds']=elapsed
        if requests:output['ticket_request_budget']=requests.snapshot()
        used=(requests.snapshot()['used'] if requests else
              self.continuation['requests'] if self.continuation else {'setup':0,'investigation':0})
        if output.get('status')=='NEEDS_INPUT':
            question=output.get('question') or output.get('intake',{}).get('question')
            self.pause=self.state.put(self.namespace,self.case_id,{'status':'NEEDS_INPUT','question_hash':digest(question),
                'requests':used,'elapsed_seconds':elapsed},revision=self.pause['revision'] if self.pause else None)
        elif self.pause:
            self.pause=self.state.put(self.namespace,self.case_id,{'status':output.get('status'),'requests':used,
                'elapsed_seconds':elapsed},revision=self.pause['revision'])
        output['logical_request_key']=self.request_key
        output['cost_is_cumulative']=True
        return output
