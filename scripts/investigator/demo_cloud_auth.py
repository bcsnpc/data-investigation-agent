"""Entra authentication boundary for the demo facade, independent of the engine."""
import io
import base64
import json
import secrets
from urllib.parse import urlencode, parse_qs

PLACEHOLDERS = frozenset(('demo-presenter', 'presenter', 'demo', 'demo-user'))


def person_name(value):
    if not isinstance(value, str) or not value.strip() or value.strip().lower() in PLACEHOLDERS:
        return 'Unknown user'
    return value.strip()


def display_people(value, *, legacy_name='Unknown user'):
    """Normalize presentation identity fields, never ticket/evidence prose."""
    if isinstance(value, list): return [display_people(v,legacy_name=legacy_name) for v in value]
    if not isinstance(value,dict): return value
    result = {}
    for key, item in value.items():
        if key in ('requester','requester_name','principal') and isinstance(item,str):
            result[key] = legacy_name if item.strip().lower() in PLACEHOLDERS else person_name(item)
        else: result[key] = display_people(item,legacy_name=legacy_name)
    return result


from .adapters.demo_cloud_identity import EntraIdentity


def cloud_facade(service, identity, *, hostname, assets, tickets, ready=lambda: False, service_identity=None, teams_identity=None, additional_hosts=()):
    from .demo_service import browser_app
    from .investigation_api import TokenAuth, MAX_BODY

    def reply(start, status, payload, headers=()):
        raw = json.dumps(payload).encode('utf8')
        start(status, [('Content-Type', 'application/json; charset=utf-8'),
                       ('Cache-Control', 'no-store'), ('Content-Length', str(len(raw))), *headers])
        return [raw]

    def app(env, start):
        path = env.get('PATH_INFO', '/')
        request_host = env.get('HTTP_HOST')
        if request_host not in (hostname, *additional_hosts):
            return reply(start, '403 Forbidden', {'error': 'HOST_NOT_ALLOWED'})
        if path == '/v1/health':
            return reply(start, '200 OK', {'ready': bool(ready())})
        is_teams = bool(env.get('HTTP_X_DIA_TEAMS_TENANT')) and teams_identity is not None
        is_service = bool(env.get('HTTP_AUTHORIZATION')) and service_identity is not None and not is_teams
        try:
            user = teams_identity.resolve(env) if is_teams else service_identity.resolve(env) if is_service else identity.resolve(env)
            if is_teams:
                from .demo_teams_identity import permitted
                if not permitted(env): raise PermissionError('ACCOUNT_NOT_ALLOWED')
            if is_service or is_teams:
                import re
                match = re.fullmatch(r'/v1/investigations/([0-9a-f]{32})(?:/result|/replies)?', path)
                if match:
                    try: owner = service.history.get(match[1]).get('requester_object_id')
                    except KeyError: raise PermissionError('ACCOUNT_NOT_ALLOWED') from None
                    if owner != user['object_id']: raise PermissionError('ACCOUNT_NOT_ALLOWED')
        except PermissionError as error:
            if str(error) == 'ACCOUNT_NOT_ALLOWED':
                return reply(start, '403 Forbidden', {'error': 'ACCOUNT_NOT_ALLOWED'})
            if path.startswith('/v1/'):
                return reply(start, '401 Unauthorized', {'error': 'AUTHENTICATION_REQUIRED'})
            target='/'
            import re
            query=env.get('QUERY_STRING','')
            if re.fullmatch('investigation=[0-9a-f]{32}',query):
                target=(path if path in ('/behind-scenes.html','/run-trace.html') else '/')+'?'+query
            return reply(start, '302 Found', {}, [('Location', '/.auth/login/aad?' + urlencode({'post_login_redirect_uri': target}))])
        if env.get('HTTP_ORIGIN', '') not in ('', 'https://' + request_host):
            return reply(start, '403 Forbidden', {'error': 'SAME_ORIGIN_REQUIRED'})
        import re
        if (is_service or is_teams) and path in ('/behind-scenes.html','/inspector.js','/inspector.css','/run-trace.html','/run-trace.js','/run-trace.css'):
            return reply(start, '403 Forbidden', {'error':'ACCOUNT_NOT_ALLOWED'})
        inspector = re.fullmatch(r'/v1/investigations/([0-9a-f]{32})/(inspector|trace)', path)
        if inspector:
            if is_service or is_teams:
                return reply(start, '403 Forbidden', {'error':'ACCOUNT_NOT_ALLOWED'})
            if env.get('REQUEST_METHOD') != 'GET':
                return reply(start, '405 Method Not Allowed', {'error':'READ_ONLY'})
            try:
                return reply(start, '200 OK', (service.trace_saved if inspector[2]=='trace' else service.inspect_saved)(inspector[1]))
            except PermissionError:
                return reply(start, '403 Forbidden', {'error':'ACCOUNT_NOT_ALLOWED'})
            except KeyError:
                return reply(start, '404 Not Found', {'error':'SAVED_RUN_NOT_FOUND'})
            except (ValueError, RuntimeError):
                return reply(start, '409 Conflict', {'error':'SAVED_CAPTURE_UNAVAILABLE'})
        if env.get('REQUEST_METHOD') == 'POST' and path == '/v1/resolve-report':
            try:
                size = int(env.get('CONTENT_LENGTH', '0'))
                if not 0 < size <= MAX_BODY: raise ValueError()
                value = json.loads(env['wsgi.input'].read(size))
                result = service.resolve_report(value.get('text'), value.get('selection', ''))
                return reply(start, '200 OK', result)
            except (ValueError, TypeError, AttributeError):
                return reply(start, '400 Bad Request', {'error': 'REPORT_ROUTING_REQUEST_INVALID'})
        if is_teams and path.startswith('/v1/teams/state/'):
            # Only this user's channel references; never arbitrary run-control keys.
            import hashlib
            key='teams:'+hashlib.sha256((user['teams_tenant']+':'+user['object_id']+':'+path.rsplit('/',1)[1]).encode()).hexdigest()
            if env['REQUEST_METHOD']=='GET':
                try:value=service.controls.get(key)
                except KeyError:value=None
                return reply(start,'200 OK',{'value':value})
            try:
                size=int(env.get('CONTENT_LENGTH','0'))
                if not 0<size<=16384:raise ValueError()
                value=json.loads(env['wsgi.input'].read(size))
                if not isinstance(value,dict) or set(value)-{'status','case_id','user','ref','updated','message_id','accepted'}:raise ValueError()
                service.controls._operation('INSERT INTO dia_web.run_control(identity,body) VALUES (%s,%s::jsonb) ON CONFLICT(identity) DO UPDATE SET body=excluded.body',(key,json.dumps(value)))
                return reply(start,'200 OK',{'saved':True})
            except (ValueError,TypeError):return reply(start,'400 Bad Request',{'error':'CHANNEL_STATE_INVALID'})
        if env.get('REQUEST_METHOD') == 'GET' and path == '/v1/session':
            return reply(start,'200 OK',{'principal':user['name'],'initials':''.join(w[0].upper() for w in user['name'].split()[:2]),
                'mode':service.mode,'live_enabled':service.live_enabled,'history_shared':True,
                'estates':[{'id':k,'name':v.get('name',k)} for k,v in getattr(service,'estates',{}).items()], 'default_estate':service.default_estate,'image_tag':getattr(service.live_runner,'image_tag',None)})
        if env.get('REQUEST_METHOD') == 'GET' and path == '/v1/run-status' and hasattr(service,'run_status'):
            return reply(start,'200 OK',service.run_status())
        if env.get('REQUEST_METHOD') == 'GET' and path == '/v1/investigations' and hasattr(service, 'list_history'):
            try:
                query = parse_qs(env.get('QUERY_STRING', ''), strict_parsing=True)
                if set(query) - {'search','verdict','estate','requester','status'} or any(len(v)!=1 for v in query.values()):
                    raise ValueError('HISTORY_FILTER_INVALID')
                rows = service.list_history(**{k:v[0] for k,v in query.items()})
                rows = [r for r in rows if r['estate'] in service.estates]
                if is_service or is_teams: rows = [r for r in rows if r.get('requester_object_id') == user['object_id']]
                return reply(start, '200 OK', {'investigations':rows})
            except ValueError:
                return reply(start, '400 Bad Request', {'error':'HISTORY_FILTER_INVALID'})
        proxy = dict(env, HTTP_HOST='127.0.0.1:8080', HTTP_ORIGIN='http://127.0.0.1:8080')
        if env.get('REQUEST_METHOD') == 'POST' and path == '/v1/investigations':
            try:
                size = int(env.get('CONTENT_LENGTH', '0'))
                if not 0 < size <= MAX_BODY: raise ValueError()
                value = json.loads(env['wsgi.input'].read(size))
                value['requester'] = user['name']
                if is_teams and value.get('mode')=='live':
                    from .admission_policy import deployment_limits
                    limits=deployment_limits('teams')
                    spent=service.history.teams_test_spend(user['object_id'])
                    if spent>=limits.stop_microdollars or spent+limits.forecast_microdollars>limits.cap_microdollars:
                        return reply(start,'409 Conflict',{'error':'TEAMS_TEST_SPEND_STOP'})
                raw = json.dumps(value).encode('utf8')
            except (ValueError, TypeError):
                return reply(start, '400 Bad Request', {'error': 'INVALID_REQUEST'})
            proxy.update({'wsgi.input': io.BytesIO(raw), 'CONTENT_LENGTH': str(len(raw))})
        auth = TokenAuth(secrets.token_hex(32), principal=user['name'], estates=service.estates)
        auth.display_name=user['name']
        # Trusted principal crosses the same API boundary as local mode. No
        # provider, query, or investigation path is introduced here.
        from contextlib import nullcontext
        context=service.request_identity({**user,'log_channel':'teams' if is_teams else 'servicenow' if is_service else 'portal'}) if hasattr(service, 'request_identity') else nullcontext()
        with context:
            return browser_app(service, auth, port=8080, assets=assets, tickets=tickets)(proxy, start)
    return app
