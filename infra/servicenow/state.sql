-- Dedicated channel state only. Apply as schema owner; no estate grants.
-- Runtime credentials receive DML on these tables, never public.state_documents.
CREATE SCHEMA IF NOT EXISTS dia_servicenow;
CREATE TABLE IF NOT EXISTS dia_servicenow.ticks (
 tick_id text PRIMARY KEY, received_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS dia_servicenow.events (
 event_id text PRIMARY KEY, incident_id text NOT NULL, payload jsonb NOT NULL,
 received_at timestamptz NOT NULL DEFAULT now(),
 state text NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','processing','done','attention')),
 lease_until timestamptz, lease_token text, attempts integer NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS dia_servicenow.incidents (
 incident_id text PRIMARY KEY, payload jsonb NOT NULL, updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS dia_servicenow.effects (
 incident_id text NOT NULL, effect_key text NOT NULL, payload jsonb NOT NULL,
 state text NOT NULL CHECK(state IN ('pending','done')), created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(incident_id,effect_key)
);
CREATE TABLE IF NOT EXISTS dia_servicenow.reservations (
 incident_id text PRIMARY KEY, reserved numeric NOT NULL CHECK(reserved>=0),
 spent numeric CHECK(spent>=0)
);
REVOKE ALL ON SCHEMA dia_servicenow FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA dia_servicenow FROM PUBLIC;
