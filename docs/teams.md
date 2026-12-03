# DIA in Teams — installed, replay verified, live budget-gated

Open Teams as `admin@skynwhy.com`, select DIA in the left sidebar, then Chat.
`help` and `status` are verified. The deployed bot currently submits **replays
only**. New wording without an exact saved replay will not start a live run.
Do not treat `DIA is ready` as permission to bypass the separate live budget.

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

Local tests use SQLite. Production stores conversation references, message IDs
and submission state through a user-namespaced web API in the existing
`dia_web.run_control` table. The bot has no database or storage credentials.
Restart recovery resumes polling without submitting another investigation.
Cloud scale-to-zero recovery still requires verification before promotion.

Owner approved only the stable `staging` label's exact sign-in callback on the
existing web app registration. No roles, scopes or credentials may change.
Remove the added URI after successful promotion unless staging remains in use;
record that choice here and include the URI in the teardown receipt.

## Installation and user changes

The real version 1.0.0 package is installed personally for admin@skynwhy.com;
the DIA chat is open in Teams desktop. It is not published tenant-wide.
Adding a user requires both Teams tenant/object-ID
allow-list configuration and the corresponding web service-user allow-list;
changing only the bot cannot grant API access. No workspace or estate access is
granted through this channel.

## Current verification

At a8d11330, Linux CI 46985812102: 6,395 passed, 63 skipped; all eight image
shards green. Separate bot image build 46985811850 passed. The partial Windows
suite showed failures and was stopped; it is not claimed as a successful run.
Latest focused tests: 11 channel, 6 service-identity, 7 history tests passed.
SDK missing/forged-token checks and seven saved replay-card checks passed.
Microsoft Agents Playground completed a local API replay with one card created
and then updated in place. Screenshots: `.local/teams/screens/`.
The newer acceptance results below supersede this initial checkpoint.
Live investigation spend for this task: $0.

## Staging checkpoint, 2 December 2026

Source 9a12d52e passed 6,402 tests (63 skipped), all eight shards and 179 saved card projections. Exact resource scopes are in teams-resources.json. Main portal remains on dia-demo-web--0000017 at 100%; staging is 0%. Staging sign-in resolved Leela Mounika Garaga; saved case 65c78cc3 rendered its original result, three queries and two definitions.

The package is uploaded in Developer Portal. Teams initially refused installation because custom uploads were off. With the owner's additional approval, the separate DIA owner evaluation setup policy enables uploads and retains user pinning/default pins. Assigned only to admin@skynwhy.com; UI confirmed one assigned user. Global uploads remain off. Revoke by restoring that user's prior Global setup-policy assignment, then removing only DIA owner evaluation.

Cloud tests found two first-use issues before any investigation: missing aiohttp transport (fixed d8c8afb1 with an identity construction test), and absent conversation state raising KeyError (fixed 78d1e3d5 with a regression test). Bot managed-identity authentication reached the staged API. Replacement staging checks pending. No live investigation or model call for this task.

At 23:48 UTC the bot started successfully and rejected unauthenticated HTTP
requests with 401. An actual owner `help` message reached the authenticated
handler and received a reply. It exposed Teams' inline HTML body being mistaken
for an image upload. Commit 0b6d787d ignores only inline text/html without a
content URL; actual attachments retain the image and host guards. Three SDK
tests and eleven channel tests pass. Published image qualification 46998190358
passed. Correct help/status/replay responses are still being verified; the
initial attachment-error response is not counted as a passing help check.

The staging callback remains registered because the staging label is still in
use for acceptance checks. Main-host traffic remains on the rollback revision.
No permission changes were needed to handle the inline message body.

23:53 UTC: owner help and status passed in Teams desktop. Replay submit exposed the existing portal's X-DIA-Demo header requirement; the request was refused before submit. Fixed in cf289b7d with an HTTP transport regression test (four SDK tests passed), qualified bot image run 46998868983 passed. No guard or API contract was relaxed. Bot subscription ARM role-assignment readback was empty; main portal old revision remains 100%, staging 0%.

## Verified native Teams result and remaining gate

The replacement replay succeeded as case `8b07cc9fec304ec5913b54ac9e1cb566`.
Teams showed one edited card labelled Replay, verdict Deviation, reported 8,765,
compared 7,661 and gap 1,104. Its source/Bronze/Silver trail matched 7,661;
Gold/model/report showed 8,765. The card's portal link opened the same saved case
on the main URL. The same case also rendered on the staging label URL using
the existing signed-in browser. Initial refused attempts remain in the chat;
they are not counted as successful replay tests.

Screenshots: `.local/teams/screens/teams-native-replay-final.png` and
`teams-native-replay-trail.png`. The final card was observed updated in place.
Live progress and live ask-back screenshots are **not established**; local
mocked ask-back and card-update tests are separate evidence.

Authoritative ledger read after these checks: demo round charged $31.821864,
stop $35, leaving $3.178136. The unchanged harness requires a $4 admission
forecast, so the next live ticket is short by **$0.821864**. Cash estimate is
$89.318136 with the existing $8 protection; cash availability does not override
the demo-round stop. No live admission was attempted and this Teams task used
$0 AI. Coastal and live ask-back checks remain blocked by that gate.

Therefore the portal is **not promoted**: `dia-demo-web--0000017` stays at 100%,
the staging revision at 0%, and the bot remains in replay mode. The callback is
retained while staging is in use. A later owner-approved budget decision and
successful remaining acceptance checks are needed before live Teams use and
portal promotion. No merge was performed.


Final code qualification at cf289b7d: CI 46998991298 completed successfully, **6,403 passed, 63 skipped**, all **8/8 image shards green**. Separate Teams SDK tests: 4 passed; channel tests: 11 passed. Later commits only record deployment/test facts. Live acceptance and promotion remain budget-gated as above.


## Owner live-mode request, 2 December 2026

Owner requested live mode for their own ticket. The bot now uses `DIA_MODE=live` on the identical qualified image, revision `dia-teams-bot--owner-live-1202`. This supersedes the replay-only mode above. No ticket was submitted by the operator. Practice-fixture remains the configured estate. All admission limits remain unchanged: the last ledger check leaves $3.178136 against the $4 forecast, so mode selection does not authorize or guarantee admission. Portal main traffic stays on the old revision at 100%; staging remains at 0%. Live acceptance is not claimed.


Owner approved $35 additional demo allowance: cumulative stop **$70**, deployed to the Teams staging API in `dia-demo-web--teams-budget70` (image digest in teams-resources.json). Main portal still old100%; staging0%. Prior usage/baseline preserved; last observed round usage $31.821864 leaves $38.178136 before new spending. Shared cash/monthly/reserve and Teams $10 cap/$8 stop unchanged. 72 mocked cloud tests +12 demo tests passed; offline $66+$4 boundary admits, $66.000001+$4 refuses. Web image workflow47022896608 passed; deployed revision Healthy and health endpoint200. No live ticket or AI call submitted.


## Teams conversation rework (v2, owner request 2 December)

Teams-only changes: greeting/help/new cards, deterministic intent routing, an editable confirmation before any submit, explicit saved-answer/live choice, in-place Adaptive Cards with tables and collapsible evidence/steps, matched/deduplicated clarification buttons. No AI intent calls. Native technical underscores are preserved. Copy handoff exposes selectable text because Teams has no portable clipboard action.

Drafts are held only in bot memory for 30 minutes. A restart expires them safely; the user must paste the question again. Durable pre-submit claims prevent duplicate Start clicks, including uncertain POST responses. No backend state schema or portal changes. The bot still uses the configured practice estate and all existing spending guards. Saved lookup uses exact text in the configured estate against the owner-visible history and seven installed recording descriptors; attachments do not match text-only recordings.

Local verification: 30 channel tests and 4 SDK tests passed; 179 saved case/recording card projections passed content and 24 KB bounds; 12 cards validate in the installed Teams SDK. Screenshot files are under `.local/teams/screens-v2/`. Ask-back screenshots are explicitly labelled display fixtures, not live investigations. $0 model spend; no live tickets admitted.

Package 1.1.0 adds the `new` command alongside help/history/status. Existing installations may need this package update for the command menu; typing `new` works with the deployed bot immediately. Only dia-teams-bot is to be redeployed; portal revisions/traffic remain unchanged under the owner's 3 December 2pm CT restriction.

Deployed bot-only revision `dia-teams-bot--cards-v2`, image `sha256:9c4d1321e7e5466b2f0ff83176fa04c2fd43a86e9bf32890ddbf46274269ad03`, qualified workflow47026466052. Azure readback Healthy/latest-ready. Native Teams `help` and `hi` returned structured help/welcome cards; neither submitted a ticket. Existing live clarification remains untouched. Portal ingress traffic compared equal before/after deployment. Native screenshots teams-native-help.png and teams-native-welcome.png supplement the twelve card-designer screenshots. Personal package1.1.0 upload submitted; installation readback pending.

Package update completed in Teams desktop: Added successfully, then opened DIA. View prompts readback shows Help, History, Status, New. Screenshot `teams-command-menu.png`. No permission changes or new app identity. Bot and package are ready for owner retest; existing clarification was not answered or cancelled by this task.

## Teams interaction repair (2026-12-02)

The report chooser was incorrectly applying answer-prose cleanup to catalog labels, stripping native suffixes and then deduplicating different reports. It now preserves each exact report name and maps each visible option directly to its original ID. Options are numbered to distinguish identical native labels; only repeated IDs are removed. Clicking a choice explicitly sends the reply, and the card acknowledges receipt.

Progress keeps the last meaningful action visible instead of replacing it with heartbeats, shows the latest three checks, and offers Refresh status. Transient polling or delivery failures retry at the existing ten-second cadence, with a maximum of four consecutive failures. Status can restart observation without resubmitting a ticket. Logs retain exception class, HTTP status and case reference only, not tokens, ticket contents or response bodies.

Research: Microsoft recommends dynamic message updates for asynchronous state and modifying cards after button presses: https://learn.microsoft.com/en-us/microsoftteams/platform/bots/build-conversational-capability . Supported action patterns: https://learn.microsoft.com/en-us/microsoftteams/platform/task-modules-and-cards/cards/executing-actions . Existing Action.Submit transport is retained to avoid a simultaneous invoke-handler migration. No decorative fake progress or invented percent-complete.

Verification uses saved projections and mocked failures only ($0 AI). No engine or portal change. Existing captures and outcomes are unchanged; this does not repair a previously selected wrong target.

Deployment verified: `dia-teams-bot--cards-v3` is Healthy, active and at 100% traffic; source `72aa3817`; image `sha256:c4c9055d0bf08bf98112f9de1aa8371da31c0fd574bbb21e052589121de8e441`. Qualified CI run `47035728598` succeeded. Readback confirmed portal traffic unchanged. Local verification: 34 channel tests, 4 SDK tests, 179 saved projections and 12 card schema checks passed. Native designer refresh could not be completed because computer-control geometry was unavailable; regenerated payloads are in `.local/teams/screens-v3/`, not claimed as new screenshots. Existing already-posted cards may retain old labels; use Status to obtain a fresh card. No ticket was submitted in this verification.
