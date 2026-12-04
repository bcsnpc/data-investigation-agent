"""SDK boundary tests, run with the isolated Teams requirements installed."""
import unittest
import os
from unittest.mock import patch
from azure.identity.aio import ManagedIdentityCredential
import httpx
from fastapi import FastAPI
from microsoft_teams.apps import App, FastAPIAdapter
from service import uploaded_attachments, image_attachment
from api import API

class SDKAuthentication(unittest.IsolatedAsyncioTestCase):
    async def test_service_posts_include_existing_portal_header(self):
        seen=[]
        def transport(request):
            seen.append(request)
            return httpx.Response(200,json={'case_id':'a'*32})
        async def token():return 'synthetic'
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            api=API('https://example.test',token,client=client)
            await api.submit({'mode':'replay'},dict(tenant_id='tenant',object_id='owner',display_name='Owner'))
        self.assertEqual(seen[0].headers['x-dia-demo'],'1')
        self.assertEqual(seen[0].headers['authorization'],'Bearer synthetic')
        self.assertEqual(seen[0].headers['x-dia-teams-user'],'owner')

    async def test_inline_teams_body_is_not_an_upload(self):
        body={'contentType':'text/html','content':'<p>help</p>'}
        self.assertEqual(uploaded_attachments([body]),[])
        self.assertIsNone(await image_attachment([body],None,'',set()))
        image={'contentType':'image/png','contentUrl':'https://example.test/image'}
        self.assertEqual(uploaded_attachments([body,image]),[image])
        remote={'contentType':'text/html','contentUrl':'https://example.test/body'}
        with self.assertRaises(ValueError):
            await image_attachment([remote],None,'',set())

    async def test_container_app_identity_transport_constructs_offline(self):
        with patch.dict(os.environ, {'IDENTITY_ENDPOINT':'http://127.0.0.1:1/msi/token', 'IDENTITY_HEADER':'synthetic'}, clear=False):
            credential=ManagedIdentityCredential(client_id='00000000-0000-0000-0000-000000000001')
            await credential.close()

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
