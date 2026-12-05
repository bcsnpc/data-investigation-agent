# Persistent worker logs

## Infrastructure

Owner-approved change on 5 December 2026 (America/Chicago): one workspace,
`law-dia-platform`, in `rg-dia-platform`, South Central US, SKU `PerGB2018`.
Customer ID: `ee80f7de-2e25-4922-b65d-88a51baa90ec`.
Retention: 30 days. Daily ingestion quota: 0.1 GB, read back as `RespectQuota`.

`cae-dia-platform` before: `destination: null`, `logAnalyticsConfiguration: null`.
After: `destination: log-analytics`, customer ID as above; provisioning succeeded.
The workspace shared key was read into process memory and passed directly to the
CLI; it was not printed or persisted. Microsoft.OperationalInsights registration
was required and completed. No additional resource was created.

Before/after SHA-256 comparison of the complete Azure app and job readbacks matched
for dia-demo-web, dia-teams-bot, dia-servicenow-connector, job-dia-worker,
job-dia-graph-scan and job-dia-collectors. Their templates, identities and traffic
settings did not change during Part 1. The environment destination applies to
console/system logs from the environment, not only this job.

## Implementation

Branch `worker-step-logs` starts at `demo-kit` commit `2851a5c1`.
The existing DurableCapture and normal-audit hooks project selected events onto
stdout as `dia-worker-step-v1`. No new log service or evidence pipeline is added.
Native captures and model inputs retain their existing behavior. New observation
events cover provider calls and investigator turns; stdout failure does not change
the investigation result or replace its exception.

Records contain UTC timestamp, per-process sequence, run ID, ticket correlation ID,
channel, role, durations, query object references/layer, row counts, evidence IDs,
validation decisions, evaluator check categories, token counts and final verdict.
The run ID is the launcher ticket correlation ID; a separate internal case ID is
recorded on investigator turns. The existing worker input does not carry the entry
channel, so it is honestly `not_recorded`, never inferred from ticket text.

No prompts, model response bodies, free-text evaluator reasons, query parameters,
query text, result cells, secrets or connection strings are projected. Evaluator
reasons use failure-kind categories; detailed prose remains in private captures.
Query text is deliberately omitted even when valid. Object references are the
validator's bound asset IDs. Early refusals have no established object/evidence ID.

## Queries

Azure's job console schema uses ContainerGroupName_s for the replica name, whose
prefix is the execution name. Use the actual execution returned by job start:

```kusto
let execution = "<execution-name>";
ContainerAppConsoleLogs_CL
| where ContainerJobName_s == "job-dia-worker"
| where ContainerGroupName_s startswith execution
| extend step = parse_json(Log_s)
| where tostring(step.schema) == "dia-worker-step-v1"
| project TimeGenerated, Sequence=tolong(step.sequence),
    Run=tostring(step.run_id), Ticket=tostring(step.ticket_id),
    Channel=tostring(step.channel), Event=tostring(step.event),
    Role=tostring(step.role), Turn=toint(step.turn),
    Details=step
| order by Sequence asc, TimeGenerated asc
```

The initial ingestion check uses the existing practice configuration preflight,
which loads and validates the approved bundle and exits before intake: no new
ticket, estate query or AI call. Its initial host-side launch was refused because
the archived Azure cost receipt was older than 24 hours. The existing native
month-to-date cost reader refreshed the receipt without changing caps or jobs.

Usage is ingestion volume, not an invoice. Azure billing data can lag:

```kusto
Usage
| where TimeGenerated >= startofday(now())
| summarize Quantity=sum(Quantity) by DataType, QuantityUnit, IsBillable
```

References: [job log queries](https://learn.microsoft.com/en-us/azure/container-apps/jobs-get-started-cli),
[log destination](https://learn.microsoft.com/en-us/azure/container-apps/log-options).

Qualification, execution receipts, ingestion output and rollback image will be
recorded below after verification. No application traffic promotion is involved.
