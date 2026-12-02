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


class EntraIdentity:
    def __init__(self, *, tenant_id, client_id, allowed_object_ids, verify=None, platform_auth=False):
        self.tenant_id, self.client_id = tenant_id, client_id
        self.allowed = frozenset(allowed_object_ids)
        if not self.allowed: raise ValueError('ALLOW_LIST_REQUIRED')
        self.verify = verify or self._verify
        self.platform_auth = platform_auth

    def _platform_claims(self, env):
        # Enabled only behind Container Apps Easy Auth on its sole HTTP ingress.
        # Azure strips external identity headers and supplies validated claims.
        # Token-store permissions are unnecessary: no delegated tokens are used.
        raw=env.get('HTTP_X_MS_CLIENT_PRINCIPAL','')
        if not 0<len(raw)<=65536:raise ValueError('PRINCIPAL_BOUND')
        principal=json.loads(base64.b64decode(raw,validate=True))
        if principal.get('auth_typ')!='aad':raise ValueError('PROVIDER_DIFFERS')
        claims={}
        for item in principal['claims']:
            if item['typ'] in claims and claims[item['typ']]!=item['val']:raise ValueError('DUPLICATE_CLAIM')
            claims[item['typ']]=item['val']
        return {'tid':claims.get('tid',claims.get('http://schemas.microsoft.com/identity/claims/tenantid')),
                'oid':claims.get('oid',claims.get('http://schemas.microsoft.com/identity/claims/objectidentifier')),
                'name':claims.get('name',claims.get('http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name'))}

    def _verify(self, token):
        import jwt
        if not hasattr(self, '_keys'):
            self._keys = jwt.PyJWKClient(f'https://login.microsoftonline.com/{self.tenant_id}/discovery/v2.0/keys')
        key = self._keys.get_signing_key_from_jwt(token).key
        return jwt.decode(token, key, algorithms=['RS256'], audience=self.client_id,
                          issuer=f'https://login.microsoftonline.com/{self.tenant_id}/v2.0',
                          options={'require': ['exp', 'iat', 'iss', 'aud', 'tid', 'oid']})

    def resolve(self, env):
        # Do not trust unsigned x-ms-client-principal JSON or a browser name.
        token = env.get('HTTP_X_MS_TOKEN_AAD_ID_TOKEN', '')
        if not token and not self.platform_auth: raise PermissionError('AUTHENTICATION_REQUIRED')
        try: claims = self.verify(token) if token else self._platform_claims(env)
        except Exception: raise PermissionError('AUTHENTICATION_REQUIRED') from None
        if claims.get('tid') != self.tenant_id:
            raise PermissionError('AUTHENTICATION_REQUIRED')
        if claims.get('oid') not in self.allowed:
            raise PermissionError('ACCOUNT_NOT_ALLOWED')
        return dict(object_id=claims['oid'], name=person_name(claims.get('name')))


def cloud_facade(service, identity, *, hostname, assets, tickets, ready=lambda: False):
    from .demo_service import browser_app
    from .investigation_api import TokenAuth, MAX_BODY

    def reply(start, status, payload, headers=()):
        raw = json.dumps(payload).encode('utf8')
        start(status, [('Content-Type', 'application/json; charset=utf-8'),
                       ('Cache-Control', 'no-store'), ('Content-Length', str(len(raw))), *headers])
        return [raw]

    def app(env, start):
        path = env.get('PATH_INFO', '/')
        if env.get('HTTP_HOST') != hostname:
            return reply(start, '403 Forbidden', {'error': 'HOST_NOT_ALLOWED'})
        if path == '/v1/health':
            return reply(start, '200 OK', {'ready': bool(ready())})
        try: user = identity.resolve(env)
        except PermissionError as error:
            if str(error) == 'ACCOUNT_NOT_ALLOWED':
                return reply(start, '403 Forbidden', {'error': 'ACCOUNT_NOT_ALLOWED'})
            if path.startswith('/v1/'):
                return reply(start, '401 Unauthorized', {'error': 'AUTHENTICATION_REQUIRED'})
            target='/'
            import re
            query=env.get('QUERY_STRING','')
            if re.fullmatch('investigation=[0-9a-f]{32}',query):target+='?'+query
            return reply(start, '302 Found', {}, [('Location', '/.auth/login/aad?' + urlencode({'post_login_redirect_uri': target}))])
        if env.get('HTTP_ORIGIN', '') not in ('', 'https://' + hostname):
            return reply(start, '403 Forbidden', {'error': 'SAME_ORIGIN_REQUIRED'})
        if env.get('REQUEST_METHOD') == 'GET' and path == '/v1/session':
            return reply(start,'200 OK',{'principal':user['name'],'initials':''.join(w[0].upper() for w in user['name'].split()[:2]),
                'mode':service.mode,'live_enabled':service.live_enabled,'history_shared':True,
                'default_estate':service.default_estate,'image_tag':getattr(service.live_runner,'image_tag',None)})
        if env.get('REQUEST_METHOD') == 'GET' and path == '/v1/investigations' and hasattr(service, 'list_history'):
            try:
                query = parse_qs(env.get('QUERY_STRING', ''), strict_parsing=True)
                if set(query) - {'search','verdict','estate','requester'} or any(len(v)!=1 for v in query.values()):
                    raise ValueError('HISTORY_FILTER_INVALID')
                rows = service.list_history(**{k:v[0] for k,v in query.items()})
                rows = [r for r in rows if r['estate'] in service.estates]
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
                raw = json.dumps(value).encode('utf8')
            except (ValueError, TypeError):
                return reply(start, '400 Bad Request', {'error': 'INVALID_REQUEST'})
            proxy.update({'wsgi.input': io.BytesIO(raw), 'CONTENT_LENGTH': str(len(raw))})
        auth = TokenAuth(secrets.token_hex(32), principal=user['name'], estates=service.estates)
        auth.display_name=user['name']
        # Trusted principal crosses the same API boundary as local mode. No
        # provider, query, or investigation path is introduced here.
        from contextlib import nullcontext
        context=service.request_identity(user) if hasattr(service, 'request_identity') else nullcontext()
        with context:
            return browser_app(service, auth, port=8080, assets=assets, tickets=tickets)(proxy, start)
    return app
