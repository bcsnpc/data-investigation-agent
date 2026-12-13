# Investigation step logs

Branch `worker-investigation-logs` starts at demo-kit commit `2beb92b79cddb08355bf3b3d6c7088b98c5ed30f`.

The existing `dia-worker-step-v1` stdout projection now includes investigator turn boundaries, requested tools, query outcomes, evidence metadata, lineage loading, setup spans, delivery checks and repair attempts. Existing sequence, run ID and ticket ID meanings are unchanged. `turn_end.tools` records the tools requested by that turn; these are not known when `turn_start` is emitted.

Every event includes `code` as `scripts/.../file.py:function`, obtained by walking the caller frames inside the logging hook. Capture/callback plumbing is skipped. Absolute filenames, frame locals and source text are never copied. The additive field does not change existing field meanings, so the schema remains v1.

`query` is emitted once for each query request reaching the query port, including cached reads and validation refusals. The investigator's own retained-query cache is also observed. Legacy `query_start`/`query_end` events remain available; filter `event == "query"` to count requests without double counting. An allowed query can still fail in native execution: `validation` and `status` are separate fields. The row cap includes the existing overflow sentinel. A cached tool result has no newly applied row cap.

Only validated executed query text is eligible for logging, after secret screening, and is limited to 2,000 characters. Rejected queries have no `query_text`. Parameters, result cells, prompts, responses and arbitrary native/model error prose are excluded. Check reasons are machine classifications, not copies of evaluator prose. Evidence records contain column names and row counts only.

Layer names come from the installed manifest's native asset bindings. No object-name or ticket-text matching supplies them. An unmapped or ambiguous layer is null, with the native route retained separately. The authenticated facade records the channel in private run metadata; the launcher passes the enum to the worker outside ticket text. This requires a staged web-image update as well as the worker update. Teams and ServiceNow application code is unchanged.

Bootstrap materialization and the durable capture share the same console instance and sequence. There is no second logging pipeline. Setup spans cover intake resolution, post-intake setup, case admission, lineage loading, native-schema/context preparation and triage. Screenshot reading is timed when present. Capture observation now precedes UI progress publication.

## Observed gap

Log Analytics execution `job-dia-worker-jmosy07` recorded intake `role_end` at `2026-12-06T01:58:26.9654106Z`, followed by investigator `role_start` at `02:00:31.6310058Z`: **124.7 seconds** without an intermediate console event. It did contain two query start/end pairs later. The retained private capture attributes **119.947 seconds** to route/native-schema preparation and **0.141 seconds** to triage. It does not identify each individual native operation within that preparation. The new setup spans expose the intervening work directly.

## Qualification and deployment

PR [#451](https://github.com/bcsnpc/data-investigation-agent/pull/451) merged into **demo-kit only** at `243dbe4f422328f72dddb0e12b5e26a68031fd24`, after all checks passed, including the strict thirty-answer acceptance replay.

- Linux full suite: **6,568 passed, 65 skipped**; all **8/8** image shards passed. Repeated successfully at the merge commit in publication workflow `47601705417`.
- Local Windows full suite: **6,582 passed, 51 skipped, 2,378 subtests passed**.
- Worker: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:1dde601472b4adf1551e0f59ec0ac2d30027cac16f8b31e41de2e520c26338c4`.
- Web: `ghcr.io/bcsnpc/data-investigation-agent/dia-demo-web@sha256:d79d216537cc736081c78a4cd9ecd4bc2b8eadd28ca0b7eabcc935675fdf1787`, built from PR head `c2aa5676`, whose tree is identical to the merge commit.
- New portal revision: `dia-demo-web--investigation-logs-1206`. Staged at 0% before promotion. Signed-in session, allow-list, saved investigation, explicit replay, anonymous refusal and Teams/ServiceNow service checks passed on staging.
- Exact deployment-bundle preflights: Practice `job-dia-worker-r48szt0`, HealthNet `job-dia-worker-7nf503a`; both `CONFIG_VALIDATED_NO_INTAKE`, **0 AI calls, 0 estate reads**.
- The job default image update was read back with configuration and identity unchanged. Its first PATCH connection reset; an independent GET confirmed the old image before retry. No duplicate live investigation was submitted.

Main-URL checks also passed: signed-in access, saved investigation, explicit replay, anonymous refusal, and the existing Teams/ServiceNow service identities. Teams and ServiceNow app images are unchanged. No new resources or permissions were created.

Rollback worker image read directly from Azure:

`ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:c807a31a2520c36aec45bb8b44ef370224fc27c0474e8337aa5481440f8ce08d`

Previous source/tag: `beb6e7b99fc00400503d12f9cac005098e1367fa`. Portal rollback revision: `dia-demo-web--worker-logs-1205c` (must be rechecked immediately before deployment).

## KQL

```kusto
ContainerAppConsoleLogs_CL
| where ContainerJobName_s == "job-dia-worker"
| where ContainerGroupName_s startswith "job-dia-worker-4zwq4su"
| extend j = parse_json(Log_s)
| where tostring(j.schema) == "dia-worker-step-v1"
| project seq = toint(j.sequence), event = tostring(j.event), code = tostring(j.code), role = tostring(j.role), turn = tostring(j.turn),
          target = tostring(j.target), layer = tostring(j.layer), status = tostring(j.status),
          rows = toint(j.rows), evidence = tostring(j.evidence_id), secs = round(todouble(j.duration_seconds), 1)
| order by seq asc
```

For setup names, tool names and check reasons, add `j.step`, `j.tools`, `j.check`, `j.reason`, `j.validation` and `j.channel` to the projection. The requested compact query omits those useful fields.

## Live proof

One Practice ticket was submitted through the authenticated portal API, using the already recorded ticket and report selection. No new wording or duplicate live run was submitted.

| Item | Result |
| --- | --- |
| Portal investigation | `7f095d3031de40b78390158296824bfa` |
| Worker execution | `job-dia-worker-4zwq4su` ? Succeeded |
| Run ID | `20a34202-08b7-4439-b3da-706e1636d076` |
| Verdict | Deviation |
| Investigation duration | 326.05 seconds |
| Whole logged worker duration | 332.67 seconds |
| Actual charged cost | $1.004307; budget headroom decreased by exactly this amount |
| Model calls | 6 total: 1 intake, 4 investigator, 1 evaluator. The result's case-only counter is 5. |
| Query requests | 9: 8 succeeded, 1 allowed DAX request failed at the endpoint |
| Evidence events | 8; query IDs, column names and counts only |
| Investigator turns | 4, each with start/end events |
| Checks | 24, including delivery failures and evaluator outcomes |
| Console events | 113, contiguous sequences 1?113; every event has `code` and channel `portal` |
| Admission after completion | Released; no blocking run |

The first finding cited a failed query and was rejected by delivery checks. The next investigator turn corrected the draft. The evaluator retained an advisory unsupported-claim result; this was not a blocking rejection. No engine decisions or evaluator policy were changed for this logging task.

The full requested KQL and **all 113 output rows** are pasted in [worker-investigation-log-output.md](worker-investigation-log-output.md). The additional privacy verification found no prompts, responses, result objects or data-row arrays in the event fields. Query text was present only on allowed queries and never exceeded 2,000 characters. Rejected-query text suppression and dedicated repair events are verified in offline regression tests; this live run did not invoke the dedicated repair function or reject a query during validation.

## Ingestion for 5 December 2026, Central time

Read on 6 December UTC, with the day beginning at `2026-12-05T06:00:00Z`:

```kusto
Usage
| where TimeGenerated >= datetime(2026-12-05T06:00:00Z)
| summarize Quantity=sum(Quantity) by DataType, QuantityUnit, IsBillable
```

| DataType | QuantityUnit | IsBillable | Quantity |
| --- | --- | --- | ---: |
| ContainerAppConsoleLogs_CL | MBytes | true | 0.811909 |
| ContainerAppSystemLogs_CL | MBytes | true | 0.229173 |
| Operation | MBytes | false | 0.000183 |

Usage therefore reports **1.041082 MB billable** so far. Usage aggregation lags recent events: a separate `_BilledSize` sum over the two container log tables reported **1,572,901 bytes (1.572901 MB)** through `2026-12-06T03:31:49.2090635Z`. This is an observed byte total, not a final invoice amount. Existing retention, ingestion cap, permissions and billing settings were not changed.

## Rollback

Keep the previous worker source tag `beb6e7b99fc00400503d12f9cac005098e1367fa` and immutable digest below. Portal rollback is the previously live revision; the Git branch `main` was never changed.

```powershell
az containerapp job update -g rg-dia-platform -n job-dia-worker --image ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:c807a31a2520c36aec45bb8b44ef370224fc27c0474e8337aa5481440f8ce08d
az containerapp ingress traffic set -g rg-dia-platform -n dia-demo-web --revision-weight dia-demo-web--worker-logs-1205c=100
```

The staged rollout and main checks passed, so rollback was not used. The historical `dia-demo-2026-12` fallback and sealed test images were not changed.
