# Demo UI v5

Branch starts from demo-kit d40fbc12975e21e983cf15292a5e6f373a557bde, which includes the generic intake/comparison fixes and explicit-send ask-back. Display-only rebuild following the owner's dia-v5.html reference, inspected in Edge (example, submit, report choice, tabs and expanded query details).

Uses the supplied Segoe/Fluent visual system, compact form and answer panel, horizontal native lineage, Activity/Evidence/For developers tabs, and Details sidebar. No engine, prompt, evaluator, runner-event or API contract changes. Summary is client display metadata; screenshots use the existing base64 PNG/JPEG request field. Ask-back keeps the same reply endpoint and pause behavior.

Content derives from recorded result fields. Diagnostics prohibited by the owner are omitted from visible prose; full unmodified results remain behind View raw result. Technical object names preserve underscores; display names may omit internal short suffixes. Query previews show aggregate values or key rows rather than only a row count. Source text is split only at sentence boundaries. No recommendation about which value to use is invented when the result does not establish it.

Lineage uses native graph links, including side inputs. Repeated identical metadata nodes share a rendered box with all original edges retained. Column/relationship metadata stays in evidence rather than becoming an extra data-layer node. Unknown links are not guessed. Browser-local history lists only runs opened in that browser, because the unchanged API has no list endpoint.

Qualified saved replay set includes original 32 recordings plus seven current completed API case snapshots, including today's Coastal run; this count includes overlapping native executions retained under API case IDs. No replay or UI-build AI calls. Full suite and eight image shards passed before the two authorized live checks. Spend before admission was $25.571568 / $35; existing guard and $8 protection remained unchanged.

Screenshots: .local/demo-kit/ui-screens-v5/. Worker remains dia-demo-2026-12d; original dia-demo-2026-12 and frozen R27/HealthNet images untouched. No worker-side runtime file changed, so no 12e rebuild is needed. No main merge/tag.


Final content behavior: the compact answer shows up to four full sentences from direct_answer and up to two user-relevant undecided sentences. Numeric tokens must be supported by retained query/definition evidence or the displayed subtraction; unsupported sentences are omitted from the compact panel and remain in the full recorded result. For developers retains the full undecided list after filtering the explicitly prohibited diagnostics. Original SQL and answer bytes remain unchanged in saved results; copied query text is the original. Visible definition JSON is rendered without raw JSON delimiters under the owner's no-raw-content rule.

Report choices preserve the actual candidate names, including short suffixes when present, so separate reports cannot become visually indistinguishable. This is a display exception to optional display-name suffix removal, not a change to intake, routing or ask-back behavior.

Qualification source: 65520dc1 (runtime UI 317ee8c1). Workflow 46809933384 passed the full repository suite (6,316 passed, 61 skipped) and all eight image shards with live access disabled and publish=false. The earlier full run found one obsolete static-HTML assertion, with 6,315 other tests passing; that test now checks the active dynamic UI rather than the retired static labels. No engine assertion was changed.

Offline results: 44 focused tests passed; 39/39 saved browser replay records passed, with original result JSON unchanged. Every Activity, Evidence and For developers view passed the visible-content rules and page-overflow checks at 1366x768, 1920x1080 and 390x844. Compact-answer numbers are checked against retained evidence and the explicit gap calculation. Copied queries preserve the exact recorded text. The mocked ask-back check verifies selection does not submit; Send does. Screenshots include form, running, finished and each tab, plus the separate waiting-for-answer fixture.

The 39 records include overlapping API case snapshots; this is a UI replay count, not 39 independent investigation scores. No AI or estate call was used for these checks.

Coastal completed through the UI on unchanged 12d (case e98bbd36063c470498dc7b4054306965): Deviation, 336.03 seconds end to end, $0.981291, matching the earlier verdict. One report question was answered with explicit Send. Nine query records (including a timeout), two definitions, 13 lineage nodes; no JavaScript errors or prohibited visible text. The original run was Deviation, 179.45 investigation seconds, $0.967883. Runtime result duration for the new run is 287.73 investigation seconds; API duration additionally includes admission/startup/publication. Neither run was independently regraded for this display task.

## Live results

Both tickets ran once through the new Edge UI on unchanged dia-demo-2026-12d. No additional live runs or model calls were made. Earlier and new investigation times use the same result field; total API time includes startup and publication. Verdict matching is comparison with the retained earlier outcome, not a new independent grading pass.

| Ticket | Earlier verdict | New verdict | Earlier investigation | New investigation | New end-to-end | Earlier cost | New cost |
|---|---|---|---|---|---|---|---|
| coastal | Deviation | Deviation | 179.45s | 287.73s | 336.03s | $0.967883 | $0.981291 |
| quantity | Deviation | Deviation | 279.09s | 152.48s | 197.32s | $0.677616 | $0.480460 |

Both pages passed live visible-content and overflow checks with no JavaScript errors; lineage rendered (Coastal 13 nodes, quantity 11). Coastal asked one grounded report question and resumed only after Send; quantity asked none. Coastal retained one read timeout and continued. Captures and receipts remain saved. No SQL paid setting or estate/model permission changed.

This task spent $1.461751; total demo spend is $27.033319 / $35. All local demo admission claims are settled. Screenshots are under .local/demo-kit/ui-screens-v5/ (live-coastal and live-quantity plus 39 replay folders).

Use dia-demo-2026-12d. No runner-side file changed, so 12e was not built. Original fallback remains dia-demo-2026-12. The change merges into demo-kit only and updates draft PR #439; no main merge or tag.


## Responsive follow-up
The owner's screenshot exposed a missed layout defect: event markup has two children (marker, content), while the copied CSS allocated three columns (56px, 18px, remaining space). Text landed in the 18px column and wrapped vertically. Activity now uses a 12px marker plus the full remaining content width, with a non-wrapping timestamp above the sentence.

The owner also superseded the original allowance for internal lineage scrolling. Native nodes now reflow into width-dependent bands, retaining side inputs and existing native edges; resizing redraws positions without querying anything. Node labels retain their readable size rather than shrinking the whole graph. No horizontal lineage scroll is needed at the tested desktop and phone widths. Regression checks measure actual visible activity text width and lineage scroll width, in addition to the earlier page-overflow and content checks. Display only; no live/model calls or engine changes.

Follow-up validation: 23 focused tests passed, the augmented layout browser test passed, and all 39 saved replay records passed the new visible-text-width and lineage-overflow assertions at 1366, 1920 and 390 pixels. Original raw results are unchanged. Updated screenshots remain in .local/demo-kit/ui-screens-v5/. No new AI cost.


## Number trail
The main graph is replaced by an Answer-panel number trail, directly below the calculation. It uses one evidenced value per layer in source-to-report order, collapses same-value objects into a tooltip, excludes model fields and lookup reads, and names the Model measure and Report visual. The report value is the recorded measure recreation for that visual, not a new screenshot read. The first differing layer is red; downstream values carry red text. A cause step is shown only when the captured definition supports the answer's join/build explanation; side-input notes require retained native links. Missing evidence produces no box.

The trail fills from existing events, uses straight arrows and wraps without crossing lines on smaller windows. On phone widths it uses more rows to retain readable boxes. The original trail release kept the full graph in For developers; the drawer update below supersedes that placement. No engine, prompt, rule, API or runner changes; no model/live calls. Saved replay coverage now includes the owner's completed Declared predicate ticket and all other locally saved completed live cases (51 recording entries, including overlapping snapshots). Qualification source is 0264b334. All 51 browser replays and eight image shards passed. Full repository suite: 6,317 passed, 61 skipped; 24 focused tests passed. Workflow 46815978734 completed successfully with publish=false.

Trail screenshots: .local/demo-kit/ui-screens-v5/trail/. The owner's Declared predicate saved run shows Source app 133, Silver 133, the captured build step and linked rates input, Gold 266, Model 266 and Report 266. Bronze is omitted because that run did not read it. The full graph expand/collapse check passed on that completed case without any POST. Legacy result formats retain their original query evidence; replay-only presentation supplies only recorded layer mappings and exact SQL FROM object names, with missing model/visual bindings left absent.


## Full-lineage drawer (display only)

View full lineage above the unchanged number trail opens a non-modal, 480-pixel right drawer (viewport width on narrow screens). The answer is not dimmed. Close with the cross or Escape; a trail-box click scrolls to its layer. The developer tab no longer contains a graph.

The vertical path uses recorded nodes and edges: report visual, model measure and table, Gold, build step, Silver, Bronze and source. Model columns and fields are excluded. Native side inputs branch at the recorded step; missing links are dashed and labelled not traced. Queries and captured results expand under the corresponding object, and expanded evidence survives display updates. No new reads or inferred connections are added.

Trail object labels omit database/schema prefixes but retain the full path in a tooltip. Report labels use the visual title. Compact Not confirmed text contains at most two short sentences, omitting machine-flag diagnostics; the complete prior limitation text remains in For developers.

Qualification: source d8e26ee5; all 51 saved replay records passed with original results unchanged; 25 focused tests passed; full suite 6,318 passed / 61 skipped and all 8 image shards green in workflow 46819290330 (publish=false). Screenshot directory: `.local/demo-kit/ui-screens-v5/drawer/`, including `coastal.png` and `8765.png`. Separate saved-case checks passed layer scrolling, expanded evidence, Esc/cross closing and 390px mobile fit with no POST requests. The 51 records include overlapping saved snapshots, not 51 independent quality scores. All work is display/test/documentation only; no engine, evaluator, prompt, API, runner, image or estate changes; zero AI calls and zero live runs.
