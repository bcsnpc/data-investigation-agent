# ServiceNow connector plan

Status: partially implemented, not deployed. Branch `servicenow-connector` starts at demo-kit `fa66fe01`. Portal, engine and MFA unchanged. The owner-confirmed property, group, dedicated Machine user and role records are now created; see `infra/servicenow/created-objects.json` and the current status in `docs/servicenow.md`.

## Access diagnosis (2 December 2026)

- PDI: `https://dev463539.service-now.com`, Brazil, build `glide-brazil-08-25-2026__patch1-hotfix1-10-10-2026` (12 October 2026 build date). Read from the signed-in `/stats.do` page.
- The Key Vault admin value is 12 ASCII characters. Trimming and Unicode normalization make no change; no control characters. The secret was never printed, hashed into a receipt, or written to a file.
- One password-only REST GET returned HTTP 401, `User is not authenticated`, `Required to provide Auth information`; `WWW-Authenticate: Basic realm="Service-now"`.
- Browser admin session works. Admin is active, not locked out, and does not need a password reset, verified on the user form. Identity type is unset and Internal Integration User is unchecked.
- `glide.authenticate.multifactor=true`; `glide.authenticate.multifactor.for_integrations=true`. The latter's native description is “Enforce Multifactor Authentication (MFA) for the inbound integration authentication requests”. This is consistent with the password-only 401; the specific failed request has not been correlated with an authentication log, so sole-cause attribution remains unverified.
- `glide.basicauth.required.api=true` requires authentication; it does not mean Basic authentication is disabled.
- No record exists for `glide.oauth.inbound.client.credential.grant_type.enabled`. Grant availability is documented by the vendor, but activation and a successful token exchange on this PDI are not yet verified. No paid plugin will be installed.

Decision: leave MFA and admin settings intact. Use the signed-in browser for setup and a separate noninteractive OAuth integration identity for runtime. Do not keep trying admin passwords or use browser cookies as API credentials.

Vendor references: [REST authentication and MFA](https://www.servicenow.com/docs/r/api-reference/rest-api-explorer/c_RESTAPI.html), [inbound client credentials](https://www.servicenow.com/docs/r/platform-security/authentication/client-credentials.html), [grant property](https://www.servicenow.com/docs/r/platform-security/authentication/create-cc-sys-prop.html). These establish supported mechanisms, not proof of this PDI's token flow.

## Flow and planned objects

Incident assigned to DIA → signed, timestamped webhook → separate connector → existing DIA API → existing worker/engine/gateway. Connector polls captured progress/results, writes bounded journals, passes caller replies, and routes to configured groups. No model calls or investigation logic in the connector.

ServiceNow objects to create and record by exact sys_id: DIA assignment group; incident category/subcategories; noninteractive Machine user `dia.integration`; custom `dia_integration` role and narrowly scoped incident/journal/attachment ACLs; OAuth application with that run-as user; client-credentials property; outbound REST message and credential; endpoint/on-off properties; assignment and caller-reply business rules. Integration remains OFF until positive and negative ACL/token tests pass. No broad `itil` grant by default. Access after routing away must not include unrelated incidents.

Azure objects: separate consumption Container App `dia-servicenow-connector`, min 0/max 1; new UAMI; secret-level Key Vault grants only for this connector's secrets. No estate access. No deployment yet.

Secrets: `servicenow-pdi-url`, `servicenow-dia-client-id`, `servicenow-dia-client-secret`, `servicenow-webhook-secret` in `kv-dia-d5dd7d65`. Admin secret is setup-only, never mounted into the app. Webhook authentication is HMAC-SHA256 of timestamp + newline + exact request bytes, five-minute clock window, constant-time comparison. OAuth token is for ServiceNow; Azure identity token is for DIA. Neither is passed into tickets or journal fields.

## Portal freeze and durable state

The deployed Teams service verifier (`demo_teams_identity.py` on teams-bot) accepts one exact principal/client and `DIA.Invoke`, with separately allow-listed end users. It is not a general multi-channel caller registry. Reusing Teams credentials or impersonating its principal is prohibited. A new ServiceNow caller requires an additive web configuration/code change; hold until **3 December 2026 14:00 America/Chicago**. Do not replace the Teams caller or modify existing identities.

Cloud processing also needs durable incident/event/run mappings, outbox state and budget reservations. Container-local SQLite is suitable only for offline tests, not a min-zero cloud deployment. The existing `/v1/teams/state/` endpoint is Teams-specific and must not be repurposed. Prepare a channel-specific durable API store after the freeze; no unapproved database/storage grants now. Ambiguous submit timeouts must hold for reconciliation rather than duplicate a live run.

## Costs and gates

No ServiceNow paid plugins or Azure paid SKU authorized. Consumption usage may still incur charges; exact infrastructure cost is unverified, not guaranteed $0. Local mocked/replay tests make no provider or estate calls. Live investigation cap $10, stop admitting at $8 with outstanding reservations included. Require enough headroom for the next complete run before starting. No live checks until authentication, durability, replay, negative access tests and freeze gate pass. SQL 42119 or a charge prompt stops live work; never enable paid continuation.

## Remaining acceptance

Repeatable setup/teardown; native ACL positive/negative tests; authenticated connector/API contract; full suite and eight image shards; replay, Coastal live and ambiguous ask-back live; activity screenshots; portal/Teams nonregression. None of these live checks has been claimed complete.
