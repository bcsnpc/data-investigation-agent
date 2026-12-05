"""Read existing runner captures; never submit or evaluate a ticket."""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from ..process_tape import bytes_of
from ..run_capture import record_value
from ..shared_state import StateConflict


class MissingFinalCapture(RuntimeError):
    """The exact final manifest is absent; no claim about evidence validity."""


class Captures:
    def __init__(self, transport):self.transport=transport

    def saved_case(self, reference):
        if not isinstance(reference,str) or reference.count('@')!=1:raise ValueError('HISTORY_REFERENCE_REQUIRED')
        sha,path=reference.split('@')
        if not re.fullmatch('[0-9a-f]{64}',sha):raise ValueError('HISTORY_HASH_REQUIRED')
        raw=self.transport.capture(path)
        if hashlib.sha256(raw).hexdigest()!=sha:raise StateConflict('HISTORY_CAPTURE_HASH_DIFFERS')
        return json.loads(raw)

    def progress(self, run_id):
        if not re.fullmatch('[A-Za-z0-9-]{1,100}',run_id):raise ValueError('RUN_ID_INVALID')
        prefix='demo-kit/runner/'+run_id+'/'
        document=ET.fromstring(self.transport.list_captures(prefix))
        records=[]
        for blob in document.findall('./Blobs/Blob'):
            name=blob.findtext('Name')
            if not name.startswith(prefix) or '/' in name[len(prefix):]:raise ValueError('CAPTURE_LIST_BINDING_DIFFERS')
            if not name.endswith('-progress.json'):continue
            saved=record_value(self.transport.capture(name))
            if 'demo_event' in saved:records.append({'demo_event':saved['demo_event']})
        return records

    def outcome(self, run):
        # Reuse the exact sealed-outcome reader used by the existing run harness.
        from .investigator_harness_user import AzureCLIUser
        from .demo_cloud_launcher import ManagedIdentityCommands
        user=AzureCLIUser.__new__(AzureCLIUser)
        user.config={'capture':{'account_url':'https://'+self.transport.account+'.blob.core.windows.net','prefix':'demo-kit/runner'}}
        fetch=ManagedIdentityCommands(self.transport,'').fetch
        manifest_url=user.config['capture']['account_url']+'/captures/demo-kit/runner/'+run['run_id']+'/run-record.json'
        def fetch_final(url):
            try:return fetch(url)
            except RuntimeError as error:
                if url==manifest_url and str(error)=='CLOUD_HTTP_404':
                    raise MissingFinalCapture('FINAL_CAPTURE_ABSENT') from None
                raise
        user.fetch=fetch_final
        state=self.transport.status(run['execution_name'])['properties']
        return user.outcome(run, {k:state.get(k) for k in ('status','startTime','endTime')})
