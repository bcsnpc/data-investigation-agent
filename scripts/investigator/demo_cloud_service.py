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
    def __init__(self, *, history, read_saved_case, recording_references=None, controls=None, **kwargs):
        self.history, self.read_saved_case = history, read_saved_case
        self.recording_references=recording_references or {}
        self.controls=controls
        super().__init__(**kwargs)

    @contextmanager
    def request_identity(self, user):
        token=_request_identity.set(user)
        try:yield
        finally:_request_identity.reset(token)

    def _write(self, name, value):
        if re.fullmatch('[0-9a-f]{32}',name) and getattr(self,'controls',None):
            from .demo_cloud_stop import marker,project
            intent=marker(self,name)
            if isinstance(intent,dict):value=project(value,intent)
        caller=_request_identity.get()
        if caller and re.fullmatch('[0-9a-f]{32}', name) and not (self.root / (name + '.json')).exists() and not value.get('requester_object_id'):
            value['requester_object_id']=caller['object_id']
            value['log_channel']=caller.get('log_channel','not_recorded')
        if re.fullmatch('[0-9a-f]{32}',name) and value.get('mode')=='LIVE' and getattr(self,'live_runner',None):
            execution_id=(value.get('attempts') or [{}])[-1].get('execution_id')
            try:run=self.live_runner.controls.get(execution_id) if execution_id else None
            except KeyError:
                # Never reopen an earlier physical attempt while its successor
                # is being prepared or has failed before dispatch.
                value.pop('result_reference',None);value.pop('events_reference',None)
            else:
                if run is not None:
                    value['result_reference']='native:'+execution_id
                    value['events_reference']='demo-kit/runner/'+run['run_id']+'/'
                    value['image_digest']=run['image']
        if value.get('mode')=='REPLAY' and value.get('request'):
            from .investigation_api import signature
            ref=getattr(self,'recording_references',{}).get(signature(value['request']))
            if ref:value['result_reference']='replay:'+ref
        super()._write(name, value)
        if re.fullmatch('[0-9a-f]{32}',name) and getattr(self,'controls',None):
            self.controls.save_ui(value)
        if re.fullmatch('[0-9a-f]{32}', name):
            row = summary(value, requester_object_id=value.get('requester_object_id'))
            self.history.save(row)

    def get(self, identity, principal, allowed):
        # cloud_facade verified tenant and allow-list before calling this port.
        row = self.history.get(identity)
        if row['estate'] not in allowed: raise KeyError(identity)
        if getattr(self,'controls',None):
            from .demo_cloud_stop import marker,poll
            intent=marker(self,identity)
            if intent:return poll(self,identity,intent)
        path = self.root / (identity + '.json')
        with self.lock:
            recoverable=row['status'] in ('RUNNING','CLARIFYING','RESUMING') or (row['status']=='FAILED' and str(row.get('result_reference') or '').startswith('native:'))
            if not path.exists() or recoverable and identity not in getattr(self,'_active',{}):
                saved = self.read_saved_case(row)
                if saved.get('id') != identity or saved.get('estate_id') != row['estate']:
                    raise ValueError('HISTORY_CAPTURE_BINDING_DIFFERS')
                # Reopening uses captures. A recorded pending worker question
                # receives the same UI formatting as a live captured question.
                pending=saved.pop('_cloud_question',None)
                if pending:self._ask(saved,pending)
                else:self._write(identity, deepcopy(saved))
            saved = json.loads(path.read_bytes())
        if saved.get('estate_id') != row['estate']: raise ValueError('HISTORY_ESTATE_DIFFERS')
        return super().get(identity,saved['requester'],allowed)

    def list_history(self, **filters):
        return self.history.list(**filters)

    def stop(self, identity, submitted, principal, allowed):
        from .demo_cloud_stop import stop
        from .investigation_api import RequestError
        if submitted!={'confirm':True}:raise RequestError('STOP_CONFIRMATION_REQUIRED')
        return stop(self,identity,principal,allowed)

    def run_status(self):
        reconcile=getattr(getattr(self,'live_runner',None),'reconcile',None)
        if callable(reconcile):reconcile()
        blocking=self.controls.blocking() if self.controls else None
        if blocking and blocking.get('estate') not in (None,*self.estates):
            blocking={'state':'RECONCILIATION_REQUIRED','case_id':None}
        return {'blocking':blocking}
