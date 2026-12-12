# How the AI plans

![The investigation loop](img/investigation-loop.svg)

The AI receives the ticket, the resolved report selection, the admitted path and a menu of permitted tools. The case also contains available object names, column descriptions, retained definitions, earlier observations and remaining limits. A **tool** is a named action the model can request with structured arguments, such as a query and a layer identity.

The AI does not receive unrestricted access to a database. Its output is a proposed action. Python validates that action, dispatches an installed reader and gives the resulting observation or error back to the next model call. That repeated exchange is the **tool loop**.

## The offered tool menu

Availability depends on the admitted path and recorded capabilities. An empty or unavailable scope does not become accessible because the model names it.

| Tool | Plain meaning |
| --- | --- |
| run_sql | Request a bounded read on an admitted SQL layer. |
| run_dax | Request a bounded calculation read on an admitted semantic model. |
| get_definition | Read a retained measure, view, SQL or notebook definition. |
| get_lineage | Follow or search recorded dependencies within the admitted estate. |
| get_job_runs | Read available execution and load records for an admitted build object. |
| get_refresh_history | Read available model refresh and schedule facts. |
| get_security_definitions | Read available access definitions; it grants no rights. |
| list_candidates | Rank known objects and optionally run proposed checks. |
| get_target_candidates | Read plausible report targets and their recorded filters when installed. |
| check_target_candidates | Compare proposed scalar reads for those target candidates. |
| contribution_analysis | Compare two bounded breakdowns to identify contributions to a difference. |
| row_layer_diff | Compare bounded keyed results across two layers. |
| record_trace | Follow the same record identity through proposed layer reads. |
| get_evidence | Fetch already saved case evidence; it is not a new estate query. |
| ask_user_choice | Ask a grounded question about a missing user fact or business rule. |
| submit_finding | Propose a finding, its numbers, references and next owner. |

Intake separately uses catalog lookup and `resolve_intake`. Screenshot work has its own description and lookup actions when an attachment is present. The evaluator uses `evaluate_delivery`; the repair role uses `repair_delivery` where that route is enabled. These are not additional database permissions.

## A plan is visible in actions, not hidden thoughts

In saved run 20a34202, turn 1 requested definitions and totals. After receiving a timeout plus a Gold-only increase, turn 2 requested a simpler model read and a breakdown of the rate join. The returned observations narrowed the explanation. Turns 3 and 4 proposed and corrected the finding.

This is the plan we can demonstrate: the recorded tool calls, their arguments and their results. The capture does not expose the model's private thought process. In the new run 5e522664, turn 1 proposed a DAX read containing Activity Entries. The gate rejected that unknown member before dispatch. Turn 2 requested a simpler Handled Quantity read; turns 2 and 3 compared rate contributions. Turns 4 and 5 proposed a conclusion, but code still required target-candidate checks. The model did not complete those checks before the 15-tool limit, so the result stayed Unresolved. The full sequence is in chapter 02; finding a likely arithmetic explanation is not the same as delivering a validated finding.

## What limits the loop

The inspected deployed engine defaults to **15 tool uses** and a **900-second investigation deadline**. Its model-loop bound is the tool limit plus three calls, not a promise that a ticket will use that many calls. Intake, preparation and wrapper work have separate timing; 900 seconds is not a guaranteed total response time.

There are at most **three correction attempts per layer and purpose** in the query manager. Repeated identical successful reads can return existing evidence rather than dispatch again. A reader is normally given a **30-second timeout**, with a validated configuration bound up to 60 seconds. A timeout is retained as an unsuccessful attempt.

The normal result ceiling is **250 rows plus one overflow-detection row**. That bounds returned results, not the size of the underlying table or its scan cost. Chapter 05 explains why SQL often shows TOP 251 even for a SUM.

The inspected parallel path allows **two or three independent query calls on different layers**. Other tool batches run in their recorded sequence, and exact tape replay stays serial. A turn requesting five queries is not proof that all five ran in parallel; tool count and simultaneous query count are different limits.

The deployment's per-ticket AI threshold is **$3**. Actual usage accounting can stop later work; a final already-in-flight call can cross that threshold, as the cost record explicitly warns. It is not a prepaid guarantee that every run costs less than $3. This guide authorizes only one new live ticket and does not raise any budget.

If a limit prevents proof, code stops or returns a bounded handoff. It must not turn missing evidence into a confident cause. A handoff is a saved statement of what was checked and what remains for someone else.

**For the curious:** `scripts/investigator/ai_investigation.py:Investigator.run`, `Investigator.parallel_queries`; `scripts/investigator/investigative_queries.py:Queries._run`.

---

[← Previous: A run that needed fixing](03-a-run-that-needed-fixing.md)

[Next: How code checks the AI →](05-how-code-checks-the-ai.md)
