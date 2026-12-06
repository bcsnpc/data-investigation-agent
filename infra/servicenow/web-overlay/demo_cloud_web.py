"""Authenticated cloud web facade; the investigation stays on the pinned job."""
import json
import os
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer,WSGIRequestHandler,make_server
from investigator.adapters.demo_cloud_transport import CloudTransport
from investigator.adapters.demo_cloud_captures import Captures
from investigator.demo_cloud_auth import EntraIdentity,cloud_facade
from investigator.demo_cloud_service import CloudService
from investigator.demo_admission_reporting import AdmissionReporting
from investigator.investigation_api import signature
from demo_cloud_installation import install,restore


class Server(ThreadingMixIn,WSGIServer):daemon_threads=True
class Quiet(WSGIRequestHandler):
    def log_message(self,*args):pass

class ReportingService(AdmissionReporting, CloudService):
    pass

def build(settings, *, transport=None):
    transport=transport or CloudTransport.managed_identity(client_id=settings['identity_client_id'],
        job_resource=settings['job_resource'],account=settings['storage_account'])
    captures=Captures(transport)
    manifest=captures.saved_case(settings['manifest_reference'])
    root=Path('/work/demo-web');root.mkdir(parents=True,exist_ok=True)
    recordings=[];references={}
    for ref in manifest['recording_references']:
        value=captures.saved_case(ref);recordings.append(value);references[signature(value['request'])]=ref
    base=Path(__file__).resolve().parents[1]
    runner,history,controls,captures=install(manifest,transport,root=root/'native',
        bootstrap=(base/'infra/demo-web/file-bootstrap.py').read_text(encoding='utf8'),
        materializer_source=(base/'scripts/investigator/demo_cloud_inputs.py').read_text(encoding='utf8'))
    estates=manifest['estates']
    def read_case(row):return restore(row,controls=controls,captures=captures,estates=estates,image_tag=manifest['cloud']['image_tag'])
    service=ReportingService(root=root/'cases',history=history,read_saved_case=read_case,
        recording_references=references,controls=controls,estates=estates,recordings=recordings,
        live_runner=runner if settings.get('live_enabled') else None,
        authorized_demo_estates=manifest['authorized_demo_estates'])
    service.default_estate=manifest['default_estate']
    from investigator.demo_report_routing import resolve
    def resolve_report(text, selection=''):
        result=resolve(text, manifest['cloud']['catalogs'], service.estates, selection)
        if result.get('estate_id'):
            from investigator.admission_policy import normal
            try: normal(authorized=True,estate=service.estates[result['estate_id']],budget_available=True)
            except ValueError as error: result['admission_error']=str(error)
        return result
    service.resolve_report=resolve_report
    from investigator.demo_inspector import inspect_saved
    code_pack=json.loads((base/'apps/demo-kit/inspector-code.json').read_text(encoding='utf8'))
    from functools import lru_cache
    service.inspect_saved=lru_cache(maxsize=32)(lambda key: inspect_saved(key,history=history,controls=controls,captures=captures,estates=estates,code_pack=code_pack))
    from investigator.run_trace import inspect_saved as trace_saved
    service.trace_saved=lambda key: trace_saved(key,history=history,controls=controls,captures=captures,estates=estates)
    service.stop_transport=transport
    identity=EntraIdentity(tenant_id=settings['tenant_id'],client_id=settings['application_client_id'],allowed_object_ids=settings['allowed_object_ids'],platform_auth=True)
    from investigator.demo_service_identity import ServiceIdentity
    caller = ServiceIdentity(settings['servicenow_service']) if settings.get('servicenow_service') else None
    from investigator.demo_teams_identity import TeamsIdentity
    teams=TeamsIdentity(settings['teams_service']) if settings.get('teams_service') else None
    return cloud_facade(service,identity,hostname=settings['hostname'],assets=base/'apps/demo-kit',tickets=manifest['tickets'],ready=lambda:True,
                        service_identity=caller,teams_identity=teams,additional_hosts=settings.get('additional_hosts',()))


def main():
    settings=json.loads(os.environ['DIA_WEB_SETTINGS'])
    app=build(settings)
    with make_server('0.0.0.0',8080,app,server_class=Server,handler_class=Quiet) as server:server.serve_forever()

if __name__=='__main__':
    import sys
    if '--self-test' in sys.argv:
        assert os.getuid()!=0
        for forbidden in ('agent_loop.py','adaptive_runtime.py','runtime.py','ledger_investigator.py'):
            assert not (Path(__file__).parent/'investigator'/forbidden).exists()
        assert not (Path(__file__).parent/'cloud_guided_investigator.py').exists()
        # Exercise the launcher's lazy imports inside the curated image, not
        # merely in a checkout where omitted modules remain importable.
        from investigator.adapters.demo_cloud_plan import packaging_selftest
        packaging_selftest()
        assert "log_channel" in CloudService._write.__code__.co_consts, "PORTAL_BASE_MISSING_CHANNEL_LOGGING"
        print('Web imports passed; non-root; engine implementation absent; no network calls.')
    else:main()
