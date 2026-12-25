"""User-requested cancellation of one recorded web execution. No budget refunds."""
from copy import deepcopy
from .investigation_api import RequestError

TERMINAL={'Succeeded','Failed','Stopped','Cancelled','Canceled','Completed'}

def marker(service, identity):
    try:return service.controls.get('stop:'+identity)
    except KeyError:return None

def project(case, intent):
    value=deepcopy(case)
    value['status']='INTERRUPTED' if intent.get('confirmed') else 'STOPPING'
    value.pop('question',None)
    if intent.get('confirmed'):
        result=value.setdefault('result',{})
        stopped=intent.get('native_status') in (None,'Stopped','Cancelled','Canceled')
        result.update(status='INTERRUPTED',verdict='Stopped' if stopped else 'Ended',explanation=
            ('Stopped at your request. ' if stopped else 'The execution ended after the stop request ('+intent['native_status']+'). ')+
            'Saved evidence is retained. Usage already incurred remains charged; interrupted calls are not refunded.')
    return value

def release(service, attempt):
    runner=getattr(service,'live_runner',None)
    reconcile=getattr(runner,'release_terminal',None)
    if callable(reconcile):reconcile(attempt)
    else:service.controls.release(attempt)


def stop(service, identity, principal, allowed):
    with service.lock:
        row=service.history.get(identity)
        if row['estate'] not in allowed:raise KeyError(identity)
        intent=marker(service,identity)
        if intent:return identity
        case=service.controls.get('ui:'+identity)
        if case.get('mode')!='LIVE':raise RequestError('ONLY_LIVE_RUNS_CAN_BE_STOPPED')
        if row['status'] not in ('RUNNING','RESUMING','CLARIFYING','STOPPING','FAILED'):
            return identity
        attempts=case.get('attempts',[])
        if not attempts:
            if row['status']!='CLARIFYING':raise RequestError('EXECUTION_START_NOT_YET_ESTABLISHED_TRY_STOP_AGAIN')
            service.controls.stop_intent(identity,{'confirmed':True,'requester':principal})
            service._write(identity,project(case,{'confirmed':True}))
            return identity
        attempt=attempts[-1]['execution_id']
        try:run=service.controls.get(attempt)
        except KeyError:
            try:proof=service.controls.get('prestart:'+attempt)
            except KeyError:proof={}
            if proof.get('confirmed_no_start') is not True:
                raise RequestError('EXECUTION_START_UNCERTAIN_REQUIRES_RECONCILIATION') from None
            intent={'confirmed':True,'requester':principal,'attempt':attempt}
            service.controls.stop_intent(identity,intent)
            service._write(identity,project(case,intent))
            release(service,attempt)
            return identity
        name=run['execution_name']
        status=service.stop_transport.status(name)['properties']['status']
        if status in TERMINAL:
            # A durable ask-back outlives its physical worker. Ending that
            # conversation must persist cancellation, not merely release a claim.
            intent={'confirmed':True,'requester':principal,'attempt':attempt,
                    'execution_name':name,'native_status':status}
            service.controls.stop_intent(identity,intent)
            service._write(identity,project(case,intent))
            release(service,attempt)
            return identity
        intent={'confirmed':False,'requester':principal,'attempt':attempt,'execution_name':name}
        # Persist before POST. Uncertain responses are polled, not resubmitted.
        if service.controls.stop_intent(identity,intent):
            service._write(identity,project(case,intent))
            try:service.stop_transport.stop(name)
            except Exception:raise RequestError('STOP_NOT_CONFIRMED_CHECK_STATUS_NO_AUTOMATIC_RETRY') from None
        return identity

def poll(service, identity, intent):
    if not intent.get('confirmed'):
        state=service.stop_transport.status(intent['execution_name'])['properties']['status']
        if state in TERMINAL:
            service.controls.stop_confirmed(identity,state)
            intent={**intent,'confirmed':True,'native_status':state}
            release(service,intent['attempt'])
    path=service.root/(identity+'.json')
    if path.exists():
        import json
        case=json.loads(path.read_bytes())
    else:case=service.controls.get('ui:'+identity)
    value=project(case,intent);service._write(identity,value)
    return value
