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

If metadata collection has its own existing job and gateway, run that approved code-only scan there. Pass its stored execution reference with `--scan-run <reference>` and its exact configuration with `--scan-config`. The onboarding worker does not receive the scanner's permissions. It checks the stored configuration hash, estate, execution reference, current graph snapshot and timestamp. The receipt must be no more than ten minutes old, cover every declared owner, and contain no unavailable owner. A stale or different receipt fails. Without this option the command invokes the configured native scanner directly under its existing authority.

## What it checks

1. Config: declared references, usage policy, identities and objects resolve.
2. Gateway: exact metadata and query routes exist. Missing routes are reported; the command does not add a wildcard.
3. Access: audit own-session database, schema and object authority on every SQL route and verify a fresh native workspace IAM observation before issuing bounded layer probes. Record direct, role, group and public sources. Missing or ambiguous provenance fails access.
4. Scan: the existing native scan and lineage builder complete. A missing fresh scan configuration is a failure, not a pass based on an old file.
5. Traversal: each visual uses the same catalog expansion and source-binding code as a ticket. Its saved default scope must compile. Each route is probed through normal validation and the gateway. Probe results retain row counts, not data values. A connectivity-only lower-layer probe does not establish equivalent filters; missing scope translation is reported as a gap.

The report counts fully traversable visuals and lists every remaining gap. Unsupported visuals, ambiguous bindings, empty results, missing filter support and unavailable layers are failures. A report with no visuals cannot pass.

## What failures mean

A config failure means that a name or binding does not resolve. Correct the deployment configuration; do not add a fallback to another estate or usage policy.

A gateway failure means a required exact route is absent. Compare the route with the worker's real API request, including bounded query parameters. Add only a separately authorized read route, then rerun onboarding.

An access failure means the existing reader could not complete its bounded read. Check its existing grant and endpoint. Do not test with an owner identity or silently widen access.

A scan failure means the discovery configuration or scan result is incomplete. Fix collection and keep its evidence. Existing scan warnings are not proof of full coverage.

A traversal failure names the visual and missing layer. Check literal DAX references, default filters, partition source identities and retained producer bindings. A disconnected measure table is supported; its storage location does not define its data inputs.

Add `--publish-readiness --enable-config <estate-config.json>` to write `mode=live` only after the result is accepted. A failed or unpublished result cannot enable the config. The runtime check still protects against a manual file edit.

## Explicit exceptions

An owner can accept a specific traversal gap in the manifest's `onboarding_exceptions` list. Each item must identify the visual, layer and exact gap code, and include a plain acceptance reason. No blanket exception is supported. Exceptions cannot waive config, gateway, access or scan failures. Do not add an exception automatically to make a report green.

## Adding a future platform

The ordered stage runner calls connector ports for config, routes, access, scan and traversal. Register a new adapter in the CLI only after its own validator, identity and probe contracts exist. Microsoft ports do not supply defaults for another platform. No additional connector is included here.

## December request allocation

The owner approved moving 3,000 unused physical investigation requests to scans for December 2026 only. SCAN is 5,500, INVESTIGATION is 3,405, and the protected RESTORATION reserve is 95. The total remains 9,000. The source policy and shared authoritative policy must both agree. January returns to the existing defaults. This does not increase AI dollar limits or authorize investigations during onboarding.


Fresh scan handover uses the scanner's recorded completion time, not the beginning of a potentially long collection. The scanner writes this timestamp only after all collection steps finish. The ten-minute handover window, exact estate/config/run and graph snapshot checks remain in force. Legacy receipts without a completion timestamp keep their original observation-time limit; no completion time is invented for an old receipt.

## Native workspace permission observation

Supply `--workspace-permissions <observation.json>` from the existing authorized IAM observer. The observation must bind to the exact manifest hash, be no older than ten minutes, include every declared workspace and configured principal, and confirm complete role/item pagination. Preserve native assignment IDs and group membership provenance. Do not elevate the quantity reader to collect this metadata. Unknown effective item permissions and missing grant sources fail access; the checker never changes a permission. See permission-audit.md for the current unfinished audit and the separate read-only definition proposal.

## Schemas owned by read roles

The access inventory also flags READ_ROLE_OWNS_SCHEMA when a native read role owns a schema. Ownership supplies CONTROL; a role intended for SELECT should not own a schema. Detection uses native grants and role inheritance, including the built-in db_datareader role, rather than matching names such as "reader". It applies to any configured estate.

The readiness record retains the owner role, schema and ownership source. A global ownership warning is separate evidence from the current DIA identity's effective rights; check its token and memberships before claiming the identity holds that role. Incomplete metadata is not a clean result.

The checker does not repair ownership. An authorized operator must inventory every member and any writer dependency first, preserve the writer's required grants and confirm its next run, then use a transaction with a recorded rollback and before/after read checks. If a dependency is unknown, stop before changing ownership. Never remove a shared membership or a DENY merely to clear the report. The current four-database example is recorded in schema-owner-correction.md.
