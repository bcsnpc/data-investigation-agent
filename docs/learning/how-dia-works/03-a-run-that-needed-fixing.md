# A run that needed fixing

This chapter follows saved run `20a34202`. Its full capture, Run trace projection and 113 retained console step events were cross-checked. The standalone older projection says console events were missing; the separately retained log export supplies them. No new AI call was made to study this run.

## The question and the measured answer

The ticket asked: “the Movement Units card on the Inventory Health report looks too high to me. Nothing is filtered on the page.” It asked where the extra units came from, without supplying an expected total. A recorded report-choice reply selected **Inventory Health e1b8e1**.

Intake classified it as **NUMBER_LOOKS_WRONG**, comparing with a **SOURCE_SYSTEM**. The target was the Movement Units visual on the Inventory Health page, using Handled Quantity. The map loaded 16 objects. There was no screenshot in the retained ticket.

The final finding was **Deviation**: 8,765 in the recreated model measure versus 7,661 in the source; a difference of 1,104. Gold had 406 rows but 360 distinct movements. Source, Bronze and Silver each had 360 movements and 7,661 units. These are measured aggregates from this saved run, not live admission rules.

## Turn 1: read definitions and compare the layers

**What happens:** The investigator asks for three saved evidence items and five reads. One DAX read times out; the SQL comparisons succeed.

**Who does it:** The AI requests `get_evidence` three times, `run_dax` once and `run_sql` four times. Code checks each request and retains its success or failure.

**What it actually looked like:** The requested DAX read asks for Handled Quantity, row count and distinct movement count together. Its execution times out after 32.147 seconds. Source returns 7,661; Gold returns 8,765; Silver and Bronze return 7,661. Turn 1 takes 94.776 seconds including the model and tool work.

**Why it matters:** A permitted query can fail in the data service, and failure is not a zero result.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`.

## Turn 2: retry the measure and test the suspected duplication

**What happens:** The investigator simplifies the DAX read and measures the rate join's effect. It does not merely repeat the final explanation.

**Who does it:** The AI proposes four reads; code validates and executes them.

**What it actually looked like:** The simpler DAX result is 8,765. Silver has two rate rows for product 7. Gold's product 7 rows with rate version 2 total 1,104 units; the corresponding Silver movements total 1,104 over 46 rows. Turn 2 takes 43.700 seconds.

**Why it matters:** The measured extra contribution equals the total difference.

**For the curious:** `scripts/investigator/investigative_queries.py:Queries.run`.

## Turn 3: a useful draft has a bad reference

**What happens:** The draft already explains the product-only join. It also carries a reference associated with the failed DAX attempt into its supporting explanation.

**Who does it:** The AI proposes `submit_finding`. Code refuses the draft as submitted.

**What it actually looked like:** The cause includes the short excerpt `movements.join(rates, ['product_id'], 'left')`. The draft says the join duplicates product 7 movements because two rate rows match each movement. It also retains the failed first DAX read as an unresolved item despite the later successful measure read.

Two failure entries appear: **delivery_finding** and **submit_finding**. Both carry **FAILED_QUERY_DOES_NOT_SUPPORT_TECHNICAL_FINDING**. They are two check records for one underlying citation problem, not proof of two separate arithmetic errors. The conclusion structure check had passed. Turn 3 takes 17.976 seconds.

The tool feedback includes the rejection reason and a `repair_context` containing the rejected draft. That lets the next turn fix the identified problem while keeping the measured cause and supporting observations.

**Why it matters:** A plausible explanation is not accepted with a failed read standing in as its support.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.record_delivery_rejection`.

## Turn 4: repair the references, keep the cause

**What happens:** The model submits a corrected draft without making another database read. It keeps the product-only join explanation and the same reconciliation.

**Who does it:** The AI repairs the draft; code reruns the checks and calls the evaluator.

**What it actually looked like:** The original draft had 12 evidence handles; the corrected draft has 11. The list drops `addr207`, and the extra undecided bullet about the earlier timeout is removed. These `addr...` values are model-facing short references from this capture, not table identities. The successful replacement DAX observation remains available. The code checks pass. Turn 4, including evaluator work, takes 30.071 seconds.

**Why it matters:** The repair changes the defective delivery without discarding the correct explanation.

**For the curious:** `scripts/investigator/delivery_repair_context.py` and `scripts/investigator/ai_investigation.py:Investigator.evaluate_draft`.

## The evaluator finds a non-blocking problem

The evaluator is another AI call. Its **question**, **support** and **target** checks pass. Its **claims** check fails: the cited evidence does not establish the asserted Direct Lake source link or all refresh details.

That is a real limitation. Matching 8,765 does not by itself prove which partition supplied a model table. **Direct Lake** is a mode in which a semantic model reads lake data without importing a separate full copy in the usual import workflow; that mode still needs definition evidence.

The run records **SLIM_QUESTION_ONLY** policy. Only the question check was blocking there. `approved` is false, `blocking_rejection` is false, and `delivered_with_warning` is true. The code therefore delivers Deviation with a warning. This is not an all-clear from every check, and the book does not present the unsupported peripheral claims as established facts.

## The actual query record

The following text is what the model requested. The gate may qualify names, parameterize literals and add a bounded result limit before dispatch. Every dispatched query here was allowed by validation; the first one failed later in execution.

### Read 1: Warehouse Operations e1b8e1

```dax
EVALUATE ROW("Handled Quantity", [Handled Quantity], "Rows", COUNTROWS('Activity'), "DistinctMovements", DISTINCTCOUNT('Activity'[movement_id]))
```

This DAX request reads the model calculation.

Validation: allowed to dispatch. Execution: **ERROR**. Rows returned: **not recorded**. Reader duration: **32.147 seconds**.

Evidence identity: `query:b1db2713df226888ddc4ecd4644e2b9d293a56775cb2334f33851948528547e8:1`.

Recorded error: The read operation timed out. No successful data evidence came from this attempt.

### Read 2: ordersops

```sql
SELECT SUM(CAST(units AS bigint)) AS total_units, COUNT(*) AS row_count, COUNT(DISTINCT movement_id) AS distinct_movements FROM [app].[stock_movements_round_two_20261003]
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **4.095 seconds**.

Evidence identity: `query:c94704c8b6866a43f646acaa7318c890657fb0fb04ad861d732984ab77e45935:2`.

Synthetic result: `[{"distinct_movements": "360", "row_count": "360", "total_units": "7661"}]`.

### Read 3: warehouse_gold_e1b8e1

```sql
SELECT SUM(units) AS total_units, COUNT(*) AS row_count, COUNT(DISTINCT movement_id) AS distinct_movements FROM [dbo].[movement_values]
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **10.912 seconds**.

Evidence identity: `query:fb57adb06e9c534aab70be3e8878a90fb22b4598e0458d55fb0393e6e834b093:3`.

Synthetic result: `[{"distinct_movements": "360", "row_count": "406", "total_units": "8765"}]`.

### Read 4: warehouse_silver_e1b8e1

```sql
SELECT SUM(units) AS total_units, COUNT(*) AS row_count, COUNT(DISTINCT movement_id) AS distinct_movements FROM [dbo].[stock_movements_e1b8e1]
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **14.039 seconds**.

Evidence identity: `query:ea69522e19d8e622b5d2a4971249bea1a7539afe2ea7d77b6b3dd5f9c5d8ebb0:4`.

Synthetic result: `[{"distinct_movements": "360", "row_count": "360", "total_units": "7661"}]`.

### Read 5: warehouse_bronze_e1b8e1

```sql
SELECT SUM(units) AS total_units, COUNT(*) AS row_count, COUNT(DISTINCT movement_id) AS distinct_movements FROM [dbo].[stock_movements_e1b8e1]
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **15.193 seconds**.

Evidence identity: `query:17f2b411276f9a090d1758bcef413193e8d2afba7f9f16e7c1531b83c0b68056:5`.

Synthetic result: `[{"distinct_movements": "360", "row_count": "360", "total_units": "7661"}]`.

### Read 6: Warehouse Operations e1b8e1

```dax
EVALUATE ROW("Handled Quantity", [Handled Quantity])
```

This DAX request reads the model calculation.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **4.011 seconds**.

Evidence identity: `query:59185bb522fec637da752959b5f3f41303501689784477067b4966d2badcafbb:6`.

Synthetic result: `[{"[Handled Quantity]": 8765}]`.

### Read 7: warehouse_silver_e1b8e1

```sql
SELECT product_id, COUNT(*) AS rate_rows FROM [dbo].[product_rates_e1b8e1] GROUP BY product_id HAVING COUNT(*) > 1
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **11.161 seconds**.

Evidence identity: `query:6a0f2caea57630f87f3dfc1792e4935217ca378c31f37f5f8c47851a55073e0d:7`.

Synthetic result: `[{"product_id": "7", "rate_rows": "2"}]`.

### Read 8: warehouse_gold_e1b8e1

```sql
SELECT SUM(units) AS extra_units FROM [dbo].[movement_values] WHERE product_id = 7 AND rate_version = 2
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **7.048 seconds**.

Evidence identity: `query:15e11beb2da620b35e9f52f1b66e222a6be12b38e549b3533d49909db5761fd1:8`.

Synthetic result: `[{"extra_units": "1104"}]`.

### Read 9: warehouse_silver_e1b8e1

```sql
SELECT SUM(units) AS product7_units, COUNT(*) AS product7_rows FROM [dbo].[stock_movements_e1b8e1] WHERE product_id = 7
```

This SQL request reads the named practice table and returns the displayed aggregate or breakdown.

Validation: allowed to dispatch. Execution: **SUCCEEDED**. Rows returned: **1**. Reader duration: **8.940 seconds**.

Evidence identity: `query:685293f6d2e96ebfe808beb690d0aa9877a53c15ed2b052a66775ee5ad669917:9`.

Synthetic result: `[{"product7_rows": "46", "product7_units": "1104"}]`.


## Time, calls and cost

| Role, in call order | Input tokens | Output tokens | Provider-call seconds |
| --- | --- | --- | --- |
| intake | 27761 | 1139 | 12.959 |
| investigator | 35494 | 1078 | 9.036 |
| investigator | 57904 | 666 | 6.503 |
| investigator | 61180 | 1412 | 13.951 |
| investigator | 64262 | 1264 | 10.021 |
| evaluator | 45944 | 1334 | 13.804 |


There were six AI calls: one intake, four investigator and one evaluator. The older result's `model_calls=5` counts investigator plus evaluator; the separate intake entry makes six overall. A **token** is a small piece of text used for model accounting. Repeated context and cached context are included in the recorded input totals; tokens are not rows.

The recorded totals are 292,545 input tokens and 6,893 output tokens. AI charge was **$1.004307**. The result's wall time is **326.053 seconds**; the outer console run spans **332.666 seconds**, including additional wrapper work. Neither figure includes the person's wait before replying to the report-choice question.

There were nine query attempts: eight successful and one timed out. Source-schema preparation and triage also took time before turn 1. The console records 99.741 seconds for schema context and triage; silence in the answer panel does not mean no work occurred.

---

[← Previous: Life of a ticket](02-life-of-a-ticket.md)

[Next: How the AI plans →](04-how-the-ai-plans.md)
