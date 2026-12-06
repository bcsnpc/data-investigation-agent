# Investigation step logs

Branch `worker-investigation-logs` starts at demo-kit commit `2beb92b79cddb08355bf3b3d6c7088b98c5ed30f`.

The existing `dia-worker-step-v1` stdout projection now includes investigator turn boundaries, requested tools, query outcomes, evidence metadata, lineage loading, setup spans, delivery checks and repair attempts. Existing sequence, run ID and ticket ID meanings are unchanged. `turn_end.tools` records the tools requested by that turn; these are not known when `turn_start` is emitted.

Every event includes `code` as `scripts/.../file.py:function`, obtained by walking the caller frames inside the logging hook. Capture/callback plumbing is skipped. Absolute filenames, frame locals and source text are never copied. The additive field does not change existing field meanings, so the schema remains v1.

`query` is emitted once for each query request reaching the query port, including cached reads and validation refusals. The investigator's own retained-query cache is also observed. Legacy `query_start`/`query_end` events remain available; filter `event == "query"` to count requests without double counting. An allowed query can still fail in native execution: `validation` and `status` are separate fields. The row cap includes the existing overflow sentinel. A cached tool result has no newly applied row cap.

Only validated executed query text is eligible for logging, after secret screening, and is limited to 2,000 characters. Rejected queries have no `query_text`. Parameters, result cells, prompts, responses and arbitrary native/model error prose are excluded. Check reasons are machine classifications, not copies of evaluator prose. Evidence records contain column names and row counts only.

Layer names come from the installed manifest's native asset bindings. No object-name or ticket-text matching supplies them. An unmapped or ambiguous layer is null, with the native route retained separately. The authenticated facade records the channel in private run metadata; the launcher passes the enum to the worker outside ticket text. This requires a staged web-image update as well as the worker update. Teams and ServiceNow application code is unchanged.

Bootstrap materialization and the durable capture share the same console instance and sequence. There is no second logging pipeline. Setup spans cover intake resolution, post-intake setup, case admission, lineage loading, native-schema/context preparation and triage. Screenshot reading is timed when present. Capture observation now precedes UI progress publication.

## Observed gap

Log Analytics execution `job-dia-worker-jmosy07` recorded intake `role_end` at `2026-12-06T01:58:26.9654106Z`, followed by investigator `role_start` at `02:00:31.6310058Z`: **124.7 seconds** without an intermediate console event. It did contain two query start/end pairs later. The old console alone cannot attribute those 124.7 seconds precisely; the setup spans now instrument the intervening code rather than guessing its duration.

## Qualification and deployment

Pending final CI, publication and the one authorized Practice execution. No new live investigation has been started during implementation.

Rollback worker image read directly from Azure:

`ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:c807a31a2520c36aec45bb8b44ef370224fc27c0474e8337aa5481440f8ce08d`

Previous source/tag: `beb6e7b99fc00400503d12f9cac005098e1367fa`. Portal rollback revision: `dia-demo-web--worker-logs-1205c` (must be rechecked immediately before deployment).

## KQL

```kusto
ContainerAppConsoleLogs_CL
| where ContainerJobName_s == "job-dia-worker"
| where ContainerGroupName_s startswith "<execution>"
| extend j = parse_json(Log_s)
| where tostring(j.schema) == "dia-worker-step-v1"
| project seq = toint(j.sequence), event = tostring(j.event), code = tostring(j.code), role = tostring(j.role), turn = tostring(j.turn),
          target = tostring(j.target), layer = tostring(j.layer), status = tostring(j.status),
          rows = toint(j.rows), evidence = tostring(j.evidence_id), secs = round(todouble(j.duration_seconds), 1)
| order by seq asc
```

For setup names, tool names and check reasons, add `j.step`, `j.tools`, `j.check`, `j.reason`, `j.validation` and `j.channel` to the projection. The requested compact query omits those useful fields.
