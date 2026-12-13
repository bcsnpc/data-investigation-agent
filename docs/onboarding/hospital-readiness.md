# Hospital readiness

Status: NOT_READY

The stage table below is the last full qualification, not a new ready receipt. The later permission-only verification also failed; see the schema-owner correction section and its linked audit for current findings.

This is a code-only onboarding result. It is not a ticket answer.

| Stage | Result | Reason |
| --- | --- | --- |
| config | PASS |  |
| gateway_routes | PASS |  |
| access | FAIL | ACCESS_LAYER_PROBE_FAILED |
| scan | NOT_RUN | An earlier prerequisite failed. |
| traversal | NOT_RUN | An earlier prerequisite failed. |

Visual coverage: not measured. Traversal did not run.


Receipt pins: `74031ac35685e64475bd2598d2deedc7817c875eb27288939a0744abc31b9eb6`.

Last refused layer: APPLICATION.

Diagnostic: SourceReadError in run_source_diagnostic.py. Source transport unavailable

Read-only guard: sql_object_permissions; unexpected permission count: 1; the safe diagnostic identifies `INSERT`. No permission was changed and the guard was not relaxed.

No exception has been accepted. No tickets, investigations or AI calls were run. This is a qualification result, not a deployment approval. Later code changes require a fresh matching receipt.

## Permission follow-up

The follow-up now audits all four configured SQL databases. Application history-table INSERT observations have unverified grant provenance (including direct DENYs in clinical); raw and warehouse reported no writes in the earlier inventory. No SQL grant or DENY was changed. No temporary scanner grant has been used for hospital in this follow-up. Scan and traversal remain blocked by access qualification. See permission-audit.md.

## Schema-owner correction, 13 December

The approved source-database compatibility-schema ownership correction committed with every affected member's reads preserved and no membership or explicit grant changes. This does not waive remaining access/scan/traversal findings. See schema-owner-correction.md and permission-audit.md for fresh worker audit results and runtime verification. Readiness remains NOT_READY.
