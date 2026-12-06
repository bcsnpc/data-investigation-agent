"""Standalone channel composition. All credentials stay server-side in Key Vault."""
import asyncio
import json
import logging
import os
from pathlib import Path

from api import API
from channel import Channel
from receiver import create_app
from renderer import Renderer
from snow import Snow
from store import Store
from worker import Worker

log = logging.getLogger('dia.servicenow')


def create_runtime(settings, *, secrets, connect, token, snow_client=None, api_client=None):
    """Inject cloud ports so startup, queue and shutdown can be tested offline."""
    store = Store(connect)
    async def credentials():
        return await secrets('servicenow-dia-client-id'), await secrets('servicenow-dia-client-secret')
    snow = Snow(settings['instance'], credentials, store, group=settings['group'],
                routing_groups=list(settings['routes'].values())+[settings['default_group']],
                states=settings['states'], client=snow_client)
    dia = API(settings['api_url'], token, client=api_client)
    channel = Channel(store=store, dia=dia, snow=snow, render=Renderer(),
        callers=settings['callers'], group=settings['group'], default_group=settings['default_group'],
        routing=settings['routes'], estate=settings['estate'], portal=settings['portal_url'],
        resolve_as_designed=settings.get('resolve_as_designed', False))
    async def report(kind, incident):
        # Exception bodies and event content are deliberately absent.
        log.warning('channel processing requires review: %s', kind)
    worker = Worker(store, channel, report)
    ready, secret_value = False, None

    async def tick(tick_id):
        if not await store.claim_tick(tick_id): return 'duplicate'
        # Keep one wakeup request bounded. Cancellation leaves uncertain effects
        # and the queue lease intact for reconciliation, never a blind retry.
        await asyncio.wait_for(worker.tick(), timeout=120)
        return 'processed'

    http = create_app(channel, lambda: secret_value, durable_ready=lambda: ready,
                      enabled=lambda: settings.get('enabled', False), tick=tick)
    async def app(scope, receive, send):
        nonlocal ready, secret_value
        if scope['type'] != 'lifespan': return await http(scope, receive, send)
        while True:
            message = await receive()
            if message['type'] == 'lifespan.startup':
                try:
                    secret_value = (await secrets('servicenow-webhook-secret')).encode('utf8')
                    if len(secret_value) < 32: raise ValueError('WEBHOOK_SECRET_REQUIRED')
                    async with await connect() as conn:
                        await conn.execute('SELECT event_id FROM dia_servicenow.events LIMIT 0')
                        await conn.execute('SELECT tick_id FROM dia_servicenow.ticks LIMIT 0')
                    ready = True
                    await send({'type':'lifespan.startup.complete'})
                except Exception as exc:
                    await send({'type':'lifespan.startup.failed','message':type(exc).__name__})
                    return
            elif message['type'] == 'lifespan.shutdown':
                ready = False
                await snow.client.aclose()
                await dia.client.aclose()
                await send({'type':'lifespan.shutdown.complete'})
                return
    return app


def cloud_app():
    """New connector identity only. No owner credential or default CLI fallback."""
    from azure.identity.aio import ManagedIdentityCredential
    from azure.keyvault.secrets.aio import SecretClient
    import psycopg
    import certifi
    from psycopg.conninfo import make_conninfo
    settings = json.loads(os.environ['DIA_SERVICENOW_SETTINGS']) if 'DIA_SERVICENOW_SETTINGS' in os.environ else json.loads(Path(os.environ['DIA_SERVICENOW_CONFIG']).read_text())
    credential = ManagedIdentityCredential(client_id=settings['identity_client_id'])
    vault = SecretClient(vault_url=settings['vault_url'], credential=credential)
    allowed = {'servicenow-dia-client-id','servicenow-dia-client-secret','servicenow-webhook-secret'}
    async def secrets(name):
        if name not in allowed: raise PermissionError('SECRET_NOT_ALLOWED')
        return (await vault.get_secret(name)).value
    async def token():
        return (await credential.get_token(settings['api_scope'])).token
    async def connect():
        db_token = (await credential.get_token('https://ossrdbms-aad.database.windows.net/.default')).token
        return await psycopg.AsyncConnection.connect(make_conninfo(
            host=settings['db_host'], dbname=settings['db_name'], user=settings['db_user'],
            password=db_token, sslmode='verify-full', sslrootcert=certifi.where(), connect_timeout=20))
    return create_runtime(settings, secrets=secrets, connect=connect, token=token)
