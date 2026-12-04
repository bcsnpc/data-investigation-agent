"""Production endpoint: Teams SDK validates the Bot Framework JWT before handlers."""
import asyncio
import logging
import os
import json
import httpx
from microsoft_teams.apps import App
from microsoft_teams.api import MessageActivityInput
from microsoft_teams.cards import AdaptiveCard
from azure.identity.aio import ManagedIdentityCredential
from service import Channel, Store, image_attachment, uploaded_attachments
import ux
from api import API, RemoteStore

class Messenger:
    def __init__(self,app):self.app=app
    async def send(self,ref,content,identity=None):
        activity=MessageActivityInput(id=identity)
        if isinstance(content,dict):activity=activity.add_card(AdaptiveCard.model_validate(content))
        else:activity.text=content
        sent=await self.app.send(ref['conversation']['id'],activity,service_url=ref['serviceUrl'])
        return sent.id
    async def update(self,ref,identity,content):return await self.send(ref,content,identity)

def build():
    # Explicit False overrides the SDK's dangerous environment escape hatch.
    app=App(client_id=os.environ['BOT_APP_ID'],tenant_id=os.environ['BOT_HOME_TENANT'],
            managed_identity_client_id=os.environ['BOT_IDENTITY_CLIENT_ID'],
            dangerously_allow_unauthenticated_requests=False,fetch_user_token=False)
    credential=ManagedIdentityCredential(client_id=os.environ['BOT_IDENTITY_CLIENT_ID'])
    async def token():return (await credential.get_token(os.environ['DIA_API_SCOPE'])).token
    api=API(os.environ['DIA_API_URL'],token)
    owner=json.loads(os.environ['TEAMS_OWNER'])
    channel=Channel(api,Messenger(app),RemoteStore(api,owner),
        tenant=owner['tenant_id'],users=[owner['object_id']],
        portal=os.environ['DIA_PORTAL_URL'],estate=os.environ['DIA_ESTATE'],mode=os.getenv('DIA_MODE','replay'))
    @app.on_message
    async def message(ctx):
        activity=ctx.activity.model_dump(by_alias=True,exclude_none=True)
        try:
            channel.user(activity)  # Authorize before downloading any attachment.
            screenshot=None
            attachments=uploaded_attachments(activity.get('attachments'))
            if attachments:
                bot_token=await app._get_bot_token()
                async with httpx.AsyncClient(timeout=20) as client:
                    screenshot=await image_attachment(attachments,client,str(bot_token),set(os.getenv('TEAMS_ATTACHMENT_HOSTS','').split(',')))
            await channel.receive(activity,screenshot)
        except (ValueError,PermissionError) as error:await channel.messenger.send({k:activity[k] for k in ('serviceUrl','conversation')},ux.card('Please check',[ux.text(str(error))]))
        except Exception as error:
            logging.warning('Teams message failed type=%s status=%s',type(error).__name__,getattr(getattr(error,'response',None),'status_code',None))
            await channel.messenger.send({k:activity[k] for k in ('serviceUrl','conversation')},ux.card('DIA is temporarily unavailable',[ux.text('Check history before trying again; the request may have been received.')],[ux.button('My investigations','history')]))
    @app.on_install_add
    async def installed(ctx):
        activity=ctx.activity.model_dump(by_alias=True,exclude_none=True)
        try:await channel.welcome(activity)
        except PermissionError:pass
    return app,channel

if __name__=='__main__':
    app,channel=build()
    async def start():
        await app.initialize()
        await channel.restore()
        await app.start(int(os.getenv('PORT','3978')))
    asyncio.run(start())
