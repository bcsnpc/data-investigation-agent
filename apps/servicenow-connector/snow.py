"""Dedicated OAuth transport. No admin password, arbitrary URL or broad table API."""
import asyncio
import base64
import re
import time
from urllib.parse import urlsplit

LIMIT = 1024 * 1024


def native_id(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9a-f]{32}', value):
        raise ValueError('NATIVE_ID_REQUIRED')
    return value


class Snow:
    def __init__(self, base, credentials, effects, *, group, routing_groups, states, client=None):
        parsed = urlsplit(base)
        if (parsed.scheme != 'https' or not parsed.hostname or
                not parsed.hostname.endswith('.service-now.com') or parsed.username or
                parsed.password or parsed.port or parsed.query or parsed.fragment or
                parsed.path not in ('', '/')):
            raise ValueError('INSTANCE_ORIGIN_REQUIRED')
        if set(states) != {'in_progress', 'awaiting_caller', 'resolved'}:
            raise ValueError('NATIVE_STATE_MAPPING_REQUIRED')
        if any(not re.fullmatch(r'-?\d+', str(x)) for x in states.values()):
            raise ValueError('NATIVE_STATE_MAPPING_REQUIRED')
        self.base, self.credentials, self.effects = base.rstrip('/'), credentials, effects
        self.group = native_id(group)
        self.groups = {native_id(x) for x in routing_groups} | {self.group}
        self.states = states
        if client is None:
            import httpx
            client = httpx.AsyncClient(timeout=30, follow_redirects=False)
        self.client = client
        self._token, self._expires = '', 0
        self._lock = asyncio.Lock()

    async def headers(self):
        async with self._lock:
            if time.monotonic() >= self._expires:
                client_id, secret = await self.credentials()
                response = await self.client.request('POST', self.base + '/oauth_token.do',
                    data={'grant_type': 'client_credentials', 'client_id': client_id, 'client_secret': secret})
                if response.status_code != 200:
                    raise RuntimeError('SN_OAUTH_HTTP_' + str(response.status_code))
                value = response.json()
                if not value.get('access_token') or value.get('token_type', '').lower() != 'bearer':
                    raise RuntimeError('SN_OAUTH_RESPONSE')
                lifetime = int(value.get('expires_in', 0))
                if lifetime < 60: raise RuntimeError('SN_OAUTH_EXPIRY')
                self._token = value['access_token']
                self._expires = time.monotonic() + min(lifetime - 30, 3600)
        return {'Authorization': 'Bearer ' + self._token, 'Accept': 'application/json'}

    async def read(self, incident):
        response = await self.client.request('GET', self.base + '/api/global/dia_channel/incidents/' + native_id(incident),
            headers=await self.headers(), params={'sysparm_fields': 'sys_id,assignment_group,caller_id',
                                                 'sysparm_display_value': 'false'})
        if response.status_code != 200: raise RuntimeError('SN_INCIDENT_HTTP_' + str(response.status_code))
        value = response.json()['result']
        group = value.get('assignment_group')
        if isinstance(group, dict): group = group.get('value')
        if group != self.group: raise PermissionError('SN_INCIDENT_OUTSIDE_DIA_GROUP')
        if value.get('sys_id') != incident: raise PermissionError('SN_INCIDENT_ID_MISMATCH')
        return value

    async def write(self, incident, body, *, key):
        native_id(incident)
        if not body or set(body) - {'comments', 'work_notes', 'assignment_group', 'state'}:
            raise ValueError('SN_WRITE_FIELDS')
        payload = dict(body)
        for field in ('comments', 'work_notes'):
            if field in payload and (not isinstance(payload[field], str) or len(payload[field]) > 12000):
                raise ValueError('SN_JOURNAL_BOUND')
        if 'assignment_group' in payload and payload['assignment_group'] not in self.groups:
            raise ValueError('SN_ROUTING_GROUP_NOT_ALLOWED')
        if 'state' in payload:
            if payload['state'] not in self.states: raise ValueError('SN_STATE_NOT_MAPPED')
            payload['state'] = self.states[payload['state']]
        # An existing pending effect is deliberately not repeated. The durable
        # effects implementation must distinguish completed from uncertain writes.
        disposition = await self.effects.claim(incident, key, payload)
        if disposition == 'done': return
        if disposition != 'new': raise RuntimeError('SN_WRITE_RECONCILIATION_REQUIRED')
        await self.read(incident)
        response = await self.client.request('PATCH', self.base + '/api/global/dia_channel/incidents/' + incident,
            headers=await self.headers(), json=payload)
        if response.status_code != 200: raise RuntimeError('SN_WRITE_HTTP_' + str(response.status_code))
        await self.effects.done(incident, key)

    async def image(self, incident):
        await self.read(native_id(incident))
        response = await self.client.request('GET', self.base + '/api/now/attachment', headers=await self.headers(),
            params={'sysparm_query': 'table_name=incident^table_sys_id=' + incident + '^ORDERBYsys_created_on',
                    'sysparm_fields': 'sys_id,table_sys_id,table_name,content_type,size_bytes', 'sysparm_limit': '10'})
        if response.status_code != 200: raise RuntimeError('SN_ATTACHMENT_HTTP_' + str(response.status_code))
        for row in response.json()['result']:
            if row.get('table_sys_id') != incident or row.get('table_name') != 'incident':
                raise PermissionError('SN_ATTACHMENT_PARENT_MISMATCH')
            mime = row.get('content_type')
            if mime not in ('image/png', 'image/jpeg'): continue
            if not 0 < int(row.get('size_bytes', 0)) <= LIMIT: continue
            async with self.client.stream('GET', self.base + '/api/now/attachment/' + native_id(row['sys_id']) + '/file',
                                          headers=await self.headers()) as file:
                if file.status_code != 200: raise RuntimeError('SN_ATTACHMENT_DOWNLOAD_HTTP_' + str(file.status_code))
                if file.headers.get('content-type', '').split(';')[0] != mime:
                    raise ValueError('SN_ATTACHMENT_MIME_MISMATCH')
                data = bytearray()
                async for chunk in file.aiter_bytes():
                    data.extend(chunk)
                    if len(data) > LIMIT: raise ValueError('SN_ATTACHMENT_STREAM_BOUND')
            if len(data) != int(row['size_bytes']): raise ValueError('SN_ATTACHMENT_SIZE_MISMATCH')
            signature = b'\x89PNG\r\n\x1a\n' if mime == 'image/png' else b'\xff\xd8\xff'
            if not data.startswith(signature): raise ValueError('SN_ATTACHMENT_MAGIC')
            return 'data:' + mime + ';base64,' + base64.b64encode(data).decode('ascii')
        return None
