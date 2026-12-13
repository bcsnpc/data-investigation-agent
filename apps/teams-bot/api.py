"""HTTP-only port to DIA; never starts an Azure worker directly."""
from urllib.parse import urlsplit, urlencode
import httpx
import hashlib

class API:
    def __init__(self,base,token,*,client=None,local=False):
        u=urlsplit(base)
        if u.scheme!='https' and not(local and u.hostname in ('localhost','127.0.0.1')):raise ValueError('HTTPS required')
        self.base,self.token=base.rstrip('/'),token
        self.client=client or httpx.AsyncClient(timeout=30,follow_redirects=False)
    async def call(self,method,path,user,body=None):
        # Values originate from validated Teams activities, never card action data.
        headers={'Authorization':'Bearer '+await self.token(),
            'X-DIA-Demo':'1',
            'X-DIA-Teams-Tenant':user['tenant_id'],'X-DIA-Teams-User':user['object_id'],
            'X-DIA-Teams-Name':user['display_name'].encode('utf-8').hex()}
        r=await self.client.request(method,self.base+path,headers=headers,json=body)
        r.raise_for_status();return r.json()
    async def resolve_report(self,text,user,selection=''):
        return await self.call('POST','/v1/resolve-report',user,{'text':text,'selection':selection})
    async def submit(self,body,user):return await self.call('POST','/v1/investigations',user,body)
    async def get(self,identity,user):return await self.call('GET','/v1/investigations/'+identity,user)
    async def result(self,identity,user):return await self.call('GET','/v1/investigations/'+identity+'/result',user)
    async def reply(self,identity,body,user):return await self.call('POST','/v1/investigations/'+identity+'/replies',user,body)
    async def history(self,user,search=None):
        value=await self.call('GET','/v1/investigations'+('?' + urlencode({'search':search}) if search else ''),user)
        return value.get('investigations',[])
    async def health(self,user):
        health=await self.call('GET','/v1/health',user)
        status=await self.call('GET','/v1/run-status',user)
        if status.get('blocking'):health['ready']=False
        return health

class RemoteStore:
    """Conversation references through the API; no database or storage credentials."""
    def __init__(self,api,user):self.api,self.user=api,user
    def path(self,key):return '/v1/teams/state/'+hashlib.sha256(key.encode()).hexdigest()
    async def get(self,key):return (await self.api.call('GET',self.path(key),self.user)).get('value')
    async def put(self,key,value):await self.api.call('PUT',self.path(key),self.user,value)
