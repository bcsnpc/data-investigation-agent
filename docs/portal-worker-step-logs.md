# Channel worker logging rollout — 5 December 2026

Owner approved updating the portal's worker-image pin so normal portal runs emit the structured step logs already verified in Log Analytics. Teams and ServiceNow submit to this same portal runner, so their new runs use the same pin; their application images do not need redeployment.

## Image and configuration

- Worker image: `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:c807a31a2520c36aec45bb8b44ef370224fc27c0474e8337aa5481440f8ce08d`.
- Source/tag: `beb6e7b99fc00400503d12f9cac005098e1367fa`.
- Existing qualification: 6,552 passed, 65 skipped; all eight image shards passed. See [worker logging proof](worker-step-logs.md).
- Effective previous portal pin: `sha256:d7801adab70d2d66ce5e59416bb7b9e7b472ca089ff59929ab76b43d125edd66`, tag `a1ad5fb0`.
- Updated `cloud.image`, `cloud.image_tag` and both per-estate runner image entries. The global image is the effective override passed to `prepare()` by `demo_cloud_installation.install()`.
- New web revision: `dia-demo-web--worker-logs-1205c`. Web application image unchanged.
- Rollback revision: `dia-demo-web--healthnet-live-1205`.
- New immutable portal manifest: `cf98d97d0472114b1828f392e59dc2a069dc3493b304f2f55667bf16781446c8`.

No new engine code, model, prompt, evaluator, budget limit, identity permission or estate-data change. HealthNet and Practice retain live admission. Existing executions and saved results are not rewritten. Frozen test images and original demo fallback remain untouched.

## Exact-bundle checks

Practice passed configuration validation in Azure execution `job-dia-worker-wuh9y2j`.

HealthNet's local preflight first rejected an obsolete top-level `fixture_states` field in its archived manifest. Before promotion, a replacement bundle removed only that field. The other six archive files remain byte-for-byte identical. The manifest filename/hash, archive URL/hash/limits and the existing exact-GET grant were rebound to the replacement artifact; access was not broadened. Original immutable artifacts remain available.

- Replacement HealthNet bundle: `a458ee281eb94ea8b30be4ca632a6837bfd4babf55623e622e3846fbb9d79072`.
- Replacement manifest: `43fbd4f5ca84039944c587d6176e660caf6cc5450ecbdb90962243eda6ac7980`.
- HealthNet Azure dry execution: `job-dia-worker-zxo2mwq`.

Both executions succeeded with `CONFIG_VALIDATED_NO_INTAKE`, reported the exact new image source, and recorded zero ticket runs, zero AI calls and zero estate reads. Native execution images and receipts were checked by `require_receipt()`. They used a current native platform cost observation for dry-run admission; budget limits were unchanged. The expired deployment cost observations were subsequently refreshed from native Azure Cost Management; its receipt remains under the existing platform cap. This is a read-only financial observation refresh, not a cap increase.

The 14 targeted logging, bundle-preflight and cloud-plan tests passed again. These dry checks do not constitute a new live investigation or a new answer-quality evaluation.

## Access checks and rollback

The revision is staged using the existing `servicenow-staging` label/callback. Authentication configuration is unchanged from the owner-confirmed staging sign-in during the preceding HealthNet admission rollout. Anonymous session/inspector access returns 401 and the inspector page redirects to sign-in.

Promoted to 100% main traffic and read back Healthy. Both actual channel managed identities passed staging and main session/history access, both estate-resolution checks, and the expected inspector denial. Main session responses additionally asserted the new image tag `beb6e7b99fc00400503d12f9cac005098e1367fa`. Anonymous checks passed on both hosts. No Teams or ServiceNow app redeployment was needed.

The read-only budget admission check passed with no blocking run. No paid investigation or model call was started for this rollout. Authentication configuration was preserved; a fresh automated interactive browser sign-in was not performed during this image-pin rollout.

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--healthnet-live-1205=100 dia-demo-web--worker-logs-1205c=0 dia-demo-web--teams-budget70=0
```

Detailed step events apply to future runs. Persistent console capture is already enabled in `law-dia-platform`; allow ingestion time after execution. The logging implementation still records `channel=not_recorded` when the worker input lacks the channel, and its `ticket_id` is the worker correlation ID. Filter by execution name to follow one run. See [the verified KQL and example output](worker-step-log-proof.md).
