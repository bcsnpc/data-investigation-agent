# Practice readiness

Status: NOT_READY

This is a code-only onboarding result. It is not a ticket answer.

| Stage | Result | Reason |
| --- | --- | --- |
| config | PASS |  |
| gateway_routes | PASS |  |
| access | PASS |  |
| scan | FAIL | FRESH_SCAN_RECEIPT_DOES_NOT_MATCH |
| traversal | NOT_RUN | An earlier prerequisite failed. |

Visual coverage: not measured. Traversal did not run.


Receipt pins: `1127100dbd4cef39018aa9cd4e8ede8bd0988cf60ab961673e7d573f36469f27`.


The retry passed seven configured access probes across every layer. Its fresh-scan prerequisite then refused the retained receipt (`FRESH_SCAN_RECEIPT_DOES_NOT_MATCH`). An earlier native scanner attempt observed unavailable owners; that failed or stale receipt is not accepted as a successful scan.

The operator used only the 16 exact metadata GET additions explicitly approved by the owner. No Azure or Fabric role was added for this practice probe. No ticket, investigation or AI call was run. No readiness exception has been accepted. This receipt predates later documentation changes; deployment still needs fresh matching qualification.
