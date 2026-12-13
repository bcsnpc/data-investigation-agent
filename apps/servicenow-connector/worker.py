"""Durable channel processing; never blindly repeat uncertain side effects."""
import asyncio


class Worker:
    def __init__(self, store, channel, report):
        self.store, self.channel, self.report = store, channel, report

    async def handoff(self, incident):
        record = await self.store.incident(incident)
        if not record or record.get('phase') == 'complete': return
        try:
            # A distinct idempotent failure effect, never a repeat of the failed
            # submit/reply/journal. Its budget reservation remains held.
            await self.channel.fail(record, 'DIA could not finish processing this incident. The retained run needs review.')
        except Exception as exc:
            # If ServiceNow is unavailable or the final reassignment already
            # landed, do not bypass its group guard or duplicate journal writes.
            await self.report(type(exc).__name__, incident)
            record['phase'] = 'attention'
            await self.store.save(record)

    async def tick(self):
        item = await self.store.take()
        if item:
            token, event = item
            attention = False
            async with self.store.locked(event['incident_id']) as acquired:
                if not acquired:
                    # No replay of an event whose competing processor is unknown.
                    attention = True
                    await self.report('INCIDENT_BUSY', event['incident_id'])
                else:
                    try:
                        await self.channel.process(event)
                    except Exception as exc:
                        attention = True
                        # Never log exception bodies: HTTP errors may contain tokens.
                        await self.report(type(exc).__name__, event['incident_id'])
                        await self.handoff(event['incident_id'])
                await self.store.finish(event['event_id'], token, attention=attention)
        for record in await self.store.active():
            async with self.store.locked(record['incident_id']) as acquired:
                if not acquired: continue
                # Re-read after lock; queued replies/finalization may have advanced it.
                current = await self.store.incident(record['incident_id'])
                if not current or current.get('phase') not in ('running', 'waiting'): continue
                try:
                    await self.channel.poll(current)
                except Exception as exc:
                    await self.report(type(exc).__name__, current['incident_id'])
                    # A failed journal may already have landed. Preserve its pending
                    # effect and stop polling rather than generating another write.
                    await self.handoff(current['incident_id'])

    async def run(self, stop):
        while not stop.is_set():
            try: await self.tick()
            except Exception as exc: await self.report(type(exc).__name__, None)
            try: await asyncio.wait_for(stop.wait(), timeout=10)
            except asyncio.TimeoutError: pass
