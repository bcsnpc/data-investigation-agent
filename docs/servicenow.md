# ServiceNow status and operating notes

**Acceptance checks in progress. Do not create additional demo incidents yet.**

## Current deployment checkpoint ? 3 December 2026, 18:25 CT

This section supersedes the historical setup checkpoints below.

- Microsoft verification completed. Staging and main browser sign-in, allow-list, saved investigation and labelled replay checks passed. The connector?s actual managed identity passed session/history/saved-result checks; the Teams bot?s existing managed identity passed history and health checks. Teams revision and its `staging` label remain unchanged.
- Main now uses `dia-demo-web--servicenow-cost-1203`, with the same qualified web image and a hash-verified immutable manifest whose only change is a fresh native Azure platform-cost observation. All budgets are unchanged. The first promotion was rolled back during the sign-in redirect; another was rolled back after one service replay HTTP500. Three staging repeats and sequential main checks passed afterward. The transient HTTP500?s root cause remains unverified.
- Original portal rollback revision: `dia-demo-web--portal-budget70`. The separate `servicenow-staging` callback is retained for ongoing staging and is included in teardown. No engine, prompt, evaluator, worker image or Teams image changed.
- Native outbound and its scheduled tick are enabled for acceptance; the connector is healthy. INC0010003 reached the same DIA API, posted an ask-back and accepted the caller?s comment. Its first resume failed before worker admission on `RUNNER_PLATFORM_COST_OBSERVATION_STALE`; no AI call occurred. Its original failure/handoff journals are retained. After refreshing Azure?s observation, the same case and reservation were reconciled; no replacement investigation was submitted.
- The intended saved-answer probe exposed a blank-line search mismatch between ServiceNow summary and description. Generic normalization and a regression test were committed as `5ddd849e`; 55 focused tests pass. Qualification of that connector revision is in progress; the prior complete qualification passed 6,372 tests, 61 skipped and all eight image shards.
- INC0010004, from an unlisted caller, received the refusal comment and was handed to Platform with no investigation. Forged HMAC was refused with HTTP401. Full live outcomes, replay-choice delivery and final loop-guard counts are still being checked.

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
