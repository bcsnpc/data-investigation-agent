# DIA demo room

Worktree: `C:\temp\dia-r26-build`, branch `demo-kit`, based on qualified PR #437 head `892be561`. This kit does not modify the frozen HealthNet or R27 images. Do not use it to resume confirmation or ungraded HealthNet tickets.

## Start and stop

From the worktree:

```powershell
.local\llm-env\Scripts\python.exe scripts\demo_kit.py --manifest .local\demo-kit\manifest.json --port 8788
```

Open `http://127.0.0.1:8788`. Use Edge full screen (F11) for the projector. The health indicator says whether a qualified live runner is installed. The browser calls the same `/v1/health`, `/v1/investigations`, status and result endpoints. Its server-held API token is ephemeral, never displayed or stored in the browser. Requests cannot choose an image or execution command.

Stop with Ctrl+C **after the active run finishes**. If interrupted, preserve `.local/demo-kit/cases/` and `native/`: the submit intent and execution ID prevent blind duplicate submission. Reconcile the existing Azure execution and shared reservations before starting another live case. A new API process does not release pending admissions.

Fallback:

```powershell
.\dia-demo.ps1 -Ticket HN-011 -Replay -BaseUrl http://127.0.0.1:8788
# Omit -Replay only after the qualified live installation and funding checks pass.
```

## Running the talk

1. Check health and the SQL/free-allowance and funding receipts. Submit one qualified live ticket from the page at the start.
2. Explain the question and open the separate replay tab and show two **Replay** recordings while the live ticket runs. Choose 1× or 5×. Never describe a replay as live.
3. Return to the live case's URL at the end. Open its query evidence and handoff.

Every live attempt goes through `AzureCLIUser` and `RunHarness` → `dia run` → the existing `job-dia-worker`. Configuration uses the proven hash-checked file transport. Progress is projected from actual captured intake/query/check/verdict events; polling reads captures, not extra estate data. Final results are read from the sealed capture. No new investigation engine exists in the web server.

## Qualified choices

Each kept candidate has two actual browser-UI live runs matching its earlier graded finding. OpenAI grading credit expired; these are comparisons with earlier grades, not new independent scores.

| Ticket ID | Finding | Engine seconds, two UI runs | Opus cost, two UI runs |
|---|---|---|---|
| `form-v2-fixture-quantity-v1` | Deviation: 7,661 ? 8,765 at the rate join | 259.3 / 190.6 | $0.6825 / $0.8908 |
| `form-v2-record-absent-everywhere-v1` | As designed in checked scope, retention limit explicit | 187.0 / 188.3 | $0.5554 / $0.8363 |
| `form-v2-screenshot-record-01-v1` | As designed: unique 17-unit record matches source | 157.0 / 130.8 | $0.4883 / $0.3457 |
| `HN-011` | As designed: payment/reversal/repost net 1,939.26 | 318.0 / 196.2 | $0.5942 / $0.7532 |

Use the screenshot ticket for the live slot: fastest kept engine time 130.8 seconds. End-to-end UI time also includes startup, polling and publication. Full records: `demo-live-results.json`. Repeated-Gold record and HN-001 are dropped because their second answers were unresolved. No extra reasoning attempts or prompt tuning were used to qualify them.

```powershell
.\dia-demo.ps1 -Ticket form-v2-screenshot-record-01-v1 -BaseUrl http://127.0.0.1:8788
```

Omitting `-Replay` selects Live. The shell and UI use the same submit/status/result API and the same existing Azure runner, never a separate engine path.

## Fallbacks

- **API does not start:** check the console and local manifest paths; start replay-only without a live installation. If it still fails, use the backup video.
- **Live run exceeds 25 minutes:** leave it running and show a labelled replay. Do not resubmit. Retrieve the existing execution and result later.
- **SQL paused / 42119:** keep the free offer and AutoPause unchanged. Wait for the allowance reset; use a replay or video. The brief allows live attempts after December 1, 00:05 UTC (November 30, 18:05 Chicago).
- **AI provider fails or budget stops admission:** keep the capture, use a replay/video, and do not bypass the shared guard.

The demo has a $40 Anthropic ceiling and stops new admissions at $35. The shared dollar and physical ledgers remain authoritative, with the separate $8 protection intact. Per-run measured costs and pending claims are private under `.local/demo-kit/native/`. An approved round cap does not establish provider cash. Admission holds a conservative $4 forecast for the unchanged $3 actual-use worker stop, including its possible final-call overrun; pending or uncertain runs are not silently released. The independent cash bound carries across the month reset.

## Rehearsal and backup status

Two cold API/browser-process rehearsals were performed. **Two cold laptop boots were not performed**: rebooting would interrupt the owner's open work. This remains an owner rehearsal action; process restarts are not laptop starts.

Backup: `demo/recording/dia-demo-backup.mp4`, **6m 45.4s**, SHA-256 `7ae898f29128703a45cbae0391189584afd2840751d61c38c271fb3b8b6edabc`. Actual live submission/result and two labelled replays are shown. Waiting was edited and visibly disclosed; this is not continuous real-time footage. Private Cool Blob copy verified against Azure Content-MD5 without download; see `demo-backup-video.json`.

## Slide corrections from saved evidence

The 425-encounter gap belongs to **HN-001**, not HN-011: 250,000 − 249,798 = **202** soft-deleted encounters; 249,798 − 249,575 = **223** encounters belonging to deleted patients. The baseline saved read and final explanation support the split. HN-011 instead checks three distinct payment rows (payment, reversal, repost), net **1,939.26**, and was graded AS DESIGNED.

Official frozen HealthNet progress: **9 fully correct, 5 useful handoffs, 0 reviewed harmful across 18 graded outcomes**; the test is incomplete. R28's separate initial SuperVL development run: **0/8 correct, 0 useful handoffs, 0 harmful** (one grader), not a replacement official score. Those eight free-generation runs cost $0 each; wall-time min/median/max **6.98 / 347.97 / 575.73 seconds**, including the intake hold. Do not present the free-model generation cost as an Opus cost. Revised R28 attempts lacking complete grades are excluded from that distribution.

Latest practice Opus confirmation remains **14 correct, 2 useful handoffs, 0 reviewed harmful out of 21/25 completed**, guard 14/16 measured; it is incomplete and on its own frozen image. These are not demo scores or a passed gate. See `round-twenty-seven-summary.md` and `round-twenty-eight-fixes.md` for separate cohorts and limitations.


## Image and daily readiness

Worker pinned to `sha256:6886edf9de728fdfff8d3019875c4fffe44aa5f4a637f057403466866bdf0e55` (`dia-demo-2026-12`), source `d0ede114`. Do not rebuild or retag after rehearsal. Host-only display and polling source `f07f8979` passed 6,278 tests, 54 skipped, all eight shards; it did not publish or change the worker image.

Platform cost observations expire. Read native costs with the existing maintenance helper:

```powershell
.local\llm-env\Scripts\python.exe scripts\renew_platform_cost_observation.py --apply --output .local\demo-kit\cost-maintenance
```

Only after success, install its generated `.local/demo-kit/platform-cost-observation-current.json` as `.local/demo-kit/platform-cost-current.json`. A 429 is a failed refresh; never retimestamp an old receipt. Do not use `--publish-schedules` for the demo. Use Replay while a required observation is expired.

Explicit replay-only server fallback:

```powershell
.local\llm-env\Scripts\python.exe scripts\demo_kit.py --manifest .local\demo-kit\manifest-replay-only.json --port 8788
```

The December source restoration and scoped visibility checks passed: original source hashes restored, application model 7,661, warehouse model 8,765. These are observational snapshots, not proof of aligned versions or global absence of RLS. Frozen R27 and HealthNet checkpoints remain unchanged; no sealed answers were opened for rehearsal.

Shell live rehearsal completed: Azure `job-dia-worker-u2js9zi` Succeeded; same API, As designed, 299.24 seconds end to end / 255.55 seconds engine, four model calls, $0.688481. Receipt: `demo-shell-live-rehearsal.json`.


## Display refresh, December 1

The demo page follows the supplied `dia-ui-target.html`: readable ticket and chips, five progress pills, six role-based layer boxes, newest-first activity, concise verdict and math, calculation/limitations, routing, expandable query evidence and metrics. SQL/DAX stays behind details; raw JSON opens only on request. No AI writes the display prose. Unknown event kinds show Working and are logged. Native query timestamps are shown where available; other times are when the view observed the event.

Layer values are observations, not invented full-path proof. Noncomparable subset totals and diagnostic counts cannot overwrite a full total. Report stays unchecked when only the model was queried. A shared HealthNet warehouse is displayed once as Gold, with Silver unchecked. A bookmarked case has no original question in the existing status contract: this tab remembers its own submitted text; a new tab without it shows an explicit unavailable message rather than guessing.

All four replays pass the visible-text and layer-state checks, with unchanged returned JSON, zero AI calls and zero live admissions. Screenshots (in-progress and result for each) are in `.local/demo-kit/ui-screens/`; receipt `demo-display-check.json`. Repeat the browser check with:

```powershell
.local/demo-kit/browser-env/Scripts/python.exe scripts/check_demo_display_replays.py
```

## New questions, December 1

The dropdown now has three once-run questions under **New questions**: HealthNet people versus patient numbers, a missing Practice movement, and a Practice current-total/late-data question. The fourth proposed question stopped during setup at its existing request cap and is excluded. These are curated matching verdicts, not independent grades or twice-qualified backups. See `demo-new-questions.md` for every question, expected numbers, actual answer and wording cautions. Source presets are in `demo/new-questions.json`; the local manifest retains their captured replays. Current UI: http://127.0.0.1:8788.
