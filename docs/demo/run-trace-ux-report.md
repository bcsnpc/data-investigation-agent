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
- `performance-states.json`: 46 steps rendered in 39 ms after data load; four AI-tab transitions took 6.2â€“23.7 ms. Signed-out, forbidden, missing/unavailable capture and in-progress states passed.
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
