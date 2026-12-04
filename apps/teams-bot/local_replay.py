"""Loopback-only Playground harness. Cannot install or invoke a live runner."""
import asyncio
import json
import secrets
import sys
from pathlib import Path
from threading import Thread
from wsgiref.simple_server import make_server,WSGIRequestHandler
import uvicorn
from fastapi import FastAPI
from microsoft_teams.apps import App,FastAPIAdapter
from service import Channel,Store
from api import API
from main import Messenger

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from investigator.demo_service import DemoService
from investigator.investigation_api import create_app,TokenAuth

async def main():
    manifest=json.loads((ROOT/'.local/demo-kit/manifest.json').read_bytes())
    row=json.loads(Path(manifest['recordings'][0]).read_bytes())
    if manifest.get('presentation_file'):
        projections=json.loads(Path(manifest['presentation_file']['path']).read_bytes())
        display=projections.get('recordings',{}).get(row.get('sha256'))
        if display:row['display']=display;row['result']['display']=display
    # The Playground exercise is text-only. Preserve the original exact request.
    if row['request'].get('screenshot'):raise ValueError('Choose a text recording')
    estate=row['request']['estate_id'];owner='Local Test User'
    data=ROOT/'.local/teams/local-cases';data.mkdir(parents=True,exist_ok=True)
    svc=DemoService(root=data,estates={estate:json.loads(Path(manifest['estates'][estate]).read_bytes())},recordings=[row])
    bearer=secrets.token_hex(32);auth=TokenAuth(bearer,principal=owner,estates=[estate])
    class Quiet(WSGIRequestHandler):
        def log_message(self,*args):pass
    server=make_server('127.0.0.1',8799,create_app(svc,auth,port=8799),handler_class=Quiet)
    Thread(target=server.serve_forever,daemon=True).start()
    async def api_token():return bearer
    # SDK reads outbound token claims even in local mode. Ephemeral synthetic
    # signature is accepted only by the loopback Playground, never Microsoft.
    import jwt,time
    local_token=jwt.encode({'appid':'00000000-0000-0000-0000-000000000001','exp':int(time.time())+3600},secrets.token_bytes(32),algorithm='HS256')
    async def emulator_token(*args):return local_token
    fast=FastAPI()
    app=App(client_id='00000000-0000-0000-0000-000000000001',token=emulator_token,
            http_server_adapter=FastAPIAdapter(app=fast),dangerously_allow_unauthenticated_requests=True,fetch_user_token=False)
    @app.event('error')
    async def error(event):
        import traceback
        traceback.print_exception(event.error)
    channel=Channel(API('http://127.0.0.1:8799',api_token,local=True),Messenger(app),Store(str(data/'channel.sqlite')),
        tenant='local-tenant',users=['local-owner'],portal='http://127.0.0.1:8799',estate=estate)
    @app.on_message
    async def message(ctx):
        activity=ctx.activity.model_dump(by_alias=True,exclude_none=True)
        # Test tool identity normalization only, never imported by production.
        activity['from'].update(aadObjectId='local-owner',name=owner)
        activity['channelData']={'tenant':{'id':'local-tenant'}}
        activity['conversation']['conversationType']='personal'
        try:await channel.receive(activity)
        except Exception as e:await ctx.send('Local test failed: '+type(e).__name__)
    @fast.get('/sample')
    def sample():return {'text':row['request']['text']}
    await app.initialize()
    await uvicorn.Server(uvicorn.Config(fast,host='127.0.0.1',port=3978,log_level='warning')).serve()

if __name__=='__main__':asyncio.run(main())
