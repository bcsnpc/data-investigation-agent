"""Channel-independent admission. Ticket content is deliberately not an input."""
from dataclasses import dataclass


class AdmissionDenied(ValueError):
    pass


def normal(*, authorized, estate, budget_available):
    if not authorized:
        raise AdmissionDenied('ESTATE_NOT_AUTHORIZED')
    mode = estate.get('mode', 'disabled')
    if mode == 'evaluation_only':
        raise AdmissionDenied('This estate is reserved for testing.')
    if mode != 'live':
        raise AdmissionDenied('ESTATE_DISABLED')
    if not budget_available:
        raise AdmissionDenied('BUDGET_UNAVAILABLE')


def evaluation(*, runner_authorized, estate, ticket_id, dataset_version, sealed_index):
    """Called by the trusted evaluation runner, never exposed as an HTTP mode.

    sealed_index is the runner's verified dataset manifest, not request data.
    """
    if not runner_authorized or estate.get('mode') not in ('live', 'evaluation_only'):
        raise AdmissionDenied('EVALUATION_RUNNER_REQUIRED')
    if not dataset_version or ticket_id not in sealed_index.get(dataset_version, ()):
        raise AdmissionDenied('SEALED_DATASET_TICKET_REQUIRED')


def replay(*, selected_run_id, available_runs):
    if not selected_run_id or selected_run_id not in available_runs:
        raise AdmissionDenied('SELECT_SAVED_RUN_REQUIRED')
    return 'Replay'


@dataclass(frozen=True)
class BudgetLimits:
    forecast_microdollars: int
    stop_microdollars: int
    cap_microdollars: int
    reserve_microdollars: int
    per_ticket_microdollars: int

    @classmethod
    def parse(cls, value):
        result = cls(**value)
        if any(type(v) is not int or v < 0 for v in value.values()):
            raise ValueError('BUDGET_CONFIG_NONNEGATIVE_INTEGERS_REQUIRED')
        if not (0 < result.per_ticket_microdollars <= result.forecast_microdollars
                <= result.stop_microdollars <= result.cap_microdollars):
            raise ValueError('BUDGET_CONFIG_LIMIT_ORDER')
        return result


def deployment_configuration():
    """Approved deployment values live in versioned config, never ticket code."""
    import json
    import os
    from pathlib import Path
    path = Path(os.environ.get('DIA_ADMISSION_CONFIG',
        Path(__file__).resolve().parents[2] / 'config/deployment/admission.json'))
    return json.loads(path.read_text(encoding='utf8'))


def ticket_limit_microdollars():
    value=deployment_configuration()['execution']['per_ticket_microdollars']
    if type(value) is not int or value<=0:raise ValueError('TICKET_LIMIT_POSITIVE_INTEGER_REQUIRED')
    return value


def ticket_setup_limits():
    values=deployment_configuration()['execution']
    requests=values['ticket_setup_requests'];freshness=values['ticket_setup_freshness_seconds']
    if type(requests)is not int or not 1<=requests<=32:raise ValueError('TICKET_SETUP_REQUEST_CONFIG_INVALID')
    if type(freshness)is not int or not 60<=freshness<=86400:raise ValueError('TICKET_SETUP_FRESHNESS_CONFIG_INVALID')
    return requests,freshness


def deployment_limits(channel):
    result=BudgetLimits.parse(deployment_configuration()['budgets'][channel])
    if result.per_ticket_microdollars>ticket_limit_microdollars():raise ValueError('CHANNEL_EXCEEDS_EXECUTION_LIMIT')
    return result
