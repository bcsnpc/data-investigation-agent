# Demo fixes: qualification and live comparison

Completed 2026-12-01 on `demo-fixes`, based on `demo-kit`. Draft PR [440](https://github.com/bcsnpc/data-investigation-agent/pull/440) targets `demo-kit`; no merge or tag. The evaluator is unchanged. All five authorized tickets ran exactly once through the real demo UI, API and existing Azure runner.

## Inventory and diagnosis

Before editing, the case inventory found no submissions for the other seven new filtered questions. They were not run. The submitted question had two earlier setup-cap stops, a zero-model-cost worker-spec failure, and a completed Unresolved answer; all remain recorded. One same-text case awaits report selection without an admitted worker. No existing result was overwritten.

The failing trace already contained a correct first draft. Intake discarded the explicit comparison figure, causing the display-verification check to reject it. Repair produced Unresolved, carried a recovered timeout as a blocker, and omitted decisive rows from the findings preview.

## Three generic fixes

1. Preserve an explicitly role-labelled comparison figure and its ticket-token provenance when the mapper emits NOTHING. Use EXPECTED_NUMBER when no source identity was mapped, without inventing a source ID. Existing mapped comparisons retain their behavior. Distinct competing figures require resolution; dates and identifiers do not become comparisons.
2. Give investigation and repair context the read-attempt history. Exact same-query recoveries are labelled recovered; a different query requires proof of the same target and scope. Failures remain on the tape. Generic instructions require reconciling recovered blockers before delivery.
3. Include every already-returned row of bounded results in findings rather than the first three. Native truncation remains explicit. This creates no query, value or causal conclusion.

Runtime code contains no ticket-specific values, products or table names. Regression fixtures contain saved Practice evidence. Evaluator and conclusion-contract source are unchanged from the parent.

## Qualification

- 58 focused tests passed.
- Full repository suite: **6,301 passed, 54 skipped**, zero failures/errors.
- **8/8 image shards passed**. Three saved-data regression tests execute in the full repository gate; they skip inside the public code-only image, which excludes their JSON fixture. Generic regression tests execute inside the image.
- Full engine replay: **22/22 saved captured investigations passed**, without classification regressions or missing saved boundaries. Six original preflight traces also passed. Replay preserves saved intakes and model responses; it does not claim to reclassify old failures.
- Separate saved-outcome/contract replay: 22 outcomes unchanged. The recorded correct first draft passes counterfactual validation with the comparison preserved; this is not a new quality score.
- Four original browser replay views passed desktop/mobile checks with unchanged raw results. Qualification used no paid model calls.

Qualification [workflow 46767669297](https://github.com/bcsnpc/data-investigation-agent/actions/runs/46767669297) built source `ae0e625bc552e7b95d71c0eba3368acf95399674`.

New alias `dia-demo-2026-12b` pins:

`ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:a526d490eec166977dce73c714e55d2ffbd49e92d7d546620a53ef44d7a818e2`

Fallback `dia-demo-2026-12` remains unchanged:

`sha256:6886edf9de728fdfff8d3019875c4fffe44aa5f4a637f057403466866bdf0e55`

Receipts: [qualified image](demo-fixes-qualified-image.json), [engine replay](demo-fixes-engine-replay.json), [saved-outcome replay](demo-fixes-replay.json).

## Before and after

Times are API elapsed seconds, measured consistently before/after, excluding a wait for report-selection replies. Costs are actual recorded AI usage. These single runs are not statistical performance measurements.

| Ticket | Before verdict | After verdict | Seconds before -> after | AI USD before -> after |
| --- | --- | --- | --- | --- |
| Filtered Movement Units (North, receipts, 10-14 September) | Unresolved | Deviation | 399.99 -> 384.80 | 1.304690 -> 0.974199 |
| Original quantity discrepancy | Deviation | Deviation | 323.29 -> 200.16 | 0.786644 -> 0.639178 |
| Record absent everywhere | As designed | As designed | 306.47 -> 296.65 | 0.613116 -> 0.925542 |
| Screenshot record explanation | As designed | As designed | 324.15 -> 193.85 | 0.630285 -> 0.410375 |
| HN-011 Collections | As designed | As designed | 410.74 -> 384.26 | 0.486394 -> 0.613227 |

The filtered answer identifies the complete 239-unit gap: source/Bronze/Silver total 1,420; Gold/model total 1,659. The affected contribution is 239 before the join and 478 after it, with two matching rate rows. A later successful DAX read supplies 1,659 despite an initial timeout; the obsolete timeout is no longer a delivery blocker. No delivery repair was needed for this ticket or the original quantity demo.

The quantity demo retains 7,661 -> 8,765 and its 1,104-unit duplicated contribution. The absent-record answer establishes current absence, while retention beginning October 23 cannot establish September history. The screenshot retains stored units 17 unchanged across checked layers. HN-011 retains one account, three distinct payment records and net Collections 1,939.26.

All five Azure executions read back **Succeeded**, on the exact qualified digest, with sealed captures. The local demo admission ledger has no open reservations. [Detailed results](demo-fixes-results.json) preserve case/execution IDs, queries, model calls, costs and evaluator findings.

New five-run AI spend: **$3.562521**. Shared demo-round spend: **$20.114762 / $35**, with **$8 protected** unchanged. No limits increased, no estate writes or permissions changed, and no additional new questions ran. The active local demo API pins 12b; the old image remains available as fallback.

## Remaining limitations, not waived

All five core verdicts match the expected demonstration outcomes, and the unchanged evaluator question/support/target checks pass. However, **every answer has an advisory claims failure**; evaluator `approved` is false, with no blocking failures under the existing slim mode. This is not a claim of independently graded fully correct answers or zero harmful claims.

- Filtered and original quantity: uncited model-binding and refresh/schedule assertions.
- Absent record: uncited model/pipeline linkage and an unverified latest-run claim from an incomplete listing. Current absence is established; pre-retention history is not.
- Screenshot record: uncited pipeline-history assertions and their claimed lack of effect on the record.
- HN-011: equates the unseen user export entries with the queried payments, although the export was not read. The model display name is also uncited. The queried account/payment facts and net total are established separately.

The existing UI diagram has a display limitation for filtered aggregates and some sum-plus-count rows: it can leave the large layer values blank or say a comparable pair was not confirmed even though the evidence and final answer contain the pair. This task changed no display code and did not mask the issue. Warnings and original evidence remain in the result receipts; no extra grading or live rerun was performed.
