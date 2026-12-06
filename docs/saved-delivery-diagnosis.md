# Saved portal / ServiceNow delivery diagnosis

Owner date: 3 December 2026. Saved executions finished 4 December UTC. Branch `no-hardcoding`; baseline `fb6a7dc8`. No new live run, model call, estate read, deployment, merge or tag for this repair.

## Finding

This was a **delivery control-flow failure**, not failure to discover the cause. Both investigations fetched the notebook join, the visual definition and the measure expression. The portal wrote a causal Deviation draft twice. Code rejected it before the evaluator because `check_target_candidates` had not been called. The final generic handoff discarded the cause and definition citations; the evaluator then correctly rejected that weaker handoff.

The ServiceNow investigation initially encountered the same rule, then called `check_target_candidates` (its query 8), resubmitted its causal draft, and passed the blocking question check. Its other evaluator findings remained advisory. This is not evidence of different channel-specific reasoning rules; different model tool sequences reached the shared delivery code.

## Saved provenance

| | Portal | ServiceNow |
|---|---|---|
| Case | `5bea5d11ae504ccab5416ca6de974f85` | `36b3c187e2614c6ebc7732efb1d4eb59` |
| Worker capture | `b8ce0e1b-55ee-4953-b9e6-3f523ffe4b7a` | `390c4a67-762b-4de6-a4be-90ccd48fcce1` |
| Capture seal | `98457eda78189b003000e3937f414ff9c28a3c4d7fcfbf5e3dfd2e6369073570` | `289d7964e1d87df655e4e51ccb9f46e0c752871c6c4cbddd9806a422d6487d90` |
| Original result | Unresolved | Deviation |
| Queries | 9 attempts: 8 successful, 1 rejected member | 8 successful |
| AI calls / duration / original charge | 6 / 302.18 s / $0.973386 | 6 / 189.61 s / $1.076995 |

Read existing `captures/demo-kit/runner/` records only. Each manifest seal and downloaded record hash was checked. Original results remain unchanged. The regression fixture contains retained synthetic evidence, drafts and capture-file hashes, outside engine/admission/config code.

## Query comparison in execution order

| Portal | ServiceNow |
|---|---|
| Q1 model: Handled Quantity plus nonexistent Activity Entries; member rejection | Q1 model: Handled Quantity 8,765; rows 406 |
| Q2 Gold sum: 8,765 | Q2 Gold sum 8,765; rows 406; distinct movements 360 |
| Q3 source sum: 7,661 | Q3 source sum 7,661; rows 360 |
| Q4 model Handled Quantity alone: 8,765; supersedes Q1 for the requested measure | Q4 Silver sum 7,661; rows and distinct movements 360 |
| Q5 Bronze sum: 7,661 | Q5 Silver rate counts: product 7 has 2 |
| Q6 Silver sum: 7,661 | Q6 Bronze sum 7,661; rows 360 |
| Q7 Silver rate counts: product 7 has 2, other products 1 | Q7 Gold product 7 / rate version 2: 1,104 units, 46 rows |
| Q8 Gold product 7 grouped by rate version: each version 1,104 units, 46 rows | Q8 model scalar 8,765, through candidate-check tool after the first delivery rejection |
| Q9 Silver product 7 sum: 1,104 | — |

Exact executed/proposed query text and result rows are in `scripts/fixtures/saved-delivery-target-traces.json`. Both fetched notebook definition reference `case-evidence:0a4898bbbc7b513df5e5e206aab400f2e9ac816772cdddaa3c212bea42df209f`, visual reference `case-evidence:1829310b25820816af52cf83540c4f672dee6b0bb102c3c4c834903baa8fcb14`, and measure reference `case-evidence:232414aa4bd2459005cb73ac672f4d01c8ce6482f01c48e0326a84d1b7ef699d`.

The native notebook excerpt joins movements to rates by the product key. Both traces had the two-rate observation and an extra 1,104-unit copy. The portal's actual draft said:

> The notebook that builds the gold movement_values table joins each movement to product_rates on product_id alone, and product 7 has two rate versions in that table, so every product 7 movement appears twice.

This quoted saved draft is evidence for the regression, not a runtime template.

## Exact delivery failure

1. After Q9 the portal submitted its full causal draft (`MODEL_RESPONSE` ending `94fb8570416c67495b9357f449f34b04ecc55f69036bce43666a5807b3568ae2`). It omitted `selected_target`.
2. `delivery_coverage.candidate_resolution` raised `CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION`. The draft had cited the successful model recreation and retained native definitions, but the code required a particular tool call.
3. The next draft (`MODEL_RESPONSE` ending `b7209b8dd9a8bc02e550b6c4b4d15506083ead2598c2603551fcba2020610cd7`) supplied the explicit target but still hit the same rule.
4. At the loop limit, `Investigator.run/finish` constructed a generic `TOOL_OR_TIME_LIMIT` handoff and sent that to the evaluator with query IDs only. It omitted the existing cause and target/notebook definition citations.
5. The question check rejected that fallback: no cause; the earlier failed Activity Entries query was not an actual remaining blocker because Q4 reproduced the requested measure; the handoff failed to name the genuine delivery/target-validation issue. This was not an evaluator rejection of the original causal draft.

ServiceNow's first draft was also rejected by step 2. It used its next action for the candidate-check Q8, then resubmitted. The saved blocking question check passed. Advisory claims findings questioned the source-binding and refresh-history citations; those findings are preserved, not retroactively cleared.

## Generic repairs

- Reuse an already cited successful native measure recreation for a **single explicit target**, including the report/page/visual chosen during ask-back. The exact graph binding and parsed DAX measure must agree; a same-valued different measure never qualifies.
- Scope proof is deliberately narrow: the ticket must explicitly declare no filters; structured filter/date/record/user scope, contradictory scope language, missing definitions, unknown shapes, grouped visuals and native filter wrappers refuse reuse. The existing retained-report compiler checks the selected visual and report/page restrictions. This is stated-ticket scope, not a claim to have inspected the user's interactive browser filters. Filtered tickets continue through candidate checks until their scope can be proven; no guessed equivalence.
- Failed/truncated/uncited reads and ambiguous or incomplete candidate inventories cannot satisfy reuse. Existing source-read, native evidence, conclusion and evaluator checks still run.
- Rejection feedback now includes the actual rejected draft and exact reason. A target-only repair cannot erase its cause or cited evidence. The checkpoint retains that draft. If validation still fails or time expires, the handoff retains it as **unvalidated**, with the real blocking check; it never promotes rejected claims into an accepted answer or silently substitutes the generic weaker explanation. Substantive evaluator rejection and retry limits remain intact.
- No ticket wording, product, rate-version, expected number or table name is embedded in the runtime repair. Generic unfiltered-scope parsing is not admission matching. The evaluator is unchanged.

## $0 replay results and limits

`python scripts/replay_saved_target_delivery.py` revalidates the saved portal drafts and ServiceNow's final draft through reference normalization, target/scope coverage, conclusion validation and the native grounded-answer consumer.

| Saved draft | Before | After |
|---|---|---|
| Portal causal draft, target omitted | Candidate-check rule rejected | Deterministic checks PASS; explicit target filled from cited bound recreation; cause/direct answer unchanged |
| Portal causal draft, target supplied | Same rule rejected | Deterministic checks PASS; cause/direct answer unchanged |
| ServiceNow final draft | Delivered Deviation with recorded question-check PASS | Same candidate-check resolution and causal answer unchanged |

**This does not claim a new AI evaluator PASS.** No saved evaluator response exists for the portal's original causal drafts. Reusing the fallback rejection for a different draft, or borrowing ServiceNow's review, would be invalid. The offline result proves the code blocker is repaired and that the original cause survives. A fresh end-to-end/evaluator result remains pending owner approval for live calls. Machine receipt: `docs/saved-delivery-replay.json`.

Validation on source `04ce3aca`: **6,517 passed, 64 skipped, zero failures/errors; all 8 image shards passed**, workflow [47268939493](https://github.com/bcsnpc/data-investigation-agent/actions/runs/47268939493). Focused checks: 118 passed / 35 subtests. Broader replay: all 38 saved native outcomes unchanged, saved files unchanged, no classification regressions. Receipt: `docs/saved-delivery-verification.json`.

Qualification caught and corrected two issues before the final green run: the native scope helper belongs in `adapters/` under the platform-literal boundary; an older synthetic retry test changed causal text after a target-only rejection, so it now exercises those revisions after a cause-specific rejection. The new portal regression separately prohibits dropping cause/citations during a target-only repair. No guard baseline was relaxed.

No new live run, model call, estate read, deployment, merge or tag. The live portal/ServiceNow results remain the originals; a new AI evaluator/end-to-end result requires owner approval.
