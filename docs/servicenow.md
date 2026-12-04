# ServiceNow channel

## Current status - 3 December 2026

Live acceptance is complete. The final connector is deployed and healthy; no further live acceptance calls are planned. Historical checkpoints below describe earlier states and are superseded by this section.

Instance: https://dev463539.service-now.com, **Brazil**, native build `glide-brazil-08-25-2026__patch1-hotfix1-10-10-2026`. The channel uses the existing DIA API. Report-based routing supports the enabled Practice and HealthNet installations; see the deployment status below. Engine, prompts, evaluator, worker image and Teams image are unchanged.

### HealthNet admission wording incident (3 December, diagnosed 4 December UTC)

The owner's Admissions-versus-Visits submission created portal case `fdb38077bd8549b3a7e0a4397dc050a9`, but admission refused it before a worker started. Readback shows `FAILED / ADMISSION_REFUSED`, no attempts and no admission receipt. A read-only evaluation of the installed admission checks returned `ONLY_ALREADY_GRADED_TICKETS`; routing correctly selected HealthNet. The historical configuration key is an exact-text manual-demo allow-list, not proof that these manual questions were previously graded. ServiceNow prepended the short title, and the suggested description quoted the visual title. That text was different from the existing approved entry. No AI or estate query ran for this refusal.

The configuration repair adds only the owner's authorized description and title-plus-description renderings to that list (9 to 11 entries). Their SHA-256 values are `32759cef395573b93f9414dd9a06df824f3c740a0baf5cdf4d9123a4d7b008d8` and `057642a4bc1c9270ef28e2296a5cc5cebc6153538f01ec26cd7c29c1e26b80b5`; the latter matches the retained request. There is no fuzzy matching, unrestricted HealthNet admission, engine change or expectation injection. Other wording can still require owner approval.

The web reporting mixin retains the failed case ID for known initial admission refusals and stores a safe, allow-listed explanation. It neither bypasses admission nor catches unknown errors as zero-cost refusals. ServiceNow retrieves that result, links the retained investigation, avoids saying investigation started, and settles its reservation at zero only with an explicit known refusal and `worker_started=false`. Unknown failures and resumed attempts preserve the uncertainty hold. The original incident is not automatically rerun.

Runtime source: `9709c70a`. Focused contracts: 75 passed. Saved-capture content checks: 208 passed, $0. Image build/publish: `47250121555`. Full-suite/eight-shard qualification: `47250419654` (rollout results recorded below). Worker image, permissions, shared $70 demo stop, $8 protection and connector $8 stop/$10 cap are unchanged.

Staging caught a preparation-script error: reusing a routing probe's mutated in-memory estate map carried its temporary `enabled=true` into the first manifest. The validator rejected startup on zero-traffic revision `admission-report-1203`; main traffic stayed on `report-routing-1203`. The script was corrected to reparse original hash-verified blob bytes. Replacement manifest `db32c0569440259439e9d9852bbc2d6b3bb6ad993b478324e5d9182fd88a8cc2` preserves all original fields except the two authorized text entries. This failed staging revision is included in teardown.

Rollout completed: main portal 100% on `dia-demo-web--admission-report-1203b`, web digest `sha256:59ba4e831358b240f8293a089a10d40a7864498cde60e4612cd0da222925c861`; connector latest-ready `dia-servicenow-connector--admission-report-1203`, digest `sha256:9e1205ef48bc767348829b28d12bf37b2cee45e343afbabb54f2eb5258e72764`. Connector health is 200, ready and processing enabled. Full qualification: **6,392 passed, 62 skipped; eight shards passed**. Authenticated staging and main sessions, saved Coastal case, HealthNet route and service-identity access passed. Labelled $0 replays completed: staging `2ecad2be29ee471ca34c29a6c1871ab3`, main `0c01aeabaffc4694812607dadf11aa89`. Teams' `staging` label remains on `teams-budget70`; its app/config/identity are untouched. Screenshots: `.local/servicenow/screens/admission-*.png`.

The deployed image's real **read-only** `Budget.admit` passed the exact failed request (matched by SHA-256), with 110,649,409 microdollars of shared headroom; round usage was 39,350,591 microdollars against the owner-approved $70 stop. An offline composition check inside the image used the real DemoService with a refusing mock runner and proved failed-ID retention without starting a worker. No end-to-end paid HealthNet investigation was run by this repair.

The original connector incident `816bb3f793389310adc736befaba10eb` was reconciled to retained portal case `fdb38077bd8549b3a7e0a4397dc050a9`; its held $4 reservation was settled at $0 after request-hash, failure-state and no-attempt readbacks. Its attention state and original journals were preserved; no duplicate submission or journal write occurred. To retest, the owner can create a new DIA-group incident using the same approved title and description. Other wording still requires admission to the HealthNet manual-demo list.

Immediate portal rollback (preserves the separate Teams staging label):
```powershell
az containerapp ingress traffic set -n dia-demo-web -g rg-dia-platform --revision-weight dia-demo-web--report-routing-1203=100 dia-demo-web--admission-report-1203b=0
```
Connector rollback image: `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-connector@sha256:1bd4a9194c60f280f931acc805fb0e925727aa13d57ee8c57fea9752118c472d`. Use an image-only new revision; do not replace settings or permissions. Earlier deployment sections below are historical.

### Using it

Create an incident with your question in Short description/Description, caller System Administrator (the approved email `leelamounika14@gmail.com`), and the DIA Data Investigation assignment group, ID `5fa6e32f93381310adc736befaba109b`. The native group label contains an en dash. Do not assign it to the separate Data Engineering handoff group initially. Replies must be customer-visible comments from the incident caller. A numbered report choice or free text follows the existing DIA reply path.

For a matching saved ticket, the connector offers **Show saved answer** or **Run live**. It never silently substitutes a replay. If a saved run has no recorded date, the label says "unknown date" rather than inventing one. Production uses OAuth as `dia.integration`, never the admin password. Auto-resolution is off.

### Acceptance results

| Incident | Check | Result | Elapsed | New AI cost |
|---|---|---|---:|---:|
| INC0010003 | Ambiguous Inventory Health; caller answered 1 | Finished, Unresolved; customer comment and engineer note, Data Engineering, In Progress | 352.1 s | $1.161252 |
| INC0010005 | Coastal 308 versus 262; caller chose Run live, then report 2 | Deviation: Gold duplicates two movements, adding 46; customer comment and engineer note, Data Engineering, In Progress | 223.8 s | $0.844087 |
| INC0010006 | Explicit Show saved answer | Labelled 7,661 to 8,765 saved answer; same existing replay case, no new investigation | Saved result | $0 |
| INC0010004 | Caller outside allow-list | Refusal comment, Platform handoff; no investigation | N/A | $0 |

**Total new AI spend: $2.005339**, below the $8 stop/$10 acceptance cap. Own-schema reservation readback has zero unsettled reservations. The connector reserves $4 conservatively before a live admission. Neither guard nor cap was increased. Missing cost continues to keep its reservation held.

Both live incidents posted a started note and one progress note (within the three-note limit), then final journals. The caller identity and portal links were preserved. The Coastal result has six read-only queries; its displayed engine time is 183.7406 seconds while API elapsed is 223.8 seconds. The ask-back result has eight queries. INC0010003 selected the 0fd86f report; its DAX returned HTTP401 and its answer stayed Unresolved. That is an engine/access outcome, not a claim of a correct resolved answer. No permission or engine change was made to improve it.

Negative checks: invalid HMAC HTTP401; unrelated incidents/attachments refused; forbidden write fields/routes refused; arbitrary Table API403. Final queue audit found 10 events and zero integration-user events, despite DIA's own journals and routing updates. All three admitted incidents are complete; replay has no budget reservation.

### Deployment and verification

Main portal: https://dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io

Main revision is `dia-demo-web--servicenow-cost-1203` at 100%. Original rollback: `dia-demo-web--portal-budget70`. Teams `staging` label/revision remains unchanged. The independent `servicenow-staging` label/callback is retained for future staging; teardown removes that exact callback. Web image digest: `sha256:c57bb4318fbbd7464f87e7ce18103b9af3ff4c19151f4ea7772f0913b92722be`.

Staging and main Microsoft sign-in, allow-list, saved investigation, replay, actual connector service access and existing Teams managed-identity checks passed before/after promotion. Two attempted promotions were immediately rolled back: a browser check raced sign-in redirection, and one service replay returned HTTP500. Three subsequent staging repeats and sequential main checks passed. The transient HTTP500 root cause remains unverified.

The first ask-back resume hit `RUNNER_PLATFORM_COST_OBSERVATION_STALE` before any worker attempt or AI call. A real Azure cost read, immutable manifest hash verification and staged cost-only revision refreshed the observation without changing the $20 Azure limit. The same case resumed; the original failure/handoff notes remain. Cost observations expire after 24 hours; never alter only a timestamp.

Connector: https://dia-servicenow-connector.ashymoss-7544b38a.southcentralus.azurecontainerapps.io, Consumption 0.25 CPU/0.5 GiB, min0/max1. Native outbound processing and the minute wake-up schedule are enabled. Repository configuration defaults remain disabled for safe provisioning.

Generic connector fixes found during acceptance: normalize whitespace between short description and description before exact saved-answer lookup; tolerate a missing saved-run date; read actual provider/conversation microdollar cost from the API result. The last issue initially omitted the journal cost and safely retained both $4 reservations. The recorded API amounts were verified against completed cases, settled through the connector's own Store, and appended as explicit cost-readback notes without rerunning either case. The renderer now includes that amount automatically.

Validation: 60 focused tests; 208 saved captures passed content checks with zero model calls or estate reads. Full repository suite and all eight shards passed at `27886f3a` in workflow47238807561; connector image published in47238811539. Direct job readbacks were used when GitHub's aggregate jobs endpoint returned502. Full-suite job144726853247 completed successfully at01:03:16 UTC on4 December (19:03 CT on3 December).

Final connector revision: `dia-servicenow-connector--actual-cost-1203`; image `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-connector@sha256:6edd5489fcdadf83b867f3efdd3d7592ea038381b81494fb3a24eb1365e4237d`. Azure readiness is Succeeded/ready, health200, processing enabled. This final update changes only the connector image; configuration, identity, portal traffic and all other apps are unchanged. Deployment receipt: `.local/servicenow/final-connector-deployment.json`.

Inside that deployed image, the connector's own managed identity fetched both completed acceptance results and its renderer preserved their verdicts and exact recorded costs (1.161252 and0.844087). This used saved results only: no new ticket, engine invocation or AI call. Final portal traffic readback remains ServiceNow cost revision100%, Teams staging0%.

Screenshots: `.local/servicenow/screens/` contains incident activity for saved answer, started, progress, ask-back and final; `.local/servicenow/pw-screens/` contains setup/save readbacks and portal checks. Private receipts and actual API results are in `.local/servicenow/`; no secrets or plaintext credentials are committed.

Owner action: rotate the OAuth client secret that was exposed in chat, then store its replacement through the hidden-prompt helper. Setup did not disable MFA or grant itil/admin to the machine user. See `docs/owner-actions.md`. Teardown is prepared, tested offline and **not executed**. No merge.

## Historical checkpoint ? 3 December 2026, evening

- Owner-approved `servicenow-staging` Microsoft callback added and read back. No roles, scopes or credentials changed. Main `dia-demo-web--portal-budget70` remains at 100%; Teams `dia-demo-web--teams-budget70`, label `staging`, remains at 0%. No new web revision has been deployed.
- Playwright Edge uses the dedicated `C:/temp/pw-servicenow` profile and classic ServiceNow pages. Admin credentials are fetched in memory from Key Vault, never printed. Temporary session elevation is used for ACL setup only.
- Scoped OAuth positive and negative probes pass: DIA-group incident GET/PATCH 200; outside incident GET/PATCH 404; arbitrary Table API 403; forbidden fields/routing 400; DELETE 405; allowed attachment 200 and outside attachment 404. The actual Python Snow transport also passes without an explicit token scope.
- A native journal readback caught HTTP 200 without a saved work note. Corrected the task-owned PATCH operation to use `setJournalEntry()` rather than `setValue()` for journal fields. Repeated OAuth checks and native `sys_journal_field` readback now confirm persistence. Earlier HTTP-only update receipts do not prove journal delivery.
- Machine user retains only the custom role and its automatic platform prerequisite: no `itil`, admin, MFA change or broad incident role. General Table API scope mappings and the experimental machine policy/control are inactive. Dedicated REST operations explicitly check the machine user, custom role, incident group and field ACLs, with four writable fields only.
- Native setup artifacts and IDs are in `infra/servicenow/`. The historical machine-boundary script is retained inactive; do not use it as the production route. Nine scoped ACLs and nine bindings are registered. API path: `/api/global/dia_channel/incidents/{id}`.
- CI `47227391430` passed build, full suite and all eight shards at `c4c4a747`. Additional staging changes are undergoing qualification; focused channel and staging authentication tests currently pass 50/50. The 208 saved-file rendering replay was repeated successfully with zero model calls and estate reads.
- Production API port, existing-saved-run handling and authenticated scheduled wakeup are implemented offline. Runtime composition is being qualified. Database migration, new connector identity, signed ServiceNow outbound rules, deployment and live acceptance are not complete. Integration remains disabled; no AI calls or estate reads: **$0 investigation spend**.

### Separate staging callback and rollback

Approved application object: `03428b24-8839-4b26-b799-5684e694d874`.

Exact added URI: `https://dia-demo-web---servicenow-staging.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/.auth/login/aad/callback`.

Keep this only while the separate staging label is in use. Teardown removes this exact URI while preserving all other callbacks. Current rollback command (only use after an actual staged promotion):

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--portal-budget70=100 dia-demo-web--teams-budget70=0
```

No traffic switch has occurred. Before a future promotion, re-read and retain the complete traffic configuration, including the Teams label.

Journal API reference: [ServiceNow GlideRecord documentation](https://www.servicenow.com/docs/r/api-reference/server-api-reference/c_GlideRecordAPI.html). Screenshots and sanitized receipts: `.local/servicenow/pw-screens/`, `oauth-scoped-access.json`, `transport-probe.json`, `journal-readback.txt`, `staging-callback.json`.

The sections below retain the earlier setup history; this checkpoint supersedes their older pending OAuth and CI status.

The setup is on `servicenow-connector`, based on demo-kit `fa66fe01`. The offline channel is implemented against injected API/store/ServiceNow ports, with 25 focused tests passing (32 including build-context checks). Production ports, native setup and deployment are not complete. Five ServiceNow records were created, listed with readbacks and revoke steps in `infra/servicenow/created-objects.json`. No Azure changes, model calls or live tickets were run. Journal content checks passed on 208 saved-case files; these are artifacts, not a claim of 208 unique investigations. Full suite is still running; eight image shards have not yet been dispatched.

## Authentication diagnosis

See [the plan](servicenow-plan.md). Password representation checks passed without revealing the secret. The instance enforces MFA for inbound integrations and password-only REST returns 401. Admin browser access works; the account is active and not locked. MFA is unchanged. After the owner confirmed limited OAuth setup and restored the window, the property was saved and read back true. The DIA group, Machine/API-only user, custom non-elevated role and user-role binding were created. No password or incident ACLs were created. The platform automatically added `snc_required_script_writer_permission`; its native description says it is a prerequisite and grants no script-write access by itself. No contained roles were found on the custom role. This automatic role is recorded, not omitted from the access account.

Browser control then stopped on selecting **New Inbound Integration Experience**, because it could not verify the Windows browser URL. OAuth application creation, client-secret storage, ACLs and token tests remain pending. No security warning or policy was bypassed. The [vendor's noninteractive-user documentation](https://www.servicenow.com/docs/r/xanadu/platform-administration/user-administration/c_NonInteractiveSessions.html) describes Machine selecting web-service-only; the new user's native filtered-list readback independently confirmed that flag.

## Tonight's portal override

Owner permits a **config-only** ServiceNow caller addition, on a new 0%-traffic revision, subject to sign-in, allow-list, saved case, replay, Teams and connector checks before promotion. Hard stop: 3 December 2026 01:00 America/Chicago. No general authentication code change was approved by that override.

Native readback: main is `dia-demo-web--0000017`, weight 100, image `sha256:b4225133f5d8116a6fdb57272fd9a42d26cfa895c4628acbbbf2c610ce15711f`. Existing staging is `dia-demo-web--teams-budget70`, weight 0 with label `staging`, image `sha256:fb0783b042b73ec01f23943e20c2bf71b7e3eb887b78edf7510bee2a8f47f667`. Main has no `teams_service` entry; staging has a single principal/client entry. The staged verifier compares one exact principal and client ID and accepts no caller list. Adding a config key would be ignored; replacing the existing pair would break Teams. Therefore no new revision or traffic promotion is justified under config-only authorization. Main remains the rollback point, untouched.

Rollback command (only if a later authorized staging promotion occurs):

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--0000017=100
```

Do not move the current `staging` label casually: the Teams bot uses that URL. A future ServiceNow staging revision needs an isolated label and sign-in callback before testing.

## Channel behavior implemented offline

- Exact-byte HMAC-SHA256 verification; five-minute timestamp window; 32-KiB webhook bound; duplicate JSON keys refused; queue failure returns 503.
- Ignore integration-user updates, unrelated assignment events and replies from anyone other than the caller. Unique event queue and per-incident run mapping are required from the durable store.
- Caller email maps to an explicit allow-list. Submit carries the real caller name. Unlisted users are handed back without an investigation.
- Saved answer requires explicit `Show saved answer` or `Run live`; replay is labelled.
- At most three progress journals: target, first change, checks. Ask-back forwards the native question/choice IDs or caller free text.
- Final customer comment and engineer note reuse existing display templates. No own AI, SQL execution or engine logic. Route using configured groups; automatic resolution is off by default.
- Reserve a conservative $4 before each live run; spent plus outstanding reservations must fit the $8 stop within the $10 cap. Missing cost or uncertain submission never releases a reservation automatically.

## Still required before enabling

1. Finish browser setup with native readbacks: group/categories, Machine noninteractive user, dedicated role/ACLs, OAuth application, secrets stored directly in Key Vault, outbound HMAC message and async rules. Verify the grant without installing paid plugins. MFA remains on.
2. Positive/negative access tests, including unrelated incidents and attachments. Do not substitute broad admin/itil rights.
3. Durable API state and service identity support after the approved boundary, plus production transports, poller and reconciliation. The prototype deliberately has no enabled production launcher.
4. Native journal/state mappings, bounded image download and failure handling tested through the real transport.
5. Full suite/eight image shards, saved-capture content checks; replay and the two authorized live checks; portal/Teams checks and screenshots. Do not call offline state-machine tests live acceptance.

To pause a future deployment: set its recorded on/off property false, stop new admissions, reconcile existing cases and hand off unfinished ones. Do not delete journals or captures. Add users only through reviewed caller mappings; routing group IDs must be native readbacks. Teardown must remove only recorded objects created by this task, with the integration switch disabled first; no teardown has been run.

## Additional staging preparation (not deployed)

The separate application/managed identity is created and its own DIA.Invoke app-role assignment readied; IDs are in `infra/servicenow/azure-resources.json`. An initial Graph404 during identity propagation was retried successfully. It has no Key Vault, PostgreSQL, estate or worker grants yet. No existing identity was modified apart from the approved redirect URI.

The web overlay uses the exact live portal base digest (`20f249563d681d07ac9a27778bee97b16c95776218e94dac6ff60acd928e97c8`, source06e5a8b6), changing only service authentication and the additional staging hostname. It is not deployed. Teams keeps its separate existing revision. Service callers cannot read another caller's run, access Teams state, or stop workers. Browser shared history stays unchanged.

Three task-owned handoff groups, six incident category/subcategory choices, and the disabled endpoint properties are created and read back. No members or roles were added to these groups. `routing.json` contains their IDs and remains disabled. Native state3 is On Hold; state2 is In Progress; automatic resolution remains off.

Both owner decisions were approved and applied on 3 December 2026. The email-only guarded script changed admin `6816f79cc0a8016401c5a33be04be441` from `admin@example.com` to `leelamounika14@gmail.com`; native readback and screenshot confirm it. Password, roles and MFA were unchanged. Reversal: change only that record's email back to `admin@example.com` after confirming the current value is the approved address.

PostgreSQL role `dia-servicenow-connector` maps to managed-identity object `c3ca00ab-eb82-4ef9-8811-a947d7767f1d`. In database `investigator` it has CONNECT, USAGE on `dia_servicenow`, and SELECT/INSERT/UPDATE/DELETE on the five tables `ticks`, `events`, `incidents`, `effects`, `reservations`. The schema and tables remain owned by the provisioning owner. No runtime CREATE, superuser, role creation, database creation, replication, bypass-RLS or owner rights were granted. Effective privilege readback found zero outside-schema table privileges, zero outside-schema CREATE privileges, and zero executable outside-application security-definer functions. No `dia_web`, `dia_state` or estate grants were made. Receipt: `.local/servicenow/state-grant-readback.json`.

Removal after disabling both processing switches: `scripts/servicenow-teardown.ps1 -RemoveConnectorState -ProcessingDisabled`. It removes only the five recognized tables, the dedicated schema, CONNECT grant and identity role, without CASCADE; unknown objects or dependencies stop removal. It has not been executed. Connector deployment and live acceptance remain pending.

`scripts/servicenow-teardown.ps1 -RemoveStagingCallback` removes only the approved callback with readback. Full teardown is explicitly unqualified and refuses execution until all setup objects and deployment resources are finalized. It has not been run.

## Approved access and outbound checkpoint

The managed identity has `Key Vault Secrets User` at exactly three secret resource scopes in `kv-dia-d5dd7d65`: `servicenow-dia-client-id`, `servicenow-dia-client-secret`, and `servicenow-webhook-secret`. Assignment IDs and scopes are in `infra/servicenow/azure-resources.json`; teardown must remove those assignments. No vault-wide grant was added. The webhook secret was generated in memory, stored in Key Vault, and entered into the masked ServiceNow credential form. No plaintext secret file was created.

Native outbound records are registered in `created-objects.json`: the REST message/method, credential reference property, Script Include, event registration/action, two queueing rules and disabled one-minute wake-up schedule. The rules queue native asynchronous events instead of making HTTP calls in the incident transaction. The reply rule captures the immutable journal record ID at insertion so a later comment cannot replace the caller's reply before dispatch. Both paths ignore `dia.integration`; reply dispatch verifies the journal belongs to that incident and caller. The global processing property remains false and the schedule remains inactive.

The credential-provider read succeeded. A native HMAC of a fixed setup message matched Python's HMAC using the Key Vault value; only the comparison boolean was reported. The outbound MAC conversion also passed an offline all-byte test. The latest focused tests are 54/54. Full suite and eight shards passed at `86f10dd8`; the access/setup/TLS checkpoint subsequently passed qualification47230527367. No AI calls or live investigations have been made for this setup.

## Disabled staging deployment

The connector is deployed at `https://dia-servicenow-connector.ashymoss-7544b38a.southcentralus.azurecontainerapps.io`, min0/max1 on Consumption, using image `sha256:c22d6c69dbf1cb8a22099164194d4f97486081525555b2a06c70d5ad7278a597`. Its health check returned 200, ready=true, processing_enabled=false. Startup used its own managed identity to read the webhook secret and query only its dedicated state schema.

Web revision `dia-demo-web--servicenow-13b92722be` uses image `sha256:c57bb4318fbbd7464f87e7ce18103b9af3ff4c19151f4ea7772f0913b92722be`, label `servicenow-staging`, weight0. Main remains `dia-demo-web--portal-budget70` at100; the Teams `staging` label remains unchanged at0. Both images were built, offline checked and published by workflow47230715961. No promotion has occurred. Full qualification47230527367 passed: 6,371 tests passed, 61 skipped, all eight shards green.

Tests executed from inside the connector container under its own managed identity: staging session/history200; forbidden Teams state route403; saved result858ed65d1ce3475f9d1e2263374ccd5a200. Replaye87568b8e9f64bb983ad433445b50b29 submitted202, completed in REPLAY mode, result200/Deviation. This is a saved-evidence replay, not a live investigation or new AI spend. Actual ServiceNow OAuth transport read INC0010001 and refused the outside incident with404. Receipts: `.local/servicenow/staging-checks.json`, `connector-health.json`, `staging-traffic.json`.

Microsoft sign-in on the staging URL needs the owner to select the existing allowed account `leelamounika14@gmail.com`; the prompt is pending. No sign-in success is claimed. Browser saved-case/replay checks, Teams check, main-URL checks, processing enablement and live incident acceptance remain outstanding. All processing switches remain off.

Teardown preparation: `scripts/servicenow-teardown.ps1 -PrepareNativeTeardown` emits the exact recorded native-record removal script for the classic signed-in UI. It first disables outbound processing, preserves test incident/attachment evidence, and refuses to remove groups with assigned incidents. The shared OAuth feature property is preserved for a consumer review. After processing is disabled and active runs reconciled, `-RemoveConnectorCloud -ProcessingDisabled` removes the task-owned connector app, its three secret-reader grants, own database state/role, own API role assignment and own managed identity/application. The scripts have not been executed. The staging web revision must remain at0 and be deactivated before removing its callback; do not remove or redirect the Teams staging label. Restore the approved admin email separately only if requested.

## Operating and removal details

The caller remains restricted to `leelamounika14@gmail.com` (native ServiceNow admin caller email). Add callers only through reviewed `routing.json` mappings. Runtime uses `dia.integration` OAuth, never the setup admin password. Native replies are accepted only from the incident caller. Assignment routes are the exact recorded Data Engineering, Business owner and Platform groups; As designed does not auto-resolve by default.

### Report routing update (3 December)

The previous connector always submitted to Practice; the portal recognized estate names or exact saved examples. The new channel-only resolver uses report names from the already installed catalog. It selects an enabled estate only when matching reports identify one estate. Same-estate report ambiguity remains with the existing target checks. Cross-estate or unknown reports produce a report-name clarification before admission; there is no default-to-Practice fallback. No model call or estate query is used to route.

Both authenticated browser and ServiceNow use `POST /v1/resolve-report`. Its response contains only report names, an estate display label and opaque choices, or the resolved estate/report. It changes no state. ServiceNow stores the choice per incident, accepts a numbered choice or a free-text report name, then performs the existing saved-answer/live flow. Existing incidents preserve their selected estate. The portal hides the technical estate selector and asks for a report only when needed. A choice never auto-submits.

The web overlay applies a checked patch to the immutable qualified portal assets, rather than replacing them with older branch files. Engine, prompts, worker image, permissions, caller allow-list and budget limits remain unchanged. Deployment requires a zero-traffic staging revision and the existing sign-in, saved investigation, replay and service checks before promotion. Rollback point at preparation: `dia-demo-web--servicenow-cost-1203`.

Portal deployment: `dia-demo-web--report-routing-1203` now serves 100% of main traffic, image `sha256:8b0e2c5ded6955b2305721b88b58f09519d0d1f9776cdcf3defad439bef6d25b`, source `468bd35e`. Its full suite passed 6,387 tests with 62 skipped; all eight image shards passed (workflow47245365100). The Teams `staging` label remains on `dia-demo-web--teams-budget70`; the ServiceNow staging label points to the promoted revision.

Staging and main checks: authenticated session200, saved Coastal investigation rendered, labelled replay completed, report prompt rendered with estate selector hidden, and the connector's managed identity accessed routing and its saved result. The HealthNet submit payload was intercepted in the browser and verified without launching a run. Selecting a report generated zero submissions until Submit. All 15 installed report names routed correctly from existing metadata. An unknown report asks instead of defaulting. The Teams bot's own identity read its three history entries through its unchanged endpoint. Screenshots: `.local/servicenow/screens/report-routing-*.png`. New AI spend: $0; no business-data reads.

Replays used only saved evidence: staging `e529fcef19f74026a6df6f1acb3efca2`, main `022d254ad3fb43558f856626b7f614bc`, both COMPLETED / REPLAY. Local replay content checks passed for all 208 saved captures. Focused routing/channel/auth/teardown checks: 70 passed.

Connector deployment: `dia-servicenow-connector--report-routing-1203`, image `sha256:1bd4a9194c60f280f931acc805fb0e925727aa13d57ee8c57fea9752118c472d`, source `102cd45b`. Final qualification47246751875 passed 6,387 tests with 62 skipped and all eight shards green. Publish47246756342 succeeded. Azure readback confirms this is the latest ready revision and provisioning succeeded. Its runtime settings, managed identity, native processing switch and budgets are unchanged. All four existing incidents were complete before rollout. Previous connector image for rollback: `sha256:6edd5489fcdadf83b867f3efdd3d7592ea038381b81494fb3a24eb1365e4237d` (`actual-cost-1203`).

Post-deployment `/health` returned200 with ready/processing enabled. A smoke check inside the new container used its installed Channel and API classes and its own managed identity against the real report-routing endpoint. Direct HealthNet routing, unknown-report clarification before admission, and a free-text HealthNet reply all passed. Investigation submission, journals and budget reservation were mocked in memory: zero real submissions, zero incident writes, zero model calls. Azure exec disconnected once; reconnecting and transferring the probe in a shorter form succeeded. No service setting was changed for the probe.

For a ticket, write the report name in the summary or description. If DIA asks which report, reply with the displayed number or its name. No estate ID is required. The original ticket is preserved, and the caller's report clarification selects routing before any live admission.

Immediate portal rollback: set main traffic to `dia-demo-web--servicenow-cost-1203` (100%) and `dia-demo-web--report-routing-1203` (0%), preserving the Teams `staging` label and ServiceNow `servicenow-staging` label. The original cost revision is retained. Full channel teardown separately restores the original pre-ServiceNow portal and now records the report-routing revision among its own revisions; do not use teardown for a routine traffic rollback.

Pause by applying `infra/servicenow/set-processing.js` with its checked-in `enabled=false`. It verifies the endpoint, disables new outbound events and disables the wake-up schedule. Reconcile active runs before disabling the connector or tearing down state. Do not delete their journals or captures. Re-enable only after checking API readiness and budgets, using `enabled=true` and native readback. Native cost observations expire after 24 hours: refresh through the real Azure cost query and stage the resulting config, never merely edit a timestamp.

Teardown is prepared and has not been run. With processing disabled and active runs reconciled:

1. `scripts/servicenow-teardown.ps1 -RestorePortal -ProcessingDisabled` restores the exact original portal revision and deactivates only the two recorded ServiceNow web revisions, preserving Teams. It refuses if another owner revision has become live.
2. `-PrepareNativeTeardown` generates the exact-record removal script for the classic signed-in ServiceNow UI. Review and run that file; it preserves incident/attachment evidence and the shared OAuth client-credentials property. Groups with assigned incidents stop removal. Existing admin email is not reverted automatically.
3. `-RemoveConnectorCloud -ProcessingDisabled` removes only the connector app, its secret-reader grants, own schema/state/role and own API identity. It never deletes the shared vault, storage, portal, worker or estate resources. The three Key Vault secret values are retained for owner-controlled rotation/removal rather than purged.
4. `-RemoveStagingCallback` removes only the exact ServiceNow staging callback. Keep it while the staging label remains in use; do not remove the Teams callback.

The exposed OAuth client secret must be rotated by the owner using the hidden-prompt helper; see `docs/owner-actions.md`. It has not been copied into this repository.

## Owner-approved ServiceNow budget increase — 4 December 2026

The owner approved $10 more for the ServiceNow channel. Its admission stop increases from $8 to $18 and its cap from $10 to $20, retaining the $2 margin. Forecast remains $4 and the per-ticket limit remains $3. Existing committed spend is $4.931191; no ledger or reservation is reset. Demo/Teams limits, shared cash protection, permissions and the portal revision are unchanged. This does not retry the incident that failed report resolution.

Deployment verified: `dia-servicenow-connector--budget-plus10-1204` is latest-ready with provisioning Succeeded. Container `/health` reports ready and processing enabled. Effective configuration readback confirms forecast $4, stop $18, cap $20 and per-ticket $3. PostgreSQL committed spend remains $4.931191. Image digest `sha256:a63d32e1a636920b325270d0274656b050bee612265c54dd87b0f5d4f207a14e`, source `27c52c1e`, build/self-tests [47401471480](https://github.com/bcsnpc/data-investigation-agent/actions/runs/47401471480) passed; 62 focused policy/channel tests passed locally. Previous connector revision: `dia-servicenow-connector--no-hardcoding-1203`. Portal was not redeployed. The report-lookup timeout and its held incident are unchanged; no live investigation or AI call was made for this budget update.

## Report lookup timeout resilience — 4 December 2026

The owner requested a narrow fix before the demo. The connector now retries only `resolve-report` timeout exceptions, at most three total attempts with 2/4-second backoff. This metadata operation does not submit investigations. Submission, ask-back replies and journal writes retain their no-blind-retry behavior. Exhaustion gives a clear message that report lookup timed out and no investigation started. No engine, portal or budget behavior changes are included.

65 focused policy/channel tests pass, including timeout recovery, exhaustion, no submit retries and the no-run handoff. Build/self-tests [47402643297](https://github.com/bcsnpc/data-investigation-agent/actions/runs/47402643297) passed. Deployed connector revision `dia-servicenow-connector--lookup-retry-1204`, image `sha256:d0de0048eb23fb61743187372f5fc9a2d1437fefb73246167f030a50fdee4a45`, source `4ffcc94d`. Azure reports Healthy/RunningAtMaxScale and latest-ready; public health reports ready and processing enabled. Rollback revision: `dia-servicenow-connector--budget-plus10-1204`. The attempted in-container metadata-only lookup verification was blocked by Azure exec handshake HTTP404 after three retries; no successful live lookup is claimed. No new ticket or AI call was made. Original failed incident remains in attention; it was not silently retried. Portal unchanged.
