"""Webhook HTTP boundary. Deployment requires a durable queue, not local tasks."""
import json
from security import authenticate, authenticate_tick


def create_app(channel, secret, *, durable_ready, tick=None, enabled=lambda: True):
    async def app(scope, receive, send):
        if scope['type'] != 'http': raise ValueError('HTTP_ONLY')
        async def reply(code, value):
            await send({'type': 'http.response.start', 'status': code,
                        'headers': [(b'content-type', b'application/json'), (b'cache-control', b'no-store')]})
            await send({'type': 'http.response.body', 'body': json.dumps(value).encode()})
        if scope['path'] == '/health' and scope['method'] == 'GET':
            ready = bool(durable_ready())
            return await reply(200 if ready else 503, {'ready': ready, 'processing_enabled': bool(enabled())})
        is_tick = scope['path'] == '/api/servicenow/tick' and tick is not None
        if (scope['path'] != '/api/servicenow/events' and not is_tick) or scope['method'] != 'POST':
            return await reply(404, {'error': 'NOT_FOUND'})
        if not durable_ready(): return await reply(503, {'error': 'NOT_READY'})
        if not enabled(): return await reply(503, {'error': 'INTEGRATION_PAUSED'})
        headers = {}
        for key, value in scope['headers']:
            key = key.decode('latin1').lower()
            if key in headers: return await reply(400, {'error': 'DUPLICATE_HEADER'})
            headers[key] = value.decode('latin1')
        if headers.get('content-type', '').split(';')[0] != 'application/json':
            return await reply(415, {'error': 'JSON_REQUIRED'})
        body = bytearray()
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect': return
            body.extend(message.get('body', b''))
            if len(body) > 32768: return await reply(413, {'error': 'BODY_BOUND'})
            if not message.get('more_body'): break
        try:
            event = (authenticate_tick if is_tick else authenticate)(bytes(body), headers.get('x-dia-timestamp'),
                                 headers.get('x-dia-signature'), secret())
        except PermissionError: return await reply(401, {'error': 'WEBHOOK_AUTH'})
        except (ValueError, UnicodeError): return await reply(400, {'error': 'EVENT_INVALID'})
        try:
            # A signed scheduled ServiceNow request wakes a min-zero container.
            # Await the durable worker before ending this request; no detached
            # task is abandoned when Container Apps scales back to zero.
            status = await tick(event) if is_tick else await channel.accept(event)
        except Exception: return await reply(503, {'error': 'QUEUE_UNAVAILABLE'})
        return await reply(202, {'status': status})

    return app
