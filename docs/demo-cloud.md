# Cloud demo deployment

Status: implementation in progress; not deployed. Branch `demo-cloud` starts at
`162e81b53d425106c9094e263fbc551ac6b6e2f1`. No live run admitted by this task yet.

## Owner approval, 2026-12-02

Initial allow-listed account and $10/month resource-group budget notification:
`leelamounika14@gmail.com`. Resolve its object ID in the platform tenant before
deployment; authorization checks tenant and object ID, not a caller-supplied name.
The original document's Prasad references are not a second allowed login.

The owner additionally allows create-only ticket blobs under `demo-kit/inputs/`
in the runner's existing container, enforced with a role assignment condition.
No overwrite, delete or other prefix. Payload contains ticket text, optional
screenshot and an immutable run-configuration reference only. A complete catalog
bundle is not a ticket-input payload. Separate immutable configuration from it.
If path conditions cannot enforce this, the approved fallback is a dedicated
`dia-inputs` container, with the same create-only restriction.

## Existing resources (read back before creation)

| Resource | Existing name / location |
|---|---|
| Resource group | rg-dia-platform |
| Container Apps environment | cae-dia-platform / South Central US / Consumption |
| Worker | job-dia-worker / same environment |
| Registry | ghcr.io/bcsnpc/data-investigation-agent |
| Storage | diaplatformd5dd7d65 / East US / captures container |
| Key Vault | kv-dia-d5dd7d65 / East US |
| PostgreSQL | pg-dia-d5dd7d65 / South Central US |

Pinned engine remains `dia-demo-2026-12d`, digest
`sha256:a38bbe90efc6a0f07a462122017613e1897a17429ab4455b8867486bb1a9bebc`.
The fallback and frozen R27/HealthNet images are untouched.

## Cost estimate, recorded before resource creation

Azure Retail Prices API read on 2026-12-02 for South Central US reports active
CPU $0.000024/vCPU-second and memory $0.000003/GiB-second. At 0.25 vCPU and
0.5 GiB, web compute is $0.027/hour, or **$0.216 per eight-hour demo day** before
free grants. Scale-to-zero idle compute is $0. Twenty such days cost $4.32;
continuous 730-hour activity would cost $19.71, so $10 is an alert, not a hard
spending cap. Requests are $0.40/million before the shared free allowance.
Existing environment is Consumption; no new dedicated environment is proposed.
Existing storage/database/vault are reused; incremental storage and logs depend
on volume and are not assumed free. Model and worker execution costs remain
separate, under the existing demo admission stop at $35 and protected funds.

Sources: [Azure pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/),
[Retail Prices API](https://prices.azure.com/api/retail/prices).

## Permission plan (not yet assigned)

- New identity: only worker start and execution/status reads at the worker resource.
- Capture reader: blob reads at the existing capture container, condition-limited
  to the required runner captures; no listing beyond the approved path.
- Input creator: custom role containing only `blobs/add/action`, at the capture
  container with a condition for `demo-kit/inputs/*`. Require the tagged-write
  suboperation so append operations cannot mutate existing inputs. Verify both
  denied overwrite/delete and out-of-prefix access before enabling launches.
- Secret reader: only individually named secrets actually required.
- PostgreSQL: operational history in `dia_web` only; no estate access.

Microsoft distinguishes [new block-blob creation from overwrite](https://learn.microsoft.com/en-us/rest/api/storageservices/put-blob).
Its [ABAC attributes](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-auth-abac-attributes)
also document that add/action alone includes append operations; do not claim
create-only isolation from a role name or an SDK overwrite flag alone.
Exact deployed role IDs, scopes, conditions and readbacks will be appended here.
