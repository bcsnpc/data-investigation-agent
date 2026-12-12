# Cricket estate onboarding

## Current status

The cricket source and Fabric workspace exist. The source count and sampled JSON
round trips passed. Local scorecard preflight checks passed. **The estate is not
ready for live tickets.** Source rows transfer unchanged through a hash-verified
owner-side export, using existing Azure and Fabric sessions. This avoids an
additional cross-tenant key-vault grant. The clean cloud pipeline is being
qualified; live model validation and gateway probes are still pending.

`config/estates/cricket.json` is a disabled, unbound installation template. It
contains public table names and named runtime references, not account identifiers
or credentials. It must remain disabled until the full cloud validation and
gateway probes pass. Do not enable it by changing a flag alone.

## Layer contract

| Layer | Surface |
| --- | --- |
| Source | Native Azure SQL `json` in `src.match_document`; original document, file hash and load batch. |
| Bronze | Unparsed document string, source hash, arrival batch and loaded time. |
| Silver | Parsed matches, innings, deliveries, extras, wickets, fielders, people, venues and quality checks. Each record retains match ID and JSON path. |
| Gold | Delivery, batting innings, bowling innings and match facts, plus player/team/venue/competition/season/date/phase dimensions. |
| Model | Direct Lake model, Cricket Analytics. |
| Report | Cricket Analytics, seven pages with explicit measure bindings. |

Source JSON paths are provenance locations, not conclusions. Runtime lineage must
link each Silver output to the source document and Bronze raw table. Gold SQL and
model definitions provide the next boundaries. No ticket wording, saved ticket
identifier, expected total or verdict participates in these bindings.

## SQL gate changes

The bounded T-SQL compiler now admits `JSON_VALUE`, `JSON_QUERY`, single-argument
`ISJSON`, and default-column `OPENJSON` under `CROSS APPLY`. Native `json` casts
work through the existing type syntax. `OPENJSON WITH` and unrelated lateral or
remote table functions remain unsupported.

The original one-SELECT rule, approved-object binding, row/column limits,
complexity caps, parameterisation and gateway authorization remain in place.
The JSON tests include refused writes, multi-statements, remote reads, unknown
functions, unknown tables and unknown columns. These are offline tests.

## Completion gates

1. Complete the approved source-to-Bronze transfer without adding identities,
   permissions or secret copies beyond the owner's authorization.
2. Run Bronze → Silver → Gold and reconcile file/source/layer counts.
3. Publish the Direct Lake model and seven-page report. Compare at least fifteen
   independent raw-file calculations with the live model.
4. Bind native object IDs from the scanned runtime inventory. Reuse the existing
   reader credentials, approved budgets and per-ticket limits. Keep account and
   subscription identifiers out of the public configuration.
5. Validate the exact worker bundle and installation schema before deployment.
6. Run code-only scan and readiness checks. Under the worker reader identity,
   through the existing gateway, probe source JSON_VALUE, a Silver table and DAX.
7. Deploy through a zero-traffic revision, run the standard portal/service checks,
   then promote only after all checks pass. Record and preserve the rollback pin.
8. Verify estate visibility and normal admission across portal, Teams and
   ServiceNow without submitting a ticket or calling an AI provider.

No live DIA ticket or model call is authorized by this onboarding task. A config
listing, local preflight or schema parse is not a substitute for these gates.
