# Qualified release and rollback record

Recorded before promotion on 13 December 2026. All three candidate contexts are READY: practice 83/83, hospital 36/36 and cricket 88/88, with zero blocking gaps. These are code-only results, not ticket answers.

Qualified application code: `b5cdb75ca22ca94e5c85c41059400ce18dcbbacc`. Full suite: 6,708 passed, 65 skipped, zero failures/errors; all eight shards passed. Workflow: https://github.com/bcsnpc/data-investigation-agent/actions/runs/49163578155

Worker image: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:13b25083182f8889af408358da676a783e85195304741d97ce167251bbfebc3c`.

Portal image: `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:32d3739ee8e9a4c383c18849c91d91e66465aec5bb85222ba9076f5f717fe317`. Its build and offline self-test passed; an initial registry-upload EOF was retried successfully in workflow 49164050911. No connector or bot deployment is required by these code changes.

All three exact-image, exact-bundle worker preflights passed `CONFIG_VALIDATED_NO_INTAKE`: zero tickets, zero AI calls and zero estate reads. Immutable installation artifacts remain private. They contain native metadata and configuration, not sealed tests, tickets or expected answers.

Rollback portal revision captured: `dia-demo-web--cricket-history-1212`. Candidate revision name: `dia-demo-web--onboarding-b5cdb75c`. The old revision retains 100% traffic until staging authentication, allow-list, saved investigation, saved replay display and both existing service callers pass. No new investigation or replay is submitted for these checks.

Rollback command:

```powershell
az containerapp ingress traffic set --name dia-demo-web --resource-group rg-dia-platform --revision-weight dia-demo-web--cricket-history-1212=100
```

Previous default worker image: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:f6dc81edd3dc071e4d54e6d88a49dde739e078d896560015fc04e792ff14d29d`. The complete pre-deployment revision/settings are retained in the private operator rollback record. Restore that exact worker template if an image rollback is needed; do not reconstruct identities or settings from memory.

Promotion and post-promotion checks are recorded in PR #460 and the operator receipts. This pre-promotion record does not claim that traffic has already switched. There is no approval to submit a ticket or call AI during this release.

Source parity verification after squash merge:

```powershell
git diff --exit-code b5cdb75ca22ca94e5c85c41059400ce18dcbbacc origin/main -- scripts infra apps config .github
```

Documentation may differ; code, deployment and CI files used to build the two qualified images must have no difference. The earlier live source reconciliation is recorded in live-source-parity.md.


## Inherited observation caught after initial promotion

The first portal checks passed, but an additional read-only admission check found the inherited cost observation older than the existing 24-hour limit. The original portal traffic and worker default image were restored. No ticket was submitted. The existing owner maintenance command collected a fresh native Azure ActualCost observation under the existing cap; no cap, role, identity or scheduled job was changed.

Bundle preflight now checks that same freshness rule, so a valid schema with an expired cost observation cannot pass staging. A separate zero-intake check calls the existing read-only budget admission method for each configured estate, without ticket text, reservations, AI or estate queries. Data/runtime bindings and their qualified engine hash are unchanged by this maintenance. Final revision and post-deploy outcomes are recorded in PR #460 and its follow-up preflight PR.
