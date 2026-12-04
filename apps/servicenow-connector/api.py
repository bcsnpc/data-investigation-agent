"""Service-client port to the existing DIA API; no worker or estate access."""
import re
import asyncio
import httpx
from urllib.parse import urlsplit, urlencode


def identity(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,100}', value):
        raise ValueError('CASE_ID_INVALID')
    return value


class API:
    def __init__(self, base, token, *, client=None):
        u = urlsplit(base)
        if (u.scheme != 'https' or not u.hostname or u.username or u.password or
                u.query or u.fragment or u.path not in ('', '/')):
            raise ValueError('DIA_HTTPS_ORIGIN_REQUIRED')
        self.base, self.token = base.rstrip('/'), token
        if client is None:
            import httpx
            client = httpx.AsyncClient(timeout=30, follow_redirects=False)
        self.client = client

    async def call(self, method, path, caller, body=None):
        # Caller is resolved from the connector allow-list, not supplied by a
        # ticket or action. The web service also validates this mapping.
        headers = {'Authorization': 'Bearer ' + await self.token(), 'X-DIA-Demo': '1',
                   'X-DIA-Service': 'servicenow',
                   'X-DIA-Service-Tenant': caller['tenant_id'],
                   'X-DIA-Service-User': caller['object_id']}
        response = await self.client.request(method, self.base + path, headers=headers, json=body)
        if not 200 <= response.status_code < 300:
            # Do not expose HTTP bodies or credentials in exception logs.
            raise RuntimeError('DIA_API_HTTP_' + str(response.status_code))
        return response.json()

    async def submit(self, body, caller):
        return await self.call('POST', '/v1/investigations', caller, body)

    async def resolve_report(self, text, caller, selection=''):
        # Metadata lookup only: it never submits a ticket or creates a worker.
        # Do not apply these retries to submit, reply or journal writes.
        for attempt in range(3):
            try:
                return await self.call('POST', '/v1/resolve-report', caller, {'text': text, 'selection': selection})
            except httpx.TimeoutException:
                if attempt == 2:
                    raise TimeoutError('DIA_REPORT_LOOKUP_TIMEOUT') from None
                await asyncio.sleep(2 * (attempt + 1))

    async def status(self, case, caller):
        return await self.call('GET', '/v1/investigations/' + identity(case), caller)

    async def result(self, case, caller):
        return await self.call('GET', '/v1/investigations/' + identity(case) + '/result', caller)

    async def reply(self, case, body, caller):
        return await self.call('POST', '/v1/investigations/' + identity(case) + '/replies', caller, body)

    async def saved(self, text, estate, caller):
        # ServiceNow joins summary and description with a blank line. Search the
        # same whitespace-normalized wording that the exact comparison uses.
        normalize = lambda s: ' '.join(str(s).split()).casefold()
        value = await self.call('GET', '/v1/investigations?' + urlencode({'search': ' '.join(text.split())}), caller)
        # Search can be fuzzy; a saved answer may only match the complete ticket
        # and estate. Do not turn approximate matches into silently reused runs.
        rows = [r for r in value.get('investigations', [])
                if r.get('status') == 'COMPLETED' and r.get('estate') == estate
                and normalize(r.get('ticket_text', '')) == normalize(text)]
        rows.sort(key=lambda r: r.get('started_at') or '', reverse=True)
        if not rows: return None
        row = rows[0]
        return {'case_id': identity(row['id']), 'date': row.get('started_at') or 'unknown date'}
