# Practice readiness

Status: NOT_READY.

This is a code-only qualification, not a ticket result. No investigation or AI call was made. The live portal and worker default image remain unchanged.

| Stage | Latest full native result |
| --- | --- |
| Config | PASS |
| Gateway routes | PASS |
| Access | PASS |
| Scan | PASS, with non-blocking collection exceptions |
| Traversal | FAIL: 14 of 78 visuals and slicers fully traversable |

The receipt contains 75 missing-source-path findings and 36 HTTP 401 findings. These are per-binding findings, so their sum is not the number of failed visuals. There are 64 failed visuals overall.

One already-failed visual per affected model was queried for diagnosis. Each returned `401 / PowerBINotAuthorizedException`, with definite rejection. The three affected native models are Warehouse Operations 0fd86f, f28cf2 and 23619e. They use Automatic connections. The working e1b8e1 model uses ShareableCloud. The existing reader security group already has ReadExplore on all six models; no Build grant was changed.

Microsoft excludes service principals with SSO from Execute Queries. The owner approved exact, read-only XMLA controls and explicit model-scoped bindings for these three already-admitted models only. It changes no model connection, identity, native role, data or capacity. It must not become an automatic permission fallback. See [Microsoft's Execute Queries limitations](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/execute-queries-in-group).

The failed/new-only native follow-up passed all 69 selected visuals. Together with the prior successful items, all 83 current visuals and slicers are accounted for. No relationship is inferred from matching labels or equal values. Final pinned-runtime activation remains pending.

Non-blocking exceptions include fourteen Fabric read-role schema ownership warnings with no current DIA write right, one verified active temporal history INSERT anomaly, unsupported metadata owner kinds, and incomplete permission provenance. See permission-audit.md and blocking-and-exceptions.md.

The full qualification used 385 SCAN requests. The original failed-visual diagnostics used three more. A second, approved XMLA diagnostic used three: 23619e and f28cf2 passed. An isolated retry of only 0fd86f then passed with one bounded row, using one additional request. The earlier error was unclassified; its cause is not asserted. The 69 failed/new visual follow-up used 242 requests and passed. Successful visuals will not be queried again merely to diagnose these failures.

## Transport and origin follow-up

Transport overrides are validated against the exact workspace, model and existing reader scope. Other models retain their prior transport. Config qualification reports retained Automatic/SSO or RLS incompatibility for service principals, with an unapplied exact XMLA-control proposal. Model security-role definitions alone do not prove the reader is a role member. A positive native effective-identity requirement blocks; otherwise a fresh bounded access probe verifies the configured reader. Missing native connection observations are unverified; onboarding does not grant item-write access to collect them.

The retained practice notebooks seed several Bronze tables from literal inputs. Their declared origin is the notebook, not an inferred application-database copy. The graph now records a literal source with an exact definition citation, no data values and no execution claim. A literal calculated table is handled in the same way. These are explicit exceptions; no upstream database lineage is fabricated. The latest offline metadata has 83 visual/slicer assets, including items outside the earlier scoped 78-item native qualification. An offline path result is not a new native read receipt.
