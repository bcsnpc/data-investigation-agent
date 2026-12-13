# Practice readiness

Status: NOT_READY

The stage table below is the last full qualification, not a new ready receipt. The later permission-only verification also failed; see the schema-owner correction section and its linked audit for current findings.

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

## Permission follow-up

Practice scanner and older code reader direct Contributor assignments were changed to Viewer and verified. No group/public grant or other user changed. The latest metadata scan still contains unavailable owners; it is not a successful scan. The expanded permission audit also retains an unresolved history-table INSERT observation. See permission-audit.md. This estate has not been requalified after these changes.

Direct readback from the exact latest scanner execution artifact confirms 25 owners RESCANNED and 33 UNAVAILABLE, not the older 58-owner failure. The fresh receipt has matching config and graph hashes, recorded completion, and reports GRAPH_DEFINITION_KIND_UNAVAILABLE for the remaining owners. It still cannot pass full fresh-scan coverage.

## Schema-owner correction, 13 December

The approved source-database compatibility-schema ownership correction committed with every affected member's reads preserved and no membership or explicit grant changes. This does not waive remaining access/scan/traversal findings. See schema-owner-correction.md and permission-audit.md for fresh worker audit results and runtime verification. Readiness remains NOT_READY.
