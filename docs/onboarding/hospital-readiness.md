# Hospital readiness

Status: NOT_READY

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
