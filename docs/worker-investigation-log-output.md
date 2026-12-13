# Live worker step-log proof

Execution: `job-dia-worker-4zwq4su`. Native status: **Succeeded**. Channel: **portal**.

Captured from Log Analytics on 2026-12-06T03:32:48.607497+00:00. All 113 sequence numbers are present in order. Every event has an automatic repository-relative `code` value. Blank cells are absent/not applicable fields in the requested projection, not invented values.

```kusto
ContainerAppConsoleLogs_CL
| where ContainerJobName_s == "job-dia-worker"
| where ContainerGroupName_s startswith "job-dia-worker-4zwq4su"
| extend j = parse_json(Log_s)
| where tostring(j.schema) == "dia-worker-step-v1"
| project seq = toint(j.sequence), event = tostring(j.event), code = tostring(j.code), role = tostring(j.role), turn = tostring(j.turn),
          target = tostring(j.target), layer = tostring(j.layer), status = tostring(j.status),
          rows = toint(j.rows), evidence = tostring(j.evidence_id), secs = round(todouble(j.duration_seconds),1)
| order by seq asc
```

| seq | event | code | role | turn | target | layer | status | rows | evidence | secs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | run_start | scripts/investigator/worker_console.py:bootstrap_stage |  |  |  |  |  |  |  |  |
| 2 | stage_start | scripts/investigator/worker_console.py:bootstrap_stage |  |  |  |  |  |  |  |  |
| 3 | stage_end | scripts/investigator/worker_console.py:bootstrap_stage |  |  |  |  | COMPLETED |  |  | 1.6 |
| 4 | step_start | scripts/investigator/run_capture.py:step |  |  |  |  |  |  |  |  |
| 5 | stage_start | scripts/cloud_guided_investigator.py:_run |  |  |  |  |  |  |  |  |
| 6 | role_start | scripts/investigator/adapters/provider_runtime.py:complete | intake |  |  |  |  |  |  |  |
| 7 | model_start | scripts/investigator/adapters/reasoning_anthropic.py:complete | intake |  |  |  |  |  |  |  |
| 8 | model_end | scripts/investigator/adapters/reasoning_anthropic.py:complete | intake |  |  |  | COMPLETED |  |  | 13 |
| 9 | role_end | scripts/investigator/adapters/provider_runtime.py:complete | intake |  |  |  | COMPLETED |  |  | 15 |
| 10 | stage_end | scripts/cloud_guided_investigator.py:_run |  |  |  |  | COMPLETED |  |  | 19.3 |
| 11 | stage_start | scripts/cloud_guided_investigator.py:_run |  |  |  |  |  |  |  |  |
| 12 | stage_end | scripts/cloud_guided_investigator.py:_run |  |  |  |  | COMPLETED |  |  | 1.7 |
| 13 | stage_start | scripts/cloud_guided_investigator.py:_run |  |  |  |  |  |  |  |  |
| 14 | stage_end | scripts/cloud_guided_investigator.py:_run |  |  |  |  | COMPLETED |  |  | 2.3 |
| 15 | stage_start | scripts/investigator/guided_investigator_installation.py:__call__ |  |  |  |  |  |  |  |  |
| 16 | stage_end | scripts/investigator/guided_investigator_installation.py:__call__ |  |  |  |  | COMPLETED |  |  | 10.1 |
| 17 | lineage | scripts/investigator/guided_investigator_installation.py:__call__ |  |  |  |  |  |  |  | 10.1 |
| 18 | stage_start | scripts/investigator/guided_investigator_installation.py:__call__ |  |  |  |  |  |  |  |  |
| 19 | stage_end | scripts/investigator/guided_investigator_installation.py:__call__ |  |  |  |  | COMPLETED |  |  | 99.7 |
| 20 | turn_start | scripts/investigator/ai_investigation.py:run | investigator | 1 |  |  |  |  |  |  |
| 21 | investigator_turn | scripts/investigator/ai_investigation.py:run |  | 1 |  |  |  |  |  |  |
| 22 | role_start | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  |  |  |  |  |
| 23 | model_start | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  |  |  |  |  |
| 24 | model_end | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  | COMPLETED |  |  | 9 |
| 25 | role_end | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  | COMPLETED |  |  | 11.2 |
| 26 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 27 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 28 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 29 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 30 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2d42754f9d02ac097d82 |  |  | query:b1db2713df226888ddc4ecd4644e2b9d293a56775cb2334f33851948528547e8:1 |  |
| 31 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2d42754f9d02ac097d82 | ERROR |  | query:b1db2713df226888ddc4ecd4644e2b9d293a56775cb2334f33851948528547e8:1 | 32.1 |
| 32 | query | scripts/investigator/investigative_queries.py:run | investigator | 1 | Activity, movement_id, Handled Quantity | semantic | ERROR |  | query:b1db2713df226888ddc4ecd4644e2b9d293a56775cb2334f33851948528547e8:1 | 32.7 |
| 33 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 34 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:9e3796a26d8d5c1a039e |  |  | query:c94704c8b6866a43f646acaa7318c890657fb0fb04ad861d732984ab77e45935:2 |  |
| 35 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:9e3796a26d8d5c1a039e | SUCCEEDED |  | query:c94704c8b6866a43f646acaa7318c890657fb0fb04ad861d732984ab77e45935:2 | 4.1 |
| 36 | query | scripts/investigator/investigative_queries.py:run | investigator | 1 | app.stock_movements_round_two_20261003 | source | SUCCEEDED | 1 | query:c94704c8b6866a43f646acaa7318c890657fb0fb04ad861d732984ab77e45935:2 | 4.6 |
| 37 | evidence | scripts/investigator/investigative_queries.py:run |  | 1 |  |  |  | 1 | query:c94704c8b6866a43f646acaa7318c890657fb0fb04ad861d732984ab77e45935:2 |  |
| 38 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 39 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:4cae44c18700427b5bd6 |  |  | query:fb57adb06e9c534aab70be3e8878a90fb22b4598e0458d55fb0393e6e834b093:3 |  |
| 40 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:4cae44c18700427b5bd6 | SUCCEEDED |  | query:fb57adb06e9c534aab70be3e8878a90fb22b4598e0458d55fb0393e6e834b093:3 | 10.9 |
| 41 | query | scripts/investigator/investigative_queries.py:run | investigator | 1 | dbo.movement_values | gold | SUCCEEDED | 1 | query:fb57adb06e9c534aab70be3e8878a90fb22b4598e0458d55fb0393e6e834b093:3 | 11.7 |
| 42 | evidence | scripts/investigator/investigative_queries.py:run |  | 1 |  |  |  | 1 | query:fb57adb06e9c534aab70be3e8878a90fb22b4598e0458d55fb0393e6e834b093:3 |  |
| 43 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 44 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2bace10c68be9c1798d1 |  |  | query:ea69522e19d8e622b5d2a4971249bea1a7539afe2ea7d77b6b3dd5f9c5d8ebb0:4 |  |
| 45 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2bace10c68be9c1798d1 | SUCCEEDED |  | query:ea69522e19d8e622b5d2a4971249bea1a7539afe2ea7d77b6b3dd5f9c5d8ebb0:4 | 14 |
| 46 | query | scripts/investigator/investigative_queries.py:run | investigator | 1 | dbo.stock_movements_e1b8e1 | silver | SUCCEEDED | 1 | query:ea69522e19d8e622b5d2a4971249bea1a7539afe2ea7d77b6b3dd5f9c5d8ebb0:4 | 14.6 |
| 47 | evidence | scripts/investigator/investigative_queries.py:run |  | 1 |  |  |  | 1 | query:ea69522e19d8e622b5d2a4971249bea1a7539afe2ea7d77b6b3dd5f9c5d8ebb0:4 |  |
| 48 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 1 |  |  | PASS |  |  |  |
| 49 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:5f79ea32cda68657788b |  |  | query:17f2b411276f9a090d1758bcef413193e8d2afba7f9f16e7c1531b83c0b68056:5 |  |
| 50 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:5f79ea32cda68657788b | SUCCEEDED |  | query:17f2b411276f9a090d1758bcef413193e8d2afba7f9f16e7c1531b83c0b68056:5 | 15.2 |
| 51 | query | scripts/investigator/investigative_queries.py:run | investigator | 1 | dbo.stock_movements_e1b8e1 | bronze | SUCCEEDED | 1 | query:17f2b411276f9a090d1758bcef413193e8d2afba7f9f16e7c1531b83c0b68056:5 | 15.7 |
| 52 | evidence | scripts/investigator/investigative_queries.py:run |  | 1 |  |  |  | 1 | query:17f2b411276f9a090d1758bcef413193e8d2afba7f9f16e7c1531b83c0b68056:5 |  |
| 53 | turn_end | scripts/investigator/ai_investigation.py:run | investigator | 1 |  |  | COMPLETED |  |  | 94.8 |
| 54 | turn_start | scripts/investigator/ai_investigation.py:run | investigator | 2 |  |  |  |  |  |  |
| 55 | investigator_turn | scripts/investigator/ai_investigation.py:run |  | 2 |  |  |  |  |  |  |
| 56 | role_start | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  |  |  |  |  |
| 57 | model_start | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  |  |  |  |  |
| 58 | model_end | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  | COMPLETED |  |  | 6.5 |
| 59 | role_end | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  | COMPLETED |  |  | 8.5 |
| 60 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 2 |  |  | PASS |  |  |  |
| 61 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2d42754f9d02ac097d82 |  |  | query:59185bb522fec637da752959b5f3f41303501689784477067b4966d2badcafbb:6 |  |
| 62 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2d42754f9d02ac097d82 | SUCCEEDED |  | query:59185bb522fec637da752959b5f3f41303501689784477067b4966d2badcafbb:6 | 4 |
| 63 | query | scripts/investigator/investigative_queries.py:run | investigator | 2 | Handled Quantity |  | SUCCEEDED | 1 | query:59185bb522fec637da752959b5f3f41303501689784477067b4966d2badcafbb:6 | 4.5 |
| 64 | evidence | scripts/investigator/investigative_queries.py:run |  | 2 |  |  |  | 1 | query:59185bb522fec637da752959b5f3f41303501689784477067b4966d2badcafbb:6 |  |
| 65 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 2 |  |  | PASS |  |  |  |
| 66 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2bace10c68be9c1798d1 |  |  | query:6a0f2caea57630f87f3dfc1792e4935217ca378c31f37f5f8c47851a55073e0d:7 |  |
| 67 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2bace10c68be9c1798d1 | SUCCEEDED |  | query:6a0f2caea57630f87f3dfc1792e4935217ca378c31f37f5f8c47851a55073e0d:7 | 11.2 |
| 68 | query | scripts/investigator/investigative_queries.py:run | investigator | 2 | dbo.product_rates_e1b8e1 | silver | SUCCEEDED | 1 | query:6a0f2caea57630f87f3dfc1792e4935217ca378c31f37f5f8c47851a55073e0d:7 | 11.7 |
| 69 | evidence | scripts/investigator/investigative_queries.py:run |  | 2 |  |  |  | 1 | query:6a0f2caea57630f87f3dfc1792e4935217ca378c31f37f5f8c47851a55073e0d:7 |  |
| 70 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 2 |  |  | PASS |  |  |  |
| 71 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:4cae44c18700427b5bd6 |  |  | query:15e11beb2da620b35e9f52f1b66e222a6be12b38e549b3533d49909db5761fd1:8 |  |
| 72 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:4cae44c18700427b5bd6 | SUCCEEDED |  | query:15e11beb2da620b35e9f52f1b66e222a6be12b38e549b3533d49909db5761fd1:8 | 7 |
| 73 | query | scripts/investigator/investigative_queries.py:run | investigator | 2 | dbo.movement_values | gold | SUCCEEDED | 1 | query:15e11beb2da620b35e9f52f1b66e222a6be12b38e549b3533d49909db5761fd1:8 | 7.5 |
| 74 | evidence | scripts/investigator/investigative_queries.py:run |  | 2 |  |  |  | 1 | query:15e11beb2da620b35e9f52f1b66e222a6be12b38e549b3533d49909db5761fd1:8 |  |
| 75 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 2 |  |  | PASS |  |  |  |
| 76 | query_start | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2bace10c68be9c1798d1 |  |  | query:685293f6d2e96ebfe808beb690d0aa9877a53c15ed2b052a66775ee5ad669917:9 |  |
| 77 | query_end | scripts/investigator/investigative_queries.py:_run |  |  |  | native:2bace10c68be9c1798d1 | SUCCEEDED |  | query:685293f6d2e96ebfe808beb690d0aa9877a53c15ed2b052a66775ee5ad669917:9 | 8.9 |
| 78 | query | scripts/investigator/investigative_queries.py:run | investigator | 2 | dbo.stock_movements_e1b8e1 | silver | SUCCEEDED | 1 | query:685293f6d2e96ebfe808beb690d0aa9877a53c15ed2b052a66775ee5ad669917:9 | 9.4 |
| 79 | evidence | scripts/investigator/investigative_queries.py:run |  | 2 |  |  |  | 1 | query:685293f6d2e96ebfe808beb690d0aa9877a53c15ed2b052a66775ee5ad669917:9 |  |
| 80 | turn_end | scripts/investigator/ai_investigation.py:run | investigator | 2 |  |  | COMPLETED |  |  | 43.7 |
| 81 | turn_start | scripts/investigator/ai_investigation.py:run | investigator | 3 |  |  |  |  |  |  |
| 82 | investigator_turn | scripts/investigator/ai_investigation.py:run |  | 3 |  |  |  |  |  |  |
| 83 | role_start | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  |  |  |  |  |
| 84 | model_start | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  |  |  |  |  |
| 85 | model_end | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  | COMPLETED |  |  | 14 |
| 86 | role_end | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  | COMPLETED |  |  | 16.1 |
| 87 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 3 |  |  | PASS |  |  |  |
| 88 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 3 |  |  | PASS |  |  |  |
| 89 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 3 |  |  | FAIL |  |  |  |
| 90 | check | scripts/investigator/ai_investigation.py:dispatch | delivery | 3 |  |  | FAIL |  |  |  |
| 91 | turn_end | scripts/investigator/ai_investigation.py:run | investigator | 3 |  |  | COMPLETED |  |  | 18 |
| 92 | turn_start | scripts/investigator/ai_investigation.py:run | investigator | 4 |  |  |  |  |  |  |
| 93 | investigator_turn | scripts/investigator/ai_investigation.py:run |  | 4 |  |  |  |  |  |  |
| 94 | role_start | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  |  |  |  |  |
| 95 | model_start | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  |  |  |  |  |
| 96 | model_end | scripts/investigator/adapters/reasoning_anthropic.py:complete | investigator |  |  |  | COMPLETED |  |  | 10 |
| 97 | role_end | scripts/investigator/adapters/provider_runtime.py:complete | investigator |  |  |  | COMPLETED |  |  | 12.1 |
| 98 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 4 |  |  | PASS |  |  |  |
| 99 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 4 |  |  | PASS |  |  |  |
| 100 | check | scripts/investigator/ai_investigation.py:_dispatch | delivery | 4 |  |  | PASS |  |  |  |
| 101 | role_start | scripts/investigator/adapters/provider_runtime.py:complete | evaluator |  |  |  |  |  |  |  |
| 102 | model_start | scripts/investigator/adapters/reasoning_anthropic.py:complete | evaluator |  |  |  |  |  |  |  |
| 103 | model_end | scripts/investigator/adapters/reasoning_anthropic.py:complete | evaluator |  |  |  | COMPLETED |  |  | 13.8 |
| 104 | role_end | scripts/investigator/adapters/provider_runtime.py:complete | evaluator |  |  |  | COMPLETED |  |  | 15.8 |
| 105 | check | scripts/investigator/delivery_evaluator.py:evaluate | evaluator | 4 |  |  | PASS |  |  |  |
| 106 | check | scripts/investigator/delivery_evaluator.py:evaluate | evaluator | 4 |  |  | PASS |  |  |  |
| 107 | check | scripts/investigator/delivery_evaluator.py:evaluate | evaluator | 4 |  |  | PASS |  |  |  |
| 108 | check | scripts/investigator/delivery_evaluator.py:evaluate | evaluator | 4 |  |  | FAIL |  |  |  |
| 109 | check | scripts/investigator/ai_investigation.py:dispatch | delivery | 4 |  |  | PASS |  |  |  |
| 110 | turn_end | scripts/investigator/ai_investigation.py:run | investigator | 4 |  |  | COMPLETED |  |  | 30.1 |
| 111 | verdict | scripts/cloud_guided_investigator.py:_run |  |  |  |  |  |  |  |  |
| 112 | step_end | scripts/investigator/run_capture.py:step |  |  |  |  |  |  |  | 327.5 |
| 113 | run_end | scripts/investigator/unified_runner.py:_run |  |  |  |  | COMPLETED |  |  | 332.7 |

The compact query omits stage names and check reasons. These are recorded in the JSON events. Setup durations: bundle materialization 1.64 s; intake resolution 19.28 s; post-intake setup 1.74 s; admission 2.25 s; lineage 10.06 s; schema/context and triage 99.74 s.

The initial allowed DAX request failed at the endpoint; eight later query requests succeeded. Delivery checks 89?90 rejected a finding that cited the failed query. Investigator turn 4 corrected it. Evaluator checks 105?108 passed question/support/target and reported an advisory unsupported claim. Delivery completed as Deviation. No dedicated `repair_delivery` call occurred in this run; its separate repair event is covered by offline tests. The correction here is visible as a failed delivery check followed by another investigator turn.
