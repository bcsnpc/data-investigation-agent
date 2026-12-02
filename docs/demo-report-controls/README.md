# Existing demo report controls, December 2, 2026

Owner approved updating the current pages, not adding pages. Both report definition updates and the follow-up independent-selector interactions completed with Fabric operation status Succeeded. Native getDefinition readbacks match the prepared definitions (semantic JSON equality for all parts).

Inventory Health now has Product, Movement type, Movement date and Movement ID in addition to Warehouse. Saved predicate selections gains Movement date; Location/Product, RECEIPT page predicate, and September 15 visual predicate remain. The Unfiltered control page remains unchanged. Existing visual queries and filters match the backup; only layout positions change. No model, measure, data, engine or permission changes.

Dates use a multi-select dropdown because Activity.event_day is a string. All new selectors are independent of other selectors and filter the result visuals. This allows selecting September 14 and movement 10 even though that combination is empty. Original defaults are preserved; browser personal selections may persist, so clear them between cases.

## Browser verification

All values were read from the rendered report accessibility tree after selecting the controls, not inferred from DAX alone:

| Ticket | Displayed result |
|---|---|
| 1 | Movement Units 1,659 |
| 2 | Movement Units 308 |
| 3 | Page-and-slicers 266 (extra-date card 26, not the ticket target) |
| 4 | Movement Units 72 |
| 5 | Page-and-slicers 92; extra-date card 16 |
| 6 | Movement Units BLANK on September 14, 4 on September 15 |
| 7 | Net Movement Units 35; Movement Units 149 |
| 8 | Receipt Share 0.62; Movement Units 149 |

The new predicate-page date control was additionally checked at Central / Component 7 / September 15: both cards show 26. It was then cleared. No report defaults were saved through the browser. The last viewed predicate page may retain personal Central / Component 7 / All dates selections.

## Evidence and rollback

`before/` holds freshly fetched original public report definitions; `readback/` holds the final native readbacks. `verification.json` records per-part SHA-256 hashes and checked invariants. Local request/operation receipts are in `.local/demo-kit/report-filter-update/`. No tokens or credentials are stored here.

To restore a report, use `make_restore.py REPORT_ID OUTPUT_JSON`, then submit that JSON through the existing owner-authenticated Fabric API to `workspaces/149f8d99-1c66-4a0a-9624-759be002bb60/reports/REPORT_ID/updateDefinition`, poll the returned operation, and read back its definition. This is a full restore, so inspect for newer owner edits before using it. The helper only prepares the JSON; it makes no network calls.

API reference: [Microsoft report updateDefinition](https://learn.microsoft.com/en-us/rest/api/fabric/report/items/update-report-definition).

No AI calls or DIA runs. API requests were accounted to INVESTIGATION using the existing shared ledger helper, including a one-request correction for the initial metadata read. Browser interactions were owner report editing/verification, not investigator runs.
