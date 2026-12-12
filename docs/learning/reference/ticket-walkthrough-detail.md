# One ticket, from form to answer

Start with a small existing test. It is easier to understand than a cloud run and costs $0. The test is test_round23_guided_cases.Tests.test_form_to_model_authored_native_query_to_grounded_answer_end_to_end. Its successful result is `ANSWERED`, with the checked quantity `7`.

## Set up once

Use Python 3.13, as the repository CI does. Open PowerShell at the repository root: the directory containing `scripts`, `docs` and `.github`. On your original checkout that is `D:\data_investigation_agent`; the documentation worktree may have a different path.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts/requirements-lineage.txt -r scripts/requirements-llm.txt
$env:PYTHONPATH = (Join-Path (Get-Location) 'scripts')
.\.venv\Scripts\python.exe -m unittest -v test_round23_guided_cases.Tests.test_form_to_model_authored_native_query_to_grounded_answer_end_to_end
```

If your environment is already installed and activated:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'scripts')
python -m unittest -v test_round23_guided_cases.Tests.test_form_to_model_authored_native_query_to_grounded_answer_end_to_end
```

Expected: one test, `ok`, then `OK`. The author ran this exact test successfully against the pinned main source. No Azure sign-in or provider key is needed.

## What is real and what is replaced

Real Python code: structured intake checks, case persistence/claiming, factory construction, model-facing presentation, investigator turns, SQL compilation, query recording, answer validation and final delivery.

Replaced with test fixtures: graph API, model response, native SQL result, read reservation, triage and operational readers. SQLite and a temporary directory replace production PostgreSQL/checkpoints. The model returns two prepared tool calls; this does not test model intelligence or database permissions.

The form comes from `request()` in `scripts/test_round23_intake_queries.py`. It names the synthetic `report`, `page` and `card`. The test changes the reported number from the fixture default to `7`. The installed object is `dbo.Items`, with `id` and `quantity` columns. `gold` is the route ID, `Serving` is its label, and `SOURCE_SQL` is the reader kind. These are test declarations, not a real Fabric Gold connection.

## Follow the calls

| Step | File and function | Goes in | Comes out | Why it exists |
|---|---|---|---|---|
| 1 | `scripts/test_round23_guided_cases.py:Tests.setUp` | Empty temporary directory | Migrated offline SharedState and fixture graph | Make the test independent of cloud resources. |
| 2 | `scripts/test_round23_intake_queries.py:request`, `sql_objects`, `graph` | No external input | Structured intake and tiny catalogs | Declare exactly which target and columns exist. |
| 3 | `scripts/test_round23_guided_cases.py:Tests.test_form_to_model_authored_native_query_to_grounded_answer_end_to_end` | Fixtures | Factory with injected model/native callbacks | Join real modules to safe test ports. |
| 4 | `scripts/investigator/guided_cases.py:Cases.submit` | Request key `end-to-end` and intake | Saved case in `QUEUED` state | Validate and save input once. |
| 5 | `scripts/investigator/guided_intake.py:Catalog.from_graph`, `admit_or_question` | Graph and intake | Accepted structured request | Reject unknown or incompatible target references. |
| 6 | `scripts/investigator/guided_cases.py:Cases.run` | Saved case ID | Revision-checked `RUNNING` claim | Prevent two workers from executing one case. |
| 7 | `scripts/investigator/guided_investigator_installation.py:Factory.__call__`, `target_path` | Claimed case and route registry | Investigator, Queries, ReadTools and context | Give the engine only installed paths and ports. |
| 8 | `scripts/investigator/ai_investigation.py:Investigator.run` | Context, triage and fresh checkpoint | Current-state message and first model request | Start the model/tool loop. |
| 9 | `scripts/investigator/model_case_presentation.py:Presentation.complete` | System, messages, tool schemas | Restored tool-use response | Compact addresses while preserving literal query text. |
| 10 | Test's nested `complete` function | First model call | `run_sql` for `SELECT SUM(quantity) AS quantity FROM dbo.Items` | Supply a deterministic AI plan. |
| 11 | `scripts/investigator/ai_investigation.py:Investigator.dispatch` | Tool name and arguments | Validated dispatch to Queries | Check the tool exists and arguments fit its schema. |
| 12 | `scripts/investigator/investigative_queries.py:Queries.run`, `validate` | `gold`, SQL, purpose `recreate` | Bounded compiled query | Check layer, language, purpose and query syntax. |
| 13 | `scripts/investigator/query_sql.py:compile_query` | SQL and allowed Items schema | Qualified SELECT, row limit, object IDs and parameters | Stop writes and unknown objects before dispatch. |
| 14 | `scripts/investigator/adapters/investigative_native.py:NativeQueries.__call__` | Compiled query and 30-second timeout | Fixture result containing quantity 7 | Select the installed reader and recheck object scope. |
| 15 | `scripts/investigator/investigative_queries.py:Queries.run` | Native result | `SUCCEEDED` query record, ID, digest, rows and duration | Preserve what was actually checked. The test callback receives `QUERY_RESULT`. |
| 16 | `scripts/investigator/ai_investigation.py:Investigator.run`, `save`, `evidence` | Tool result and record ID | Checkpoint, evidence and tool_result message | Let the next turn inspect the result and cite it. |
| 17 | Test's nested `complete` function | Second model call and saved query event | `submit_finding`, cause, `[7]`, checked layer and query ID | Propose an answer grounded in that read. |
| 18 | `scripts/investigator/ai_investigation.py:Investigator.dispatch` | Draft and retained IDs | Calls default `grounded_answers.finding` | Reject invented evidence references. |
| 19 | `scripts/investigator/grounded_answers.py:cited`, `finding` | Draft and case | Business answer mentioning Serving and technical number 7 | Check retained support and literal numbers. |
| 20 | `scripts/investigator/ai_investigation.py:Investigator.finish`, `terminal_findings.attach` | Accepted answer and query history | Outcome with case/report/timing | Package the answer and evidence for callers. |
| 21 | `scripts/investigator/guided_cases.py:Cases.run`, `poll` | Outcome and claimed revision | Saved `ANSWERED` case | Keep the result available after execution returns. |

For the final source of truth, read each function at the pinned commit. Some helper calls are omitted from this table so the call chain stays readable.

## What the final assertions prove

The test checks `ANSWERED`, `Serving` in the business text, `[7]` in technical numbers, one native-reader invocation and a saved query status of `SUCCEEDED`. It does not prove a source-to-report reconciliation, a real external connection, a production evaluator verdict or a portal rendering.

This test starts after free-text intake and makes no screenshot call. It does not exercise ask-back, DAX, a failure repair, paid model calls, an independent grader or a separate AI evaluator. At this main commit the guided loop's default answer checks are `grounded_answers.finding`; later demo branch behavior must not be assumed here.

## Pause in the debugger

Set breakpoints in `Cases.submit`, `Cases.run`, `Factory.__call__`, `Investigator.run`, `Investigator.dispatch`, `Queries.run`, `compile_query`, `NativeQueries.__call__`, `grounded_answers.finding`, and `Investigator.finish`. Run the same unittest through the VS Code Python debugger.

Watch `case`, `self.state`, `self.state['messages']`, `calls`, `name`, `args`, `bound`, `record`, `support` and `outcome`. Use Step Into for project functions and Step Over for library internals. Inspect values in the debugger; do not add logs that could later expose live data.

## Try the other branches safely

```powershell
python -m unittest discover -s scripts -p test_round23_guided_cases.py -v
python -m unittest discover -s scripts -p test_round23_intake_queries.py -v
python -m unittest discover -s scripts -p test_round23_reasoning.py -v
```

These existing offline suites cover failures and more query paths. Read an individual test before running it. Never replace the fixture's model with a live provider just to learn the call sequence.

---

[Back to the path](../path/01-run-a-ticket.md)
