# ServiceNow status and operating notes

**Not live. Do not create demo incidents expecting an investigation yet.**

## Latest verified checkpoint — 3 December 2026

- Dedicated OAuth client created; its two credential values are in Key Vault. Token exchange returned HTTP 200, Bearer, with a 1,799-second lifetime. No token or secret is in the receipts or repository. Incident and unrelated-object probes all returned 403; positive access is still unproved and ACL setup is unfinished.
- Authentication scope `dia_incident_channel` was saved and verified through its native preview. A GET Table API mapping is saved **inactive**. `Disable client restriction=true` is read back, preserving existing unrestricted clients rather than imposing the new scope on them. The dedicated client remains securely scoped. Exact object IDs and revoke steps are in the object register.
- CI run `47214634723` passed the full-repository job, build, and all eight offline image shards for commit `a85a7c82`. Subsequent durable-store/worker and renderer changes have **44 focused tests passing**, but are not yet covered by that CI run.
- Added PostgreSQL queue/effect/reservation implementation and worker tests locally; the SQL migration has not been applied. Production wiring, scale-to-zero wakeup, and reconciliation acceptance remain open.
- Engineer notes now include actual result values with their declared column names, rather than only the returned-row count. No engine, portal or AI changes.
- No ServiceNow live tickets or model calls: $0 investigation spend. Integration stays off.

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
