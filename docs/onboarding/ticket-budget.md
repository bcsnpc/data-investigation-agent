# Ticket setup and investigation requests

This change was diagnosed from a saved run. No ticket or live AI call was run for the diagnosis or qualification.

## Measured before the change

The saved cricket run charged 35 physical-request slots before its first investigation query. That model query used slot 36. The next two SQL operations failed at the 40-slot boundary. The capture includes both enclosing transport reservations and child-command receipts; the table describes charged slots, not an invented count of packets on the wire.

| Slots | Step | Charged requests | What they did |
| --- | --- | ---: | --- |
| 1 | Bronze endpoint | 1 | Read the lakehouse's SQL endpoint metadata. |
| 2 | Bronze schema wrapper | 1 | Reserve the enclosing native schema operation. |
| 3 | Bronze database guard | 1 | Check the current reader's database permissions. |
| 4-9 | Bronze object guards | 6 | Check objects involved in the schema lookup. |
| 10 | Bronze catalog SELECT | 1 | Read native table/column metadata. |
| 11 | Silver endpoint | 1 | Read SQL endpoint metadata. |
| 12 | Silver schema wrapper | 1 | Reserve the enclosing schema operation. |
| 13 | Silver database guard | 1 | Check database permissions. |
| 14 | Silver object guard | 1 | Check the catalog lookup's object. |
| 15 | Silver catalog SELECT | 1 | Read schema metadata. |
| 16 | Gold endpoint | 1 | Read SQL endpoint metadata. |
| 17 | Gold schema wrapper | 1 | Reserve the enclosing schema operation. |
| 18 | Gold database guard | 1 | Check database permissions. |
| 19-25 | Gold object guards | 7 | Check the schema lookup's objects. |
| 26 | Gold catalog SELECT | 1 | Read schema metadata. |
| 27 | Source schema wrapper | 1 | Reserve the source catalog operation. |
| 28 | Source connection attempt | 1 | Returned native SQL 40613 during connection. |
| 29 | Source retry | 1 | Reserve the retry. |
| 30 | Source identity | 1 | Check the actual source reader. |
| 31 | Source database guard | 1 | Check database permissions. |
| 32-34 | Source object guards | 3 | Check the catalog lookup's objects. |
| 35 | Source catalog SELECT | 1 | Read source schema metadata. |
| Before 36 | Target quantity confirmation | 0 | No formal target check had completed. |

The endpoint identities and schemas were already present in retained scan/onboarding metadata. Re-reading them also caused fresh permission checks on catalog objects. Permission facts can change: their old values are not authority to skip native enforcement on a new SELECT. The failed connection/retry is not a reusable fact.

## New boundaries

The versioned deployment configuration sets a fixed 16-request setup allowance and a 24-hour setup freshness window. The installed investigation limit remains unchanged; current deployments use 40. Both lanes reserve actual requests with the existing shared governor. Neither lane borrows from the other. There is no new accounting service or permission grant.

Qualified endpoint identities and schemas are stored in the readiness receipt. It pins their graph snapshot, reader/configuration and native route/object bindings. It contains no query rows, tokens or credentials. A ticket verifies the original observation's age and exact graph hash before intake/model work. Reading a cache never renews its timestamp. Missing/stale facts or changed graph/reader bindings return: "This estate needs re-scan before another investigation can start."

The real Factory.setup path restores schemas without native estate reads. SQL permission and identity commands still run under the actual reader immediately before a SELECT and consume setup slots. Existing within-run, credential-sensitive guard reuse is preserved. A model-requested SQL query reserves one investigation slot before connecting, including failed attempts. Its one quantity command uses that reservation exactly once; it is not charged twice. Permission and identity commands still reserve separate setup slots before execution. Metadata-only transports reserve setup instead. The child protocol asks for admission before every command; the enclosing wrapper is no longer additionally charged as a quantity query. DAX requests consume investigation slots. Failed or uncertain attempts remain charged.

An explicitly selected report, page, visual and measure are checked against native containment before the investigator is created. The existing declared-scope compiler composes saved restrictions and the ticket's supplied filters into a recreation query. Unsupported or ambiguous targets fail before investigation rather than receiving an invented scope. This establishes the ticket's reconstruction, not the live browser's interactive state.

Only a successful, cited, non-truncated execution of that exact compiled recreation carries a confirmed-scope proof. Other exploratory queries remain allowed but cannot acquire that label because they return the same number. Changed filters, measure, page or ask-back choice invalidate the proof. The evaluator receives the native-address mapping with the query evidence.

## Onboarding ticket-budget stage

After traversal, onboarding takes up to three deterministic data-visual samples, including the longest retained path, and runs Factory.setup with no AI and no investigation query. It records actual setup requests, the setup limit, investigation requests used and the full investigation allowance remaining. A cache miss or unexpected estate read fails this stage. Static presentation visuals do not substitute for data samples.

Post-deploy rechecks can take a fresh same-engine readiness receipt with --setup-readiness-cache. Engine, setup-contract version, manifest, graph, metadata references, readers, routes and original observation age must match. Current setup, query compilers and graph checks still run. Ticket admission cannot use an older engine receipt. Access is explicitly labelled REUSED_QUALIFIED_SETUP_PROOF. The original timestamp is retained. Ticket SELECT guards remain current. This is not a new native access observation and cannot renew stale proof. The regular traversal readability cache still requires original native receipts and never supplies values to tickets.

## Before / after contract

| Step | Saved run before | Qualified setup after |
| --- | ---: | ---: |
| Native endpoint metadata reads | 3 | 0 (pinned cache) |
| Native schema SELECTs | 4 | 0 (pinned cache) |
| Catalog-only guard / wrapper / retry slots | 28 | 0 (no catalog transport) |
| Target identity and filter compilation | Not completed | Local, before investigation |
| Investigation allowance consumed by setup | 35 | 0 |
| Native query permission enforcement | Current reader | Current reader; separate setup allowance |

Live code-only sample counts and deployment/rollback references are recorded in the readiness reports and release PR. These are setup qualification results, not an answer to a ticket.

