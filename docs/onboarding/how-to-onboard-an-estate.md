# How to onboard an estate

Onboarding proves that DIA can follow the estate's reports and read the relevant layers. It does not solve a ticket. It makes no model calls.

## What the owner supplies

Supply an estate manifest, its installed runtime metadata spec, a retained discovery inventory and the approved native scan configuration. The manifest names the existing read-only identities, endpoints, model and report bindings, layer roles, usage policy and budgets. Credential references point to the key vault. Do not put secret values in these files.

The existing identities must already have the required read access. This command never creates an identity or grants permission. It does not alter source data, notebooks, reports or models.

## One command

Run inside the existing installed worker identity and gateway environment:

```powershell
python scripts/onboard_estate.py --manifest <manifest.json> --spec <runtime-metadata.json> --assets <retained-assets.json> --scan-config <approved-scan.json> --output <readiness.json>
```

The spec locates runtime metadata only. The command never reads its ticket reference and never constructs an AI client. A successful run exits with code 0. A failed qualification exits with code 2 and keeps the report.

Add `--publish-readiness` only when publishing the qualified result to existing shared application state. No estate data is written. The worker requires a result matching its manifest, installed code, graph scope, metadata references, routes and usage-policy binding before intake. Changing those inputs invalidates the result. A later failed published attempt invalidates the earlier ready result too.

Do not run this command under an owner account as a substitute for the installed reader. A successful owner connection does not establish worker access.

## Reusing an existing native scanner

If metadata collection has its own existing job and gateway, run that approved code-only scan there. Pass its stored execution reference with `--scan-run <reference>` and its exact configuration with `--scan-config`. The onboarding worker does not receive the scanner's permissions. It checks the stored configuration hash, estate, execution reference, current graph snapshot and timestamp. The receipt must match the exact estate, configuration, execution reference and current graph snapshot. Age and unavailable-owner observations are listed as audit exceptions. At least one configured owner must have been collected successfully; every needed layer read and visual-to-source path must still pass. A different or future-dated receipt fails. Without this option the command invokes the configured native scanner directly under its existing authority.

## What it checks

1. Config: declared references, usage policy, identities and objects resolve.
2. Gateway: exact metadata and query routes exist. Missing routes are reported; the command does not add a wildcard.
3. Access: audit own-session database, schema and object authority on every SQL route and verify a fresh native workspace IAM observation before issuing bounded layer probes. Record direct, role, group and public sources. A recorded real write right or failed required read blocks access. Incomplete provenance is an audit exception, not proof that a write grant is absent.
4. Scan: the existing native scan and lineage builder complete. A missing fresh scan configuration is a failure, not a pass based on an old file.
5. Traversal: each visual uses the same catalog expansion and source-binding code as a ticket. Native visual projections must resolve, including measure dependencies and column bindings. Each reached route is probed through normal validation and the gateway. Probe results retain row counts, not data values. These probes are labelled CONNECTIVITY_ONLY; they do not reconstruct a ticket or saved filter state. Filter-reproduction limits are exceptions and remain subject to the unchanged ticket compiler.

The report counts fully traversable visuals and lists every remaining gap. A missing needed read, unresolved data binding, missing source path or real write right is blocking. Static presentation visuals, accepted empty reads, filter-reproduction limits and audit ownership warnings are listed as exceptions. A report with no visuals cannot pass.

## What failures mean

A config failure means that a name or binding does not resolve. Correct the deployment configuration; do not add a fallback to another estate or usage policy.

A gateway failure means a required exact route is absent. Compare the route with the worker's real API request, including bounded query parameters. Add only a separately authorized read route, then rerun onboarding.

An access failure means the existing reader could not complete its bounded read. Check its existing grant and endpoint. Do not test with an owner identity or silently widen access.

A scan failure means the discovery configuration or scan result is incomplete. Fix collection and keep its evidence. Existing scan warnings are not proof of full coverage.

A traversal failure names the visual and missing layer. Check literal DAX references, default filters, partition source identities and retained producer bindings. A disconnected measure table is supported; its storage location does not define its data inputs.

Add `--publish-readiness --enable-config <estate-config.json>` to write `mode=live` only after the result is accepted. A failed or unpublished result cannot enable the config. The runtime check still protects against a manual file edit.

## Explicit exceptions

Audit hygiene is recorded in the receipt's non-blocking exceptions with its evidence and a plain explanation. Coverage gaps contain actual missing reads or source paths and cannot be waived by deployment config. Native system-versioned history INSERT anomalies are accepted only with a linked active parent; ordinary writes remain blocking. See blocking-and-exceptions.md.

## Adding a future platform

The ordered stage runner calls connector ports for config, routes, access, scan and traversal. Register a new adapter in the CLI only after its own validator, identity and probe contracts exist. Microsoft ports do not supply defaults for another platform. No additional connector is included here.

## December request allocation

For December 2026, the owner first approved moving 3,000 unused investigation requests to scans, then approved 4,000 additional SCAN requests. The final limits are SCAN 9,500, INVESTIGATION 3,405 and protected RESTORATION 95, total 13,000. The source policy and shared authoritative policy must both agree. January returns to the existing defaults. This does not increase AI dollar limits or authorize investigations during onboarding.


Fresh scan handover uses the scanner's recorded completion time, not the beginning of a potentially long collection. The scanner writes this timestamp only after all collection steps finish. Exact estate/config/run and graph snapshot checks remain in force. Age is reported as hygiene; no completion time is invented for an old receipt.

## Native workspace permission observation

Supply `--workspace-permissions <observation.json>` from the existing authorized IAM observer. The observation must bind to the exact manifest hash, be no older than ten minutes, include every declared workspace and configured principal, and confirm complete role/item pagination. Preserve native assignment IDs and group membership provenance. Do not elevate the quantity reader to collect this metadata. Recorded real write authority fails access; missing grant-source provenance is an audit exception and does not replace the required own-identity reads. The checker never changes a permission. See permission-audit.md for the current unfinished audit and the separate read-only definition proposal.

## Schemas owned by read roles

The access inventory also flags READ_ROLE_OWNS_SCHEMA when a native read role owns a schema. Ownership supplies CONTROL; a role intended for SELECT should not own a schema. Detection uses native grants and role inheritance, including the built-in db_datareader role, rather than matching names such as "reader". It applies to any configured estate.

The readiness record retains the owner role, schema and ownership source. A global ownership warning is separate evidence from the current DIA identity's effective rights; check its token and memberships before claiming the identity holds that role. Incomplete metadata is not a clean result.

The checker does not repair ownership. An authorized operator must inventory every member and any writer dependency first, preserve the writer's required grants and confirm its next run, then use a transaction with a recorded rollback and before/after read checks. If a dependency is unknown, stop before changing ownership. Never remove a shared membership or a DENY merely to clear the report. The current four-database example is recorded in schema-owner-correction.md.

## Large estates and legacy metadata

The per-command request bound defaults to 100. An operator can explicitly select `--max-requests` up to 1000 for complete qualification. The shared monthly SCAN allowance still applies to every physical request; this is not a budget increase.

For an installation without a retained asset catalog, `--initialize-retained-catalog` imports the supplied trusted metadata before the native scan. It labels the import as retained evidence, not a fresh native observation. The exact graph-ID migration planner in scripts/investigator/onboarding_graph_scope.py can prepare replacement IDs when a legacy graph format changes; apply the plan to both the deployment bundle and its exact gateway scope through staging. It never grants native access.


## Recheck code without repeating successful data probes

The command accepts `--readability-cache <file>`. The file has version `onboarding-readability-cache/1` and an `entries` array. Each entry contains an original native qualification receipt, its retained `assets` and graph `nodes`, and the secret-free adapter `configuration` used for those reads. Use the original physical-read receipts. A receipt that already contains reused checks is not accepted as a new physical-read source.

Reuse is limited to unfiltered connectivity checks with a one-row cap. The native report/visual identity, model and measure definitions, saved report/page/visual content and reader settings must match. A changed target, definition, filter, reader or ask-back choice requires another check. Matching display names are insufficient. Cached readability is not a new query result: reused checks have `rows: null`, `execution: REUSED_READABILITY_PROOF`, and the original receipt and context hashes. Normal ticket queries do not use this cache.

The current code still resolves and validates each visual and its source path. Config, gateway and access checks still run. No existing query validator or readiness pin is bypassed.

## Keep staged metadata separate from the live portal

`onboarding_graph_scope.candidate` derives a versioned graph namespace from the source graph, retained assets and engine hash. Seed that context in the existing metadata store and bind only its exact projected IDs to the existing graph reader. It creates no Azure resource or native database/workspace permission. Keep the live graph namespace intact for rollback.

Readiness storage is keyed by the manifest, engine hash and runtime pins together. A candidate receipt cannot overwrite the live context's receipt. The worker requires that exact matching receipt; there is no fallback to a manifest-only receipt.

A basic item scan can omit native endpoint properties or source connection metadata. The Microsoft adapter retains explicitly supplied native API observations after scanning. It compares immutable identities and endpoint bindings, rejects conflicts and credential-bearing connection observations, and never finds an endpoint by a similar display name. Missing observations still need collection by an already authorized operator.


The access stage tests the configured transport for every discovered model with a bounded, catalog-bound column query before visual traversal. A rejection stops access qualification and records a review request; it never tries another identity or silently changes transport. Automatic SSO observed for a service principal produces an exact XMLA target proposal requiring owner approval. Missing connection metadata remains unverified.

RLS and OLS require a separate reader/security review. XMLA is not offered as a service-principal security bypass. See Microsoft's [Execute Queries limitations](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/execute-queries-in-group) and [XMLA model-role limitations](https://learn.microsoft.com/en-us/power-bi/enterprise/service-premium-connect-tools).

Retained scans are verified against their original collection namespace, configuration and snapshot. A candidate namespace is a separately pinned projection; its existence never makes an unrelated collection receipt valid.
