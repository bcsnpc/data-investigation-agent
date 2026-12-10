"""ServiceNow channel state machine. Ports are injected; no engine/provider imports.

The production store must atomically persist state before an external side effect.
An uncertain side effect is held for reconciliation, never submitted twice.
"""
from decimal import Decimal
from investigator.admission_policy import deployment_limits

TERMINAL = {'FAILED', 'STOPPED', 'CANCELLED', 'INTERRUPTED'}
PROGRESS = {'Pick target': 'target', 'Finding': 'change', 'Checks': 'checks'}
ADMISSION_MESSAGES = {
    'This estate is reserved for testing.': 'This estate is reserved for testing.',
    'DEMO_ADMISSION_STOP': 'The demo spending limit has insufficient room for another investigation.',
    'DEMO_35USD_ADMISSION_STOP': 'The demo spending limit has insufficient room for another investigation.',
    'DEMO_CASH_PROTECTED': 'Available AI credit is reserved or insufficient for another investigation.',
    'DEMO_SHARED_BUDGET_PROTECTED': 'The shared AI budget has insufficient room for another investigation.',
    'DEMO_SHARED_PHYSICAL_HEADROOM': 'The shared query allowance has insufficient room for another investigation.',
    'RUNNER_PLATFORM_COST_OBSERVATION_STALE': 'The deployment cost check needs refreshing before another investigation can start.',
    'DEMO_RUN_ACTIVE_OR_UNCERTAIN_RECONCILE_FIRST': 'Another investigation is active or needs reconciliation before this one can start.',
}


class Channel:
    def __init__(self, *, store, dia, snow, render, callers, group, default_group,
                 routing, estate, portal, resolve_as_designed=False):
        self.store, self.dia, self.snow, self.render = store, dia, snow, render
        self.callers = {k.casefold(): v for k, v in callers.items()}
        self.group, self.default_group, self.routing = group, default_group, routing
        self.estate, self.portal = estate, portal.rstrip('/')
        self.resolve_as_designed = resolve_as_designed

    async def accept(self, event):
        # Receiver already verified HMAC/schema. Never trigger on own writes.
        if event['actor_username'] == 'dia.integration': return 'ignored'
        if event['kind'] == 'new' and event['assignment_group'] != self.group: return 'ignored'
        if event['kind'] == 'reply' and event['actor_id'] != event['caller_id']: return 'ignored'
        return 'queued' if await self.store.enqueue(event) else 'duplicate'

    async def process(self, event):
        """Called by a durable leased queue, not a fire-and-forget HTTP task."""
        incident = event['incident_id']
        record = await self.store.incident(incident)
        if event['kind'] == 'reply':
            if not record or record.get('caller_id') != event['actor_id']: return
            if record.get('phase') == 'report-choice':
                text = event.get('text', '').strip()
                if not text or len(text) > 2000: return
                choices = record.get('report_choices', [])
                selected = choices[int(text)-1]['id'] if text.isdecimal() and 1 <= int(text) <= len(choices) else ''
                await self.route(record, event['event_id'], selection=selected, reply_text='' if selected else text)
                return
            if record.get('phase') == 'saved-choice':
                mode = {'show saved answer': 'replay', 'run live': 'live'}.get(event.get('text', '').strip().casefold())
                if mode: await self.start(record, mode)
                return
            if record.get('phase') != 'waiting': return
            text = event.get('text', '').strip()
            if not text or len(text) > 2000: return
            question = record['question']
            answers = {}
            options = [(f['field'], c['id']) for f in question.get('fields', []) for c in f.get('choices', [])]
            if text.isdecimal() and 1 <= int(text) <= len(options):
                field, choice = options[int(text) - 1]; answers[field] = choice
            record['phase'] = 'reply-pending'
            await self.store.save(record)
            # No retry after ambiguous timeout; reconcile with current question ID.
            await self.dia.reply(record['case_id'], {'question_id': question['id'], 'answers': answers,
                                  'text': '' if answers else text}, record['caller'])
            record['phase'] = 'running'; await self.store.save(record)
            await self.snow.write(incident, {'state': 'in_progress'}, key=event['event_id'])
            return
        if record: return  # reassignments and duplicate events never create a second run
        caller = self.callers.get(event['caller_email'].casefold())
        if not caller:
            await self.snow.write(incident, {'comments': "DIA isn't enabled for your account yet",
                                  'assignment_group': self.default_group, 'state': 'in_progress'}, key=event['event_id'])
            return
        # Identity is the native caller, bound to an administrator-configured allow-list.
        record = dict(incident_id=incident, caller_id=event['caller_id'], caller=caller,
                      requester=event['caller_name'], text=(event.get('short_description', '') + '\n\n' +
                      event.get('description', '')).strip(), phase='prepared', progress=[],
                      attachments=event.get('attachments', False))
        await self.store.save(record)
        await self.route(record, event['event_id'])

    async def route(self, record, key, *, selection='', reply_text=''):
        text = record['text'] + ('\n\nReport clarification: ' + reply_text if reply_text else '')
        # The caller's clarification selects the report; keep the original
        # question for investigation without letting its ambiguity override it.
        try:
            result = await self.dia.resolve_report(reply_text or text, record['caller'], selection)
        except TimeoutError as exc:
            if str(exc) != 'DIA_REPORT_LOOKUP_TIMEOUT': raise
            await self.fail(record, 'DIA could not identify the report because the portal did not respond after three attempts. No investigation was started. Please try again later.')
            return
        if result.get('admission_error'):
            await self.fail(record, result['admission_error']); return
        if not result.get('estate_id'):
            choices = result.get('choices', [])
            record.update(phase='report-choice', report_choices=choices)
            await self.store.save(record)
            lines = [result['question']] + [str(i+1)+'. '+c['name']+' — '+c['detail'] for i,c in enumerate(choices)]
            await self.snow.write(record['incident_id'], {'comments': '\n'.join(lines), 'state':'awaiting_caller'}, key=key)
            return
        record['estate_id'] = result['estate_id']
        if result.get('report'): record['report'] = result['report']
        record['text'] = text
        record['phase'] = 'prepared'
        await self.store.save(record)
        saved = await self.dia.saved(record['text'], record['estate_id'], record['caller'])
        if saved:
            record.update(phase='saved-choice', saved_date=saved['date'], saved_case_id=saved.get('case_id'))
            await self.store.save(record)
            await self.snow.write(record['incident_id'], {'comments': 'A saved answer exists from ' + saved['date'] +
                '. Reply Show saved answer or Run live.', 'state': 'awaiting_caller'}, key=key)
            return
        await self.start(record, 'live')

    async def start(self, record, mode):
        if mode == 'replay' and record.get('saved_case_id'):
            # Display the saved run itself. Submitting it again would either
            # start a new run or require an unrelated replay template.
            record.update(case_id=record['saved_case_id'], phase='running', mode='replay')
            await self.store.save(record)
            await self.poll(record)
            return
        # Store must serialize admissions and include unsettled reservations.
        # Forecast includes possible per-ticket actual-cost overrun, not just a nominal cap.
        limits = deployment_limits('servicenow')
        forecast = Decimal(limits.forecast_microdollars) / 1000000 if mode == 'live' else Decimal('0')
        if mode == 'live' and not await self.store.reserve(record['incident_id'], forecast, stop=Decimal(limits.stop_microdollars)/1000000, cap=Decimal(limits.cap_microdollars)/1000000):
            await self.fail(record, 'DIA cannot start within its test budget.'); return
        record.update(phase='submit-pending', mode=mode)
        await self.store.save(record)
        body = dict(text=record['text'], requester=record['requester'], estate_id=record.get('estate_id', self.estate), mode=mode)
        if record.get('report'): body['report'] = record['report']
        if record['attachments']:
            image = await self.snow.image(record['incident_id'])  # bounded/magic-checked by transport
            if image: body['screenshot'] = image
        response = await self.dia.submit(body, record['caller'])
        record.update(case_id=response['case_id'], phase='running')
        await self.store.save(record)
        state = await self.dia.status(record['case_id'], record['caller'])
        if state['status'] in TERMINAL:
            await self.poll(record)
            return
        await self.snow.write(record['incident_id'], {'work_notes': 'DIA started investigating\n' + self.link(record),
                              'state': 'in_progress'}, key='started:' + record['case_id'])

    def link(self, record):
        return self.portal + '/?investigation=' + record['case_id'] if record.get('case_id') else self.portal

    async def poll(self, record):
        if record.get('phase') in ('complete', 'attention'): return
        state = await self.dia.status(record['case_id'], record['caller'])
        if state['status'] in TERMINAL:
            if state.get('error') == 'ADMISSION_REFUSED':
                result = await self.dia.result(record['case_id'], record['caller'])
                if result.get('worker_started') is False and result.get('admission_reason') in ADMISSION_MESSAGES:
                    await self.store.settle(record['incident_id'], Decimal('0'))
                    await self.fail(record, 'DIA did not start. ' + ADMISSION_MESSAGES[result['admission_reason']])
                    return
            await self.fail(record, 'The investigation did not finish. This is not an answer to the question.'); return
        if state['status'] == 'CLARIFYING':
            question = state['question']
            if record.get('question', {}).get('id') == question['id']: return
            record.update(question=question, phase='waiting'); await self.store.save(record)
            await self.snow.write(record['incident_id'], {'comments': self.render.question(question),
                                  'state': 'awaiting_caller'}, key='question:' + question['id'])
            return
        if state['status'] == 'COMPLETED':
            result = await self.dia.result(record['case_id'], record['caller'])
            if record.get('mode') == 'replay':
                state = dict(state, mode='REPLAY', saved_date=record.get('saved_date'))
            display = self.render.final(state, result, self.link(record))
            group = self.routing.get(display['routing'], self.default_group)
            target_state = 'resolved' if self.resolve_as_designed and display['verdict'] == 'AS_DESIGNED' else 'in_progress'
            await self.snow.write(record['incident_id'], {'comments': display['customer'], 'work_notes': display['engineer'],
                                  'assignment_group': group, 'state': target_state}, key='final:' + record['case_id'])
            # Missing cost never releases a reservation.
            if record.get('mode') == 'live' and display.get('cost') is not None:
                await self.store.settle(record['incident_id'], Decimal(str(display['cost'])))
            record['phase'] = 'complete'; await self.store.save(record); return
        for event in state.get('progress', []):
            kind = PROGRESS.get(event.get('phase'))
            if kind and kind not in record['progress']:
                sentence = self.render.progress(event)
                if not sentence: continue
                await self.snow.write(record['incident_id'], {'work_notes': sentence}, key=record['case_id'] + ':' + kind)
                record['progress'].append(kind); await self.store.save(record)

    async def fail(self, record, explanation):
        await self.snow.write(record['incident_id'], {'work_notes': explanation + '\n' + self.link(record),
                              'state': 'in_progress', 'assignment_group': self.default_group},
                              key='failure:' + record['incident_id'])
        record['phase'] = 'attention'; await self.store.save(record)
