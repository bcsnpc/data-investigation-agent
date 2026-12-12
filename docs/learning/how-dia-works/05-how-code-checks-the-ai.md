# How code checks the AI

![The read gate](img/query-gate.svg)

There is more than one kind of protection. Permission controls what the installed reader can reach. Parsing controls the proposed query's form. Evidence checks control what the final answer can claim. An AI review provides another judgment, but it is not a substitute for the code checks.

| Guard | What code does | Concrete illustration |
| --- | --- | --- |
| Caller and estate admission | Checks authorized identity, live estate mode and budget. | The new ticket's stale cost observation blocked its first start, before AI. |
| Read-only identity | Uses a reader whose permissions and transport checks are installed outside the model. | Saved source and SQL-layer reads report `read_only_verified=true`; no write tool was offered. |
| Tool argument checks | Accepts only known tools and fields from the offered schema. | The saved run logged the tool-schema check before each dispatch. |
| Query parsing | Converts SQL or DAX into a structured representation and rejects disallowed syntax. | The existing test rejects UPDATE and a SELECT followed by DELETE. |
| Allowed objects | Binds referenced tables and columns to the admitted catalog. | The existing test rejects `dbo.Unknown`; the model cannot create an allowed object by naming it. |
| Ticket-path scope | Starts from the selected target's dependencies; expansion still needs admitted lineage. | Selecting Inventory Health e1b8e1 does not activate every report with a similar title. |
| Result bound | Applies a small returned-row ceiling and marks overflow. | A single SUM can carry TOP 251 while still returning one row. |
| Timeout and budget | Stops bounded work and retains uncertain completion or failure. | The old first DAX read timed out; the later simpler read succeeded. |
| Evidence identity | Keeps stable references to observations. | The old draft's failed query reference was refused as technical support. |
| Number checks | Checks claimed literal numbers against cited support and applicable calculation checks. | The old reconciliation cites 8,765, 7,661 and 1,104 from measured results. |
| Target and answer checks | Preserves the chosen visual and asks whether the answer addresses the actual question. | The old evaluator's target and question checks passed. |
| Evaluator policy | Classifies failures as blocking or advisory under the installed policy. | The old claims warning was non-blocking; it was not erased. |

Read-only here refers to estate data. The worker still writes its own case state, evidence captures and usage records. The installed identity is the credentialed caller used by code, not a username the AI chooses. A table may be known in the estate but outside the currently activated path. Those are different reasons not to execute a proposed read. The source-to-layer map can also be incomplete; unknown links should remain unknown.

## A real rejected-query test

Neither completed query list in saved run 20a34202 contains a validation rejection: its failed DAX request passed validation and then timed out. A timeout must not be labelled a read-only rejection.

The existing ordinary unit test `IntakeTests.test_investigative_convert_is_read_only_and_legacy_capability_unchanged` in `scripts/test_round23_intake_queries.py` exercises the following model-written request:

```sql
UPDATE dbo.Items SET quantity=CONVERT(int, 1)
```

It expects a ValueError: the validator rejects a write rather than converting it into a read. The same test rejects a second statement containing DELETE and an unknown table. These are test fixtures, not production queries and not attempts made by this guide against an estate. A fixture is controlled test data; a unit test is an automated check of a small behavior.

## A real rejection in the new run
+
+The new run proposed this DAX:
+
+```dax
+EVALUATE ROW("Handled Quantity", [Handled Quantity], "Activity Entries", [Activity Entries])
+```
+
+The gate returned **Unknown or ambiguous DAX member**. Its recorded validation result was **rejected**, and `native_dispatched` was false: the estate did not execute this request. The next turn used a simpler Handled Quantity query that passed. This is different from the old run's permitted request that timed out after dispatch.
+
+The step log deliberately omits query text for rejected requests. The quoted request comes from the private case capture, not the console log. Only this synthetic request is reproduced in the public book.
+
+## Why 251 appears

The SQL compiler adds an outer limit of the requested maximum plus one. With a 250-row maximum, TOP 251 gives code a way to detect that the result reaches the boundary. Smaller user-supplied limits remain meaningful and are tracked separately.

SUM still reads all rows admitted by its WHERE condition before returning its aggregate. An outer TOP does not change that aggregate into a sum of the first 251 input records. It also does not guarantee a cheap scan. A result at the ceiling is not proof that the complete underlying set was returned.

## What an evidence check does not prove

A matching number alone does not establish a cause. The old run needed the notebook join definition and rate breakdown as well as totals. Separate reads also do not automatically establish that every layer was observed at the same moment.

An **Unresolved** ending means the run could not establish the requested conclusion within its evidence and limits. It is different from a job crash and different from an As designed conclusion. A reader should see the distinction, not treat every non-Deviation as success.

**For the curious:** `scripts/investigator/query_sql.py:compile_query`, `scripts/investigator/query_dax.py:compile_query`, `scripts/investigator/grounded_answers.py:finding`, `scripts/investigator/delivery_evaluator.py:evaluate`.

---

[← Previous: How the AI plans](04-how-the-ai-plans.md)

[Next: What the AI sees →](06-what-the-ai-sees.md)
