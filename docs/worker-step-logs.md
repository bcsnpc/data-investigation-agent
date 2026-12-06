# Persistent worker logs

Update: the subsequent [channel worker rollout](portal-worker-step-logs.md) updates the portal's worker pin for new portal, Teams and ServiceNow runs. The older-pin limitation documented below describes the original job-only rollout.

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

No application traffic promotion is involved.

## First ingestion proof

Existing practice preflight `job-dia-worker-7qr3kzm`: Succeeded, 2026-12-05 07:06:24 to 07:06:52 UTC (01:06 CT). Query made after the five-minute ingestion interval; the console table contained one line, not 30.

```text
2026-12-05T07:06:51.3408534Z | job-dia-worker-7qr3kzm-pgfqk | {"status": "CONFIG_VALIDATED_NO_INTAKE", "bundle_sha256": "c16052eaffe14c3d37d9912ae9d75c1fc6612d014ab2a751a4d3c8f185fe557a", "estate_sha256": "0374de1436322565d0e9b38e949add2ac40fd061653d82d59ea07edcd70b784e", "selected_manifest_sha256": "5e887777be26494128e86ff712065fefba977438e3bdd5021aed9c36b661ab95", "manifest_sha256s": ["5e887777be26494128e86ff712065fefba977438e3bdd5021aed9c36b661ab95", "9674e76fd2da791dffe7b70c231323d2f4ec677168e391d5b73ed2a80968fb8e", "bf5de92e0f019facc8620d0dac45306fe41cca7a156b667f80fe3326a7dcee4a"], "reference_count": 2, "ticket_runs": 0, "ai_calls": 0, "estate_reads": 0, "image_source": "a1ad5fb00dcc7786cfd1a0d433ade6d4259fdd73", "config_sha256": "de3b67b2d76ec3baff8a450d90bf32f1e7d29ec02324dcfb2beec247007e40be"}
```

Rollback job image before the planned worker update: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:e59d3d97ee706a1666650b4dfbc7b1f7020ee044274ed73862c81d9d822a4770`. This digest remains immutable.

## Qualification and release

PR [#450](https://github.com/bcsnpc/data-investigation-agent/pull/450) merged into
`demo-kit` at `beb6e7b99fc00400503d12f9cac005098e1367fa` after every PR check passed.
`main` was not changed. Both the final PR commit and the post-merge release passed
6,552 tests with 65 skipped, and all eight image shards. The saved known-domain
acceptance replay also passed before merge.

Release workflow: [47495036853](https://github.com/bcsnpc/data-investigation-agent/actions/runs/47495036853).
Immutable image tag: `beb6e7b99fc00400503d12f9cac005098e1367fa`.
Deployed job image:
`ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:c807a31a2520c36aec45bb8b44ef370224fc27c0474e8337aa5481440f8ce08d`.

The image-only update was read back: template except image, configuration and
identity all matched. Final full-document hashes for the three apps and the two
other jobs matched the original hashes. No app revision or traffic setting changed.
The release workflow also published its existing `dia-demo-2026-12d` alias; the
original `dia-demo-2026-12` fallback was not changed.

Rollback the job image:

```powershell
az containerapp job update --resource-group rg-dia-platform --name job-dia-worker --image ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:e59d3d97ee706a1666650b4dfbc7b1f7020ee044274ed73862c81d9d822a4770
```

### Deployment scope and correlation limits

The verification uses the new digest explicitly through the existing CloudHarnessRunner,
shared admission/budget controls, launcher, managed identity and engine path.
The portal and channel apps retain their existing pinned per-execution image
configuration; a launcher override takes precedence over the job default image.
This task did not redeploy those apps or promote their pins. Their older-image
executions gain persistent stdout storage, but do not gain the new step projection
until their image pin is updated.

The worker does not receive the original portal/Teams/ServiceNow channel or portal
case ID. `channel` therefore says `not_recorded`; `ticket_id` is the worker run's
correlation ID, not a claim to be the portal ID. For this check the operator case
`8afb237e258d442eb5a727b86ff1e66a` maps to worker run
`3dd917f5-03b1-4bf9-80d5-bb792fb8f89a` and execution `job-dia-worker-fompld0`.
No ticket wording is used to infer any of these fields.

## One end-to-end practice verification

Reused the saved approved practice request and its existing report choice; no new
ticket wording, bypass, rule change or extra live retry. The normal budget admission
passed, no other run held admission, and the claim was released after completion.

- Azure execution: `job-dia-worker-fompld0`, **Succeeded**.
- UTC start/end: **2026-12-05 07:47:34 / 07:53:12**; **338 seconds** (5m 38s).
- Worker run duration from stdout: **308.4906 seconds**; investigation step **305.8928 seconds**.
- Result: **ANSWERED / DEVIATION**.
- Cost: **$1.003815**, measured by the existing serial shared-Anthropic ledger delta.
- Calls: **6 physical model calls** (1 intake, 4 investigator, 1 evaluator),
  **292,508 input tokens** including cache reads/writes, **6,884 output tokens**.
- **4 investigator turns**, **10 queries**: 9 succeeded and 1 DAX endpoint error.
  The failed query passed validation; it was not a guard rejection.
- **4 evaluator checks**: question, support and target passed; claims failed with
  `unsupported_claim`. The unchanged `SLIM_QUESTION_ONLY` evaluator mode classified
  this as advisory: `approved=false`, `blocking_rejection=false`,
  `delivered_with_warning=true`. There was **no repair call**. This is not a claim
  that the evaluator approved the answer, and no evaluator behavior was changed.
- **57 structured stdout records**, contiguous sequences 1â€“57, including run start
  and end. Every role, physical call and query start has its matching end.
- Screenshot, repair and summary role calls did not occur in this run; their
  absence is not fabricated activity. Repair labeling and sensitive-field exclusion
  are covered by regression tests.

The runner's final capture retrieval finished after the Azure execution ended;
that retrieval delay is not included in the 338-second worker execution duration.

[Complete ordered KQL output, all 57 records](worker-step-log-proof.md).
The first ingestion proof above includes every available console line (one) from
Part 1. The full live output includes object IDs, layers, evidence IDs, check
categories, token counts and durations, without prompts, responses or result rows.

## Ingestion volume observed

Queried at **2026-12-05 07:59 UTC**. The `Usage` table was filtered for the current Central-time day beginning
`2026-12-05T06:00:00Z`:

```kusto
Usage
| where TimeGenerated >= datetime(2026-12-05T06:00:00Z)
| summarize Quantity=sum(Quantity) by DataType, QuantityUnit, IsBillable
```

| DataType | QuantityUnit | IsBillable | Quantity |
| --- | --- | --- | ---: |
| Operation | MBytes | false | 0.000183 |

Console/system ingestion had not yet appeared in `Usage` at this observation.
This is delayed telemetry, not evidence of zero ingestion or zero charges.
As a separately labelled provisional check, summing `_BilledSize` over ingested
records for the same day returned:

| Table | Records | Bytes |
| --- | ---: | ---: |
| ContainerAppConsoleLogs_CL | 120 | 109906 |
| ContainerAppSystemLogs_CL | 80 | 24038 |
| Total | 200 | 133944 |

That is about **0.134 MB / 0.000134 GB**, not a dollar invoice. The workspace daily
quota remains **0.1 GB**. Both figures are point-in-time observations and will grow
with other environment logs; rerun the Usage query for the finalized volume.
