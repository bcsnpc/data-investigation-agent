"""Present known pre-worker refusals without changing admission decisions."""

MESSAGES = {
    'ONLY_ALREADY_GRADED_TICKETS': 'This wording is not in the approved demo ticket list. Ask the demo owner to approve it before retrying.',
    'DEMO_70USD_ADMISSION_STOP': 'The demo spending limit has insufficient room for another investigation.',
    'DEMO_35USD_ADMISSION_STOP': 'The demo spending limit has insufficient room for another investigation.',
    'DEMO_CASH_PROTECTS_8USD_PLUS_4USD_FORECAST': 'Available AI credit is reserved or insufficient for another investigation.',
    'DEMO_SHARED_CAP_PROTECTS_8USD_PLUS_4USD_FORECAST': 'The shared AI budget has insufficient room for another investigation.',
    'DEMO_SHARED_PHYSICAL_HEADROOM': 'The shared query allowance has insufficient room for another investigation.',
    'RUNNER_PLATFORM_COST_OBSERVATION_STALE': 'The deployment cost check needs refreshing before another investigation can start.',
    'DEMO_RUN_ACTIVE_OR_UNCERTAIN_RECONCILE_FIRST': 'Another investigation is active or needs reconciliation before this one can start.',
}


class RetainedRefusal(Exception):
    def __init__(self, identity): self.identity = identity


class AdmissionReporting:
    def _continue(self, case):
        try:
            return super()._continue(case)
        except Exception as error:
            # Strict allow-list, initial admission only. Unknown errors and
            # resumed/started attempts retain the existing uncertainty handling.
            code = str(error)
            if case.get('attempts') or case.get('status') != 'RUNNING' or code not in MESSAGES:
                raise
            case['result'] = {'status': 'FAILED', 'admission_reason': code,
                              'message': MESSAGES[code], 'worker_started': False}
            raise RetainedRefusal(case['id']) from None

    def submit(self, submitted, principal, allowed):
        try:
            return super().submit(submitted, principal, allowed)
        except RetainedRefusal as error:
            # The base submit persisted FAILED before re-raising. Return its ID
            # through the existing API so all channels can retrieve the refusal.
            return error.identity
