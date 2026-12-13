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
