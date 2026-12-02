"""Platform-owned Easy Auth claim and signed-token validation."""
import base64
import json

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

    @staticmethod
    def _person_name(value):
        from ..demo_cloud_auth import person_name
        return person_name(value)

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
        return dict(object_id=claims['oid'], name=self._person_name(claims.get('name')))

