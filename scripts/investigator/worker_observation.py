"""Best-effort metadata on the existing capture hook; never engine state."""
from contextlib import contextmanager
from time import monotonic


def record(save, event, **fields):
    try:
        save({'event': event, **fields})
    except Exception:
        pass


@contextmanager
def span(save, step, *, clock=monotonic, **fields):
    started = clock()
    record(save, 'WORKER_STAGE_START', step=step, **fields)
    status = 'COMPLETED'
    try:
        yield
    except BaseException:
        status = 'FAILED'
        raise
    finally:
        record(save, 'WORKER_STAGE_END', step=step, status=status,
               duration_seconds=max(0, clock()-started), **fields)


def reason(error):
    """Only a machine reason code, never a native/model diagnostic."""
    import re
    code = str(error).split(':', 1)[0]
    return code if re.fullmatch(r'[A-Z][A-Z0-9_]{2,100}', code) else type(error).__name__


@contextmanager
def turn(save, number, *, clock=monotonic):
    started=clock();metadata={'tools':[]};status='COMPLETED'
    record(save,'WORKER_TURN_START',turn=number)
    try:
        yield metadata
    except BaseException:
        status='FAILED'
        raise
    finally:
        record(save,'WORKER_TURN_END',turn=number,tools=metadata['tools'],status=status,
               duration_seconds=max(0,clock()-started))


def checked(save, name, call, *, role="delivery"):
    try:
        result=call()
    except BaseException as error:
        record(save,'WORKER_CHECK',check=name,role=role,passed=False,reason=reason(error))
        raise
    record(save,'WORKER_CHECK',check=name,role=role,passed=True,reason='check_passed')
    return result
