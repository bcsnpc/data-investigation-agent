"""PostgreSQL channel durability. No local disk state or estate access.

connect is an async connection factory. Each operation owns a transaction.
The worker must hold the per-incident advisory lock for process/poll effects.
"""
from contextlib import asynccontextmanager
from decimal import Decimal
import json
import uuid


def money(value):
    value = Decimal(str(value))
    if not value.is_finite() or value < 0: raise ValueError('INVALID_COST')
    return value


class Store:
    def __init__(self, connect): self.connect = connect

    async def claim_tick(self, tick_id):
        async with await self.connect() as conn:
            # Older than the authentication window plus a margin; these keys
            # are transport nonces, not investigation evidence.
            await conn.execute("DELETE FROM dia_servicenow.ticks WHERE received_at<now()-interval '1 day'")
            row = await (await conn.execute('''INSERT INTO dia_servicenow.ticks(tick_id)
                VALUES(%s) ON CONFLICT DO NOTHING RETURNING tick_id''', (tick_id,))).fetchone()
            return bool(row)

    @asynccontextmanager
    async def locked(self, incident):
        # Session lock spans network calls, and is released on connection loss.
        async with await self.connect() as conn:
            row = await (await conn.execute(
                'SELECT pg_try_advisory_lock(hashtextextended(%s, 27))', (incident,))).fetchone()
            if not row[0]:
                yield False
                return
            try: yield True
            finally:
                await conn.execute('SELECT pg_advisory_unlock(hashtextextended(%s, 27))', (incident,))

    async def enqueue(self, event):
        async with await self.connect() as conn:
            cursor = await conn.execute('''INSERT INTO dia_servicenow.events(event_id,incident_id,payload)
                VALUES(%s,%s,%s::jsonb) ON CONFLICT DO NOTHING RETURNING event_id''',
                (event['event_id'], event['incident_id'], json.dumps(event)))
            return bool(await cursor.fetchone())

    async def incident(self, incident):
        async with await self.connect() as conn:
            row = await (await conn.execute('SELECT payload FROM dia_servicenow.incidents WHERE incident_id=%s',
                                            (incident,))).fetchone()
            return row[0] if row else None

    async def save(self, record):
        async with await self.connect() as conn:
            await conn.execute('''INSERT INTO dia_servicenow.incidents(incident_id,payload) VALUES(%s,%s::jsonb)
                ON CONFLICT(incident_id) DO UPDATE SET payload=excluded.payload,updated_at=now()''',
                (record['incident_id'], json.dumps(record)))

    async def claim(self, incident, key, payload):
        async with await self.connect() as conn:
            cursor = await conn.execute('''INSERT INTO dia_servicenow.effects(incident_id,effect_key,payload,state)
                VALUES(%s,%s,%s::jsonb,'pending') ON CONFLICT DO NOTHING RETURNING effect_key''',
                (incident, key, json.dumps(payload)))
            if await cursor.fetchone(): return 'new'
            row = await (await conn.execute('''SELECT state,payload FROM dia_servicenow.effects
                WHERE incident_id=%s AND effect_key=%s''', (incident, key))).fetchone()
            if row[1] != payload: raise ValueError('EFFECT_PAYLOAD_CHANGED')
            return row[0]

    async def done(self, incident, key):
        async with await self.connect() as conn:
            cursor = await conn.execute('''UPDATE dia_servicenow.effects SET state='done'
                WHERE incident_id=%s AND effect_key=%s RETURNING effect_key''', (incident, key))
            if not await cursor.fetchone(): raise ValueError('EFFECT_NOT_CLAIMED')

    async def reserve(self, incident, amount, *, stop, cap):
        amount, stop, cap = map(money, (amount, stop, cap))
        if stop > cap: raise ValueError('STOP_EXCEEDS_CAP')
        async with await self.connect() as conn:
            await conn.execute('LOCK TABLE dia_servicenow.reservations IN EXCLUSIVE MODE')
            row = await (await conn.execute('SELECT reserved,spent FROM dia_servicenow.reservations WHERE incident_id=%s',
                                            (incident,))).fetchone()
            if row: return row[0] == amount and row[1] is None
            total = (await (await conn.execute(
                'SELECT COALESCE(SUM(COALESCE(spent,reserved)),0) FROM dia_servicenow.reservations')).fetchone())[0]
            if total + amount > stop: return False
            await conn.execute('INSERT INTO dia_servicenow.reservations(incident_id,reserved) VALUES(%s,%s)',
                               (incident, amount))
            return True

    async def settle(self, incident, cost):
        cost = money(cost)
        async with await self.connect() as conn:
            row = await (await conn.execute('SELECT spent FROM dia_servicenow.reservations WHERE incident_id=%s FOR UPDATE',
                                            (incident,))).fetchone()
            if not row: raise ValueError('RESERVATION_REQUIRED')
            if row[0] is not None and row[0] != cost: raise ValueError('SETTLEMENT_CHANGED')
            await conn.execute('UPDATE dia_servicenow.reservations SET spent=%s WHERE incident_id=%s', (cost, incident))

    async def take(self):
        token = uuid.uuid4().hex
        async with await self.connect() as conn:
            # Interrupted processing goes to attention, never blindly re-dispatch.
            await conn.execute("""UPDATE dia_servicenow.events SET state='attention'
                WHERE state='processing' AND lease_until<now()""")
            row = await (await conn.execute("""WITH next AS (
                SELECT event_id FROM dia_servicenow.events WHERE state='queued'
                ORDER BY received_at,event_id FOR UPDATE SKIP LOCKED LIMIT 1)
                UPDATE dia_servicenow.events e SET state='processing',lease_token=%s,
                lease_until=now()+interval '5 minutes',attempts=attempts+1 FROM next
                WHERE e.event_id=next.event_id RETURNING e.payload""", (token,))).fetchone()
            return (token, row[0]) if row else None

    async def finish(self, event_id, token, *, attention=False):
        async with await self.connect() as conn:
            cursor = await conn.execute('''UPDATE dia_servicenow.events SET state=%s,lease_until=NULL
                WHERE event_id=%s AND lease_token=%s AND state='processing' RETURNING event_id''',
                ('attention' if attention else 'done', event_id, token))
            if not await cursor.fetchone(): raise ValueError('EVENT_LEASE_LOST')

    async def active(self):
        async with await self.connect() as conn:
            rows = await (await conn.execute("""SELECT payload FROM dia_servicenow.incidents
                WHERE payload->>'phase' IN ('running','waiting') ORDER BY updated_at LIMIT 100""")).fetchall()
            return [row[0] for row in rows]
