"""HTTP-only port to DIA; never starts an Azure worker directly."""
from urllib.parse import urlsplit
import httpx

class API:
    def __init__(self,base,token,*,client=None,local=False):
        u=urlsplit(base)
        if u.scheme!='https' and not(local and u.hostname in ('localhost','127.0.0.1')):raise ValueError('HTTPS required')
        self.base,self.token=base.rstrip('/'),token
        self.client=client or httpx.AsyncClient(timeout=30,follow_redirects=False)
    async def call(self,method,path,user,body=None):
        # Values originate from validated Teams activities, never card action data.
        headers={'Authorization':'Bearer '+await self.token(),
            'X-DIA-Teams-Tenant':user['tenant_id'],'X-DIA-Teams-User':user['object_id'],
            'X-DIA-Teams-Name':user['display_name'].encode('utf-8').hex()}
        r=await self.client.request(method,self.base+path,headers=headers,json=body)
        r.raise_for_status();return r.json()
    async def submit(self,body,user):return await self.call('POST','/v1/investigations',user,body)
    async def get(self,identity,user):return await self.call('GET','/v1/investigations/'+identity,user)
    async def result(self,identity,user):return await self.call('GET','/v1/investigations/'+identity+'/result',user)
    async def reply(self,identity,body,user):return await self.call('POST','/v1/investigations/'+identity+'/replies',user,body)
    async def history(self,user):
        value=await self.call('GET','/v1/investigations',user)
        return value.get('investigations',[])[:5]
    async def health(self,user):return await self.call('GET','/v1/health',user)
