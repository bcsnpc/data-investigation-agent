# What is deployed and what is proven to work

Observed 04 December 2026, 23:25 CT. This is a dated snapshot, not a live status dashboard. The course code remains pinned to `2851a5c160bcefae82dc99acce0953d481f0d2f0`.

## How to read the evidence

- **Deployed:** Azure management metadata identifies a resource, revision, traffic route or grant now.
- **Observed working:** a specific saved operation completed, with its date and limitations stated. It does not prove every ticket or every dependency works now.
- **Not tested:** no fresh end-to-end ticket, model call, estate query or permission exercise was performed in this audit.

## Follow the deployed system

The browser enters `dia-demo-web`. Teams enters the separate `dia-teams-bot` app through Azure Bot Service at `/api/messages`, then calls the same main portal API; its observed mode is `live`. ServiceNow has its own `dia-servicenow-connector` app. These are channel processes, not separate AI reasoning roles. The API admits work and launches an execution of `job-dia-worker`. AI roles run inside that worker, with validated tools, captured evidence and delivery checks. PostgreSQL holds state; Blob Storage holds artifacts/captures; Key Vault holds runtime secrets. The DIA Learn website itself is on Vercel, separate from all these Azure resources.

All three Container Apps are configured min 0 / max 1. A scaled-to-zero revision is not proof of failure and is not proof it is warm. No app was warmed by this audit.

## Portal: serving revision versus newest revision

### dia-demo-web--teams-budget70
- Traffic: 0%; label: staging. A labelled 0% revision is still reachable on its label URL.
- Azure health: Healthy; running state: ScaledToZero.
- Image: `ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:fb0783b042b73ec01f23943e20c2bf71b7e3eb887b78edf7510bee2a8f47f667`.

### dia-demo-web--inspector-b5cb9e41
- Traffic: 100%; label: main traffic. A labelled 0% revision is still reachable on its label URL.
- Azure health: Healthy; running state: ScaledToZero.
- Image: `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:12d8754d497417a3f5a0ad4981a48e83b6adc2078bc2f2710917ad677b31e7e6`.

### dia-demo-web--stages-2d00f3ec
- Traffic: 0%; label: servicenow-staging. A labelled 0% revision is still reachable on its label URL.
- Azure health: Healthy; running state: ScaledToZero.
- Image: `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:fe9ef09f1f1e0feb0a71ed9416f8264746eaa39aac66dd8cb8c4c564d084936e`.

The main revision maps to inspector source `b5cb9e41` in the recorded release receipt. The newer stage-view source `2d00f3ec` is merged into the course pin but is **not serving main traffic**. The release record says its final main-URL replay check was incomplete, so promotion was rolled back. Do not present the newer display as the live main portal. Source mapping is from the repository release receipt, not a fresh OCI provenance attestation.

## Channel apps

### dia-teams-bot
- Latest ready / serving latest revision: `dia-teams-bot--no-hardcoding-1203` (100% latest-revision traffic).
- Image: `ghcr.io/bcsnpc/data-investigation-agent/dia-teams-bot@sha256:0b85439da9ebb281c8fe922dbd65a99ebb73e28979702c6a1ed261b7136247f1`.
- Managed identity: `dia-teams-bot`.

### dia-servicenow-connector
- Latest ready / serving latest revision: `dia-servicenow-connector--lookup-retry-1204` (100% latest-revision traffic).
- Image: `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-connector@sha256:d0de0048eb23fb61743187372f5fc9a2d1437fefb73246167f030a50fdee4a45`.
- Managed identity: `dia-servicenow-connector`.

The Teams image digest matches `docs/no-hardcoding-verification.json`, which records runtime source `9523d680`. The ServiceNow connector has a newer `lookup-retry-1204` image: its exact source-commit provenance remains unverified in this audit. Its deployment is confirmed; a fresh incident-processing check is not claimed.

## Worker: template is not the executed image

- `job-dia-worker`: Succeeded provisioning; trigger Schedule; template image `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:e59d3d97ee706a1666650b4dfbc7b1f7020ee044274ed73862c81d9d822a4770`.
- `job-dia-graph-scan`: Succeeded provisioning; trigger Schedule; template image `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:6b2935e8d3ff72cfbd0d45ac8a311267e7ef339729056222d6e6f72a0c0bd44e`.
- `job-dia-collectors`: Succeeded provisioning; trigger Schedule; template image `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:6b2935e8d3ff72cfbd0d45ac8a311267e7ef339729056222d6e6f72a0c0bd44e`.

Direct native execution readback: `job-dia-worker-i0uwspn` is **Succeeded**, start 2026-12-04T06:54:54+00:00, end 2026-12-04T07:00:17+00:00, image `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:d7801adab70d2d66ce5e59416bb7b9e7b472ca089ff59929ab76b43d125edd66`. The deployment receipt maps this run to engine source `a1ad5fb0`. This is the actual execution image, not the older `job-dia-worker` template.

Azure's recent-execution list returned BadGateway twice. Reading the known execution by name succeeded. Therefore this audit cannot claim the latest overall run or that there are no other running/failed jobs.

## What has actually worked

- **Portal investigation, 4 December CT:** saved case `8f936d22d5d54bffb42d4d41ebf6d428` delivered Deviation: 8,765 versus 7,661; gap 1,104; cause in the Gold join. Investigation 288.022 seconds, six provider calls, $0.898622 recorded cost, zero repairs. Native Succeeded status and digest were reread in this audit. Numbers and delivery details come from the saved verification record, not new SQL/DAX queries.
- **Important evaluator caveat:** the first draft passed the blocking gate but retained an advisory unsupported binding claim. `approved=false`, `blocking_rejection=false`, `would_reject=true`. Delivered does not mean fully evaluator-approved.
- **ServiceNow historical acceptance:** case `36b3c187e2614c6ebc7732efb1d4eb59` delivered Deviation, 189.614 seconds, six calls, $1.076995. This is a saved acceptance result; the newer connector was not rerun today.
- **Portal/channel access, 4 December CT release record:** owner sign-in, saved answer, labelled replay and inspector succeeded; both channel identities read session/history with HTTP 200 and were refused the browser-only inspector with 403. These checks are documented historical observations, not freshly repeated authenticated probes.
- **Earlier portal failure preserved:** the same earlier wording ended Unresolved after a weak draft. The course does not hide failed results or interpret worker completion as correctness.

## Supporting resources found now

- `diaplatformd5dd7d65` — Microsoft.Storage/storageAccounts; region eastus.
- `kv-dia-d5dd7d65` — Microsoft.KeyVault/vaults; region eastus.
- `pg-dia-d5dd7d65` — Microsoft.DBforPostgreSQL/flexibleServers; region southcentralus.
- `cae-dia-platform` — Microsoft.App/managedEnvironments; region southcentralus.

## Identity and permission readback

These are direct Azure RBAC assignments and custom-role definitions read now, not a complete proof of effective authorization across Entra groups, database grants and Fabric roles.

- `id-dia-worker`: Storage Blob Data Contributor on the storage account and Key Vault Secrets User on the vault. **Its infrastructure identity is not globally read-only.** DIA's read-only investigation restrictions concern estate operations; its state/capture infrastructure must write artifacts.
- `id-dia-demo-web`: worker read/start/execution-read, plus a separate specific-execution stop role, scoped to `job-dia-worker`; execution-read only on `job-dia-graph-scan`; one Key Vault secret-reader scope. Input add-only and capture-read roles are scoped to the captures container with ABAC conditions restricting `demo-kit/inputs/*` writes and `demo-kit/runner/*` reads. Full conditions and custom-role actions are retained in the sanitized snapshot.
- `dia-servicenow-connector`: direct Key Vault Secrets User grants on its three named OAuth/webhook secrets. Values were not read.
- `dia-teams-bot`: attached user-assigned identity verified; no matching direct Azure RBAC assignments appeared in this query. That does not imply no access: API app roles and data-plane grants are separate.
- PostgreSQL schema grants, Fabric Viewer/Build/RLS membership, SQL object grants, Entra app-role assignments, secret validity and current provider balances were **not freshly tested**. Their presence in code or historical receipts is not relabelled as a current proof.

## Compare course code with deployment

The course pin includes source that is newer than some running images. Follow the pinned code to learn responsibilities; use this snapshot for deployed revision facts. Do not say all Azure components run the course commit. Main portal b5cb9e41 and staged 2d00f3ec are explicitly different; worker execution a1ad5fb0 is different again. Image digests above are authoritative readback, while commit mappings are documented release provenance with the stated limits.

## Reproduce the audit safely

The sanitized `learn/data/azure-deployment-snapshot.json` stores management readback, timestamps and initial commands. Reads used `az resource list`, Container App/revision/job metadata, a named job execution, RBAC assignments/definitions and the Bot Service endpoint. Only selected non-secret environment fields (Teams URL/mode) were read; environment payloads, connection strings, passwords and secret values are absent. No new ticket, AI call, SQL/DAX query, deployment, restart or permission change occurred. AI spend: $0.

## Evidence sources

- [Saved delivery and evaluator qualification](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/docs/saved-delivery-live-confirmation.md)
- [Inspector release, tests and stage-view rollback](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/docs/behind-the-scenes.md)
- [Historical portal and ServiceNow comparison](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/docs/no-hardcoding-verification.json)
