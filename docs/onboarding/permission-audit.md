# Estate write-permission audit

Status: incomplete. This is a permission audit, not a ticket answer or a readiness approval.

## Verified changes

| Estate | Identity | Exact source | Before | After |
| --- | --- | --- | --- | --- |
| Practice | dia-scanner | Direct service-principal workspace role assignment | Contributor | Viewer |
| Practice | investigator-code-reader | Direct service-principal workspace role assignment | Contributor | Viewer |
| Cricket | dia-scanner | Direct temporary service-principal workspace assignment, two scans | Contributor during each scan | Temporary assignment removed and absence verified |

The second practice change compared every other workspace assignment before and after; they were unchanged. No shared group or public grant was changed. No SQL permission was changed. Existing DENY entries remain intact. Read access was retained for both practice identities. Cricket's investigation reader remains separate from its scanner.

## Native SQL observations

The current investigation identity was checked in its own SQL session, through a fixed metadata-only control. The control accepts no proposed query. It records effective rights, the security token, direct grants and DENYs, database-role membership, and ownership. It never tests an INSERT, UPDATE, DELETE or DDL statement.

| Estate | Databases checked | Result |
| --- | --- | --- |
| Practice | Fifteen configured SQL routes | Fourteen Fabric databases reported no write rights. ordersops reported the history-table INSERT described below. |
| Hospital | hn_clinical, hn_billing, hn_raw, hn_dw | Raw and warehouse reported no write rights. The two application databases reported five history-table INSERT entries. |
| Cricket | cricket_src, cricket_bronze, cricket_silver, cricket_gold | The earlier layer-read check passed. The expanded schema-level inventory found the shared-role schema authority described below in cricket_src. Fabric layers reported no writes. |

The subsequent schema-level audit found shared-role authority on [db_datareader] in ordersops, cricket_src, hn_billing and hn_clinical: ALTER, CONTROL, CREATE SEQUENCE, DELETE, EXECUTE, INSERT, TAKE OWNERSHIP and UPDATE. Its exact source is SCHEMA_OWNER / db_datareader / DATABASE_ROLE / CONTROL / IMPLICIT_OWNERSHIP. This is distinct from application-table write access. No shared-role or membership change was applied; owner approval is pending on the narrow proposal in shared-role-removal-proposal.md. A hospital retry after native availability error 40613 completed and confirmed the same shared-role authority on both application databases. These are not proof that every legacy identity and every schema has passed the final audit. SQL server administrator readback found no configured DIA principal as the source servers' Entra administrator.

Unresolved permission entries:

| Database | Native object | Effective permission | Grant source |
| --- | --- | --- | --- |
| ordersops | app.stock_movements_round22_history | INSERT | UNVERIFIED; no matching own-session GRANT |
| hn_billing | app.charge_history | INSERT | UNVERIFIED; no matching own-session GRANT |
| hn_billing | app.claim_history | INSERT | UNVERIFIED; no matching own-session GRANT |
| hn_clinical | app.encounter_history | INSERT | UNVERIFIED; explicit direct DENY INSERT is present |
| hn_clinical | app.order_line_history | INSERT | UNVERIFIED; explicit direct DENY INSERT is present |
| hn_clinical | app.patient_history | INSERT | UNVERIFIED; explicit direct DENY INSERT is present |

Clinical metadata confirms these three are history tables linked to active system-versioned parents, with ALTER absent. Microsoft documents that direct history changes are blocked while system versioning is on, regardless of permissions. That explains a restriction on execution; it does not identify the grant responsible for the contradictory permission-function output. The audit therefore does not invent a source or waive the finding. The read-only guard remains unchanged. Do not remove a DENY or turn off system versioning to make the audit pass.

## Workspace and item observations

Native role lists for the three current workspaces contain no group or public write assignment. Ninety item access inventories were retrieved. One hospital Dataflow permission request returned 404, so coverage remains incomplete. The API reports effective Execute access on a practice Activator item for DIA principals, but does not identify whether it is inherited or individually granted. This is UNVERIFIED provenance, not evidence of a direct grant. Further source verification is required before removing it. A fresh read after the code-reader downgrade confirms its Write permission is gone; all three DIA principals now show Read, Execute and ViewOutput on that item. Execute provenance is still unverified.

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

The workspace access check requires a fresh, manifest-bound native IAM observation covering the declared workspaces, configured identities, all item access pages and membership evidence when a shared write binding exists. Use --workspace-permissions with the operator observation. Missing, stale or incomplete observations fail access. Effective item permissions without grant provenance are reported as such. The investigator is never upgraded to read IAM. Permission removal remains an operator action; the checker does not change grants.

The operator-only scanner role lease restores Viewer, or removes a newly created direct assignment, in a finally block on success or failure. It verifies cleanup before returning a success receipt. It rejects standing write assignments and shared bindings instead of restoring or editing them silently. The caller must supply the explicitly approved workspace set; there is no built-in estate list.

## Read-only definition collection proposal ? not implemented

Prefer deployment-owned exports from Git: PBIP report definitions and TMDL semantic models, plus the actual versioned notebook and pipeline definitions. Pin each export to its native item ID, deployed commit and content hash. Missing exports or a deployment mismatch must remain an onboarding gap. A read-only Git reader can then collect definitions without workspace Contributor.

Alternatively, evaluate Fabric/Power BI's admin scanner API using an existing approved metadata-only identity and the narrow tenant settings needed for detailed model metadata. Confirm coverage for each item type first: model metadata is not a substitute for notebook or pipeline source. Propose exact permissions separately before applying them. Neither alternative was built or granted here.

Sources: [Fabric definition API permissions](https://learn.microsoft.com/en-us/rest/api/fabric/core/items/get-item-definition), [native item access details](https://learn.microsoft.com/en-us/rest/api/fabric/admin/items/list-item-access-details), and [SQL temporal table security](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/security). The native IAM observations and removal receipts are retained privately with the onboarding operator records.

## Offline validation

Code commit bd1102c0 passed the full repository suite (6,662 passed, 65 skipped) and all eight offline shards in workflow 49086421463. Later commits update documentation only. This validates the implementation, not the unresolved cloud permission sources or estate readiness. No image was published or deployed by this run.
