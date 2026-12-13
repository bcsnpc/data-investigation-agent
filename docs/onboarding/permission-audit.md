# Estate write-permission audit

Status: native write findings and accepted audit exceptions are separated below. Final estate readiness additionally requires successful layer reads and visual-to-source traversal. This audit is not a ticket answer.

## Verified changes

| Estate | Identity | Exact source | Before | After |
| --- | --- | --- | --- | --- |
| Practice | dia-scanner | Direct service-principal workspace role assignment | Contributor | Viewer |
| Practice | investigator-code-reader | Direct service-principal workspace role assignment | Contributor | Viewer |
| Cricket | dia-scanner | Direct temporary service-principal workspace assignment, two scans | Contributor during each scan | Temporary assignment removed and absence verified |

The second practice change compared every other workspace assignment before and after; they were unchanged. No shared group or public grant was changed. The four source databases later received the approved schema-owner correction described below. No membership, explicit GRANT or DENY changed. Read access was retained for both practice identities. Cricket's investigation reader remains separate from its scanner.

## Native SQL observations

The current investigation identity was checked in its own SQL session, through a fixed metadata-only control. The control accepts no proposed query. It records effective rights, the security token, direct grants and DENYs, database-role membership, and ownership. It never tests an INSERT, UPDATE, DELETE or DDL statement.

| Estate | Databases checked | Result |
| --- | --- | --- |
| Practice | Fifteen configured SQL routes | Fourteen Fabric databases reported no write rights. ordersops reported the history-table INSERT described below. |
| Hospital | hn_clinical, hn_billing, hn_raw, hn_dw | Raw and warehouse reported no write rights. The two application databases reported five history-table INSERT entries. |
| Cricket | cricket_src, cricket_bronze, cricket_silver, cricket_gold | The earlier layer-read check passed. The expanded schema-level inventory found the shared-role schema authority described below in cricket_src. Fabric layers reported no writes. |

The schema-level audit found ownership-derived authority on [db_datareader] in ordersops, cricket_src, hn_billing and hn_clinical. On 13 December the owner approved correcting ownership rather than changing four DIA memberships. All four empty schemas now belong to dbo. Before/after checks confirmed all explicit grants, memberships, objects and other schema owners unchanged. Reads were preserved for every affected member. No new write grant was needed. See schema-owner-correction.md for the complete member/dependency inventory, transactional checks and rollback.

Fresh worker access audits confirm cricket_src has no write findings and the corrected hospital source databases have no remaining schema-ownership findings. The separate history-table observations remain. The new global rule also flags read-role-owned schemas in Fabric SQL endpoints; those schemas were not included in the four-database ownership approval. A global ownership warning is not proof the current DIA principal belongs to that role.

Accepted native permission-function contradictions:

| Database | Native object | Effective permission | Grant source |
| --- | --- | --- | --- |
| ordersops | app.stock_movements_round22_history | INSERT | UNVERIFIED; no matching own-session GRANT |
| hn_billing | app.charge_history | INSERT | UNVERIFIED; no matching own-session GRANT |
| hn_billing | app.claim_history | INSERT | UNVERIFIED; no matching own-session GRANT |
| hn_clinical | app.encounter_history | INSERT | UNVERIFIED; explicit direct DENY INSERT is present |
| hn_clinical | app.order_line_history | INSERT | UNVERIFIED; explicit direct DENY INSERT is present |
| hn_clinical | app.patient_history | INSERT | UNVERIFIED; explicit direct DENY INSERT is present |

Native metadata now confirms all six entries are history tables (temporal_type=1) linked to active system-versioned parents (temporal_type=2). The DIA identity has CONTROL on neither the history nor current table. Direct history writes are prohibited while versioning is ON; the owner approved these as non-blocking exceptions. The guard recognizes only this native condition for INSERT; ordinary writes and CONTROL/ALTER remain blocking. No grant source is invented. No DENY or versioning setting was changed. See blocking-and-exceptions.md for each verified current/history pair.

## Workspace and item observations

Native role lists for the three current workspaces contain no group or public write assignment. Ninety item access inventories were retrieved. One hospital Dataflow permission request returned 404, so permission-provenance coverage remains incomplete; this is a non-blocking audit exception unless a required read fails. The API reports effective Execute access on a practice Activator item for DIA principals, but does not identify whether it is inherited or individually granted. This is UNVERIFIED provenance, not evidence of a direct grant. Further source verification is required before removing it. A fresh read after the code-reader downgrade confirms its Write permission is gone; all three DIA principals now show Read, Execute and ViewOutput on that item. Execute provenance is still unverified.

Directory group enumeration was unavailable under the existing observer session. No additional consent or directory role was granted. An unknown membership must not be treated as absence of membership. No other user's assignment has been changed. A separate native SQL metadata observer checked the named current/legacy DIA principals in ordersops, hospital application databases and cricket_src; it found no explicit write GRANT. Its Fabric SQL observations were unavailable (native 18456), so it is not a substitute for the worker's own-session checks or a completed all-identity audit. A separate native EXECUTE AS audit of the legacy orderops_investigator SQL user found only the same history-table INSERT anomaly, with no shared-schema write authority. REVERT completed; no permission was changed.

## Standing definition-reader write roles outside the three current estates

| Identity | Workspace | Standing role | Source |
| --- | --- | --- | --- |
| dia-scanner | dia-billing | Contributor | Direct assignment |
| dia-scanner | dia-sample-estate | Contributor | Direct assignment |
| investigator-code-reader (older definition reader) | dia-rebuild-rehearsal | Contributor | Direct assignment |
| investigator-code-reader (older definition reader) | dia-billing | Contributor | Direct assignment |

These workspaces are outside the authorized three-estate removal scope. The assignments are reported, not silently removed.

## Future onboarding behavior

Access inventories every configured SQL route before data probes, including routes after the first refusal. Native grant sources and unknown provenance appear in the readiness report. Schema authority and grant options are included; partial or truncated metadata cannot pass as read-only.

The workspace access check requires a fresh, manifest-bound native IAM observation covering the declared workspaces, configured identities, all item access pages and membership evidence when a shared write binding exists. Use --workspace-permissions with the operator observation. Missing, stale or incomplete observations are listed as non-blocking audit exceptions unless they reveal a real write right or a required read fails. Effective item permissions without grant provenance remain explicitly unverified; they are not described as direct grants. The investigator is never upgraded to read IAM. Permission removal remains an operator action; the checker does not change grants.

The operator-only scanner role lease restores Viewer, or removes a newly created direct assignment, in a finally block on success or failure. It verifies cleanup before returning a success receipt. It rejects standing write assignments and shared bindings instead of restoring or editing them silently. The caller must supply the explicitly approved workspace set; there is no built-in estate list.

## Read-only definition collection proposal ? not implemented

Prefer deployment-owned exports from Git: PBIP report definitions and TMDL semantic models, plus the actual versioned notebook and pipeline definitions. Pin each export to its native item ID, deployed commit and content hash. Missing exports or a deployment mismatch must remain an onboarding gap. A read-only Git reader can then collect definitions without workspace Contributor.

Alternatively, evaluate Fabric/Power BI's admin scanner API using an existing approved metadata-only identity and the narrow tenant settings needed for detailed model metadata. Confirm coverage for each item type first: model metadata is not a substitute for notebook or pipeline source. Propose exact permissions separately before applying them. Neither alternative was built or granted here.

Sources: [Fabric definition API permissions](https://learn.microsoft.com/en-us/rest/api/fabric/core/items/get-item-definition), [native item access details](https://learn.microsoft.com/en-us/rest/api/fabric/admin/items/list-item-access-details), and [SQL temporal table security](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/security). The native IAM observations and removal receipts are retained privately with the onboarding operator records.

## Offline validation

Before the new schema-owner rule, code commit bd1102c0 passed the full repository suite (6,662 passed, 65 skipped) and all eight offline shards in workflow 49086421463. The new rule at 0b8f01d2 passed the full repository suite (6,664 passed, 65 skipped) and all eight offline shards in workflow 49128409032. Focused validation also passed 27 tests plus 10 subtests. This validates the implementation, not the unresolved cloud permission sources or estate readiness. No image was published or deployed by this run.
