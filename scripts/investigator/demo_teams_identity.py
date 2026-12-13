"""Narrow managed-identity service caller, with separately allowed Teams users."""
import re

class TeamsIdentity:
    def __init__(self,settings,*,verify=None):
        self.settings=settings;self.verify=verify or self._verify
        if not settings.get('users'):raise ValueError('TEAMS_ALLOW_LIST_REQUIRED')
    def _verify(self,token):
        import jwt
        tenant=self.settings['home_tenant']
        if not hasattr(self,'keys'):self.keys=jwt.PyJWKClient(f'https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys')
        return jwt.decode(token,self.keys.get_signing_key_from_jwt(token).key,algorithms=['RS256'],
            audience=self.settings['audience'],issuer=f'https://login.microsoftonline.com/{tenant}/v2.0',
            options={'require':['exp','iat','iss','aud','tid','oid']})
    def resolve(self,env):
        try:
            header=env.get('HTTP_AUTHORIZATION','')
            if not header.startswith('Bearer ') or len(header)>16384:raise ValueError()
            claims=self.verify(header[7:]);s=self.settings
            if (claims.get('tid')!=s['home_tenant'] or claims.get('oid')!=s['principal_id'] or
                claims.get('azp',claims.get('appid'))!=s['client_id'] or 'DIA.Invoke' not in claims.get('roles',[])):raise ValueError()
            tenant=env.get('HTTP_X_DIA_TEAMS_TENANT');oid=env.get('HTTP_X_DIA_TEAMS_USER')
            record=next((u for u in s['users'] if u['tenant']==tenant and u['object_id']==oid),None)
            if record is None:raise ValueError()
            # Never trust a caller-provided display name. Use native-readback config.
            return {'name':record['name'],'object_id':oid,'teams_tenant':tenant,'service':'teams'}
        except Exception:raise PermissionError('ACCOUNT_NOT_ALLOWED') from None

def permitted(env):
    method=env.get('REQUEST_METHOD');path=env.get('PATH_INFO','')
    if method=='GET' and path in ('/v1/investigations','/v1/session','/v1/run-status','/v1/health'):return True
    if method=='POST' and path in ('/v1/investigations','/v1/resolve-report'):return True
    if method=='GET' and re.fullmatch(r'/v1/investigations/[0-9a-f]{32}(?:/result)?',path):return True
    if method=='POST' and re.fullmatch(r'/v1/investigations/[0-9a-f]{32}/replies',path):return True
    if method in ('GET','PUT') and re.fullmatch(r'/v1/teams/state/[a-z0-9-]{1,80}',path):return True
    return False
