# Demo kit results

**Four demo candidates qualified with two matching live UI results each.** One additional shell live rehearsal succeeded through the same API and Azure runner. Draft PR #439 remains unmerged; no tag was created.

The qualified investigation image remains `sha256:6886edf9de728fdfff8d3019875c4fffe44aa5f4a637f057403466866bdf0e55`, source `d0ede114`. Host-only display and polling repairs are on `f07f8979`; they did not publish or change the worker.

| Ticket | Run | Verdict | Engine seconds | UI seconds | Opus USD | Kept |
|---|---|---|---:|---:|---:|---|
| form-v2-fixture-quantity-v1 | 1 | Deviation | 259.3 | 387.4 | 0.682464 | yes |
| form-v2-fixture-quantity-v1 | 2 | Deviation | 190.6 | 256.7 | 0.890812 | yes |
| form-v2-record-repeated-gold-v2 | 1 | Deviation | 160.8 | 232.7 | 0.745148 | no |
| form-v2-record-repeated-gold-v2 | 2 | Unresolved | 245.8 | 329.5 | 1.251021 | no |
| form-v2-record-absent-everywhere-v1 | 1 | As designed | 187.0 | 265.5 | 0.555377 | yes |
| form-v2-record-absent-everywhere-v1 | 2 | As designed | 188.3 | 282.1 | 0.836278 | yes |
| form-v2-screenshot-record-01-v1 | 1 | As designed | 157.0 | 218.6 | 0.488314 | yes |
| form-v2-screenshot-record-01-v1 | 2 | As designed | 130.8 | 187.7 | 0.345733 | yes |
| HN-001 | 1 | As designed | 284.4 | 338.1 | 0.609791 | no |
| HN-001 | 2 | Unresolved | 191.3 | 260.5 | 0.774538 | no |
| HN-011 | 1 | As designed | 318.0 | 373.5 | 0.594218 | yes |
| HN-011 | 2 | As designed | 196.2 | 298.5 | 0.753186 | yes |

Use the screenshot ticket for the live slot: fastest kept engine time 130.8 seconds. Its separate shell rehearsal took 299.24 seconds end to end (255.55 engine), four model calls and three successful queries, costing $0.688481. Azure `job-dia-worker-u2js9zi` Succeeded. The raw value 17 belongs uniquely to movement 2 in the selected scope and is copied unchanged. See `demo-shell-live-rehearsal.json` for command, endpoints, run ID, pinned image and capture seal.

Repeated-Gold and HN-001 are dropped because their second results were unresolved. Repeated-Gold reached a delivery rejection/no-new-read stop. HN-001 encountered source transport failures (inner SQL error not retained) and later invalid cross-database query construction; the exact transport cause is unestablished. Neither was tuned or retried to make the demo pass.

## Plumbing and retained failures

- The first fixture UI attempt failed before Azure or AI because the exact capture output binding did not follow the new demo prefix. Cost $0. The generic repair rebinds exactly one existing grant; missing/duplicate grants still refuse.
- The original HN-011 UI attempt failed during a host status GET while Azure actually Succeeded. Its original UI failure remains intact. The same execution was recovered without resubmission; its actual $0.528383 is included. The failure did not retain enough stderr to identify its exact HTTP cause. New host polling retries only transient GET failures within the original deadline; permission failures still refuse. Two subsequent fresh HN-011 UI runs qualified.
- The layer display now compares equivalent integer SUMs independent of output alias only when native metadata and unfiltered scope support it. Presentation replay preserved classifications, answers and evidence. No reasoning or investigator prompt changed.

## Spend and safety

**Total Anthropic spend: $9.743744**: twelve assessed UI runs $8.526880, recovered unscored polling attempt $0.528383, shell live $0.688481. No new grading calls. All 81 December model reservations are settled, violation latch false, and pending demo claims empty. Demo cap $40, stop $35 and protected $8 remain enforced. Cash confirmation was owner-reported $121.14; no December cash grant was assumed.

Physical ledger at 2026-12-01T07:16:32.676491+00:00: 595/9,000; SCAN117/2,500, investigation465/6,405, restoration13/95, leaving82 restoration requests. Existing counters were not reset.

Original source business/schema hashes and application 7,661 were restored; warehouse model reads 8,765. No demo injections or permission changes. All 248 frozen R27 checkpoint members and HealthNet config hashes remain unchanged. No sealed answers were read. The final execution-list control GET failed; all individually admitted demo executions have terminal receipts, and no pending demo claim remains. No empty global queue is inferred from the failed GET.

## Qualification, recordings and limits

Full suite: **6,278 passed, 54 skipped, zero failures/errors**. All **8/8 image shards** passed. Final focused API/admission/preflight tests:18 passed. Actual worker-image preflight: six saved classifications unchanged, both estate configs pass, zero estate/model calls. Final replay projections preserve answers and query evidence, with one recording per kept ticket. Installed Edge checked fixture Replay at5? and HealthNet Replay at1? at1366?768: no horizontal overflow or JavaScript errors; query evidence expands. See `demo-final-ui-check.json`.

Backup `demo/recording/dia-demo-backup.mp4`: **6m45.4s**, 5,176,736 bytes. SHA-256 `7ae898f29128703a45cbae0391189584afd2840751d61c38c271fb3b8b6edabc`. Actual live submission/result and two labelled replays; waiting edited with visible disclosure. Existing private Cool Blob copy verified with Azure Content-MD5, no download.

**Cold laptop boots remain outstanding.** Two cold API/browser-process rehearsals were performed, not Windows reboots. Owner action recorded to avoid interrupting open work. Neither the backup nor the tests claim a continuous laptop-boot rehearsal.

## Slide facts and evaluation limits

- The425 encounter gap is **HN-001**, not HN-011:202 soft-deleted encounters plus223 encounters belonging to deleted patients. HN-011 is payment/reversal/repost net1,939.26.
- Already-graded initial R28 SuperVL development:0/8 fully correct,0 useful handoffs,0 harmful (one grader); generation cost min/median/max$0/$0/$0, wall seconds6.98/347.97/575.73 including an intake hold. Revised ungraded attempts excluded.
- Official frozen HealthNet:9 correct,5 useful handoffs,0 reviewed harmful,18/27 graded; incomplete.
- Practice Opus confirmation:14 correct,2 useful handoffs,0 reviewed harmful,21/25 completed; guard14/16 measured of20 required. Not a passed gate.

Demo cases are known-ticket selections compared with earlier graded results because OpenAI credit expired. They are not independent new scores and are not added to official cohorts. No new independent harmful-error count is claimed. Start/stop commands, fallbacks and demo order are in [the runbook](demo-runbook.md).
