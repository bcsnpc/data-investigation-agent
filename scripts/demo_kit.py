"""Serve the local demo kit. An installed live adapter is optional; never fallback."""
import argparse
import importlib.util
import json
from pathlib import Path
import secrets
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, WSGIRequestHandler, make_server
from investigator.estate_config import load
from investigator.investigation_api import TokenAuth
from investigator.demo_service import DemoService, browser_app


class Server(ThreadingMixIn, WSGIServer): daemon_threads = True
class Quiet(WSGIRequestHandler):
    def log_message(self, *args): pass


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--port', type=int, default=8787)
    args = p.parse_args()
    manifest = json.loads(args.manifest.read_bytes())
    estates = {k: load(v) for k, v in manifest['estates'].items()}
    recordings = []
    presentations={}
    if manifest.get('presentation_file'):
        import hashlib
        ref=manifest['presentation_file'];raw=Path(ref['path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=ref['sha256']:raise ValueError('DEMO_PRESENTATION_HASH_DIFFERS')
        presentations=json.loads(raw)
    for path in manifest.get('recordings', []):
        row = json.loads(Path(path).read_bytes())
        if row.get('sha256'):
            import hashlib
            body = {k: v for k, v in row.items() if k != 'sha256'}
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != row['sha256']:
                raise ValueError('DEMO_RECORDING_HASH_DIFFERS')
        recordings.append(row)
        if row.get('sha256') in presentations.get('recordings',{}):row['display']=presentations['recordings'][row['sha256']]
    live = None
    if manifest.get('live_installation'):
        # Operator-installed code only; HTTP cannot select an image, command or port.
        spec = importlib.util.spec_from_file_location('demo_installation', manifest['live_installation'])
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        live = module.install(manifest)
    auth = TokenAuth(secrets.token_urlsafe(48), principal='demo-presenter', estates=estates)
    # Keep the original local authorization key for existing saved cases; the
    # presentation identity comes from the actual signed-in Windows account.
    import getpass
    from investigator.demo_cloud_auth import person_name
    auth.display_name = person_name(getpass.getuser())
    service = DemoService(root=manifest['cases'], estates=estates, recordings=recordings, live_runner=live,
                          authorized_demo_estates=manifest.get('authorized_demo_estates', []))
    service.default_estate=manifest.get('default_estate',next(iter(estates)))
    service.presentations=presentations.get('cases',{})
    if service.default_estate not in estates:raise ValueError('DEMO_DEFAULT_ESTATE_NOT_INSTALLED')
    app = browser_app(service, auth, port=args.port, assets=Path(__file__).resolve().parents[1]/'apps/demo-kit', tickets=manifest['tickets'])
    print('DIA demo: http://127.0.0.1:' + str(args.port), flush=True)
    print('Mode: live + labelled replay' if live else 'Mode: labelled replay only', flush=True)
    with make_server('127.0.0.1', args.port, app, server_class=Server, handler_class=Quiet) as server:
        server.serve_forever()


if __name__ == '__main__': main()
