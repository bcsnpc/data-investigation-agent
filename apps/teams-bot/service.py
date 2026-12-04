"""Teams channel only: authenticated identities, API forwarding, one updating card."""
import asyncio
import logging
import base64
import json
import re
import sqlite3
import subprocess
import time
from pathlib import Path
import uuid
import sys
sys.path.insert(0,str(Path(__file__).parent))
import ux
from urllib.parse import urlsplit

TERMINAL = {'COMPLETED', 'FAILED', 'STOPPED', 'CANCELLED', 'INTERRUPTED'}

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
        self.tasks=set(); self.lock=asyncio.Lock(); self.drafts={}
        self.saved_questions=json.loads(Path(__file__).with_name("saved-questions.json").read_text(encoding="utf8")) if Path(__file__).with_name("saved-questions.json").exists() else []

    def user(self, activity):
        sender=activity.get('from',{}); tenant=activity.get('channelData',{}).get('tenant',{}).get('id')
        oid=sender.get('aadObjectId')
        if tenant!=self.tenant or oid not in self.users:raise PermissionError("You don't have access to DIA yet. Ask your admin.")
        if activity.get('conversation',{}).get('conversationType')!='personal':raise PermissionError('Please message DIA in a personal chat.')
        return dict(tenant_id=tenant,object_id=oid,display_name=sender.get('name') or 'Teams user')

    async def welcome(self, activity):
        self.user(activity)
        ref={k:activity[k] for k in ('serviceUrl','conversation')}
        key='welcome-v2:'+activity['conversation']['id']
        if not await self.store.get(key):
            await self.messenger.send(ref,ux.help_card(True))
            await self.store.put(key,{'accepted':True})

    async def receive(self, activity, screenshot=None):
        user=self.user(activity); ref={k:activity[k] for k in ('serviceUrl','conversation')}
        key='message:'+self.tenant+':'+activity['conversation']['id']+':'+activity['id']
        async with self.lock:
            if await self.store.get(key):return
            value=activity.get('value') or {}; action=value.get('action')
            if action=='reply':
                record=await self.store.get('run:'+str(value.get('case_id')))
                if not record or record['user']!=user or record['ref']['conversation']['id']!=ref['conversation']['id']:raise PermissionError('Only the original requester can answer.')
                state=await self.api.get(record['case_id'],user)
                if state.get('status')!='CLARIFYING' or state['question']['id']!=value.get('question_id'):raise ValueError('This question is no longer waiting for an answer.')
                await self.api.reply(record['case_id'],dict(question_id=value['question_id'],answers=value.get('answers',{}),text=value.get('reply_text','')),user)
                await self.store.put(key,{'accepted':True})
                await self.messenger.update(ref,record['message_id'],ux.card('Answer received',[ux.text('Continuing with your selection. Updates will appear here.')]))
                self.watch(record);return
            if action in ('start','saved','edit','report-choice'):
                draft=self.drafts.get(value.get('draft_id'))
                if not draft or draft['user']!=user or draft['ref']!=ref or self.clock()-draft['at']>1800:
                    await self.messenger.send(ref,ux.card('Draft expired',[ux.text('Please paste your question again. Nothing was started from this button.')]));return
                if action=='edit':
                    await self.messenger.send(ref,ux.card('Edit your question',[
                        dict(type='Input.Text',id='edited_text',value=draft['text'],isMultiline=True,maxLength=6000)],
                        [dict(type='Action.Submit',title='Review changes',data={'action':'review','draft_id':value['draft_id']})]));return
                resolved = await self.api.resolve_report(draft['text'],user,value.get('selection',''))
                if resolved.get('admission_error') and action!='saved':
                    await self.messenger.send(ref,ux.card('Cannot start',[ux.text(resolved['admission_error'])]));return
                if not resolved.get('estate_id'):
                    choices=resolved.get('choices',[])
                    await self.messenger.send(ref,ux.card('Choose your report',[ux.text(resolved['question']),
                        dict(type='Input.ChoiceSet',id='selection',choices=[dict(title=c['name']+' / '+c['detail'],value=c['id']) for c in choices],isRequired=True)],
                        [dict(type='Action.Submit',title='Continue',data={'action':'report-choice','draft_id':value['draft_id']})]))
                    return
                draft['estate_id']=resolved['estate_id']
                draft['report']=resolved.get('report')
                claim='draft-submit:'+value['draft_id']
                if await self.store.get(claim):
                    await self.messenger.send(ref,ux.card('Already received',[ux.text('This Start was already received. Use status or history; do not submit it again.')]));return
                await self.store.put(claim,{'status':'submitting'})
                # Save the claim BEFORE POST. A timeout must never create a duplicate.
                if action=='saved' and draft.get('saved',{}).get('case_id'):
                    saved=draft['saved'];state=await self.api.get(saved['case_id'],user)
                    result=await self.api.result(saved['case_id'],user)
                    state.update(case_id=saved['case_id'],mode='REPLAY',saved_date=saved['date'])
                    await self.messenger.send(ref,render(state,result,self.portal));return
                payload=dict(text=draft['text'],estate_id=draft['estate_id'],requester=user['display_name'],mode='live')
                if action=='saved':raise ValueError('Select an existing saved investigation from history.')
                if draft.get('report'):payload['report']=draft['report']
                if draft.get('screenshot'):payload['screenshot']=draft['screenshot']
                message_id=await self.messenger.send(ref,ux.card('Starting investigation',[ux.text('Your request is being checked for admission. No need to send it again.')]))
                try:submitted=await self.api.submit(payload,user)
                except Exception as error:
                    # Only known server refusals are safe to describe. Never expose response bodies.
                    status=getattr(getattr(error,'response',None),'status_code',None)
                    await self.messenger.update(ref,message_id,ux.card('Could not start' if status in (400,403,409,429) else 'Checking submission status',[
                      ux.text('The API refused this request. Check status for an active run or budget restriction.' if status in (400,403,409,429) else 'The response was interrupted. Check history before retrying; a run may have started.')],
                      [ux.button('My investigations','history'),ux.button('Status','status')]))
                    await self.store.put(key,{'accepted':True});return
                record=dict(case_id=submitted['case_id'],user=user,ref=ref,updated=self.clock(),message_id=message_id)
                # Store only existing approved reference fields. Drafts are memory-only and expire.
                await self.store.put('run:'+record['case_id'],record);await self.store.put('active',record)
                await self.store.put(key,{'case_id':record['case_id']});self.watch(record);return
            text=activity.get('text','').strip()
            if action=='review':
                draft=self.drafts.get(value.get('draft_id'))
                if not draft or draft['user']!=user or draft['ref']!=ref:raise ValueError('Draft expired; paste your question again.')
                text=str(value.get('edited_text',''))[:6000];screenshot=draft.get('screenshot')
                self.drafts.pop(value['draft_id'],None)
            kind=action if action in ('help','history','status','new','example') else ux.intent(text)
            if kind in ('greeting','help','new'):
                await self.messenger.send(ref,ux.help_card(kind!='help'));return
            if kind=='history':
                rows=await self.api.history(user)
                await self.messenger.send(ref,ux.card('My investigations',[
                    ux.text((r.get('title') or 'Investigation')+' / '+r.get('status','')) for r in rows[:5]],
                    [dict(type='Action.OpenUrl',title='Open '+str(r.get('started_at') or 'investigation'),url=self.portal+'/?investigation='+r['id']) for r in rows[:5]]));return
            if kind=='status':
                active=await self.store.get('active')
                if active and active.get('case_id'):
                    state=await self.api.get(active['case_id'],user);state['case_id']=active['case_id']
                    result=await self.api.result(active['case_id'],user) if state['status']=='COMPLETED' else None
                    await self.messenger.send(ref,render(state,result,self.portal));
                    if state.get('status') not in TERMINAL and state.get('status')!='CLARIFYING':self.watch(active)
                    return
                state=await self.api.health(user)
                await self.messenger.send(ref,ux.card('DIA status',[ux.text('Ready to review your question. Start still checks budgets.' if state.get('ready') or state.get('status')=='ok' else 'A run or service condition needs attention. Open the portal.')],
                  [ux.button('New investigation','new'),dict(type='Action.OpenUrl',title='Open portal',url=self.portal)]));return
            await self.welcome(activity)
            if kind=='example':text=next((x['text'] for x in self.saved_questions if x['estate_id']==self.estate),ux.EXAMPLE);kind='candidate'
            if kind=='missing':
                await self.messenger.send(ref,ux.card('Tell me a little more',[ux.text('Please include the report and the number you see. If the visual is blank, say blank instead of a number.'),ux.text(ux.EXAMPLE)], [ux.button('Try an example','example')]));return
            if not text or len(text)>6000:raise ValueError('Use a question of at most 6,000 characters.')
            active=await self.store.get('active')
            if active and active.get('case_id'):
                state=await self.api.get(active['case_id'],user)
                if state.get('status') not in TERMINAL:
                    state['case_id']=active['case_id']
                    await self.messenger.send(ref,ux.card('Your investigation is still open',[ux.text('Use its answer choices for a clarification. This message has not started another ticket.')], [ux.button('Status','status'),dict(type='Action.OpenUrl',title='Open full investigation',url=self.portal+'/?investigation='+active['case_id'])]));return
            saved=next((x for x in self.saved_questions if x['text'].strip()==text),None)
            rows=await self.api.history(user,search=text) if not screenshot else []
            if screenshot:saved=None
            for r in rows:
                if r.get('ticket_text','').strip()==text and r.get('status')=='COMPLETED':
                    saved={'case_id':r['id'],'date':r.get('started_at') or 'date unavailable'};break
            identity=uuid.uuid4().hex
            self.drafts={k:v for k,v in self.drafts.items() if self.clock()-v['at']<1800}
            self.drafts[identity]=dict(text=text,user=user,ref=ref,at=self.clock(),screenshot=screenshot,saved=saved)
            await self.messenger.send(ref,ux.confirm(text,identity,saved));await self.store.put(key,{'accepted':True})

    async def restore(self):
        record=await self.store.get('active')
        if record and record.get('case_id'):self.watch(record)

    def watch(self,record):
        if any(getattr(t,'case_id',None)==record['case_id'] for t in self.tasks):return
        task=asyncio.create_task(self.poll(record));task.case_id=record['case_id'];self.tasks.add(task);task.add_done_callback(self.tasks.discard)

    async def poll(self, record):
        start=self.clock();last=None;failures=0
        while self.clock()-start<7200:
            await self.sleep(max(0,10-(self.clock()-record['updated'])))
            try:
                state=await self.api.get(record['case_id'],record['user']);state['case_id']=record['case_id']
                if str(state.get('mode','')).upper()=='REPLAY':
                    saved=next((x for x in self.saved_questions if x['text']==state.get('ticket',{}).get('text')),None)
                    if saved:state['saved_date']=saved['date']
                result=await self.api.result(record['case_id'],record['user']) if state['status']=='COMPLETED' else None
                card=render(state,result,self.portal)
                if card!=last:
                    await self.messenger.update(record['ref'],record['message_id'],card);last=card
                record['updated']=self.clock();await self.store.put('run:'+record['case_id'],record)
                failures=0
                if state['status'] in TERMINAL:
                    await self.store.put('active',{'status':'closed'});return
                if state['status']=='CLARIFYING':return
            except Exception as error:
                failures+=1;record['updated']=self.clock()
                logging.warning('Teams poll failed case=%s type=%s status=%s attempt=%s',record['case_id'],type(error).__name__,getattr(getattr(error,'response',None),'status_code',None),failures)
                try:
                    await self.messenger.update(record['ref'],record['message_id'],ux.card('Reconnecting to investigation' if failures<4 else 'Updates interrupted',[ux.text('The investigation may still be running. '+('Retrying updates automatically; no need to submit again.' if failures<4 else 'Use Refresh status to reconnect; do not submit it again.'))],[ux.button('Refresh status','status'),dict(type='Action.OpenUrl',title='Open full investigation',url=self.portal+'/?investigation='+record['case_id'])]))
                except Exception as delivery_error:
                    logging.warning('Teams reconnect card failed type=%s',type(delivery_error).__name__)
                if failures>=4:return
        await self.messenger.update(record['ref'],record['message_id'],ux.card('Updates timed out',[ux.text('The investigation may still be running. Open the portal to check its status.')]))
