"""Meter physical requests inside an admitted diagnostic operation.

The first slot is conservatively reserved before transport preparation. Each
subsequent SQL command/HTTP request needs admission before the child may send it.
Authentication and connection handshakes are not data/metadata read requests.
"""
from contextlib import contextmanager
from contextvars import ContextVar
import json
from hashlib import sha256
from .process_tape import uuid4
from pathlib import Path
import subprocess
from threading import Timer

_scope=ContextVar('physical_read_scope',default=None)
_guards=ContextVar('run_guard_cache',default=None)
WORKER_OBSERVER=ContextVar('physical_worker_observer',default=None)


def worker_frame(value):
    if (set(value)!={'worker_event','pid','last_action'}
            or value['worker_event']not in ('START','HEARTBEAT','EXIT')
            or type(value['pid'])is not int or value['pid']<=0
            or value['last_action']not in ('setup','token','connect','query','sql_identity',
                'sql_database_permissions','sql_object_permissions','sql_quantity','metadata_read')):
        raise ValueError('WORKER_TELEMETRY_INVALID')
    return value


class PhysicalWorkerExited(RuntimeError):
    def __init__(self,code):
        self.worker_exit_code=code if type(code)is int else None
        super().__init__('Physical read worker exited without response; exit='+str(self.worker_exit_code))


def decode_completion(raw,kind,*,guard=False):
    done=json.loads(raw)
    if not isinstance(done,dict):raise RuntimeError('Physical request completion unavailable')
    if done.get('physical_read')!='DONE' or done.get('kind')!=kind:
        if done.get('error') or done.get('status')=='UNAVAILABLE':return None
        raise RuntimeError('Physical request completion unavailable')
    if guard and done.get('status')=='REFUSED' and done.get('guard_passed') is False:
        return done
    if done.get('status')!='AVAILABLE':raise RuntimeError('Physical request failed')
    if guard and done.get('guard_passed') is not True:raise RuntimeError('Guard success not established')
    return done


@contextmanager
def guard_scope(record):
    # Never persisted or shared between runs; a restart establishes guards anew.
    token=_guards.set({'cache':{},'record':record})
    try: yield
    finally: _guards.reset(token)



@contextmanager
def scope(meter, *, reserve_first=True, reserve_quantity=False):
    if type(reserve_first) is not bool:raise ValueError('PHYSICAL_FIRST_RESERVATION_BOOLEAN_REQUIRED')
    if type(reserve_quantity) is not bool:raise ValueError('PHYSICAL_QUANTITY_RESERVATION_BOOLEAN_REQUIRED')
    state={'first':reserve_first,'quantity_reserved':reserve_quantity,'meter':meter,'first_report':None}
    token=_scope.set(state)
    try: yield state
    finally: _scope.reset(token)


def retry_connection(read):
    """Admit each connection retry before transport; preserve the failed slot.

    The enclosing diagnostic's initial reservation stays charged. The retry's
    meter installs a fresh physical scope, so its first guard consumes its own
    reservation, and subsequent commands remain individually admitted.
    """
    state=_scope.get()
    if state is None:return read()
    if state['first']:
        state['first']=False
        state['first_report']={'status':'FAILED','request_kind':'sql_connection'}
    return state['meter']('sql_connection_retry',read)


def connection_failure(number):
    """The reserved slot observed a failed connection, before any SQL command."""
    state=_scope.get()
    if state is not None and state['first']:
        state['first']=False
        state['first_report']={'status':'FAILED','request_kind':'sql_connection',
                               'sql_error_number':number,'stage':'connect'}


def run(command, *, input, timeout, fallback=None, **kwargs):
    from .run_capture import protocol_publications
    with protocol_publications():
        return _run(command,input=input,timeout=timeout,fallback=fallback,**kwargs)


def _run(command, *, input, timeout, fallback=None, **kwargs):
    # Replay consumes the originally sealed worker bytes; no live transport is
    # opened and no retrospective policy alters those receipts.
    from .process_tape import ACTIVE as RUN_TAPE
    replay=RUN_TAPE.get()
    if not (replay and replay.replaying):
        from .live_gateway import _network_unlocked
        _network_unlocked()
        candidate=json.loads(input)
        if isinstance(candidate,dict) and 'query' in candidate and 'server' in candidate:
            from .live_gateway import authorize_sql_payload, authorize_sql_control
            if candidate.get('control_mode')=='PREWARM':
                authorize_sql_control(candidate['server'],candidate['database'],'PREWARM')
            else:
                candidate=authorize_sql_payload(candidate)
                input=json.dumps(candidate)
    state=_scope.get()
    if state is None:
        from .tape_worker import run as worker_run
        return worker_run(command,input=input,timeout=timeout,fallback=fallback,**kwargs)
    command=list(command)+(['-Metered'] if any(str(c).endswith('.ps1') for c in command) else ['--metered'])
    payload=json.loads(input)
    if (state['quantity_reserved'] and not (replay and replay.replaying)
            and any(str(c).endswith('managed_sql_worker.py') for c in command)):
        # Ticket SQL uses one native round trip containing the unchanged
        # server-side guards and the admitted SELECT. Historical tapes retain
        # their original protocol and bytes.
        payload['guarded_query_batch']=True
        input=json.dumps(payload)
    # Credential fingerprint stays in memory only, never in receipts.
    def secret_connection():
        credential=payload.get('access_token','')
        if payload.get('authentication',{}).get('mode') in ('managed_identity','key_vault_user_cache','federated_reader'):
            credential=json.dumps(payload['authentication'],sort_keys=True)
        if payload.get('credential_file'):
            credential=Path(payload['credential_file']).read_bytes().hex()
        return sha256(json.dumps([command,payload.get('server'),payload.get('database'),credential],sort_keys=True).encode()).hexdigest()
    from .process_tape import ACTIVE as RUN_TAPE,value
    tape=RUN_TAPE.get()
    if tape:
        def opaque_connection():
            # Only a random label crosses the tape boundary. Secret hashes stay
            # in memory, with exactly the existing credential-sensitive keying.
            from uuid import uuid4 as fresh_id
            if not hasattr(tape,'connections'):tape.connections={}
            fingerprint=secret_connection()
            return tape.connections.setdefault(fingerprint,str(fresh_id()))
        connection=value('AUTH_STATE','guard_connection',opaque_connection)
    else:connection=secret_connection()
    guards=_guards.get()
    from .tape_worker import popen
    from uuid import uuid4 as trace_id
    from datetime import datetime,timezone
    info={'worker_id':str(trace_id()),'pid':None,'last_action':'spawn','timeout_seconds':timeout}
    def observe(event,**values):
        callback=WORKER_OBSERVER.get()
        if callback:callback({**info,'event':event,'observed_at':datetime.now(timezone.utc).isoformat(),**values})
    observe('START')
    try:
        child=popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                               text=True,encoding='utf-8',worker_timeout=timeout)
    except BaseException as exc:
        observe('EXIT',worker_exit_code=None,error_type=type(exc).__name__)
        raise
    info['pid']=getattr(child,'pid',getattr(getattr(child,'child',None),'pid',None))
    def expire():
        child.deadline_expired=True
        child.kill()
    timer=Timer(timeout,expire);timer.daemon=True;timer.start()
    def line():
        while True:
            value=child.stdout.readline(2*1024*1024+1)
            if not value:
                from .tape_worker import check_deadline
                check_deadline(child)
            if not value:raise PhysicalWorkerExited(child.wait(timeout=5))
            if len(value)>2*1024*1024: raise RuntimeError('Physical read response unavailable')
            message=json.loads(value)
            if isinstance(message,dict)and 'worker_event'in message:
                frame=worker_frame(message)
                # A Windows venv launcher can have a different PID from its
                # Python interpreter. Keep both observations, never attest one
                # as the other; subsequent frames must retain the same PID.
                if info.get('reported_pid')is not None and frame['pid']!=info['reported_pid']:
                    raise ValueError('WORKER_TELEMETRY_PID_CHANGED')
                info.update(reported_pid=frame['pid'],last_action=frame['last_action'])
                observe({'START':'CHILD_STARTED','EXIT':'CHILD_STOPPING'}.get(frame['worker_event'],frame['worker_event']))
                continue
            return value
    final=None
    refused_guard=False
    refusal_metadata_reads=0
    try:
        if (tape and tape.replaying and tape.index<len(tape.events)
                and tape.events[tape.index]['kind']=='WORKER_SEND'
                and any(str(c).endswith('managed_sql_worker.py') for c in command)):
            # Replay the recorded protocol, not today's selection. Old tapes
            # have no batch flag; new tapes must retain it byte-for-byte.
            import base64
            prior=json.loads(base64.b64decode(tape.events[tape.index]['body']))
            if isinstance(prior,dict) and prior.get('guarded_query_batch') is True:
                payload['guarded_query_batch']=True
                input=json.dumps(payload)
        child.stdin.write(input+'\n');child.stdin.flush()
        while True:
            raw=line();message=json.loads(raw)
            if message.get('physical_read')!='REQUEST':
                child.wait(timeout=5)
                return subprocess.CompletedProcess(command,child.returncode,raw,'')
            kind=message.get('kind')
            if refused_guard:
                if kind!='metadata_read' or refusal_metadata_reads:
                    raise ValueError('Only one permission-source metadata read may follow a refused guard')
                refusal_metadata_reads+=1
            if kind not in ('sql_identity','sql_database_permissions','sql_object_permissions',
                            'sql_quantity','onelake_listing','onelake_commit','metadata_read'):
                raise ValueError('Unknown physical request')
            info['last_action']=kind
            cache_key=(connection,kind,message.get('object'))
            cacheable=kind in ('sql_database_permissions','sql_object_permissions') and message.get('cache_guard') is True
            if cacheable and kind=='sql_object_permissions' and message.get('object') not in payload.get('read_only_objects',[]):
                raise ValueError('Guard object outside admitted request')
            if cacheable and guards and cache_key in guards['cache']:
                guards['record']({'status':'REUSED','kind':kind,'established_receipt':guards['cache'][cache_key],
                                  'server':payload.get('server'),'database':payload.get('database'),'object':message.get('object')})
                child.stdin.write('REUSE\n');child.stdin.flush()
                continue
            established=None
            def send():
                nonlocal final,established,refused_guard
                child.stdin.write('ALLOW\n');child.stdin.flush()
                raw_done=line();done=decode_completion(raw_done,kind,guard=cacheable)
                if done is None:
                    final=raw_done
                    return {'status':'UNAVAILABLE','request_kind':kind}
                if done.get('status')=='REFUSED':
                    refused_guard=True
                    return {'status':'UNAVAILABLE','request_kind':kind,'guard_passed':False}
                if cacheable:
                    established=str(uuid4())
                return {'status':'AVAILABLE','request_kind':kind,'guard_receipt':established}
            if kind=='sql_quantity' and state['quantity_reserved']:
                state['quantity_reserved']=False
                send()  # This data operation was reserved before connecting.
            elif state['first']:
                state['first']=False
                state['first_report']={'status':'UNCERTAIN','request_kind':kind}
                state['first_report']=send()
            else: state['meter'](kind,send)
            if established and guards:
                guards['record']({'status':'ESTABLISHED','kind':kind,'established_receipt':established,
                                  'server':payload.get('server'),'database':payload.get('database'),'object':message.get('object')})
                guards['cache'][cache_key]=established
            if final is not None:
                child.wait(timeout=5)
                return subprocess.CompletedProcess(command,child.returncode,final,'')
    finally:
        timer.cancel()
        try:
            if child.poll() is None: child.kill()
        except OSError: pass
        child.wait()
        observe('EXIT',worker_exit_code=child.returncode,
                deadline_expired=getattr(child,'deadline_expired',False) is True)
        for pipe in (child.stdin,child.stdout):
            try: pipe.close()
            except OSError: pass  # Cleanup must not replace an admission refusal.
