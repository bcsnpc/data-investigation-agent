# Qualification resource limits

Qualification is code only. It does not submit tickets or call an AI provider.

Before another native qualification operation, read Azure SQL's `free_amount_remaining` and `free_amount_consumed` metrics for every free-offer database involved. Record the metric timestamp as well as the observation time. These metrics are delayed; a fresh observation is not an instantaneous measurement.

Keep at least 40% of each database's monthly free vCore allowance. Estimate the next bounded operation at the database's maximum vCores, including the telemetry delay. If that estimate crosses the floor, or the allowance cannot be verified, stop before starting the operation. Do not change AutoPause, database size, service tier or capacity to make qualification pass.

Run full qualification once per estate on the final engine code. Retain that receipt. After a failure, diagnose its saved metadata and retry only failed visuals. Do not repeat a full estate scan or all successful probes to diagnose one failure.

Graph reads are cached within a qualification phase. Native probes are cached by their admitted route and validated query, so identical requests from different visuals share a result. A connectivity-only read is labelled as such; it does not prove the user's filtered number.

Record SCAN usage from the governed request counter. Record Fabric throttling separately from capacity state: Active is not evidence that there was no throttling. Report unavailable capacity telemetry as unverified, and distinguish it from any observed request-level throttling.

## Initial allowance observation

Observed 13 December 2026 at 17:51 UTC. The latest metric interval began at 17:36 UTC. All four databases have a measured monthly allowance of 100,000 vCore-seconds and retain AutoPause.

| Database | Free vCore-seconds remaining, conservative minimum | Required floor |
| --- | ---: | ---: |
| ordersops | 69,841 | 40,000 |
| hn_billing | 80,043 | 40,000 |
| hn_clinical | 65,371 | 40,000 |
| cricket_src | 85,733 | 40,000 |

The already-running qualification jobs have a 3,600-second timeout and no replica retries. Each source database has a maximum of two vCores. Even a whole remaining job at that maximum, plus the observed metric delay, fits above the floor. This bound covers qualification, not unrelated workloads; refresh the allowance before any further operation.
