# Qualification resource observations, 13 December 2026

All three full code-only qualifications completed. No ticket or AI call was made. No app revision, job default, traffic split, capacity, service tier, AutoPause setting or paid resource changed.

| Qualification | SCAN requests | Fully traversable |
| --- | ---: | ---: |
| Practice | 385 | 14 / 78 |
| Hospital | 220 | 4 / 36 |
| Cricket | 292 | 88 / 88 |
| Total | 897 | |

Six additional requests diagnosed one already-failed visual on each affected practice model. The governed December SCAN counter was 6,397 before the first three requests, against the approved 9,500 limit. The other monthly allocations remain investigation 3,405 and restoration 95; the total is 13,000. AI dollar caps were not changed.

## Free SQL allowance

The initial observation is in resource-qualification.md. A later read at 18:14 UTC reported these conservative minima. Each database has a measured monthly allowance of 100,000 vCore-seconds. The required floor is 40,000.

| Database | Remaining vCore-seconds |
| --- | ---: |
| ordersops | 69,099 |
| hn_billing | 79,544 |
| hn_clinical | 64,958 |
| cricket_src | 85,235 |

Metric timestamps lag observation time. The operator guard charges the entire lag conservatively at the current maximum vCores, then allows for a full bounded job. It refuses another operation if that projected balance crosses the floor. No further full qualification is allowed; follow-up is limited to failed visuals.

## Fabric throttling

No HTTP 429 or capacity-throttle failure was observed in these qualification receipts. Practice's observed service failures were HTTP 401 authorization refusals. The capacity was Active. Capacity-wide throttling is unverified: the signed-in owner has no accessible capacity-metrics workspace, and Active alone does not establish the absence of throttling. No capacity setting or grant was changed to inspect this.

## Release status

PR #460 remains draft. Cricket's native full qualification passed; practice and hospital retain blocking source/read gaps. Generic fixes and failed-visual follow-up are in progress. No readiness gate was waived, and no later engine hash was attached to an older receipt. The current live revision remains the rollback point for any future staged release.

The approved XMLA follow-up queried only the three affected practice models. Two returned one bounded row; the third returned a native error and remains under diagnosis. No model connection, SSO setting, native role or identity was changed. A separate owner metadata read obtained 14 native catalog observations; it queried no estate rows and is separate from the governed worker SCAN counter.


## Failed/new-only follow-up

The original full receipts are retained. No successful visual was queried again to diagnose another failure.

- Hospital: 32 previously failed data visuals passed in `job-dia-worker-2s0o1lz`, using 229 SCAN requests. Four earlier static items complete the 36-item inventory.
- Practice: 64 failed plus five newly discovered visuals passed in `job-dia-worker-9zj2tgj`, using 242 requests. The current inventory is 83 items. Original and current inventories share the same 78 native identities; five were added and none retired.
- Three-model REST diagnosis used three requests. Approved XMLA diagnosis used three; two passed. Only the remaining failed model was retried, and passed, using one request.

Known governed requests through those follow-ups: 1,375. Subsequent current-runtime qualification and post-deployment totals must be reported separately from this subtotal. No ticket or AI call was made.

Readability reuse retains the original receipt hash and current metadata/access context hash. It cannot supply ticket values or authorize an investigation. Changed filters, measure, reader, transport, schema or transformation definitions invalidate reuse. Current-runtime qualification uses a separate graph namespace and readiness key, preserving the old live context until promotion.


## Current pinned runtime qualification

At code b5cdb75c, practice passed all 83 items, hospital all 36 and cricket all 88. All five stages passed with zero blocking gaps. Original physical visual-read receipts were reused only under matching metadata/access context; no successful visual data probe was silently rerun. Current access checks included every discovered model transport.

Practice used 237 governed requests and cricket 136 in their successful candidate qualification. These include access and metadata requests, not fresh reads of every visual. Hospital and the final monthly observation are retained in its native receipt. Separate failed setup/access attempts remain charged and are not hidden or refunded. The initial cross-namespace scan mismatch was fixed generically. One cricket shared-state lock timeout and one hospital native query transport error were followed by serial successful access checks, without changing native permissions or relaxing validation.

All exact-image bundle preflights passed with no intake, ticket, AI or estate query. See release-status.md for pinned images and the captured rollback point. Final production traffic and post-deploy observations are recorded in PR #460.
