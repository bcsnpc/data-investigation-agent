# Proposed laptop authentication — NOT applied

Local live debugging is blocked. The cloud worker requires a particular managed
identity; an `az login` user is not that identity. Do not replace its token, skip
principal checks, impersonate the worker, or download a credential cache to disk.

Proposed identity: the individual Entra **user object** signed into the selected
Azure CLI tenant/subscription on Prasad's laptop. Resolve and record its object ID
before approval; do not grant access by display name or assume the current login
belongs to Prasad. No application, service principal, or managed identity is proposed.

Proposed permissions, subject to a separate reviewed implementation:

| Service | Exact proposed permission and scope |
| --- | --- |
| Key Vault | `Key Vault Secrets User` at the **individual secret resource** for the selected estate's model `secret_ref`, under `kv-dia-d5dd7d65`; currently `anthropic-api-key`. No vault-wide grant, secret listing, writes, or `dia-api-token` access. Other provider secrets require their own approval. Full resource scope is the existing vault ARM ID plus `/secrets/` plus the selected configured secret name. |
| Captures | `Storage Blob Data Reader` on the existing `captures` container of `diaplatformd5dd7d65`, restricted by an ABAC condition to the chosen capture prefix. Live capture writes require a separate custom role containing create-only blob write with overwrite/delete forbidden, restricted to `local-debug/<user-object-id>/<run-id>/`. Do not grant unrestricted Blob Data Contributor. Exact support for create-only enforcement must be validated before approval; otherwise live stays blocked. |
| Shared budget/state | No Azure database contributor role. On `pg-dia-d5dd7d65.postgres.database.azure.com`, database `investigator`, a new login mapped to the approved user needs narrowly reviewed SQL EXECUTE grants for existing budget reservation/settlement and capture/checkpoint operations. No blanket `dia_state` table access, ownership, CREATE, superuser, `dia_web` or `dia_servicenow` access. The current worker uses direct shared-state operations, so a restricted function interface does **not yet exist**: exact function signatures and grants must be proposed before any grant. |
| SQL / Fabric / Power BI | No new estate grants in this proposal. Reuse only a separately approved existing read-only user route. SQL permissions must be SELECT on the selected estate config's bound objects; model access Viewer + Build on the bound models/workspaces. No model writes, workspace admin, paid SQL, or alternate identity fallback. If the user cannot read a configured object, fail closed. |
| Azure job/app control | None. A local debugger needs no permission to start/stop/update jobs, apps, revisions, traffic, or identities. |

Reach: only the selected enabled live estate's declared read routes, the selected
model endpoint, its one Key Vault secret, and bounded state/capture operations.
The current configuration is not a ready-to-use laptop identity configuration.
Exact user object ID, ARM subscription/resource scopes, SQL function signatures,
and native user-route compatibility remain unverified. This is deliberately a
proposal, not an executable permissions script.

Secrets would be retrieved at runtime using the explicit Azure CLI credential,
kept in memory, and cleared at process exit. Never store them in launch.json,
`.env`, temporary files, debugger logs, screenshots, or the repository. VS Code's
Variables panel can expose in-memory credentials: do not expand credential or
transport objects during a presentation.

Removal: record each new role-assignment ID in the approved deployment receipt;
delete only those assignments. Revoke only the proposed SQL EXECUTE grants, drop
the dedicated database login after checking for remaining dependencies, and
remove the local auth configuration. Revoke any explicitly added workspace/model
user grants. Retain immutable captures under the existing retention policy. Do
not delete shared resources or alter cloud worker permissions.

No part of this proposal has been applied. The owner requested completion of the
offline replay debugger while live local debugging remains blocked.
