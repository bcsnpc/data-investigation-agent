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

Microsoft excludes service principals with SSO from Execute Queries. A proposal to use exact, read-only XMLA controls for these three already-admitted models is awaiting approval. It changes no model connection, identity, native role, data or capacity. It must not become an automatic permission fallback. See [Microsoft's Execute Queries limitations](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/execute-queries-in-group).

Missing source paths remain blocking. No relationship is inferred from matching labels or equal values.

Non-blocking exceptions include fourteen Fabric read-role schema ownership warnings with no current DIA write right, one verified active temporal history INSERT anomaly, unsupported metadata owner kinds, and incomplete permission provenance. See permission-audit.md and blocking-and-exceptions.md.

The full qualification used 385 SCAN requests. The three failed-visual diagnostics used three more. Successful visuals will not be queried again merely to diagnose these failures.
