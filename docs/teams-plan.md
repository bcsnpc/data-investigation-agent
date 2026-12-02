# Teams implementation plan — 2 December 2026

## Read-only findings

Azure subscription `d5dd7d65-1b61-4025-b9f1-5f7b2f8d1ef9` is in tenant
`aeb4d0a9-e637-4a7e-8efc-63cf0c3827df` (Azure CLI account readback).
The `skynwhy.com` OpenID discovery issuer is tenant
`dff91047-ebc2-4657-8dbe-5af328d57780`. These are different tenants.
The owner selected `admin@skynwhy.com` as the sole initial Teams user.
Its object ID must be resolved from that tenant, never guessed or matched by name.

## Setup

Use the current Microsoft Teams Python SDK, pinned at 2.2.1. Keep its inbound
signature, issuer, audience, expiry and algorithm checks enabled. Also check the
activity's tenant and sender object ID. Personal chat only by default.

Use an Azure Bot F0 resource and an Entra app registration in the existing Azure
tenant, with a federated credential from the new bot user-assigned identity.
Use Single Tenant **Bot Service type**, with the app registration configured for
the Teams tenant availability required by the cross-tenant installation.
No Graph delegated permissions or tenant-wide consent are requested. Installation
must remain limited to the owner in skynwhy. Stop if that needs wider consent.

Microsoft's current [registration guidance](https://learn.microsoft.com/en-us/microsoftteams/platform/agents-in-teams/choose-agent-registration-type)
says new Teams bots should use Single Tenant Bot Service type; the legacy
Multi Tenant and User-Assigned Managed Identity Bot Service types are not for new
development. Federate the runtime identity on the app registration instead.
[Agent tenancy](https://learn.microsoft.com/en-us/microsoftteams/platform/agents-in-teams/agent-tenancy)
is separately controlled by the app registration. The SDK's
[authentication checks](https://learn.microsoft.com/en-us/microsoftteams/platform/agents-in-teams/incoming-request-authentication)
must not be disabled on the deployed endpoint.

Flow: Teams → authenticated Bot Service activity → separate `dia-teams-bot` →
managed-identity service token to DIA web API → existing runner and worker.
The service passes the authenticated Teams tenant, object ID and display name;
the web API independently applies its mapped user allow-list. No estate
impersonation, engine logic or AI calls belong in the bot.

## Costs and rollout

Bot F0 and Teams standard channel: no paid bot SKU. Consumption Container App:
min 0, max 1. Expected usage may fit the shared free grant, but **$0 infrastructure
is not guaranteed**: active polling, logs and registry usage consume resources.
No new subscription or paid SQL. Investigation tests: $10 cap, stop admission at
$8, also subject to existing shared model and demo budgets.

Owner superseded the original December 3 freeze: Phase 2 may proceed today.
Record the current live revision before any web change. Deploy new web code at
zero traffic in multiple-revision mode; test its revision URL first, then promote
and repeat checks. Roll back immediately on failure. Deadline: December 2,
21:00 America/Chicago (December 3 03:00 UTC). If incomplete, retain the old live
revision. No change to existing web/worker identities is authorized.

Phase 1 branch starts at demo-kit `fa66fe01`. The existing cloud implementation
is on demo-cloud/PR441, not yet on demo-kit. Any cloud integration must preserve
that deployed implementation; do not replace it with the older demo-kit server.

## Not yet established

Owner Teams licence/install permission, bot federation, cross-tenant install,
service access and all Phase 2 live checks remain unverified until performed.
No cloud resource has been created by this plan.
