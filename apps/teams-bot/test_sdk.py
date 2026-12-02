"""SDK boundary tests, run with the isolated Teams requirements installed."""
import unittest
import httpx
from fastapi import FastAPI
from microsoft_teams.apps import App, FastAPIAdapter

class SDKAuthentication(unittest.IsolatedAsyncioTestCase):
    async def test_missing_and_forged_bearer_never_reach_handler(self):
        server=FastAPI();seen=[]
        app=App(client_id='00000000-0000-0000-0000-000000000001',tenant_id='00000000-0000-0000-0000-000000000002',
                http_server_adapter=FastAPIAdapter(app=server),dangerously_allow_unauthenticated_requests=False)
        @app.on_message
        async def message(ctx):seen.append(ctx)
        await app.initialize()
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=server),base_url='http://localhost') as client:
            for headers in ({},{'Authorization':'Bearer forged'}):
                response=await client.post('/api/messages',json={'type':'message','text':'test'},headers=headers)
                self.assertEqual(response.status_code,401,response.text)
        self.assertEqual(seen,[])

if __name__=='__main__':unittest.main()
