"""Teams channel only: authenticated identities, API forwarding, one updating card."""
import asyncio
import base64
import json
import re
import sqlite3
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

TERMINAL = {'COMPLETED', 'FAILED', 'STOPPED', 'CANCELLED'}

class Store:
    """Conversation references only; no credentials, prompts or result copies."""
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS turns (k TEXT PRIMARY KEY, body TEXT NOT NULL)')
    async def get(self, key):
        row = self.db.execute('SELECT body FROM turns WHERE k=?', (key,)).fetchone()
        return json.loads(row[0]) if row else None
    async def put(self, key, body):
        self.db.execute('INSERT INTO turns VALUES (?,?) ON CONFLICT(k) DO UPDATE SET body=excluded.body', (key,json.dumps(body)))
        self.db.commit()

def render(state, result, portal):
    identity = state.get('case_id', '')
    if not re.fullmatch('[a-zA-Z0-9_-]{1,80}', identity): raise ValueError('Invalid investigation reference')
    link = portal.rstrip('/')+'/?investigation='+identity
    p = subprocess.run(['node',str(Path(__file__).with_name('cards.cjs'))],
        input=json.dumps(dict(state=state,result=result,link=link)),text=True,encoding='utf-8',capture_output=True,timeout=10)
    if p.returncode: raise ValueError('Card rendering unavailable')
    return json.loads(p.stdout)

def uploaded_attachments(attachments):
    # Teams sends the formatted message body as inline text/html. It is not
    # an uploaded file and must never be fetched as one.
    return [item for item in attachments or []
            if not (item.get('contentType') == 'text/html' and not item.get('contentUrl'))]

async def image_attachment(attachments, client, token, hosts):
    attachments=uploaded_attachments(attachments)
    if not attachments:return None
    if len(attachments)!=1:raise ValueError('Please attach one PNG or JPEG, up to 1 MiB.')
    item=attachments[0]; kind=item.get('contentType'); url=item.get('contentUrl',''); u=urlsplit(url)
    if kind not in ('image/png','image/jpeg') or u.scheme!='https' or u.hostname not in hosts or u.username or u.port not in (None,443):
        raise ValueError('Only a PNG or JPEG from an approved Teams attachment host is supported.')
    async with client.stream('GET',url,headers={'Authorization':'Bearer '+token},follow_redirects=False) as response:
        response.raise_for_status()
        if response.headers.get('content-type','').split(';')[0]!=kind:raise ValueError('Image type does not match.')
        data=bytearray()
        async for chunk in response.aiter_bytes():
            data.extend(chunk)
            if len(data)>1048576:raise ValueError('Image exceeds 1 MiB.')
    if not (data.startswith(b'\x89PNG\r\n\x1a\n') if kind=='image/png' else data.startswith(b'\xff\xd8\xff')):raise ValueError('Invalid image.')
    encoded=base64.b64encode(data).decode()
    # Existing API has a stricter encoded-field bound; do not silently truncate.
    if len(encoded)>1000000:raise ValueError('This image exceeds the portal input limit. Please use a smaller image.')
    return encoded

class Channel:
    def __init__(self, api, messenger, store, *, tenant, users, portal, estate, mode='replay', clock=time.time, sleep=asyncio.sleep):
        self.api,self.messenger,self.store=api,messenger,store
        self.tenant,self.users,self.portal,self.estate,self.mode=tenant,set(users),portal,estate,mode
        self.clock,self.sleep=clock,sleep
        self.tasks=set(); self.lock=asyncio.Lock()

    def user(self, activity):
        sender=activity.get('from',{}); tenant=activity.get('channelData',{}).get('tenant',{}).get('id')
        oid=sender.get('aadObjectId')
        if tenant!=self.tenant or oid not in self.users:raise PermissionError("You don't have access to DIA yet. Ask your admin.")
        if activity.get('conversation',{}).get('conversationType')!='personal':raise PermissionError('Please message DIA in a personal chat.')
        return dict(tenant_id=tenant,object_id=oid,display_name=sender.get('name') or 'Teams user')

    async def receive(self, activity, screenshot=None):
        user=self.user(activity); ref={k:activity[k] for k in ('serviceUrl','conversation')}
        key='message:'+self.tenant+':'+activity['conversation']['id']+':'+activity['id']
        async with self.lock:
            if await self.store.get(key):return
            value=activity.get('value') or {}
            if value.get('action')=='reply':
                record=await self.store.get('run:'+str(value.get('case_id')))
                if not record or record['user']!=user or record['ref']['conversation']['id']!=ref['conversation']['id']:raise PermissionError('Only the original requester can answer.')
                state=await self.api.get(record['case_id'],user)
                if state.get('status')!='CLARIFYING' or state['question']['id']!=value.get('question_id'):raise ValueError('This question is no longer waiting for an answer.')
                await self.api.reply(record['case_id'],dict(question_id=value['question_id'],answers=value.get('answers',{}),text=value.get('reply_text','')),user)
                await self.store.put(key,{'accepted':True});self.watch(record);return
            text=activity.get('text','').strip()
            if text.lower()=='help':
                await self.messenger.send(ref,'DIA investigates disputed report numbers with read-only checks. Include the report, filters, what you see and what you expected. You can attach one PNG or JPEG. Commands: help, history, status.');return
            if text.lower()=='history':
                rows=await self.api.history(user)
                await self.messenger.send(ref,'\n\n'.join('[Open investigation]('+self.portal+'/?investigation='+r['id']+')' for r in rows[:5]) or 'No investigations yet.');return
            if text.lower()=='status':
                state=await self.api.health(user)
                await self.messenger.send(ref,'DIA is ready.' if state.get('status')=='ok' or state.get('ready') is True else 'DIA is not ready. Open the portal for details.');return
            if not text:raise ValueError('Please describe the number you want checked.')
            # Persist before POST: an uncertain submission must never be automatically duplicated.
            await self.store.put(key,{'status':'submitting'})
            payload=dict(text=text,estate_id=self.estate,requester=user['display_name'],mode=self.mode)
            if screenshot:payload['screenshot']=screenshot
            submitted=await self.api.submit(payload,user)
            record=dict(case_id=submitted['case_id'],user=user,ref=ref,updated=self.clock())
            record['message_id']=await self.messenger.send(ref,render(dict(case_id=record['case_id'],mode=self.mode.upper(),status='RUNNING'),None,self.portal))
            await self.store.put('run:'+record['case_id'],record);await self.store.put('active',record)
            await self.store.put(key,{'case_id':record['case_id']});self.watch(record)

    async def restore(self):
        record=await self.store.get('active')
        if record and record.get('case_id'):self.watch(record)

    def watch(self,record):
        if any(getattr(t,'case_id',None)==record['case_id'] for t in self.tasks):return
        task=asyncio.create_task(self.poll(record));task.case_id=record['case_id'];self.tasks.add(task);task.add_done_callback(self.tasks.discard)

    async def poll(self, record):
        start=self.clock();last=None
        while self.clock()-start<7200:
            await self.sleep(max(0,10-(self.clock()-record['updated'])))
            try:
                state=await self.api.get(record['case_id'],record['user']);state['case_id']=record['case_id']
                result=await self.api.result(record['case_id'],record['user']) if state['status']=='COMPLETED' else None
                card=render(state,result,self.portal)
                if card!=last:
                    await self.messenger.update(record['ref'],record['message_id'],card);last=card
                record['updated']=self.clock();await self.store.put('run:'+record['case_id'],record)
                if state['status'] in TERMINAL:
                    await self.store.put('active',{'status':'closed'});return
                if state['status']=='CLARIFYING':return
            except Exception:
                await self.messenger.update(record['ref'],record['message_id'],'DIA is temporarily unavailable. Open the portal to check this investigation; do not submit it again.')
                return
        await self.messenger.update(record['ref'],record['message_id'],'Updates timed out. The investigation may still be running. Open the portal to check its status.')
