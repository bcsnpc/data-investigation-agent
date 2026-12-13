"""Demo-only shared application mailbox, not an estate connector or model tool."""
from copy import deepcopy
import time
from .estate_graph_contract import digest

NAMESPACE = 'demo_investigation_replies_v1'


def question(value, key):
    text=value.get('text') or value.get('question')
    fields=deepcopy(value.get('fields',[]))
    if not fields:
        choices=value.get('grounding',{}).get('choices') or value.get('choices',[])
        rows=[]
        for c in choices[:4]:
            name=c if isinstance(c,str) else c.get('name') or c.get('label')
            identity=digest(name) if isinstance(c,str) else c.get('identity') or c.get('id') or digest(name)
            if name: rows.append({'id':identity,'name':name})
        if rows:fields=[{'field':'choice','choices':rows}]
    return {'text':text,'fields':fields,'resume_key':key}


def wait(state, case_id, value, emit, *, timeout=1800, clock=time.monotonic, sleep=time.sleep):
    key=digest([case_id,value]);q=question(value,key)
    # A mailbox key binds the original case and exact grounded question.
    emit({'phase':'Question','value':q})
    started=clock()
    while clock()-started < timeout:
        try: reply=state.get(NAMESPACE,key)['body']
        except KeyError: reply=None
        if reply is not None:
            if reply.get('question_key')!=key or not isinstance(reply.get('text'),str): raise ValueError('DEMO_REPLY_BINDING')
            return reply['text']
        sleep(min(5,max(0,timeout-(clock()-started))))
    choices=[c for f in q['fields'] for c in f['choices']]
    if not choices: return None
    selected=choices[0]['name']
    assumption='No answer arrived within 30 minutes. Continuing with the first ranked recorded candidate: '+selected+'. This is an assumption.'
    emit({'phase':'Assumption','value':assumption})
    return assumption


def send(state, key, text):
    if not isinstance(key,str) or len(key)!=64 or not isinstance(text,str) or not 0<len(text)<=4000:
        raise ValueError('DEMO_REPLY_BOUND')
    from .planner_recording import _safe
    _safe(text.encode())
    value={'question_key':key,'text':text}
    try: old=state.get(NAMESPACE,key)
    except KeyError: old=None
    if old:
        if old['body']!=value:raise ValueError('DEMO_REPLY_ALREADY_RECORDED')
        return
    state.put(NAMESPACE,key,value)


def resume(state, cases, case_id, engine, answer):
    """Resume the same engine and settle its existing application case row."""
    saved=state.get(cases.namespace,case_id)
    if saved['body'].get('status')!='NEEDS_INPUT' or engine.case_id!=case_id:
        raise ValueError('DEMO_RESUME_CASE_BINDING')
    outcome=engine.resume_answer(answer)
    state.put(cases.namespace,case_id,{**saved['body'],'status':outcome['status'],'outcome':deepcopy(outcome)},revision=saved['revision'])
    return outcome
