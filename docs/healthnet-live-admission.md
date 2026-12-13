# HealthNet live admission — 5 December 2026

The owner approved enabling ordinary HealthNet tickets. This supersedes the earlier `evaluation_only` admission setting; it does not complete the sealed evaluation or alter its tickets, answers, data, faults or frozen images.

Only `estates.healthnet.mode` changes from `evaluation_only` to `live` in the current portal deployment manifest. The repository estate configuration records the same setting. The manifest was downloaded from the actual live revision, hash-verified, copied and compared: restoring that one field makes it identical to the original. Worker images, connection configuration, permissions, budgets, allow-listed callers, catalog and engine code are unchanged.

## Routing without ticket-specific behavior

All channels use `scripts/investigator/demo_report_routing.py` through the shared report-resolution endpoint. The resolver compares report titles from installed catalogs against the submitted question. It does not use fixed ticket text, expected values, expected verdicts or a hard-coded HealthNet/Practice keyword list.

One matching estate is selected automatically. No match or multiple matching estates produces a report-choice question. Report ambiguity within one estate is left to normal target selection and its ask-back checks. A partial description that does not match an installed report title can therefore require clarification; this is metadata-based string matching, not semantic AI classification.

Normal admission separately checks authorization, the estate's mode and available budget. Saved-answer matches do not determine admission.

## Deployment and verification

- Original live revision / rollback: `dia-demo-web--inspector-b5cb9e41`.
- New config-only revision: `dia-demo-web--healthnet-live-1205`.
- Manifest SHA-256: `f1a0280897da88a47370ebf763f827a5e2683616bea7b028034d7838100291b6`.
- Staged at zero traffic, using the existing `servicenow-staging` label and callback. No identity changes.
- Admission and report-routing tests: 14 passed.
- Catalog checks: 15 installed report entries checked; unresolved wording asks for a report.
- Staging anonymous access checks passed: session and saved inspector require authentication; the page redirects to sign-in.
- Owner confirmed staging Microsoft sign-in. The automated persistent browser profile had an expired session; it is not claimed as a successful automated browser login.
- Both actual channel managed identities passed staging session/history access and the expected inspector denial.

All 208 saved replay checks passed unchanged, with zero AI calls and zero estate reads. Both channel identities also called the staged report-resolution endpoint: HealthNet and Practice resolved to their respective estates without an admission error.

The new revision was promoted to 100% main traffic and read back Healthy. Main anonymous access checks passed. Both actual channel identities repeated session, history, expected inspector denial and both estate-routing checks on the main URL; all passed. No live ticket or AI call was initiated by this configuration change. This verifies admission configuration and routing, not a new end-to-end HealthNet investigation.

Rollback (restore the previous main traffic, leaving staging at zero):

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--inspector-b5cb9e41=100 dia-demo-web--healthnet-live-1205=0 dia-demo-web--teams-budget70=0
```

Persistent Log Analytics collection applies to existing channel runs. This admission change did not update their pinned worker images; the subsequent [worker logging rollout](portal-worker-step-logs.md) does so for new channel runs.
