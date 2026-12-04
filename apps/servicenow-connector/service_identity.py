"""Exact ServiceNow service identity and owner-configured caller bindings."""
import re


class ServiceIdentity:
    def __init__(self, settings, *, verify=None):
        self.settings, self.verify = settings, verify or self._verify
        if not settings.get('users'): raise ValueError('SERVICE_ALLOW_LIST_REQUIRED')

    def _verify(self, token):
        import jwt
        s = self.settings
        if not hasattr(self, 'keys'):
            self.keys = jwt.PyJWKClient('https://login.microsoftonline.com/' + s['tenant'] + '/discovery/v2.0/keys')
        return jwt.decode(token, self.keys.get_signing_key_from_jwt(token).key, algorithms=['RS256'],
            audience=s['audience'], issuer='https://login.microsoftonline.com/' + s['tenant'] + '/v2.0',
            options={'require':['exp','iat','iss','aud','tid','oid']})

    def resolve(self, env):
        try:
            header = env.get('HTTP_AUTHORIZATION', '')
            if not header.startswith('Bearer ') or len(header) > 16384: raise ValueError()
            claims = self.verify(header[7:]); s = self.settings
            if (claims.get('tid') != s['tenant'] or claims.get('oid') != s['principal_id'] or
                    claims.get('azp', claims.get('appid')) != s['client_id'] or
                    'DIA.Invoke' not in claims.get('roles', [])): raise ValueError()
            if env.get('HTTP_X_DIA_SERVICE') != 'servicenow' or not permitted(env): raise ValueError()
            row = next((r for r in s['users'] if r['tenant_id'] == env.get('HTTP_X_DIA_SERVICE_TENANT')
                        and r['object_id'] == env.get('HTTP_X_DIA_SERVICE_USER')), None)
            if row is None: raise ValueError()
            return {'name':row['name'], 'object_id':row['object_id'], 'service':'servicenow'}
        except Exception:
            raise PermissionError('ACCOUNT_NOT_ALLOWED') from None


def permitted(env):
    method, path = env.get('REQUEST_METHOD'), env.get('PATH_INFO', '')
    if method == 'GET' and path in ('/v1/investigations','/v1/session','/v1/run-status','/v1/health'): return True
    if method == 'POST' and path in ('/v1/investigations', '/v1/resolve-report'): return True
    if method == 'GET' and re.fullmatch(r'/v1/investigations/[0-9a-f]{32}(?:/result)?', path): return True
    return bool(method == 'POST' and re.fullmatch(r'/v1/investigations/[0-9a-f]{32}/replies', path))
