# DIA demo room

Worktree: `C:\temp\dia-r26-build`, branch `demo-kit`, based on qualified PR #437 head `892be561`. This kit does not modify the frozen HealthNet or R27 images. Do not use it to resume confirmation or ungraded HealthNet tickets.

## Start and stop

From the worktree:

```powershell
.local\llm-env\Scripts\python.exe scripts\demo_kit.py --manifest .local\demo-kit\manifest.json
```

Open `http://127.0.0.1:8787`. Use Edge full screen (F11) for the projector. The health indicator says whether a qualified live runner is installed. The browser calls the same `/v1/health`, `/v1/investigations`, status and result endpoints. Its server-held API token is ephemeral, never displayed or stored in the browser. Requests cannot choose an image or execution command.

Stop with Ctrl+C **after the active run finishes**. If interrupted, preserve `.local/demo-kit/cases/` and `native/`: the submit intent and execution ID prevent blind duplicate submission. Reconcile the existing Azure execution and shared reservations before starting another live case. A new API process does not release pending admissions.

Fallback:

```powershell
.\dia-demo.ps1 -Ticket HN-011 -Replay
# Omit -Replay only after the qualified live installation and funding checks pass.
```

## Running the talk

1. Check health and the SQL/free-allowance and funding receipts. Submit one qualified live ticket from the page at the start.
2. Explain the question and open the separate replay tab and show two **Replay** recordings while the live ticket runs. Choose 1× or 5×. Never describe a replay as live.
3. Return to the live case's URL at the end. Open its query evidence and handoff.

Every live attempt goes through `AzureCLIUser` and `RunHarness` → `dia run` → the existing `job-dia-worker`. Configuration uses the proven hash-checked file transport. Progress is projected from actual captured intake/query/check/verdict events; polling reads captures, not extra estate data. Final results are read from the sealed capture. No new investigation engine exists in the web server.

## Candidate list and qualification

| Candidate | Intended demonstration | New demo qualification |
|---|---|---|
| Practice 7,661 → 8,765 | Fan-out deviation | Pending two UI live runs |
| Practice repeated Gold record | Record duplication | Pending two UI live runs |
| Practice absent record | Checked missing record | Pending two UI live runs |
| Practice screenshot | Investigate the pictured record | Pending two UI live runs |
| HN-001 | Visits, implemented exclusion rules | Pending two UI live runs |
| HN-011 | Collections, payment/reversal/repost | Pending two UI live runs |

Earlier saved recordings are available for testing the UI only and labelled **earlier recording**. They are not a claim of two successful demo-image runs. The kept list, fastest ticket and measured live-slot time will be filled from new results, never guessed.

## Fallbacks

- **API does not start:** check the console and local manifest paths; start replay-only without a live installation. If it still fails, use the backup video.
- **Live run exceeds 25 minutes:** leave it running and show a labelled replay. Do not resubmit. Retrieve the existing execution and result later.
- **SQL paused / 42119:** keep the free offer and AutoPause unchanged. Wait for the allowance reset; use a replay or video. The brief allows live attempts after December 1, 00:05 UTC (November 30, 18:05 Chicago).
- **AI provider fails or budget stops admission:** keep the capture, use a replay/video, and do not bypass the shared guard.

The demo has a $40 Anthropic ceiling and stops new admissions at $35. The shared dollar and physical ledgers remain authoritative, with the separate $8 protection intact. Per-run measured costs and pending claims are private under `.local/demo-kit/native/`. An approved round cap does not establish provider cash. Admission holds a conservative $4 forecast for the unchanged $3 actual-use worker stop, including its possible final-call overrun; pending or uncertain runs are not silently released. The independent cash bound carries across the month reset.

## Rehearsal and backup status

Two cold **application-process** rehearsals can be done without rebooting the owner's laptop. They must not be reported as cold laptop starts. Two full live rehearsals and the ≤8-minute clean backup recording remain pending until live qualification. Intended backup location: `demo/recording/dia-demo-backup.mp4`; large videos stay out of git. Do not claim this file exists until recording is verified.

## Slide corrections from saved evidence

The 425-encounter gap belongs to **HN-001**, not HN-011: 250,000 − 249,798 = **202** soft-deleted encounters; 249,798 − 249,575 = **223** encounters belonging to deleted patients. The baseline saved read and final explanation support the split. HN-011 instead checks three distinct payment rows (payment, reversal, repost), net **1,939.26**, and was graded AS DESIGNED.

Official frozen HealthNet progress: **9 fully correct, 5 useful handoffs, 0 reviewed harmful across 18 graded outcomes**; the test is incomplete. R28's separate initial SuperVL development run: **0/8 correct, 0 useful handoffs, 0 harmful** (one grader), not a replacement official score. Those eight free-generation runs cost $0 each; wall-time min/median/max **6.98 / 347.97 / 575.73 seconds**, including the intake hold. Do not present the free-model generation cost as an Opus cost. Revised R28 attempts lacking complete grades are excluded from that distribution.

Latest practice Opus confirmation remains **14 correct, 2 useful handoffs, 0 reviewed harmful out of 21/25 completed**, guard 14/16 measured; it is incomplete and on its own frozen image. These are not demo scores or a passed gate. See `round-twenty-seven-summary.md` and `round-twenty-eight-fixes.md` for separate cohorts and limitations.


Nov30 cash/readiness checkpoint: owner confirmed Anthropic USD121.14; demo cap40/stop35 and protection8 unchanged. Ledger receipt docs/demo-owner-credit-20261130.json preserves counters. Offline replay UI was checked again, including readable layer names and explicit Replay label. Local demo/recording/offline-replay-rehearsal.mp4 is a 75-second REPLAY-ONLY rehearsal, not the required final live backup or a cold-laptop rehearsal. Practice discovery needs exact scoped native metadata and readability receipts; a whole-workspace diagnostic is not a readiness result. No live demo run admitted.

Current qualified image and bounded native-read receipts: [demo readiness](demo-readiness-check.md). Exact1366x768 isolatedEdge replay check PASS. Two practice visibility proofs and the source renewal/restore remain before live qualification. These are not model-quality scores.


Shell rehearsal requirement (owner December 1): `./dia-demo.ps1 -Ticket <kept-ticket-id>` defaults to **live** and posts to the same `/v1/investigations` endpoint used by the browser. It polls the same status/result endpoints and opens the same result page; `-Replay` is the explicit recorded alternative. Include one actual shell live run in the rehearsal log, in addition to both browser runs per candidate, and charge it to the same demo cap. Until recorded, this remains pending.
