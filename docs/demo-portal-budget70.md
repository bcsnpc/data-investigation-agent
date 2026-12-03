# Portal budget correction — 3 December 2026

Owner approved an additional $35, raising the cumulative demo admission stop to $70. The earlier deployment applied this to Teams staging only; the main portal still enforced $35 and refused DIA-703b099d's report-selection continuation.

Read-only ledger check at 18:55–18:57 UTC: cumulative demo usage including pending exposure was $35.109377, leaving $34.890623 against $70. No usage history, shared caps, per-ticket limits, cash protection or reservations were reset. The $4 admission forecast remains in force.

This branch is based on the main portal's deployed source b86ce26e and cherry-picks only the approved limit patch. No Teams or ServiceNow changes are bundled. Focused tests: 19 passed with 2 subtests. Image CI 47179346487 passed 64 cloud tests, estate-routing checks and the network-disabled image self-test.

Image: `ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:20f249563d681d07ac9a27778bee97b16c95776218e94dac6ff60acd928e97c8`.

New revision: `dia-demo-web--portal-budget70`, initially staged at 0% using the old main revision's exact configuration. Teams staging label remains unchanged. Rollback point: `dia-demo-web--0000017`.

Rollback command:
```powershell
az containerapp ingress traffic set -g rg-dia-platform -n dia-demo-web --revision-weight dia-demo-web--0000017=100
```

No ticket submitted or restarted by this correction. Deployment verification follows below.

Deployment verified: portal-budget70 is Healthy at 100% traffic. Main /v1/health returned 200 ready:true; unauthenticated /v1/session returned 401; root redirected to Microsoft sign-in (302). Direct revision URL correctly refused its unapproved hostname (403); no redirect URI or host permission was added. Teams staging remains teams-budget70 at 0% with its existing label. Signed-in interactive continuation was not submitted by the agent; the owner can refresh and send the selected report answer. PR #443 remains draft; no merge.
