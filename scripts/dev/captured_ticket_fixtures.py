"""Private real-response regressions, separate from synthetic protocol smoke.

No model/native fallback is provided. Missing captured output remains missing.
The encrypted artifact keeps the synthetic estate's answer material private.
"""
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
import zlib


def load():
    from cryptography.fernet import Fernet
    root=Path(__file__).parents[1]/'fixtures'
    manifest=json.loads((root/'captured-ticket-flows.manifest.json').read_text())
    encrypted=(root/'captured-ticket-flows.enc').read_bytes()
    if hashlib.sha256(encrypted).hexdigest()!=manifest['ciphertext_sha256']:
        raise ValueError('CAPTURED_FIXTURE_CIPHERTEXT_CHANGED')
    key=os.environ.get('DIA_RECORDED_TICKET_FIXTURE_KEY')
    if not key:raise ValueError('CAPTURED_FIXTURE_KEY_REQUIRED')
    raw=zlib.decompress(Fernet(key.encode()).decrypt(encrypted))
    if hashlib.sha256(raw).hexdigest()!=manifest['plaintext_sha256']:
        raise ValueError('CAPTURED_FIXTURE_CONTENT_CHANGED')
    return json.loads(raw)


def verify_responses(part):
    actual=[hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            for v in part['responses']]
    if actual!=part['response_sha256s']:raise ValueError('CAPTURED_MODEL_OUTPUT_CHANGED')


def investigator(part):
    """Run original normalized tool responses through today's actual loop.

    NORMAL capture has projected evidence, not a complete byte-exact tape.
    Never repair its citations or invent a missing provider response to pass.
    """
    from investigator.ai_investigation import Investigator
    from investigator.investigative_queries import Queries
    class MemoryCheckpoint:
        def __init__(self):self.value=None
        def load(self):return deepcopy(self.value)
        def save(self,value):self.value=deepcopy(value)
    verify_responses(part)
    case=deepcopy(part['case']);events=[];reads={};clock=SimpleNamespace(value=0.0)
    for value in case['evidence'].values():
        name=value.get('tool')
        if name in ('list_candidates','get_lineage','get_run_history','get_refresh_history'):
            def read(args,saved=deepcopy(value)):
                if args!=saved['arguments']:raise ValueError('UNCAPTURED_NATIVE_READ')
                return deepcopy(saved['result'])
            reads[name]={'description':'Original captured native response',
                         'schema':part['tool_schemas'][name],'run':read}
    def execute(layer,bound,**kwargs):
        rows=[q for q in case['queries'] if q['layer']==layer and q.get('executed_text')==bound['query']]
        if len(rows)!=1:raise ValueError('UNCAPTURED_NATIVE_QUERY')
        record=rows[0];clock.value+=record.get('duration_seconds',0)
        if record['status']!='SUCCEEDED':raise ValueError(record.get('error','CAPTURED_NATIVE_ERROR'))
        return deepcopy(record['result'])
    queries=Queries(case['context']['layers'],execute=execute,reserve=lambda *_:None,save=events.append,
                    now=lambda:case['queries'][len(queries.records)]['time'],clock=lambda:clock.value)
    responses=iter(part['responses']);provided=[];missing=[]
    def next_response(*args,**kwargs):
        try:value=next(responses)
        except StopIteration:
            missing.append('investigator');raise ValueError('CAPTURED_MODEL_OUTPUT_EXHAUSTED') from None
        provided.append(value);return deepcopy(value)
    class NoInventedRepair:
        def complete(self,**kwargs):
            missing.append('repair');raise ValueError('NO_CAPTURED_REPAIR_RESPONSE')
    reviewer=SimpleNamespace(model='captured',complete=Mock(side_effect=deepcopy(part['reviews'])))
    loop=Investigator(queries=queries,model=NoInventedRepair(),read_tools=reads,checkpoint=MemoryCheckpoint(),
        case_id=case['case_id'],context=case['context'],triage=case['triage'],evaluator_model=reviewer)
    with patch.object(loop.presentation,'complete',side_effect=next_response):result=loop.run()
    return {'status':result['status'],'provided_model_responses':len(provided),'queries':len(queries.records),
            'reviewer_responses':reviewer.complete.call_count,'missing_captured_output':missing,
            'byte_exact_replay':False,'model_calls':0,'estate_reads':0,'result':result}
