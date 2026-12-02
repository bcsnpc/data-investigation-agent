# DIA in Teams — implementation in progress

The Teams channel is separate from the investigation engine. It forwards user
text, images and ask-back replies to the existing API. No AI or estate client is
installed in the bot. Production `/api/messages` uses the Microsoft Teams SDK's
JWT validation, plus the configured tenant and user object-ID allow-list.

Initial account: `admin@skynwhy.com`, native object ID
`23de217f-6e14-49cf-9acd-47dcd83cb82f` in tenant
`dff91047-ebc2-4657-8dbe-5af328d57780` (Graph GET, December 2).
No account is authorized just by its email or display name.

## Rollback

Before this task the live revision is **dia-demo-web--0000017**, image
`ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:b4225133f5d8116a6fdb57272fd9a42d26cfa895c4628acbbbf2c610ce15711f`.
After enabling multiple-revision mode, pin traffic explicitly to it before
deploying any new revision. Do not use `latestRevision: true` during staging.

```powershell
az containerapp ingress traffic set --name dia-demo-web --resource-group rg-dia-platform --revision-weight dia-demo-web--0000017=100
```

New revision must receive 0% main-host traffic until its revision URL passes
Microsoft sign-in, allow-list refusal, saved-case read, replay and bot service
authorization. Repeat on the main URL after promotion. Any failure: run rollback
immediately. Deadline December 2 9pm CT; incomplete validation leaves the old
revision live. No worker or existing identity changes.

## Local operation and limits

Install `apps/teams-bot/requirements.txt`; the runtime also needs Node 24 for the
same portal presentation functions. Production uses only managed identity and
federation, with no secret in the image, manifest or card. Personal chat only.
PNG/JPEG download: HTTPS, exact configured Teams host, no redirects, bot-token
authentication, streaming size limit 1 MiB and signature/type checks. The current
portal also bounds the base64 field to 1,000,000 characters, so some images below
1 MiB need reducing; they are refused explicitly, never truncated.

One card is updated no more than every 10 seconds. Cards stay under 24 KB, below
the Teams bot message limit. Optional long handoff text moves to the portal.
“Copy handoff” opens selectable text: Teams has no portable clipboard action.
Only the original authenticated requester and conversation can reply, and the
current question ID is checked again against the API. Uncertain submissions are
not retried automatically. No per-event messages are posted.

Local SQLite stores conversation references, message IDs and submission state;
no secrets or complete result copies. Durable scale-to-zero recovery must be
qualified before deployment; local ephemeral storage alone is not sufficient.

## Installation and user changes

Phase 2 package/install and service authentication are not yet verified. Do not
upload a placeholder manifest. Adding a user requires both Teams tenant/object-ID
allow-list configuration and the corresponding web service-user allow-list;
changing only the bot cannot grant API access. No workspace or estate access is
granted through this channel.

## Current verification

Initial 8 offline channel tests pass. Full suite, eight image shards, SDK HTTP
authentication, replay card sweep, local Playground, deployment and live tests
are pending. Live investigation spend for this task: $0.
