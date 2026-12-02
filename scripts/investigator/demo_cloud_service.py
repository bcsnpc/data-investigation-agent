"""Authenticated shared-team history over the existing demo service.

The caller supplies a capture reader. Reopening cannot invoke a runner.
"""
from copy import deepcopy
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
import json
import re
from .demo_service import DemoService
from .demo_cloud_history import summary


_request_identity = ContextVar('demo_web_request_identity', default=None)

class CloudService(DemoService):
    def __init__(self, *, history, read_saved_case, **kwargs):
        self.history, self.read_saved_case = history, read_saved_case
        super().__init__(**kwargs)

    @contextmanager
    def request_identity(self, user):
        token=_request_identity.set(user)
        try:yield
        finally:_request_identity.reset(token)

    def _write(self, name, value):
        caller=_request_identity.get()
        if caller and re.fullmatch('[0-9a-f]{32}', name) and not (self.root / (name + '.json')).exists() and not value.get('requester_object_id'):
            value['requester_object_id']=caller['object_id']
        super()._write(name, value)
        if re.fullmatch('[0-9a-f]{32}', name):
            row = summary(value, requester_object_id=value.get('requester_object_id'))
            self.history.save(row)

    def get(self, identity, principal, allowed):
        # cloud_facade verified tenant and allow-list before calling this port.
        row = self.history.get(identity)
        if row['estate'] not in allowed: raise KeyError(identity)
        path = self.root / (identity + '.json')
        with self.lock:
            if not path.exists():
                saved = self.read_saved_case(row)
                if saved.get('id') != identity or saved.get('estate_id') != row['estate']:
                    raise ValueError('HISTORY_CAPTURE_BINDING_DIFFERS')
                # Materialize cached presentation only, never submit or resume.
                super()._write(identity, deepcopy(saved))
            saved = json.loads(path.read_bytes())
        if saved.get('estate_id') != row['estate']: raise ValueError('HISTORY_ESTATE_DIFFERS')
        return saved

    def list_history(self, **filters):
        return self.history.list(**filters)
