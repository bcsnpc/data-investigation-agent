# DIA Learn build report

Source pin: `2851a5c160bcefae82dc99acce0953d481f0d2f0` (demo-kit head used to create dia-learn).

## Deliverable

4 paths, 17 modules, 68 units, 68 executable lab entry points and 68 companion exercises. 85 interactive knowledge-check questions. Short explanation reading time: about 68 minutes; optional code and exercises are additional.

| Path | Modules | Estimated time |
|---|---:|---:|
| Foundations | 3 | 1h 45m |
| The agent | 7 | 3h 52m |
| Knowing an estate | 2 | 1h 14m |
| Safety and operations | 5 | 2h 36m |

Estimates use 200 words/minute, an additional allowance of 35 code lines/minute, measured lab/exercise time and two minutes per observation exercise. Optional full-source reading and manual Azure work are not included.

## Verification

- All 68 core labs and all 68 exercises passed in the I/O cage. Provider and estate network operations were blocked; no live request or data mutation was made.
- Exact excerpts, line highlights, captured expected output, runtime source hashes and GitHub path/line targets were verified against the pinned Git tree. GitHub API confirmed that the pinned commit exists. Private link access still requires an authorized browser session.
- Secret-format scans passed. No secret values, connection strings or sealed answer contents were read for this course.
- Offline browser checks cover every unit and all 85 quiz questions, wrong and right answers, search, copy/fallback, previous/next, optional/reference pages, progress/reload and blocked browser storage. Screenshots: `.local/learn/screens/`.
- Added `.github/workflows/dia-learn.yml` to rerun guarded labs and offline browser checks in CI. Remote CI status belongs to the draft PR; it is not inferred from local success.

## Lab runtimes

Seconds measured inside one guarded batch process on this Windows machine, including imports on first use. Cold standalone interpreter startup and Node startup vary. These are measured execution times, not estimated learner reading time.

| Lab | Unit | Normal seconds | Exercise seconds |
|---|---|---:|---:|
| 01_01 | Follow the ten-step lifecycle | 0.473025 | 0.383101 |
| 01_02 | Read Python through the composition root | 0.004632 | 0.006439 |
| 01_03 | Distinguish a role from a running process | 0.001082 | 0.005168 |
| 01_04 | Read an outcome and run your first assertion | 0.005500 | 0.005952 |
| 02_01 | Separate the web app from the worker job | 0.017344 | 0.017200 |
| 02_02 | Understand Key Vault and managed identity | 0.013797 | 0.001348 |
| 02_03 | Separate PostgreSQL state from Blob captures | 0.011515 | 0.001194 |
| 02_04 | Validate before staging and rollback | 0.001528 | 0.001153 |
| 03_01 | Enter through the portal and API | 0.000530 | 0.026709 |
| 03_02 | Confirm a Teams ticket before starting | 0.013057 | 0.000798 |
| 03_03 | Process a ServiceNow incident safely | 0.024299 | 0.000849 |
| 03_04 | Return an answer without resolving the incident blindly | 0.001066 | 0.000656 |
| 04_01 | Admit any wording under the normal policy | 0.001311 | 0.002868 |
| 04_02 | Separate live, evaluation-only and replay | 0.000708 | 0.000502 |
| 04_03 | Validate caps and stop before a read | 0.005433 | 0.000487 |
| 04_04 | Keep one execution and account for uncertainty | 0.001479 | 0.000490 |
| 05_01 | Follow orchestration and hand-offs | 0.000953 | 0.021162 |
| 05_02 | Replay recorded turns through the real loop | 0.046517 | 0.060112 |
| 05_03 | Pause for a missing user fact | 0.018690 | 0.006753 |
| 05_04 | Resume the same case, not a new ticket | 0.000628 | 0.005640 |
| 06_01 | Identify each role and its contract | 0.001075 | 0.004493 |
| 06_02 | Inspect the scoped context and definitions | 0.043358 | 0.004146 |
| 06_03 | Build an Anthropic call without sending it | 0.003584 | 0.001401 |
| 06_04 | Track tokens, reservations and provider failures | 0.001440 | 0.001258 |
| 07_01 | Resolve the estate and report boundary | 0.002098 | 0.002086 |
| 07_02 | Preserve numbers and comparison meaning | 0.004043 | 0.002593 |
| 07_03 | Check candidates before asking | 0.005739 | 0.002218 |
| 07_04 | Treat screenshots as input, not query evidence | 0.003573 | 0.002094 |
| 08_01 | Read the tool registry and dispatch contracts | 0.001065 | 0.030441 |
| 08_02 | Compile accepted and rejected SQL | 0.005047 | 0.006951 |
| 08_03 | Compile accepted and rejected DAX | 0.006061 | 0.006439 |
| 08_04 | Authorize the exact route and bounded read | 0.004585 | 0.007574 |
| 09_01 | Create a deterministic evidence reference | 0.002830 | 0.002725 |
| 09_02 | Bind a citation to its actual query | 0.000587 | 0.000565 |
| 09_03 | Reuse only the same target and scope | 0.095094 | 0.000552 |
| 09_04 | Retain retry occurrences and supersession | 0.000796 | 0.000912 |
| 10_01 | Pass and fail the delivery contract | 0.042139 | 0.003191 |
| 10_02 | Separate evaluator judgment from code checks | 0.001882 | 0.004178 |
| 10_03 | Repair without losing the correct cause | 0.004875 | 0.003637 |
| 10_04 | Bound repair attempts and keep a handoff | 0.012592 | 0.003091 |
| 11_01 | Scan a saved metadata snapshot | 0.026113 | 0.029188 |
| 11_02 | Read dependencies instead of guessing links | 0.001222 | 0.002733 |
| 11_03 | Keep exact native definitions | 0.000979 | 0.002660 |
| 11_04 | Distinguish configured from observed readiness | 0.002445 | 0.002674 |
| 12_01 | Validate the estate schema offline | 0.069101 | 0.132388 |
| 12_02 | Apply estate modes without text matching | 0.000736 | 0.050242 |
| 12_03 | Check declared bindings before execution | 0.036653 | 0.057932 |
| 12_04 | Keep expected answers out of config | 0.003807 | 0.055633 |
| 13_01 | Read-only syntax plus object authorization | 0.039554 | 0.019730 |
| 13_02 | Authenticate a channel request | 0.000680 | 0.018601 |
| 13_03 | Refuse invented or failed evidence | 0.000568 | 0.000626 |
| 13_04 | Redact before displaying captured content | 0.019779 | 0.000688 |
| 14_01 | Keep errors distinct from empty results | 0.013153 | 0.013561 |
| 14_02 | Do not repeat an uncertain model operation | 0.001616 | 0.002051 |
| 14_03 | Show a run failure rather than a false verdict | 0.001441 | 0.001910 |
| 14_04 | Handle ask-back timeout explicitly | 0.005060 | 0.001614 |
| 15_01 | Select a saved answer explicitly | 0.000572 | 0.010081 |
| 15_02 | Consume saved reads in recorded order | 0.000511 | 0.000511 |
| 15_03 | Project captured roles and values safely | 0.001157 | 0.000533 |
| 15_04 | Separate missing capture from zero activity | 0.000843 | 0.000511 |
| 16_01 | Run one named test and explain its assertions | 0.000630 | 0.107621 |
| 16_02 | Run a small test shard without a container | 0.010558 | 0.011054 |
| 16_03 | Add a scope-sensitive regression | 0.092335 | 0.096324 |
| 16_04 | Prove the lab safety boundary | 0.005005 | 0.005408 |
| 17_01 | Keep grading outside the demo loop | 0.000665 | 0.003266 |
| 17_02 | Render a saved result for Teams and ServiceNow | 0.116527 | 0.122717 |
| 17_03 | Inspect operator tooling without running it | 2.478226 | 2.568132 |
| 17_04 | Plan read-only Azure checks and explicit live work | 0.001377 | 0.000789 |

Total measured in-process lab execution: 3.817s normal; 3.958s exercises.

## Coverage and explicit limits

- All 1,843 tracked files under scripts/apps/infra are inventoried, including 759 test/fixture files. 55 files (2.98%) have a direct unit source or lab-assertion reference. All 17 requested subject modules have lessons. Detailed omissions and reasons: `coverage.md`.
- The boundary index covers 87 inventoried application/hosting nodes. The static appendix lists 5,561 explicit raise/assert sites under scripts/investigator. This is an index, not an assertion that every failure branch was executed or every external policy was proved.
- Lab 05_02 is a lab-only saved instructional response sequence through real intake, query/tool orchestration, grounded-answer delivery and evaluator consumers. It is not an exact historical Azure-worker replay. Separate saved portal/ServiceNow traces exercise the real question-first delivery and repair protections. No new model judgment is claimed.
- Current deployment traffic, exact effective cloud/SQL/Fabric permissions, provider/model configuration, balances and secret availability remain **unverified**. Source defaults and old receipts are not presented as current readbacks.
- A complete semantic walkthrough of every inventory file and exhaustive coverage of return-based or framework/external failures remain **unverified**. The file inventory and enforcement appendix make those gaps visible.
- The I/O cage constrains these reviewed Python/Node helpers. It is not an OS sandbox for arbitrary native code.

## Files

- Site: `learn/site/dia-learn.html`; delivery copy: `C:\Users\chait\Downloads\dia-learn.html`.
- Lesson source: `learn/units/`; glossary: `learn/glossary.md`.
- Labs: `learn/labs/`; runner: `learn/labs/run.py`.
- Raw verification receipts: `learn/data/lab-results.json` and `learn/data/exercise-results.json`.
- Screenshots: `.local/learn/screens/unit.png`, `lab.png`, `knowledge-check.png`, `progress.png`.

No changes to production engine code, portal, Teams, ServiceNow, deployment configuration or cloud resources. No merge to demo-kit or main.

## Azure deployment teaching update ? 4 December 2026

Added a dated Azure deployment section, available from the header and all unit source-placement links. It contrasts the serving inspector revision with the newer staged view, distinguishes worker templates from execution overrides, records direct identity grants and resources, and separates native execution success from historical answer correctness. Recent execution-list reads returned BadGateway twice; direct known-execution readback succeeded. No AI calls, estate queries or Azure mutations. The generated unit estimate is now 569 minutes (9h29m), excluding time spent on the deployment reference.

## Plain-language rewrite

All 68 lessons now lead with a short everyday explanation, an illustrative example and wording for explaining the step to someone else. The original source excerpts, labs and detailed notes remain in a collapsed optional section. Azure deployment details are under Where DIA runs, with exact versions folded away; they are a dated reference, not a competing course. Navigation and progress use short-reading estimates; the earlier technical-course estimates above are historical. No engine or deployed DIA behavior changed.

Rewrite validation: all 68 labs and 68 companion exercises match their captured output; all 68 lessons and 85 quiz questions pass offline browser checks with no network requests or page errors. Mobile navigation, optional code, quizzes and login/logout pass at 375, 414 and 1366 pixels. Five authentication test groups and two deployment-reference tests pass. Desktop and mobile screenshots are saved under `.local/learn/screens/`.
