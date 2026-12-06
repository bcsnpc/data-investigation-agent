ï»¿# Run trace: implementation and qualification

The read-only page is `/run-trace.html?investigation=<saved investigation ID>`, linked from the investigation header. Its API is `GET /v1/investigations/<id>/trace`. It uses the existing Entra allow-list and estate access boundary. Teams and ServiceNow service identities cannot read this page or endpoint. No model, query, runner-control or estate-write endpoint is called.

## Data and source provenance

- The page reads the existing immutable runner captures. Normal-audit requests are the actual adapter API bodies, including prompt-cache transformations; they are not reconstructed from today's prompts.
- Tool results are paired by `tool_use_id`. New-message display compares the common prefix of consecutive requests for the same role and exposes a changed prefix instead of hiding it.
- New worker captures retain the existing `dia-worker-step-v1` events in `worker-step-events` records, through the existing capture publication hook. Console output remains metadata only. `run_start` carries the verified source commit.
- Older captures use their recorded WORKER hooks for turn boundaries. They do not get invented timestamps. Captures without those hooks show ordered recorded calls without invented turn numbers.
- The worker builds `run-trace-code.json` from seven explicitly allowed Python files. Function/statement anchors fail the image build if they no longer resolve. The index is retained with the capture. Source is never read from arbitrary request paths.
- A historical index is bound to the already-qualified immutable worker digest from commit `243dbe4f422328f72dddb0e12b5e26a68031fd24`. It was generated from `git show` of those same seven files. Unmatched images show source as not recorded; current source is never substituted.
- Raw API displays remain secret-filtered and row-bounded. Nested JSON strings receive the same filtering. Rows show the first five and their retained row count. They are not claims about the full underlying table.

## Display

The two-column tree/detail design follows the downloaded reference: Segoe UI, Fluent colours, four-pixel corners, shared timing ruler, role colours, rejected-step hatching, filters, arrow-key tree navigation and per-step tabs. Panels stack below 900 pixels. Code does not wrap; scrolling code panes are keyboard-focusable. Deep links retain the selected step and tab.

Draft checks are grouped by their recorded stage. Query shape checks are folded into the query detail instead of flooding the tree. Evaluator explanations and blocking/warning classifications come from the retained evaluator record. The page does not reinterpret an advisory failure as a blocking rejection.

## Issues found and fixed

| Issue | Fix | Evidence |
| --- | --- | --- |
| Initial capture publication count changed | Retain startup events and publish them through the existing investigation audit flow | Capture transaction/publication regression tests |
| Long SQL/raw-call regions were not keyboard-focusable | Focusable preformatted panes | axe re-test and tab screenshots |
| Dark-theme AI icons had inadequate contrast | Theme-specific icon foreground | Dark-theme axe re-test |
| Highlighted source line numbers had inadequate contrast in dark mode | Use normal foreground on highlighted rows | Code-tab axe re-test |
| Repeated query schema events obscured the investigation | Keep them in query details; group adjacent draft checks | Finished tree screenshots |
| Native layer IDs in the tree | Use captured layer/object labels | Real-run screenshots |
| Missing old timestamps appeared as zero-length work | Show not recorded; never estimate offsets | Older-run screenshots |

## Qualification artifacts

Private artifacts stay in `.local/run-trace/` and are not committed:

- `reference.png`: reference inspected in Edge; every step-type tab exercised.
- `screens/`: latest three retained runs plus a real saved step-event-format fixture, at 1920x1080, 1440x900, 1280x720, 1024x768, 768x1024, 390x844 and 360x740, light and dark.
- `all-saved-projection.json`: projection of all 32 authorized saved replay captures, without reading sealed ticket sets.
- `all-saved-screens/`: browser rendering of those saved runs.
- `captures/`: read-only downloads of the latest three normal runner captures.

The step-event-format fixture joins the already-saved Log Analytics events to their matching saved capture for offline qualification only. The deployed page does not query Log Analytics or backfill historical capture seals. New executions will retain these events directly in their existing capture store.

Qualification and rollout results are appended after the final tests and staged checks. No live investigations are authorized or needed for this page task.

## Offline qualification results

- All 32 authorized saved captures projected and rendered without model calls or estate reads. The seven-size, two-theme pass covers the latest three captures and a 46-step retained-event fixture (56 finished screenshots). The browser report records zero serious/critical axe issues.
- `comparison/` contains 14 side-by-side reference/actual viewport comparisons. Deliberate differences: actual ticket text is longer; the mock's sample narrative is absent; recorded setup stages remain visible; missing historical timing/source is labelled rather than invented; theme control and keyboard focus are explicit. Spacing, typography, colours and stacked narrow layout follow the reference. SQL/DAX keywords are highlighted using text nodes, not interpreted HTML.
- `content-checks.json` records ten query/result-value comparisons against each of three real captures (30 checks). Source values match; no mock values are used.
- `performance-states.json`: the initial 46-step pass rendered in 39 ms after data load; four AI-tab transitions took 6.2?23.7 ms. Signed-out, forbidden, missing/unavailable capture and in-progress states passed.
- Rejected/cached queries, DAX, intake-only/partial records, source anchors, tool pairing, request retries and secret/row filtering have unit coverage. The historical saved-run set supplies completed/Unresolved and ask-back cases. No historical timestamps are fabricated.
- `screens-final/` contains the final repeated visual/accessibility checks, including AI planned/raw/code, query checks/diff/code and phone views. `all-saved-screens/` holds the 32-run pass.

The previous full-suite attempt exposed a completion-marker ordering regression. The final COMPLETED capture marker now remains last; retained step events are flushed before it. Its existing sealed replay regression test passes without weakening the assertion. Repeated reservation IDs also retain each individual model request instead of replacing an earlier failed attempt.

## Rollout

The live revision before this task is `dia-demo-web--investigation-logs-1206`. It remains the rollback revision during staging. Final CI, immutable image digests and authenticated rollout results will be recorded in the PR after qualification; this document does not claim a deployment before those checks pass.

The final failed-draft screenshot review found nested repair-context descriptions becoming too narrow. Nested fields now stack, check names/status/reasons are immediately visible, and a captured schema check is consumed once rather than repeated in the grouped draft checklist. A regression test covers that grouping. Requested evidence screenshots are in `requested-screens/`.


## Staging packaging correction

PR #453 merged after all checks passed (6,592 passed, 65 skipped; eight shards green). Staging rendered the latest three completed runs, including rejected steps, and denied anonymous access. An initial history HTTP 500 cleared on repeat; no investigation was started. The first main-URL check returned 404 immediately after a traffic switch and traffic was rolled back.

Rollout review also found that the ServiceNow overlay Dockerfile still inherited an older portal base predating the deployed channel-logging change. The follow-up pins the exact pre-trace live portal digest and adds an image self-test that rejects a base without channel propagation. This is packaging only. Worker code, prompts, decisions, admission and routing are unchanged. Traffic remains on `dia-demo-web--investigation-logs-1206` while the replacement portal image qualifies.

The follow-up also fixes two final display issues: filtering keeps one visible tree row keyboard-focusable, and failed steps use a red hatched failure icon even when historical timing is unavailable. The browser regression now checks keyboard entry/navigation after every filter.

## Final release — 6 December 2026

This section supersedes the pending rollout notes above. PRs #453 and #454 merged into `demo-kit` after their final commits passed CI, including the full repository suite and all eight shards. No changes were merged into `main`.

- Portal: `dia-demo-web--run-trace-final-1206`, healthy, provisioning succeeded, 100% traffic. Immutable image: `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:51defc4f37d11ed5e8e01513659e3e8fa008f9fff2ec7045ce426ce0babdfbf0`.
- Worker: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:f6dc81edd3dc071e4d54e6d88a49dde739e078d896560015fc04e792ff14d29d`. Job identity and configuration were verified unchanged; only the template image changed. The portal deployment manifest also pins this qualified worker image.
- Portal rollback: `dia-demo-web--investigation-logs-1206`; previous image `ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:d79d216537cc736081c78a4cd9ecd4bc2b8eadd28ca0b7eabcc935675fdf1787`.
- Worker rollback: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:1dde601472b4adf1551e0f59ec0ac2d30027cac16f8b31e41de2e520c26338c4`.

Both the staging URL at 0% traffic and the main URL after promotion passed authenticated allow-list/history checks, rendering of the latest three completed captures (35, 17 and 24 steps, including 3, 1 and 1 failed steps), and anonymous access denial. The main URL served the exact qualified JavaScript asset. Receipts: `.local/run-trace/staging-final-browser-checks.json`, `main-final-browser-checks.json`, and `job-deployment.json`.

Open [a verified saved run](https://dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/run-trace.html?investigation=7f095d3031de40b78390158296824bfa), or use **Run trace** from an investigation. These IDs document smoke-test receipts only; they do not control application behavior.

Final screenshots are in `.local/run-trace/requested-screens/`: `investigator-tab-0.png` (planned), `investigator-tab-2.png` (raw), `investigator-tab-3.png` (code), `query-tab-0.png` (checks), `query-tab-2.png` (diff), `query-tab-1.png` (code), `failed-draft-tab-0.png` and `phone.png`. The repeated seven-viewport/light-and-dark pass is in `screens-release/`; all 32 saved-capture screenshots are in `all-saved-screens-release/`. Both reports have zero serious/critical axe findings. Reference comparisons are in `comparison/`.

Final performance receipt: 46 steps rendered in 25.3 ms after data load; tab changes took 6–25.6 ms. Thirty sampled query/result values matched the three source captures. The full suite reported 6,592 passed and 65 skipped; all eight shards passed.

No live investigations or model calls were started: AI spend was $0. Historical captures remain unchanged; missing historical timing/channel data is shown as not recorded. New worker executions retain the existing step events and build-time source index in the capture store. No new permissions, identities or resources were created.

Rollback commands (run only if needed):

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--investigation-logs-1206=100
az containerapp job update --resource-group rg-dia-platform --name job-dia-worker --image ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:1dde601472b4adf1551e0f59ec0ac2d30027cac16f8b31e41de2e520c26338c4
```
