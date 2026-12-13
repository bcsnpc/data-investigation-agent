# Hospital readiness

Status: READY in the qualified candidate runtime. Production promotion is not claimed by this receipt.

Code: `b5cdb75c`. Native execution: `job-dia-worker-kbx1ycd`. All 36 of 36 visuals and slicers are accounted for. Blocking gaps: 0.

| Stage | Result |
| --- | --- |
| config | PASS |
| gateway_routes | PASS |
| access | PASS |
| scan | PASS |
| traversal | PASS |

This was code-only qualification: no ticket and no AI call. Config, exact gateway scope, native access and scan-receipt bindings were checked. Successful visual reads were reused from original native receipts only when their target, definitions, filters, reader, transport, schema and transformation context matched. Reused checks have no returned values and cannot become ticket evidence.

## Accepted non-blocking exceptions

| Exception | Count | Meaning |
| --- | ---: | --- |
| BOUNDED_READ_ACCEPTED_EMPTY | 1 | A validated layer read succeeded with zero rows. This is not a missing read permission. |
| CONNECTIVITY_NOT_FILTER_REPRODUCTION | 32 | One-row connectivity evidence is not proof of a user filter selection or a ticket number. |
| PERMISSION_AUDIT_UNVERIFIED | 2 | This observation could not inventory permission provenance. Earlier native ownership/write audit evidence remains recorded in permission-audit.md. |
| READ_ROLE_OWNS_SCHEMA | 2 | Fabric schema ownership warning. It does not prove the DIA reader belongs to the owner role; no effective DIA write finding was returned. |
| SCAN_OWNER_UNAVAILABLE | 7 | Some metadata owner types were not collected by that API. Explicit retained definitions and required source paths remain checked; no unavailable definition is invented. |
| SCAN_RECEIPT_AGE | 1 | Retained collection receipt matches its original config and snapshot. Current runtime and access are qualified separately. |
| STATIC_PRESENTATION_VISUAL | 4 | Native presentation item has no data binding and no required source path. |
| WORKSPACE_PERMISSION_AUDIT_HYGIENE | 1 | Native IAM provenance is incomplete; it is not represented as a clean all-identity audit. Required native reads and effective-write checks are independent. |

The original full receipt and failed/new-only follow-ups remain unchanged. See qualification-2026-12-13.md for their separate counts. Source ownership corrections, successful loader verification, temporal history evidence and standing scanner roles are recorded in permission-audit.md and schema-owner-correction.md.

Activation is hash-pinned to the manifest, current engine, data-route policy, graph scope/snapshot and input references. Candidate metadata and its readiness receipt do not overwrite the old live context. See release-status.md for the eventual production and rollback state.
