"""Separate setup/security work from investigation data commands.

Both lanes still reserve every physical request with the shared governor.
SQL permission/identity commands always use setup; only the actual quantity
command uses the investigation lane. No transport can borrow from the other.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from threading import RLock
from .usage_governance import UsageHold

from .admission_policy import ticket_setup_limits
SETUP_LIMIT = ticket_setup_limits()[0]
_phase = ContextVar('ticket_request_phase', default='setup')


class TicketRequests:
    def __init__(self, meter, investigation_limit, *, setup_meter=None, record=lambda _: None, initial_used=None, check=lambda: None):
        if type(investigation_limit) is not int or not 1 <= investigation_limit <= 100:
            raise ValueError('GUIDED_PHYSICAL_REQUEST_BOUND')
        self.meter, self.record = meter, record
        self.setup_meter = setup_meter or meter
        self.limits = {'setup': SETUP_LIMIT, 'investigation': investigation_limit}
        self.used = dict(initial_used) if initial_used is not None else {'setup': 0, 'investigation': 0}
        if set(self.used) != set(self.limits) or any(type(v) is not int or not 0 <= v <= self.limits[k] for k,v in self.used.items()):
            raise ValueError('TICKET_PRIOR_REQUEST_COUNTS_INVALID')
        self.check = check
        self.lock = RLock()

    @contextmanager
    def investigation(self):
        token = _phase.set('investigation')
        try:
            yield
        finally:
            _phase.reset(token)

    def physical(self, kind, operation):
        self.check()
        lane = ('investigation' if _phase.get() == 'investigation'
                and kind in ('sql_quantity', 'investigation_query', 'sql_connection_retry') else 'setup')
        with self.lock:
            if self.used[lane] >= self.limits[lane]:
                reason = ('GUIDED_PHYSICAL_CAP_REACHED' if lane == 'investigation'
                          else 'ESTATE_SETUP_ALLOWANCE_EXHAUSTED_RESCAN_REQUIRED')
                raise UsageHold(reason)
            self.used[lane] += 1  # Failed/uncertain attempts stay charged.
        self.record({'event': 'TICKET_REQUEST', 'lane': lane, 'kind': kind,
                     'used': self.used[lane], 'limit': self.limits[lane]})
        return (self.setup_meter if lane == 'setup' else self.meter)(operation)

    def sql(self, operation):
        from .physical_reads import scope
        # The child asks before *each* command. Do not also charge its wrapper
        # as a data query or consume a query slot for the first permission check.
        with scope(self.physical, reserve_first=False):
            # Establishing a connection can fail before the child sends its
            # first command receipt. Reserve it before opening the transport;
            # it is setup, never an investigation query or a free retry.
            return self.physical('sql_connection',operation)

    def query(self, kind, operation):
        with self.investigation():
            if kind in ('SOURCE_SQL', 'FABRIC_SQL'):
                from .physical_reads import scope
                # Reserve the model's data-query attempt before connection.
                # Its one SELECT is prepaid; every permission/identity command
                # still asks separately against setup before it executes.
                with scope(self.physical,reserve_first=False,reserve_quantity=True):
                    return self.physical('investigation_query',operation)
            return self.physical('investigation_query', operation)

    def evidence(self, operation):
        """A requested current-history/security read is investigation evidence.

        It is not estate setup or a scan. The HTTP adapter calls this once per
        physical request, including pagination and failed attempts.
        """
        return self.query('METADATA_EVIDENCE', operation)

    def snapshot(self):
        return {'version': 'ticket-requests/1', 'limits': dict(self.limits),
                'used': dict(self.used)}
