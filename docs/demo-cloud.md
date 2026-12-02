# Cloud demo deployment

Status: signed-in replay acceptance passed; live disabled after a startup-only packaging failure. Branch `demo-cloud` starts at
`162e81b53d425106c9094e263fbc551ac6b6e2f1`. The one live UI attempt never submitted a worker. See the latest acceptance section below; earlier checkpoints are historical.

## Owner approval, 2026-12-02

Initial allow-listed account and $10/month resource-group budget notification:
`leelamounika14@gmail.com`. Resolve its object ID in the platform tenant before
deployment; authorization checks tenant and object ID, not a caller-supplied name.
The original document's Prasad references are not a second allowed login.

The owner additionally allows create-only ticket blobs under `demo-kit/inputs/`
in the runner's existing container, enforced with a role assignment condition.
No overwrite, delete or other prefix. Payload contains ticket text, optional
screenshot and an immutable run-configuration reference only. A complete catalog
bundle is not a ticket-input payload. Separate immutable configuration from it.
If path conditions cannot enforce this, the approved fallback is a dedicated
`dia-inputs` container, with the same create-only restriction.

## Existing resources (read back before creation)

| Resource | Existing name / location |
|---|---|
| Resource group | rg-dia-platform |
| Container Apps environment | cae-dia-platform / South Central US / Consumption |
| Worker | job-dia-worker / same environment |
| Registry | ghcr.io/bcsnpc/data-investigation-agent |
| Storage | diaplatformd5dd7d65 / East US / captures container |
| Key Vault | kv-dia-d5dd7d65 / East US |
| PostgreSQL | pg-dia-d5dd7d65 / South Central US |

Pinned engine remains `dia-demo-2026-12d`, digest
`sha256:a38bbe90efc6a0f07a462122017613e1897a17429ab4455b8867486bb1a9bebc`.
The fallback and frozen R27/HealthNet images are untouched.

## Cost estimate, recorded before resource creation

Azure Retail Prices API read on 2026-12-02 for South Central US reports active
CPU $0.000024/vCPU-second and memory $0.000003/GiB-second. At 0.25 vCPU and
0.5 GiB, web compute is $0.027/hour, or **$0.216 per eight-hour demo day** before
free grants. Scale-to-zero idle compute is $0. Twenty such days cost $4.32;
continuous 730-hour activity would cost $19.71, so $10 is an alert, not a hard
spending cap. Requests are $0.40/million before the shared free allowance.
Existing environment is Consumption; no new dedicated environment is proposed.
Existing storage/database/vault are reused; incremental storage and logs depend
on volume and are not assumed free. Model and worker execution costs remain
separate, under the existing demo admission stop at $35 and protected funds.

Sources: [Azure pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/),
[Retail Prices API](https://prices.azure.com/api/retail/prices).

## Permission plan (not yet assigned)

- New identity: only worker start and execution/status reads at the worker resource.
- Capture reader: blob reads at the existing capture container, condition-limited
  to the required runner captures; no listing beyond the approved path.
- Input creator: custom role containing only `blobs/add/action`, at the capture
  container with a condition for `demo-kit/inputs/*`. Require the tagged-write
  suboperation so append operations cannot mutate existing inputs. Verify both
  denied overwrite/delete and out-of-prefix access before enabling launches.
- Secret reader: only individually named secrets actually required.
- PostgreSQL: operational history in `dia_web` only; no estate access.

Microsoft distinguishes [new block-blob creation from overwrite](https://learn.microsoft.com/en-us/rest/api/storageservices/put-blob).
Its [ABAC attributes](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-auth-abac-attributes)
also document that add/action alone includes append operations; do not claim
create-only isolation from a role name or an SDK overwrite flag alone.
Exact deployed role IDs, scopes, conditions and readbacks will be appended here.

## Resource creation history, 2026-12-02

The following checkpoint entries preserve the sequence of approvals. Current deployed status and runtime checks are at the end.

Managed identity `id-dia-demo-web`: client ID `782f9715-9fc5-42c3-973b-47c91ca572da`, principal `494c1d97-04de-47f9-a24c-7fd54ee9e06f`. Entra application `dia-demo-web`: application ID `222a5627-5b53-49d3-a28b-fdf7fbf0b87f`; single tenant. No client secret created yet.

Custom role `DIA Demo Worker Launcher` contains only `Microsoft.App/jobs/read`, `Microsoft.App/jobs/start/action`, `Microsoft.App/jobs/executions/read`. Assignment is scoped to `rg-dia-platform/providers/Microsoft.App/jobs/job-dia-worker`, never the group/subscription. Exact IDs are in [resource receipt](demo-cloud-resources.json). Storage, Key Vault and database grants have not been assigned. No Container App or live launch yet.

Owner identity readback: object `c22c5e9b-5005-4a48-af98-51d614e6021a` in tenant `aeb4d0a9-e637-4a7e-8efc-63cf0c3827df`, display name Leela Mounika Garaga. Historical imports remain labelled Prasad as explicitly requested; new cloud tickets use verified identity claims.

## Reply mailbox approval history (now approved and applied)

The unchanged worker receives ask-back replies through `demo_investigation_replies_v1` in `public.state_documents` (`scripts/investigator/demo_pause.py:send/wait`). The cloud document approves database writes only inside `dia_web`, so granting ordinary shared-state writes would exceed it. No such grant has been made.

Narrow proposal: grant the new web MI EXECUTE on one owner-defined function `dia_web.send_worker_reply`, which can INSERT only that fixed namespace, validates question key/text, is idempotent, refuses changed duplicate replies, and cannot UPDATE/DELETE or write budgets/estate data. The reviewed SQL proposal is `infra/demo-web/proposed-reply-mailbox.sql`; it is NOT applied. Revocation removes that function grant, leaving the existing engine/worker untouched. Cloud ask-back integration awaits this approval; all independent deployment work can continue.

Owner approved the restricted reply function on 2026-12-02; execution pending. Resource-group monthly budget `dia-demo-web-10` created at USD10 with actual80% and forecast100% notifications to leelamounika14@gmail.com. It covers existing resource-group charges too, and is an alert rather than an enforcement limit.

2026-12-02 native mailbox readback correction: the unchanged worker uses `dia_state.state_documents`, not `public.state_documents` as the proposal originally said. The approved restricted function targets only its `demo_investigation_replies_v1` namespace. No direct table write grant.

### Reply permission applied and checked (2026-12-02)

The new Entra-backed database role `id-dia-demo-web` maps to managed-identity object `494c1d97-04de-47f9-a24c-7fd54ee9e06f`. It is not an administrator, superuser, database creator or role creator. On the platform `investigator` database it has schema USAGE and SELECT/INSERT/UPDATE/DELETE on `dia_web.investigations`, plus EXECUTE on `dia_web.send_worker_reply(text,text)`. It has no direct INSERT/UPDATE/DELETE on the worker mailbox. No estate grant changed.

The function has a fixed `pg_catalog` search path and fully qualified mailbox table. Its namespace is fixed; the key, payload shape and text length are validated. A duplicate identical reply succeeds; changing a saved reply fails. Role-scoped probes passed for new and identical replies, and refused changed, null and extra-field replies; the whole probe transaction was rolled back. These are database permission tests using owner `SET LOCAL ROLE`, not a claim of a completed managed-identity network login.

Readbacks: `demo-cloud-postgres-grants.json`, `demo-cloud-reply-check.json`. Revoke EXECUTE on that function from the web role; revoke table grants and schema usage before dropping the web role. The teardown script performs these before removing the web identity, preserving the history schema unless `-DropHistory` is explicitly supplied.

Qualification checkpoint: the earlier source passed all eight image shards, but the full suite had one platform-layer placement failure (6,332 passed, 61 skipped). The new provider transport modules were moved into the existing adapter package, preserving the literal-scan rule. Focused placement/transport/launcher/reply tests now pass; final full qualification remains pending.

### Storage assignments installed (2026-12-02)

`DIA Demo Input Creator` has only `Microsoft.Storage/storageAccounts/blobServices/containers/blobs/add/action`. Its assignment is scoped to the existing captures container and requires both `Blob.Write.WithTagHeaders` and the resource path `demo-kit/inputs/*`. This suboperation identifies create-capable Put Blob/Put Block List/Copy operations, excluding Append Block; the adapter uses Put Blob without tag-write permission. Overwrite (`write`) and delete are absent. Exact role IDs, scope and condition are in `demo-cloud-resources.json`. ARM accepted the condition; actual managed-identity allowed/denied data-plane probes are still pending, so create-only enforcement is not yet claimed proven.

`DIA Demo Capture Reader` has only blobs/read at that same container scope. Its condition permits GET only on `demo-kit/runner/*`, and List only with a requested prefix under `demo-kit/runner/`. No other captures or input reads were granted to the web identity.

The operation distinction follows [Microsoft?s storage ABAC actions and suboperations](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-auth-abac-attributes). No general blob write, tag-write or delete role was assigned.

Budget/status read access (same approved platform database): SELECT only on dia_state.state_schema_versions, state_accounts, state_reservations, state_documents, state_usage and state_read_allocations, with schema USAGE. This supports existing shared-budget checks and status reads; no ledger mutation is granted. Exact table grants are read back in demo-cloud-postgres-grants.json, and teardown revokes them.

`dia_web.run_control` stores only the active application admission and small worker execution references (1 MiB bound for ticket text and UI conversation metadata only), with the same web-role SELECT/INSERT/UPDATE/DELETE scope. Its unique admission row prevents another app instance or restart from admitting a duplicate; ambiguous submissions remain held for reconciliation. No budget reservations or counters are stored or changed here. No live claim has been created.

Qualification at `07395ca9`: **6,350 passed, 61 skipped**, all **8/8** image shards passed (workflow 46829889575). Later web composition and packaging changes require a fresh final qualification. Web staging explicitly refuses engine implementation modules; its image contains only the facade, existing launcher/capture readers and common validation/budget helpers. It has no model-provider key or client execution path.

Authentication deployment note: Container Apps Easy Auth validates the single-tenant session and strips externally supplied identity headers. The web facade then checks tenant and owner object ID from that platform-authenticated principal. No token store, delegated user tokens or additional storage grants are used. Local/default identity parsing still refuses unsigned headers. Reference: https://learn.microsoft.com/en-us/azure/container-apps/authentication#access-user-claims-in-application-code . Regression tests cover wrong tenant, unlisted account, wrong provider and missing claims.

Runtime proof from the deployed non-root web container: managed identity job GET and private manifest read passed; PostgreSQL authenticated as id-dia-demo-web, all three direct shared-mailbox write privileges false, restricted function execute true. New and identical reply calls passed inside a rolled-back transaction. A new ticket-only input blob succeeded and a duplicate PUT was refused HTTP403. See demo-cloud-runtime-permissions.json. No model calls or estate reads. History import:138 terminal cases (45 live,93 replay),138 unique IDs;146 private JSON objects uploaded with Content-MD5 readback.

## Current deployment and acceptance

URL: https://dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/

The Container App is deployed in the existing Consumption environment: 0.25 vCPU, 0.5 GiB, minimum zero and maximum one replica, non-root, HTTPS only. Live submissions remain disabled while signed-in acceptance is pending. The new sign-in app has a client secret stored only in Key Vault, with the managed identity's Secrets User grant scoped to that secret alone. Its expiry is 2027-01-01T07:43:28Z. Exact secret URI (not value), scope and current web image digest are in demo-cloud-resources.json.

Anonymous page requests redirect (302), anonymous API requests return401, health returns only readiness, and an externally supplied fake owner principal header was refused401. Local browser navigation/reply tests passed20/20. Full suite and all eight shards are being rerun; signed-in cloud four replays and one Coastal live run remain pending owner sign-in. No live ticket or model call has been admitted by this task.

The restricted function approval is applied, including a real managed-identity network check, as recorded above. Earlier pending entries are historical. The owner-run teardown script also removes the new sign-in secret by soft deletion only and has not been executed.

Latest web image is pinned to `sha256:89083ab2464406d407d220b2f16f8c19966b71f7cf738d85984c13f1e51b7c19` (source `8dc166b5`). ARM readback reports Succeeded. HTTPS checks again returned page302, session401 and minimal health200. App settings have one Key Vault secret reference and no inline secret value; the sole environment setting is the non-secret deployment configuration. This is a settings check, not a claim of an exhaustive image-layer/log secret scan.

Additional bounded checks found zero credential-pattern matches in the69-file curated web build context and the latest100 web console log records. Receipts: `demo-cloud-web-context-check.json` and `demo-cloud-log-check.json`. These checks do not establish an exhaustive scan of downloaded image layers or older logs.

Local backup acceptance: all four qualified replays preserve their exact saved result, with no JavaScript errors; the separate ticket-6 check preserves BLANK in the selected scope instead of substituting the record-level4. These checks used no AI calls or estate reads. Receipt and screenshots: `.local/demo-kit/cloud-deploy/local-backup/`. Latest source passed all eight image shards and the full suite: **6,360 passed, 61 skipped**, workflow46837927306 (source8dc166b5). Signed-in cloud acceptance remains pending: Edge is still on Microsoft sign-in. Live admission remains disabled.

## Signed-in acceptance and startup repair, 2026-12-02

Microsoft sign-in succeeded as Leela Mounika Garaga. The four cloud UI replays returned the expected saved verdicts: original quantity Deviation (7,661 / 8,765 / 1,104); absent record As designed (0); screenshot record As designed (17); HealthNet Collections As designed (1,939.26). All showed Replay. The first lineage drawer opened with captured values and DAX links. Shared-history search worked, and the HealthNet replay reopened by its deep link after a web deployment restart without a new investigation. Receipt: `demo-cloud-replay-checks.json`; drawer screenshot: `.local/demo-kit/cloud-deploy/ui-screens/replay-8765-drawer.png`.

The one Coastal live UI attempt is `37e5e4ec49a14968bd97ec8fd88dd8ef`. It asked which Inventory Health report; the documented e1b8e1 choice was selected, and it waited for Send answer. Preparation then failed because the curated web image omitted a lazy dependency, `investigator.adapters.blob_artifacts`. The exact failing step was `prepare -> rebind_capture -> runner_blobs.declaration`. A dry reproduction inside the deployed container confirmed it fails before input upload, runner configuration creation or job submission. No native execution reference exists. This is an environmental startup failure, not an investigation answer or a successful live rehearsal. The UI presented Unresolved without a finding; that must not be mistaken for DIA's conclusion.

The package includes the missing adapter in source `ae4bc7c5`, with an isolated staged-context regression and a network-disabled image self-test that invokes the lazy validation. The repaired web digest is `sha256:9b9daaeb2f24af1ecccd1bb19f20991a0491bf9c06df2d4306ff2ca70786f6cb`; it is deployed healthy with live disabled. The same recorded request passes dry preparation inside Azure with input upload and job start mocked. Engine decisions, engine image, prompts and estate data are unchanged. All eight shards passed; final full-suite workflow46914210665 is pending.

The failed attempt's durable admission claim was released after checking the pre-submission failure. It made zero AI calls and zero estate queries, cost $0, and leaves demo spend $28.905269 ($6.094731 below the35 stop; $8 protection retained). No retry was submitted. Azure's job-execution listing independently returned502 on repeated read-only checks; that does not establish a worker failure. Full live acceptance, progress streaming during an investigation, and live verdict/time/cost remain unproved. Receipt: `demo-cloud-live-rehearsal.json`.

### Follow-up launch check, 2026-12-02
The repaired image passed full CI 46914210665 and all eight image shards. The owner-approved startup replacement (case 5cd1cf52) then stopped before any ARM job start: `RUNNER_FIXED_AZURE_CLI_REQUIRED`. The inherited Windows Python CLI path fails the existing Linux path validation. The cloud adapter now uses the fixed `az` command marker, intercepted in-process by managed identity; it never invokes a CLI or changes the worker. A regression test preserves the original laptop config.

The unchanged demo admission also reads executions of `job-dia-graph-scan`. Its current web grant is scoped to `job-dia-worker` only. A proposal for `Microsoft.App/jobs/executions/read` on that graph job alone awaits owner approval; no role was added. The adapter supports only those two exact job names in the same subscription/resource group, refuses incomplete lists and never bypasses competing-run checks. 44 mocked cloud tests pass; new full qualification pending.

Live admission is disabled pending this gate. Both startup failures are environmental, not findings; no Azure worker or AI call ran. Latest attempt cost $0, shared demo spend remains $28.905269, protected funds unchanged. Its hash-chained log and zero-cost receipt were saved locally; its prelaunch admission claim was released after confirming no execution reference. Report selection correctly required Send answer. No additional ticket submitted.


Owner approval section 8, 2026-12-02: web identity id-dia-demo-web may list/read executions of job-dia-graph-scan only, without start/stop/update or other job access. Applied custom DIA Demo Graph Execution Reader (69aa22cf-95de-548a-9153-7410d8c7cef3), only Microsoft.App/jobs/executions/read, assignment dd8cdc42-155f-58a9-ad62-5c311cb5acf7 at the exact graph job. Before: no graph-job assignment; after: exact scope/actions read back. See docs/demo-cloud-resources.json. Teardown consumes that receipt and removes this assignment/role; no worker or estate permission changed.

The previous pending proposal is superseded by this explicit approval. Revoke: delete receipt assignment dd8cdc42-155f-58a9-ad62-5c311cb5acf7, then custom role69aa22cf-95de-548a-9153-7410d8c7cef3. The existing receipt-driven teardown includes both; it has not run.

Complete dry launch on web96c23043 passed: real managed-identity job definition and both execution lists, unchanged runner validation, file template construction, mocked input PUT and start POST. No worker/AI call. See demo-cloud-launch-preflight.json.

### Current status, 2026-12-02
The pending startup-gate paragraphs above are historical. Live mode is enabled. The unchanged worker completed Coastal case f502e457: persisted status COMPLETED, verdict Deviation, 315.019 seconds, 9 queries, AI $0.990320; owner confirmed the result was good. No second investigation was submitted. The later owner-submitted ticket8 completed As designed, 140.068 seconds, 2 queries, AI $0.528484. Its saved capture proves the full ratio explanation was correct; the web display correction is documented in demo-ratio-display-fix.md. Both earlier startup failures remain separately recorded.


## HealthNet manual questions ? 2 December 2026

Owner-approved manifest-only enablement adds six HealthNet manual templates (HNM-01?06). The cloud already installed HealthNet but accepted only three historic graded texts. Its legacy `already_graded_texts` key is an exact-text admission list; the six additions are **unrun owner-authorized manual questions**, explicitly distinguished by `manual_demo_authorization`, not historical scores. No sealed answer is published. Only ticket text goes to the portal; independent expectations and aggregate proofs stay in the documentation.

Use **Use an example ? HealthNet manual:** or paste the exact text from [the ticket guide](demo-healthnet-tickets.md). The existing UI routes exact template text to HealthNet; arbitrary edited text still falls back to Practice. No new report/estate auto-detection is claimed. Web and worker images, catalog, runner blueprint, grants, account allow-list and all caps are unchanged. Two focused admission-budget tests passed. Manifest upload was immutable and SHA-256 verified; deployed reference/image readback and readiness are in [the deployment receipt](demo-healthnet-cloud.json). No DIA or model call was made. Rollback: restore the prior manifest reference recorded in that receipt in `DIA_WEB_SETTINGS`; do not change any image or permission.

## 2026-12-02: estate selection before report clarification

The portal previously matched exact template text and otherwise silently selected
Practice. A HealthNet question with different whitespace could therefore receive
Practice report choices. The portal now resolves normalized saved-template text
or an unambiguous installed estate ID/name. If neither establishes an estate, it
requires an explicit estate selection before submitting; there is no multi-estate
default. A conflicting explicit selection is refused locally. Session metadata
exposes only installed estate IDs and display names, never connector settings.
The selector also supports estate names not mentioned in a question.

This is portal routing only. Worker images, prompts, evaluator, estate access,
budgets and HealthNet's approved-text admission boundary are unchanged. Whitespace
and case variants of a registered template submit its original registered text;
new substantive wording is routed to the right estate but remains subject to
existing server admission checks. No existing case is moved or resubmitted.

Validation: 11 offline routing assertions, 44 mocked cloud tests, and headless
Edge checks for HealthNet inference, ambiguity before submission, and explicit
selection. Browser submissions were intercepted; zero DIA/model/estate calls.
Screenshot: `.local/demo-kit/estate-routing/estate-selection.png`.

Routing release: all 116 demo tests passed; web-only CI 46960501987 passed, including image self-test with network disabled. Azure revision `dia-demo-web--0000012` is ready and health returned 200. See `docs/demo-estate-routing.json`. Existing misrouted cases are preserved, not migrated or resubmitted. The previously diagnosed stale platform-cost observation is a separate launch prerequisite and was not bypassed by this change.

## 2026-12-02: investigation history and owner Stop action

History sorts by parsed start timestamp descending, with missing dates last and
ID as a deterministic tie-breaker. This is the recorded investigation start
(timestamp shown in full local time), not a fabricated worker-start timestamp.
Search matches title, ticket text, DIA ID (including DIA- prefix), estate and
requester; LIKE wildcards remain escaped and inputs parameterized. Status has its
own column/filter; a failed launch is not hidden behind an Unresolved verdict.
Search updates after typing, filters apply immediately, Clear resets them, and
an empty result has explicit wording. The visible list refreshes every15seconds
when the filters are not being edited.

A read-only run-status banner maps the durable admission attempt to its UI case.
It distinguishes Running, Waiting and Needs attention and links directly to the
case. Readback found the held claim belongs to failed HealthNet case b9caaf0c;
this is reconciliation required, not evidence of a running worker. No claim was
silently released by these display changes.

Owner's request to stop runs is implemented as authenticated POST /stop with a
confirmation body. It targets only the recorded execution of job-dia-worker.
The durable stop intent precedes the ARM POST; duplicate requests do not resend
it. An uncertain response remains Stopping, with no automatic POST retry or
claim release. Only a terminal Azure readback releases that exact admission.
A run that finishes naturally after the request is labelled Ended, not claimed
as killed. A pre-worker clarification can be stopped without Azure. Missing
execution references require reconciliation rather than guessing. Captures,
incurred costs and uncertain reservations remain retained/charged; this code
never modifies the budget ledger. A server restart retains the stop intent.

Permission: custom role DIA Demo Specific Execution Stopper, role ID
8b914a1a-794e-5fa6-8bd4-874a955b0264, contains only
Microsoft.App/jobs/stop/execution/action. Assignment
6be6b3f1-6601-5caf-bd21-62f72df00751 binds id-dia-demo-web at the exact
job-dia-worker resource. No job-wide stop or graph-job permission was added.
Role and assignment were read back. Existing receipt-driven teardown removes
this assignment then role; see demo-cloud-resources.json. No actual execution
was stopped during verification.

The transport uses Microsoft's named-execution endpoint:
https://learn.microsoft.com/en-us/rest/api/resource-manager/containerapps/jobs/stop-execution?view=rest-resource-manager-containerapps-2025-07-01
Screenshots from mocked Edge: .local/demo-kit/history-stop/history.png and
stopping.png. No AI calls or live test tickets.

Release evidence:126 demo tests passed,then56 focused cloud tests passed after two additional coverage tests. Mocked Edge passed history ordering/search/clear and named Stop with pending confirmation. Web image CI46963058484 passed (network-disabled self-test). Azure revision dia-demo-web--0000013 is ready. Engine/worker image unchanged. No live stop was exercised; the named-execution transport is mock-tested and its scoped role is read back. See demo-history-stop-release.json.


### Failed-launch lock repair — 2 December 2026
The failed HealthNet launch retained admission although its stale platform-cost observation refused submission before any Azure start. Reconciled only that exact admission after checking FAILED status and absence of an execution reference; original history and charges remain. Fresh native December platform cost was $0.0026398384 (rounded up to 2,640 microdollars). Published a hash-verified manifest changing only the platform cost observations; images, limits and permissions unchanged. Execution-list GET returned 502, recorded separately; this is not proof that all Azure jobs are idle. Existing launch concurrency checks remain mandatory.

Cloud admission now checks observation freshness before preparation; a stale check releases its pre-submission claim. Regression tests prove no prepare/start and no retained claim, while uncertain/restart claims remain protected. The UI explains failed launch reconciliation separately from the Stop run action available on a running investigation. No ticket, query or model call was made.

The managed-identity launcher now marks a start as attempted immediately before dispatch. Proven pre-start errors release only their own admission; errors after dispatch retain it for reconciliation. This also prevents an Azure execution-list GET failure from leaving a phantom running investigation. Web revision 0000015 is healthy; workflow 46965400076 passed. Worker images, original captures and charges remain unchanged.
Validation of the final repair: 131 demo tests passed; mocked Edge history/search/stop flow passed; no network/model calls from browser tests. Additional transport test verifies a start timeout is marked uncertain before dispatch.
### HealthNet startup argument failure - 2 December 2026

DIA-46fdbddf failed before Azure start: `BeforeStartError: FILE_BOOTSTRAP_ARGUMENT_BOUND`. Capture attempt `1803089134d8426c8ed89f3fa006d2ab` recorded SUBMIT BLOCK at 20:41:11 UTC. No execution reference exists; admission was already released by the pre-start fix. Ledger delta was zero (445,940,286 microdollars before and after); round spend remains 30,424,073 microdollars. No resubmission was made.

The generated descriptor bootstrap exceeded the Linux per-argument bound. The web launcher now transports oversized bootstrap bytes compressed in 60,000-character environment chunks and verifies SHA-256 before executing exactly those bytes. The command and each environment value remain below 120,000 bytes. A 4 MB raw / 1 MB encoded bootstrap bound remains; no input, permissions, engine logic or worker image changes. Tests execute a large synthetic bootstrap, verify the same output, and refuse corrupted bytes. This is a transport fix, not a new investigation path.

New startup failures are labelled Failed to start, other runtime failures Run failed; neither is an Unresolved business verdict. Original failed captures remain intact. Tests and deployment use no tickets or AI calls.
Rollout: workflow46966755740 passed; source cc275a8e, web digest840903dd, revision0000016 ready and health200. Admission claims0 at readback. Final132 demo tests pass; exact saved HealthNet blueprint roundtrip in docs/demo-healthnet-bootstrap-proof.json. No ticket was retried.
### Denial run tracking recovery and visible controls - 2 December 2026

DIA-65c78cc3 started native execution job-dia-worker-9o5gptt at 20:56:18 UTC. Its first poll returned Unknown with no endTime. The harness treated that as terminal, requested a not-yet-published outcome and received CLOUD_HTTP_404. The worker continued and Succeeded at 21:01:26 UTC. Recovered the sealed saved outcome using read-only capture access, without resubmission: As designed, 3 queries, 266.873 seconds reported investigation duration, $0.888030. Initial 28,100/232,873 versus final 6,615/231,438; model and warehouse agree. Source/freshness remains unestablished. The earlier web delta of zero was a premature observation, not the final charge.

History now reflects the recovered completion; the exact admission was released only after native Succeeded and the saved outcome were verified. Original failed tracking capture remains retained. The web-only adapter treats every nonterminal Azure state (including Unknown) as still running for polling; only explicit terminal states permit an outcome fetch. Failed tracking with a recorded native reference reconnects on reopen, never resubmits.

A sticky action bar contains Stop investigation, Check status and Retry investigation. Stop can address a recorded active worker even when UI tracking says FAILED. Retry opens a prefilled form for review; it never submits automatically and stays disabled while any admission is held or status is unknown. Existing admission and budget guards remain authoritative. The blocking banner also offers Check status and Stop. Disabled controls remain visible with an explanation. Engine, worker image, permissions and budget limits unchanged.

Offline tests cover Unknown state, failed tracking reconnect, stopping an active native worker behind a FAILED UI row, terminal claim release, and the existing uncertain-stop protections. Mocked Edge checks show running/Stopping controls and completed retry with original text/estate; retry produces zero submit calls. Screenshots: .local/demo-kit/history-stop/stopping.png and retry-controls.png.

Run controls rollout: source b86ce26e, web digest b4225133, workflow46970777089 passed; revision0000017 ready/health200, admission claims0. Final136 demo tests and mocked Edge Stop/Check/Retry passed. No ticket was resubmitted. Receipt: docs/demo-run-controls-release.json.
