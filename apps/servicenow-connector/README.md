# ServiceNow channel (offline implementation)

Not deployed. No production entrypoint is enabled: the existing web service only trusts the Teams identity, and the owner prohibits web changes until 3 December 2026 14:00 CT.

`security.py` verifies the exact signed bytes and bounded event schema. `receiver.py` accepts only after a durable queue passes readiness. `channel.py` defines the event, saved-answer, progress, ask-back and final routing transitions against injected ports. `render.cjs` uses the existing portal templates without editing them. These modules neither launch workers nor call AI providers.

Required production ports before activation:

- Durable queue/store: atomic enqueue unique on incident/event; per-incident lease; persisted state; atomic budget reservation/settlement; recovery of pending side effects. Never use container-local SQLite on a min-zero app.
- ServiceNow: OAuth client credentials under the dedicated user; narrow incident/journal ACLs; idempotent journal writes and state mapping read back from this instance; attachment MIME/magic/stream bound (1 MiB and existing API encoded bound). No arbitrary webhook URLs.
- DIA API: new dedicated service identity accepted alongside Teams, caller allow-list, saved match, submit/status/result/reply. The server must preserve real caller identity. Do not borrow the Teams credential or silently send a presenter identity.
- Poller: resume durable active records after restart; bounded retries; uncertain submissions and replies reconcile against native execution/question records rather than retrying blindly; unresolved failures route to the configured group.

Ports intentionally remain unconnected until the authentication/durability contracts exist. This is not a claim of deployment readiness. Do not turn on ServiceNow business rules yet. See `docs/servicenow-plan.md` for readback facts, authorizations and remaining checks.
