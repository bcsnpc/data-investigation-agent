# Ticket setup accounting

A saved run stopped after using all 16 setup requests, although its onboarding cache was fresh. The scan was loaded successfully. The requests were six SQL identity checks, four database permission checks, four object permission checks and two connection retries. Nine of the 40 investigation requests were used. Credential renewal did not invalidate the scan or consume this per-ticket allowance.

## What changed

Normal tickets load graph-bound schema and endpoint facts from the qualified onboarding receipt. The original observation time and freshness window remain unchanged. Before the first investigator turn, installed SQL routes must have cached endpoint identities and supported guarded workers. Every object on the ticket's selected path must have its cached schema. Missing facts produce a clear request for onboarding; a ticket never scans the estate to fill them in. Unrelated objects do not become prerequisites for this ticket.

Each managed SQL investigation now uses one database command. That command checks the current session identity, database permissions and every referenced object's permissions, then executes the validated SELECT. The server throws before the SELECT if a check fails. The permission predicates, system-versioned history exception, gateway admission, one-SELECT compiler, row cap and statement timeout are unchanged. Permission decisions are not taken from a stale cache.

The command consumes one investigation request. Connection retries also consume investigation requests. Failed attempts stay charged. The 40-request investigation cap and 16-request setup cap are unchanged. Separate-command SQL controls and historical replay keep their existing protocol.

Requested current history and security evidence use that same investigation allowance. Each HTTP request is charged separately, including pagination and failed requests. A model's request for current job history is not a reason to rescan the estate or spend its setup allowance.

New cache receipts also bind the reader's scope independently of a versioned credential. A new version of the same credential can reuse the schema facts without changing their observation time. The reader identity, vault, credential name, graph and native query routes remain bound. Existing receipts keep their original exact binding until onboarding upgrades them. Deployment readiness and current token/permission checks remain required.

The portal displays the scope proof retained by the worker. It does not import or execute the query compiler when restoring a saved result. Missing or mismatched proof is displayed without a scope-confirmed badge.

## Verification

Regression tests cover the guarded worker protocol, permission refusal before data, retained permission predicates, repeated SQL queries, connection retries, unchanged caps, complete-cache checks before investigation, and saved-result display without engine modules. The captured failed result is also checked locally without any native or model calls. Its eight retained query records and scope proof can be displayed.

The new transport must also pass the exact-image checks before a production revision is promoted. These tests do not establish a successful live ticket result. No failed ticket is resubmitted.
