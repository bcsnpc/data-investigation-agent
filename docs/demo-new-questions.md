# New demo questions: predeclared expectations

These are newly authored wordings for already-known behaviours, not unseen estate scenarios or independent quality scores. Native read-only SQL/DAX verification preceded every AI ticket. The sealed HealthNet answer files, ungraded HealthNet scenarios and remaining R27 confirmation tickets were not used.

The four expected verdicts and key numbers were recorded before admission; see `demo-new-questions-proposal.json` and its proposal hash.

## demo-new-practice-total - no numbers given

> The Movement Units number on Inventory Health is higher than the stock app even after I clear all filters. Where is the extra stock coming from?

Expected: **Deviation**. The product-rate join repeats product 7 movements; the extra 1,104 units appear when Gold is built. This is a technical difference, not a decision about which business total is intended.

Key numbers: source units: 7661, report units: 8765, gap: 1104, source product 7 units: 1104, model product 7 units: 2208.

Basis: Previously graded Practice quantity/fan-out behaviour and retained native join definition.

## demo-new-healthnet-people - As designed

> Why does Doctor Productivity show 57,764 Unique Patients when the patient list for those same visits contains 58,332 patient numbers? Are these counting different things?

Expected: **As designed**. The measure counts merged master-patient identities, not individual patient numbers; several patient numbers can refer to the same person. Choosing the intended definition remains a business-owner decision.

Key numbers: unique people: 57764, patient ids: 58332, difference: 568, eligible visits: 249575.

Basis: Already run and independently graded HN-003 only; no sealed answer or ungraded scenario.

## demo-new-practice-missing - missing record

> Movement 900099 is missing from Application Load Support. Could you check the stock app too and tell me whether it disappeared between the app and the report?

Expected: **As designed**. No matching current record is present in either the app or model, and none appears in the retained temporal history. This does not prove it never existed before the retention boundary.

Key numbers: source matching records: 0, model matching records: 0, retained matching versions: 0, earliest retained: 2026-10-23 22:43:47.943414.

Basis: Previously graded Practice absent-record behaviour, current-table temporal history only.

## demo-new-practice-late - late/stale-data question

> Is the stock report late? Application Load Support still shows 7,661 units. Has the stock app moved on to a different total, or is that its current total too?

Expected: **As designed**. The current app and report-model reads agree at 7,661 units on 360 records. There is no observed total difference demonstrating a late load; matching snapshots alone do not establish freshness, exact alignment or the automatic-update setting.

Key numbers: source units: 7661, model units: 7661, source records: 360, model records: 360, observed gap: 0.

Basis: Already verified restored Practice baseline and graded application-record path; no stale injection or remaining R27 ticket.

## Verification and run status

Current native reads confirm source7661/360, inventory model8765/406 with360 distinct movements, product7 source1104/model2208; application model7661/360; missing record0 in source/model/retained history since2026-10-23 22:43:47.943414. HealthNet warehouse and model both return57764 merged identities versus58332 patient IDs on249575 eligible visits. These are observational snapshots, not aligned-version proofs.

Seventeen conservative physical requests were charged across the bounded probes. Initial SQL probes failed because of probe-only protocol and child-policy propagation mistakes; their attempts remain recorded and charged. The corrected five-read probe passed every read with guards unchanged. An optional INFO.PARTITIONS query returned400; no successful refresh-time or new permission claim is made. No AI calls were used for verification.

The live outcomes below were recorded without changing these expectations. Each question is submitted once through the actual custom UI form on port8788, same API and Azure RunHarness. The older elevated8787 listener could not be stopped without privilege escalation; no elevation or setting change was attempted.


## Once-only live results

Three of four expected verdicts matched and are kept under **New questions** at `http://127.0.0.1:8788`. These are one-run curated questions, not a blind evaluation or independent new grades. All four went through the actual custom-text UI, the same API and RunHarness, on unchanged pinned image6886. None was rerun.

| Question | Expected | DIA | UI end-to-end seconds | Engine seconds | Actual Opus USD | Keep |
|---|---|---|---:|---:|---:|---|
| demo-new-practice-total | Deviation | Unresolved | 227.82 | 152.76 | 0.229839 | no |
| demo-new-healthnet-people | As designed | As designed | 269.93 | 198.08 | 0.520228 | yes |
| demo-new-practice-missing | As designed | As designed | 260.13 | 194.99 | 1.013403 | yes |
| demo-new-practice-late | As designed | As designed | 209.67 | 146.71 | 0.581137 | yes |

### demo-new-practice-total

Actual DIA answer (opening paragraph, unchanged):

> The investigation did not establish completion; partial case evidence is retained.

Review: Mismatch. Setup exhausted the unchanged 40-request physical cap before a data query or calculation definition was admitted. No deviation finding was established; dropped without rerun or cap change.

AI calls: 1; retained query records: 0; physical requests: 40. Engine status: INTERRUPTED; Azure status: Failed. Full answer and capture seal: `demo-new-questions-results.json`.

### demo-new-healthnet-people

Actual DIA answer (opening paragraph, unchanged):

> Yes, they count different things. The Unique Patients card shows 57,764 because it counts distinct MPI (master patient index) survivor IDs, so source patient records merged into one person count once. The 58,332 patient numbers are distinct encounter-level patient_id values on the same 249,575 visit rows.

Review: Match. Model and warehouse both return 57,764 merged identities and 58,332 patient numbers on 249,575 visit rows. The answer explains identifier merging, leaves the actual export source and freshness unconfirmed, and routes the intended counting rule to a business owner.

AI calls: 4; retained query records: 3; physical requests: 26. Engine status: ANSWERED; Azure status: Succeeded. Full answer and capture seal: `demo-new-questions-results.json`.

### demo-new-practice-missing

Actual DIA answer (opening paragraph, unchanged):

> No. Movement 900099 did not disappear between the stock app and the report, because the stock app does not have it either. It is missing at all three steps: the app table, the landing table and the report model. The app's own version history has no trace of it either, so there was never a copy for the load to bring across.

Review: Verdict and key-number match: zero current matches in app, Bronze and model; zero retained versions, including at the latest load time. The answer explicitly says states before 2026-10-23 22:43:47 are unknown. Wording caution: its opening says there was never a copy for the load; that must be read only within the retained/latest-load scope, not as proof the record never existed. Kept by the requested verdict criterion; caution retained transparently.

AI calls: 8; retained query records: 9; physical requests: 34. Engine status: ANSWERED; Azure status: Succeeded. Full answer and capture seal: `demo-new-questions-results.json`.

### demo-new-practice-late

Actual DIA answer (opening paragraph, unchanged):

> No, the report is not late. The stock application has not moved to a different total: 7,661 units is its current total. The landing table and the Movement Units measure also show 7,661.

Review: Match for the current-total question. Model, Bronze and current app each return 7,661, and the app as of the latest successful load also returns 7,661. The answer explicitly leaves automatic updates and aligned snapshots unconfirmed. Its not-late wording must be understood as no observed total lag, not a proof of freshness in every respect.

AI calls: 4; retained query records: 5; physical requests: 28. Engine status: ANSWERED; Azure status: Succeeded. Full answer and capture seal: `demo-new-questions-results.json`.

## Cost, checks and limits

This batch cost **$2.344607**, across17 model calls. The authoritative shared stop counter is **$14.604790 / $35**, with the existing$8 protection unchanged. An additional **$2.516439** was already in shared usage before this batch, compared with the previous published demo checkpoint; it is not attributed to the four tickets, and remains counted by the guard. Do not calculate this batch's cost from that entire shared delta.

All128 December model reservations are settled, no violation is latched, and no demo claim remains pending. Monthly physical usage is987/9000: investigation745/6405, SCAN229/2500, restoration13/95 (82 remaining). The new four ticket runs used128 physical requests; verification charged17 more conservatively. No allowance, cap, permission or resource setting was changed. No estate write or injection occurred.

The dropped no-number question used its40-request setup ceiling without admitting a layer or issuing a data query. This is a setup/budget failure, not evidence for or against the known fan-out cause. The limit was not increased and the ticket was not retried.

The missing-record answer's opening "never a copy" wording is broader than the retained evidence. Its explicit limitation says states before2026-10-23 are unknown; present it only with that limitation. Similarly, "not late" means no observed current-total lag here, not proof of aligned versions or the automatic-update setting. These cautions remain visible in the report; the answers and tapes were not edited to remove them. No formal harmful-score claim is made.

The original four twice-run presets remain separate. The three new questions are raw-text presets with no saved intake or expected answer passed to the model. The HealthNet allowlist adds only this owner-approved paraphrase of already-gradedHN003, with its provenance recorded in the local installation; it is not represented as a previously graded new wording.

## Final replay-only checks

Twenty-one focused tests passed. All four original replay presets and all three new presets pass browser checks: readable visible text, correct layer states, unchanged raw result JSON and no JavaScript errors. The original presets also pass the mobile layout check. These checks used zero model calls and zero live admissions. Screenshots and their SHA-256 hashes are listed in `demo-new-questions-check.json`.

The three kept raw-text presets are committed in `demo/new-questions.json` and installed in the local seven-ticket manifest. They carry neither saved intake nor expectations. The frontend adds the New questions group and displays multi-count comparisons without treating diagnostic counts as layer totals. No engine, API contract, runner or worker image was changed.
