# Life of a ticket

This chapter follows one newly submitted live practice ticket, worker run **5e522664**. It is a normal portal submission, not a saved answer. The author submitted only this one new case; the initial admission block and later reply belong to the same case.

![The life of the ticket](img/ticket-life.svg)

The account name, cloud addresses and infrastructure identities are intentionally omitted. The actual synthetic queries, evidence identities and measured numbers remain visible. A successful model recreation is distinguished from reading pixels out of the rendered Power BI page.

## 1. Submit through the signed-in portal

**What happens:** The portal checks the signed-in account against its allowed users. The web app retains the new question and returns a case identity.

**Who does it:** Code handles sign-in, access and storage; no investigator model is involved yet.

**What it actually looked like in this run:** The portal session check returned HTTP 200: the web request succeeded. HTTP is the request-and-response protocol used by the portal. Submission returned HTTP 202, meaning the request was accepted, not that the answer was finished. The exact question was:

> On the Inventory Health report's Inventory Health page, the Movement Units card seems to overcount. All warehouses, products, dates and movement types are included. Our stock system gives a smaller total for the same scope. Please reconcile the two totals and explain the cause of any difference.

No screenshot or expected total was supplied. All warehouses, products, dates and movement types were stated as included.

**Why it matters:** The model starts from the actual question instead of an expected-answer template.

**For the curious:** `scripts/investigator/demo_cloud_auth.py:cloud_facade`.

## 2. Ask which report is meant

**What happens:** The catalog contains several reports whose names start with Inventory Health. Code asks for a choice instead of silently switching to a similarly named report.

**Who does it:** Code routes the catalog question; the author supplies the report choice.

**What it actually looked like in this run:** The question was **Which report do you mean?** The offered names were Inventory Health 0fd86f, Inventory Health e1b8e1, Inventory Health f28cf2 and Inventory Health 23619e. The selected answer was **Inventory Health e1b8e1**. This was an actual ask-back in this run, before investigation.

**Why it matters:** A correct answer for a different report would still be the wrong answer.

**For the curious:** `scripts/investigator/demo_report_routing.py:resolve`.

## 3. Pass admission and start the worker

**What happens:** Code checks that the practice estate accepts live tickets and that spending observations are current. It then prepares the approved inputs and starts the installed worker.

**Who does it:** Code decides whether the run may start. Ticket wording does not authorize it.

**What it actually looked like in this run:** The first report-choice reply returned **RUNNER_PLATFORM_COST_OBSERVATION_STALE** before any AI investigation. With explicit approval, the author refreshed only the existing platform-cost observation, staged and checked that change, then resumed the same case. No spending limit increased. The resumed reply returned HTTP 202. The worker execution and user case have different internal identities; the public worker reference used here is 5e522664.

**Why it matters:** A stale spending observation stops work rather than assuming money is available.

**For the curious:** `scripts/investigator/demo_cloud_budget.py:Budget.admit`.

## 4. Load the bundle and interpret the question

**What happens:** The worker loads its approved package and configuration. Intake turns the text into a checked description of the issue and target.

**Who does it:** Code loads and checks configuration; the intake AI proposes structured fields, and code validates them.

**What it actually looked like in this run:** The recorded issue type is **NUMBER_LOOKS_WRONG**, meaning the number looks wrong. The comparison kind is **EXPECTED_NUMBER**. No screenshot role was needed because no attachment was submitted. The recorded comparison kind is shown exactly as captured, not silently corrected to match the author's intent. In this run it was EXPECTED_NUMBER even though the text named the stock system; that mismatch is an observed intake limitation.

A model call sends text to the provider and receives a reply. A token is a small piece of that text used for usage accounting; input tokens count supplied context, and output tokens count the reply. Repeated context can be counted again.

Recorded preparation stages:

| Stage label in the log | Result | Seconds |
| --- | --- | --- |
| bundle_materialization_preflight | COMPLETED | 1.431 |
| intake_resolution | COMPLETED | 19.386 |
| post_intake_setup | COMPLETED | 1.476 |
| case_admission | COMPLETED | 1.938 |
| lineage_load | COMPLETED | 8.803 |
| schema_context_and_triage | COMPLETED | 98.496 |


These stage labels describe recorded work, not a fixed delay added to every ticket.

**Why it matters:** Preparation and interpretation are observable work, not unaccounted thinking time.

**For the curious:** `scripts/cloud_guided_investigator.py:_run`.

## 5. Keep the selected target and load its map

**What happens:** Code checks the report, page and visual relationships. It loads the known dependencies and installs only the query routes that belong to the admitted case.

**Who does it:** The intake AI suggests target references; code checks membership and preserves the report choice.

**What it actually looked like in this run:** | Target part | Recorded display name |
| --- | --- |
| report | Inventory Health e1b8e1 |
| page | Inventory Health |
| visual | Movement Units |
| measure | Handled Quantity |


The selected scope includes all dates, warehouses, products and movement types stated in the ticket. It is a recreated calculation scope; the live browser filter state was not independently captured. The lineage event records **16 objects**.

**Why it matters:** The investigator works from the chosen target rather than an unrelated object with a similar name.

**For the curious:** `scripts/investigator/guided_investigator_installation.py:Factory.__call__`.

## 6. Turn 1: propose, read and respond

**What happens:** The model receives the current case and proposes the next actions. Code returns observations or rejection reasons before the next model turn.

**Who does it:** The AI chooses proposed tools; code decides whether each request can run.

**What it actually looked like in this run:** The recorded proposed tools were: `get_evidence`, `get_evidence`, `get_evidence`, `run_dax`, `run_sql`, `run_sql`.

The model call recorded 35303 input tokens and 632 output tokens.

The requested actions read retained definitions, then compare the model, source and Gold totals.

**Warehouse Operations e1b8e1 — recreate**

```dax
EVALUATE ROW("Handled Quantity", [Handled Quantity], "Activity Entries", [Activity Entries])
```

This request evaluates the model calculation under the specified scope.

Validation: **rejected**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **not recorded**. Execution: **ERROR**; returned rows: **not recorded**; duration: **0.000 seconds**.

Evidence identity: `query:f07232610fc46d85cf4e62a1840e4e2c96fc67f68b009846b6b4f9aa5924addd:1`.

Validation rejection; no native read was dispatched. Unknown or ambiguous DAX member. This is not a successful observation.

**ordersops — compare**

```sql
SELECT SUM(CAST(units AS bigint)) AS source_units FROM [app].[stock_movements_round_two_20261003]
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **3.532 seconds**.

Evidence identity: `query:d9e2677e79949c2bed58a60daefa15a72df5da9f6689088295dc4b508dc6d6b5:2`.

Synthetic returned values: `[{"source_units": "7661"}]`.

**warehouse_gold_e1b8e1 — compare**

```sql
SELECT SUM(units) AS gold_units FROM [dbo].[movement_values]
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **27.267 seconds**.

Evidence identity: `query:74569ca0102091e1c24c0597ea4386b16379e3183e16f98560f853ec353c24c0:3`.

Synthetic returned values: `[{"gold_units": "8765"}]`.



**Why it matters:** Each next action can use saved observations instead of assuming what a layer contains.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`.

## 7. Turn 2: propose, read and respond

**What happens:** The model receives the current case and proposes the next actions. Code returns observations or rejection reasons before the next model turn.

**Who does it:** The AI chooses proposed tools; code decides whether each request can run.

**What it actually looked like in this run:** The recorded proposed tools were: `run_dax`, `run_sql`, `run_sql`, `run_sql`, `run_sql`.

The model call recorded 55893 input tokens and 787 output tokens.

The requested actions retry a simpler model measure, compare Silver and Bronze, and count repeated rate rows.

**Warehouse Operations e1b8e1 — recreate**

```dax
EVALUATE ROW("Handled Quantity", [Handled Quantity])
```

This request evaluates the model calculation under the specified scope.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **29.124 seconds**.

Evidence identity: `query:59185bb522fec637da752959b5f3f41303501689784477067b4966d2badcafbb:4`.

Synthetic returned values: `[{"[Handled Quantity]": 8765}]`.

**warehouse_silver_e1b8e1 — compare**

```sql
SELECT SUM(units) AS silver_units FROM [dbo].[stock_movements_e1b8e1]
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **13.622 seconds**.

Evidence identity: `query:f36ed6c012bc4994160e4b004c6b86103dadd4edd576a07f1b72e3574c40dc0c:5`.

Synthetic returned values: `[{"silver_units": "7661"}]`.

**warehouse_bronze_e1b8e1 — compare**

```sql
SELECT SUM(units) AS bronze_units FROM [dbo].[stock_movements_e1b8e1]
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **10.259 seconds**.

Evidence identity: `query:7c92a8b3b58a895730c7f1c4d3100902e054a5ecc7511ed2c710525e6abac49f:6`.

Synthetic returned values: `[{"bronze_units": "7661"}]`.

**warehouse_silver_e1b8e1 — compare**

```sql
SELECT product_id, COUNT(*) AS rate_rows FROM [dbo].[product_rates_e1b8e1] GROUP BY product_id HAVING COUNT(*) > 1
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **10.767 seconds**.

Evidence identity: `query:6a0f2caea57630f87f3dfc1792e4935217ca378c31f37f5f8c47851a55073e0d:7`.

Synthetic returned values: `[{"product_id": "7", "rate_rows": "2"}]`.

**warehouse_gold_e1b8e1 — compare**

```sql
SELECT SUM(units) AS duplicated_units FROM [dbo].[movement_values] WHERE product_id = 7 AND rate_version = 2
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **9.382 seconds**.

Evidence identity: `query:15e11beb2da620b35e9f52f1b66e222a6be12b38e549b3533d49909db5761fd1:8`.

Synthetic returned values: `[{"duplicated_units": "1104"}]`.



**Why it matters:** Each next action can use saved observations instead of assuming what a layer contains.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`.

## 8. Turn 3: propose, read and respond

**What happens:** The model receives the current case and proposes the next actions. Code returns observations or rejection reasons before the next model turn.

**Who does it:** The AI chooses proposed tools; code decides whether each request can run.

**What it actually looked like in this run:** The recorded proposed tools were: `run_sql`, `run_sql`.

The model call recorded 59691 input tokens and 400 output tokens.

The requested SQL measures the same product contribution in Silver and the first Gold rate version.

**warehouse_silver_e1b8e1 — compare**

```sql
SELECT SUM(units) AS product7_units FROM [dbo].[stock_movements_e1b8e1] WHERE product_id = 7
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **8.103 seconds**.

Evidence identity: `query:b172a840e26c4d02f548d0958799c876d07d41309d8999c54ea73e4a0d560f13:9`.

Synthetic returned values: `[{"product7_units": "1104"}]`.

**warehouse_gold_e1b8e1 — compare**

```sql
SELECT SUM(units) AS product7_v1_units FROM [dbo].[movement_values] WHERE product_id = 7 AND rate_version = 1
```

This request reads the named synthetic table and produces the requested totals or breakdown.

Validation: **allowed**. Allowed reads pass object and result-bound checks before dispatch; a rejected read never reaches the estate. This first DAX rejection is explained below if present. The row cap recorded by the step event is **251**. Execution: **SUCCEEDED**; returned rows: **1**; duration: **11.299 seconds**.

Evidence identity: `query:660fdb6836a8c278375fbbfd36f8165fc211618c83d2c969d21ecd45157696e8:9`.

Synthetic returned values: `[{"product7_v1_units": "1104"}]`.



**Why it matters:** Each next action can use saved observations instead of assuming what a layer contains.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`.

## 9. Turn 4: propose, read and respond

**What happens:** The model receives the current case and proposes the next actions. Code returns observations or rejection reasons before the next model turn.

**Who does it:** The AI chooses proposed tools; code decides whether each request can run.

**What it actually looked like in this run:** The recorded proposed tools were: `submit_finding`.

The model call recorded 61716 input tokens and 1136 output tokens.

The model proposes a causal finding from the observations already obtained.

Short excerpt of the proposed draft (not an accepted answer):

> The Movement Units card shows 8765 and the stock system totals 7661. The 1104-unit difference comes from product 7's movements being counted twice in the gold movement_values table.

Recorded draft/tool checks in this turn:

| Check | Pass/fail | Reason |
| --- | --- | --- |
| tool_schema | PASS | check_passed |
| submit_finding | FAIL | CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION |

In plain words, code still required the candidate-target measurements before accepting the conclusion. Rewording the answer to name the chosen report did not perform those missing checks.


**Why it matters:** Each next action can use saved observations instead of assuming what a layer contains.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`.

## 10. Turn 5: propose, read and respond

**What happens:** The model receives the current case and proposes the next actions. Code returns observations or rejection reasons before the next model turn.

**Who does it:** The AI chooses proposed tools; code decides whether each request can run.

**What it actually looked like in this run:** The recorded proposed tools were: `submit_finding`.

The model call recorded 64422 input tokens and 1331 output tokens.

The model resubmits the finding after receiving a target-check rejection.

Short excerpt of the proposed draft (not an accepted answer):

> On the Inventory Health page of Inventory Health e1b8e1, the Movement Units card (Handled Quantity) shows 8765 and the stock system totals 7661. The 1104-unit difference comes from product 7's movements being counted twice in the gold movement_values table.

Recorded draft/tool checks in this turn:

| Check | Pass/fail | Reason |
| --- | --- | --- |
| tool_schema | PASS | check_passed |
| submit_finding | FAIL | CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION |

In plain words, code still required the candidate-target measurements before accepting the conclusion. Rewording the answer to name the chosen report did not perform those missing checks.


**Why it matters:** Each next action can use saved observations instead of assuming what a layer contains.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`.

## 11. Check the proposed finding and review it

**What happens:** Code checks whether the proposed finding is ready for delivery. Here the target-candidate requirement fails before a causal draft can pass the later conclusion and numeric-support checks. The evaluator separately reviews the resulting Unresolved handoff.

**Who does it:** Code enforces deterministic checks and review policy; a separate AI call supplies the evaluator judgment.

**What it actually looked like in this run:** The finding proposes: **UNRESOLVED**. The direct answer is this short recorded excerpt:

> The investigation did not establish a complete answer to the stated question. The checked findings and remaining limits follow.

The evaluator calls a small selected metadata summary a schema slice. That summary can name a measure without containing its calculation.

| Evaluator check | Result | Recorded reason |
| --- | --- | --- |
| claims | FAIL | The claim "Handled Quantity = SUM('Activity'[units])" is not supported. The schema slice in query :1 names the measure but does not include its expression, and no cited evidence returns the DAX definition. The layer label 'Warehouse Operations e1b8e1' does not appear in the cited evidence either. |
| question | PASS | The draft is an UNRESOLVED handoff for the reconciliation the ticket asked for. It does not substitute another question. It lists checked per-layer totals: source, Bronze and Silver are 7661; Gold and the model are 8765. It names the open blockers: the target-candidate check and the failed DAX member. That is enough for a partial handoff to count as addressing the question. |
| support | PASS | The verdict is UNRESOLVED and names no cause. The cited results support leaving it unresolved. No cited evidence links the Movement Units card to a measure, and query :1 failed. The native totals listed in the findings match the cited rows exactly. |
| target | FAIL | The user confirmed the report Inventory Health e1b8e1 and a specific Movement Units card and measure. The draft calls 'Handled Quantity' on model 3484a2bc 'the' calculation. No cited evidence maps that visual or measure to Handled Quantity. No cited evidence shows that the report uses this model. The 8765 total matches Gold, but that does not make this the user's chosen card. |

Installed review mode: `SLIM_QUESTION_ONLY`; blocking failures: `[]`; delivered with warning: `True`.

Only a failed question check blocks delivery under this recorded review mode. That does not undo the earlier deterministic rejection of the causal draft; the evaluator is reviewing an Unresolved handoff here. Recorded delivery repairs: **0**. A later investigator turn that corrects `submit_finding` is a turn-level repair, which is distinct from a separate delivery-repair role. The chapter records actual failed checks above; it does not infer first-draft acceptance from the final verdict alone.

**Why it matters:** A fluent answer still needs support and must answer the selected question.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.evaluate_draft`.

## 12. Deliver and retain the outcome

**What happens:** The worker packages the outcome and its private capture. The web app reads the retained result and displays it to the original signed-in channel.

**Who does it:** Code stores and presents the result; polling and opening a Run trace do not call the model again.

**What it actually looked like in this run:** The worker result status is **UNRESOLVED** and its conclusion is **UNRESOLVED**. The portal's final status is **COMPLETED**. Result and trace reads both returned HTTP 200. The record retains the submitted text, report choice, admitted scope, model-call usage, query outcomes, evidence references, checks and final delivery. No business data was changed by the investigation. Azure marked the worker execution Failed with process exit code 1 and BackoffLimitExceeded. The retained engine outcome is Unresolved, while the portal marks the saved case Completed with an Unresolved answer. These labels describe different boundaries. The runner's delivery_exit policy returns a nonzero exit when an answer was not delivered; Completed in the portal does not mean a Deviation was proved.

**Why it matters:** The delivered answer remains connected to its observations after the worker exits.

**For the curious:** `scripts/investigator/demo_service.py:present`.

## The measured totals for this run

| Role in call order | Provider | Model | Input tokens | Output tokens | Call seconds |
| --- | --- | --- | --- | --- | --- |
| intake | anthropic | claude-opus-5-5 | 27610 | 1355 | 13.364 |
| investigator | anthropic | claude-opus-5-5 | 35303 | 632 | 5.777 |
| investigator | anthropic | claude-opus-5-5 | 55893 | 787 | 7.081 |
| investigator | anthropic | claude-opus-5-5 | 59691 | 400 | 4.699 |
| investigator | anthropic | claude-opus-5-5 | 61716 | 1136 | 10.309 |
| investigator | anthropic | claude-opus-5-5 | 64422 | 1331 | 10.522 |
| evaluator | anthropic | claude-opus-5-5 | 14523 | 1749 | 16.716 |

There were **7 AI calls**, **10 query attempts**, **9 successful queries**, **319,158 input tokens** and **7,390 output tokens** in the retained console events. AI charge: **$0.958683**. The result's worker wall time is **332.986 seconds**. These values do not include the person's earlier wait for report selection or the approved cost-observation refresh.

## What remains unconfirmed

The console channel field says not_recorded, although the authenticated portal submission establishes the actual entry channel. Some query-event layer and target fields are empty; the installed case layer labels identify the queried layers. The actual filter state of a rendered Power BI browser page was not read. Separate source and layer queries do not prove a single shared-time snapshot. The record contains tool calls, not the model's hidden reasoning. Two submit_finding attempts failed CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION; no accepted causal finding was produced. The evaluator assessed the resulting Unresolved handoff. Question and support passed; target and claims failed as non-blocking notes. This is not a successful resolution, and this documentation task does not change the engine to make it one.

---

[← Previous: The big picture](01-the-big-picture.md)

[Next: A run that needed fixing →](03-a-run-that-needed-fixing.md)
