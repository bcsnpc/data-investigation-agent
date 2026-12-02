# Eight filtered demo tickets, verified without DIA

Verified December 1, 2026. **Eight new tickets, zero ticket runs, zero LLM API calls, zero injections.** All use Practice. HealthNet was neither queried nor changed; remaining R27 controls were not changed. These are owner-validation tickets, not engine scores. No ticket was submitted to the demo API or installed as an already-tested preset.

The values are fresh SQL/DAX observations. Current report definitions, model measures/relationships/partitions and the Gold notebook were fetched read-only. Report values below are **DAX recreations of the named visual under the stated filters**, not claims of screenshots or browser-observed pixels. Filters were not saved back to reports. Warehouse is an existing slicer; in the declared-predicate report, Location and Product are existing slicers. Other explicit field restrictions are query/filter-pane scopes, not invented new controls. Validate their UI availability and display rounding before demo use. Clear personal bookmarks, cross-highlights and unlisted filters.

The portal's exact report name is **Inventory Health e1b8e1**; tickets use its plain label **Inventory Health**. [Open Inventory Health](https://app.powerbi.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60/reports/692f3ead-d1d1-4f7f-984b-51e54f3e7497). [Open Declared predicate fixture 20261001](https://app.powerbi.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60/reports/2bc1cb2d-9230-4b8f-b7dc-c9f6b2151995).

## Exact names to find in Fabric / Power BI

Open **Workspaces** and select **investigator-fixture-83139e71cbdf6a50**. This is the workspace called "Practice" in the DIA portal; **Practice is not the Fabric workspace display name**. [Open this workspace](https://app.fabric.microsoft.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60?experience=fabric-developer).

| Tickets | Exact report name in the workspace | Page inside the report | Visual to select |
|---|---|---|---|
| 1, 2, 4, 6 | **Inventory Health e1b8e1** | **Inventory Health** | **Movement Units** |
| 3 | **Declared predicate fixture 20261001** | **Saved predicate selections** | **Handled Quantity - page and slicers** |
| 5 | **Declared predicate fixture 20261001** | **Saved predicate selections** | **Handled Quantity - extra visual predicate**, compared with **Handled Quantity - page and slicers** |
| 7 | **Inventory Health e1b8e1** | **Inventory Health** | **Net Movement Units** |
| 8 | **Inventory Health e1b8e1** | **Inventory Health** | **Receipt Share** |

In the workspace list, choose the item of type **Report**, not the semantic model. The semantic model used for the DAX checks is **Warehouse Operations e1b8e1**. The three Fabric SQL items are **warehouse_bronze_e1b8e1**, **warehouse_silver_e1b8e1** and **warehouse_gold_e1b8e1**; open their SQL analytics endpoint/query editor. Their names contain "warehouse", but the saved estate inventory identifies the backing items as lakehouses.

Workspace display name is recorded in [execution-surface-inventory.md](execution-surface-inventory.md); exact report names and IDs are recorded in the saved demo metadata. These names were not freshly read from Fabric for this documentation correction. Use the direct links if an item has since been renamed.

## Report controls added December 2, 2026

The **existing pages** now expose the ticket scopes. No new page, measure or data change was made.

- **Inventory Health e1b8e1 / Inventory Health:** Warehouse, Product, Movement type, Movement date, Movement ID. All selectors filter the cards/table; they do not remove options from one another.
- **Declared predicate fixture 20261001 / Saved predicate selections:** existing Location and Product, plus Movement date. The RECEIPT page filter and the extra card's September 15 visual filter remain unchanged. The Unfiltered control page is unchanged.
- **Movement date is a multi-select list**, because the existing model column is text, not a date type. Select every day in the inclusive range (ticket 1: September 10, 11, 12, 13, 14; ticket 2: September 15, 16, 17, 18). For all dates, clear the selector. No model conversion was made.
- Before switching tickets, clear Product, Movement type, Movement date and Movement ID unless the next ticket requires them; select the next Warehouse/Location explicitly. On the predicate page, keep the existing receipts-only page rule.
- Refresh the report browser tab to load the new controls. These are published controls; your personal selections can persist between visits. Do not save new report-level defaults during a demo.

| Ticket | Warehouse / Location | Product | Movement type | Movement date | Movement ID |
|---|---|---|---|---|---|
| 1 | North | All | RECEIPT | Select 10, 11, 12, 13, 14 September | All |
| 2 | Coastal | All | ISSUE | Select 15, 16, 17, 18 September | All |
| 3 | Central | Component 7 | RECEIPT page rule | All | No ID restriction |
| 4 | North | Component 7 | RECEIPT | 18 September | 6 |
| 5 | North | Component 1 | RECEIPT page rule | All; extra card retains September 15 | No ID restriction |
| 6 | North | Component 1 | RECEIPT | 14 September, then 15 September | 10 |
| 7 | North | Component 1 | All | All (available dates are September 10-18) | All |
| 8 | North | Component 1 | All | All (available dates are September 10-18) | All |

## Presenter walkthrough: what to open (updated December 2, 2026)

All eight tickets below use **Practice**, not HealthNet. The initial walkthrough used saved SQL/DAX proof. The subsequent December 2 report-control update was verified in the live report UI for all eight scopes; see [report verification](demo-report-controls/README.md). No DIA run or AI call was made for that update. The original "zero ticket runs" statement describes authoring on December 1; the owner has since run tickets in the portal. Expected values below are the authoring observations, not a guarantee that the live estate has not changed.

### Open these tabs before presenting

| Tab | Open / connect to | What to show |
|---|---|---|
| Report A | [Inventory Health e1b8e1](https://app.powerbi.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60/reports/692f3ead-d1d1-4f7f-984b-51e54f3e7497) | Page **Inventory Health**; Movement Units, Net Movement Units or Receipt Share as specified in the ticket. |
| Report B | [Declared predicate fixture 20261001](https://app.powerbi.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60/reports/2bc1cb2d-9230-4b8f-b7dc-c9f6b2151995) | Page **Saved predicate selections**; the two named Handled Quantity cards for tickets 3 and 5. |
| Azure SQL source | Server **sql-orderops-9696025.database.windows.net**, database **ordersops** | In SSMS or Azure portal SQL database Query editor, run the ticket's source SQL against **app.stock_movements_round_two_20261003**. This represents the stock application's persisted records; it is not a separate stock-app UI. |
| Fabric Bronze | [investigator-fixture-83139e71cbdf6a50](https://app.fabric.microsoft.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60?experience=fabric-developer) -> **warehouse_bronze_e1b8e1** -> SQL query editor | Run the Bronze query below the chosen ticket. |
| Fabric Silver | Same workspace -> **warehouse_silver_e1b8e1** -> SQL query editor | Run the Silver query; for duplication, inspect the product-rate rows as well. |
| Fabric Gold | Same workspace -> **warehouse_gold_e1b8e1** -> SQL query editor | Run the Gold query; this is where tickets 1-4 first differ. |
| Semantic model | Same workspace -> **Warehouse Operations e1b8e1**, ID **3484a2bc-98c5-4cef-be5c-a6215484075e** | Use a DAX query window connected to this existing model (for example DAX Studio connected to the workspace XMLA endpoint copied from workspace settings). Run the ticket's `EVALUATE` query, not SQL. Existing Read + Build access is required; do not change permissions for the presentation. |
| Build definition | Same workspace, notebook item **7ccafe59-0460-4c8a-a691-bfdfa75a2b25** | Open the existing notebook definition and find `movements.join(rates, ['product_id'], 'left')`. Read the code only; do not run the notebook. The exact saved excerpt is at the end of this document. |
| DIA | [Cloud demo](https://dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/) | Open the corresponding saved investigation, or submit only the quoted user ticket when intentionally doing a paid live demonstration. Show the answer, number trail, query evidence and engineer handoff. |

**Fabric SQL server (SSMS alternative for all three warehouses):**

```text
i4iptx6c5nlundn6llzsrvlxqa-tggz6fdgdqfevfreown6aav3ma.datawarehouse.fabric.microsoft.com
```

Use three connections/query tabs with the explicit Bronze, Silver and Gold databases above. Do not run Fabric queries against `ordersops`, or source queries against a Fabric warehouse. Use your existing authorized Microsoft Entra sign-in for each tenant; never put passwords, tokens or application secrets into a query or a presentation. Connection addresses come from `config/estates/practice-fixture.json`; model/report bindings and values come from `demo-new-tickets-proof.json`.

### Demo order for each ticket

1. Open the named report/page/visual and apply **all** filters in that ticket. Clear unrelated filters, bookmarks and cross-highlights. Use available slicers or the existing filter pane; do not edit/save the report or add new controls. If an exact filter is not available in the viewing UI, use its DAX recreation and say so rather than claiming the visible card has that scope.
2. Show the report number, then run the source SQL in `ordersops`. Explain the business discrepancy without revealing the expected cause to DIA.
3. Run the provided Bronze, Silver and Gold SQL in their own tabs with the identical scope. Keep the results visible side by side. Run the DAX query on **Warehouse Operations e1b8e1** to bridge Gold to the measure. A recreated DAX value is not a capture of the report's live filter state.
4. For tickets 1-4, show the duplicate Gold rows and the notebook join. For tickets 5-6, show both date scopes. For tickets 7-8, show the measure calculation rather than implying a load defect.
5. Switch to DIA's saved answer and evidence and compare its verdict, filters, numbers and cause with your independent results. A replay demonstrates a recorded investigation at $0 AI cost; a new live submission costs money and remains subject to the demo $35 stop. Paste **only the quoted ticket**, not this guide, expected answer or proof SQL.

**Safe source wake-up:** use `SELECT 1 AS ok;` if the free serverless database is idle/auto-paused. Normal auto-pause can resume on connection. Stop on error **42119** or a "continue with charges" prompt; never enable paid continuation. The allowance figures below are dated December 1, not a current balance. Check the current allowance before a live presentation.

### Which comparison to narrate

| Ticket | Report to open | What the audience should see | What DIA should explain |
|---|---|---|---|
| 1 | A, Movement Units | Source/Bronze/Silver **1,420**, Gold/model **1,659** | Extra **239** introduced by the rate join. |
| 2 | A, Movement Units | **262 -> 308** in the Coastal issue scope | Extra **46**, same existing join defect under different filters. |
| 3 | B, page-and-slicers card | **133 -> 266**, Central / Component 7 / receipts | Eight movement IDs become sixteen rows. |
| 4 | A, Movement Units | Movement 6: one **36**-unit source row, two Gold rows totaling **72** | Duplicate join matches, not a duplicated source record. |
| 5 | B, both cards | **16** for September 15; **92** for September 10-18 | Different visual date scopes; no missing data. |
| 6 | A, Movement Units | September 14 **BLANK / zero rows**; September 15 **4** | Movement 10 exists but is excluded by the selected date. |
| 7 | A, Net Movement Units | Receipts **92**, issues **57**, handled **149**, net **35** | Net is subtraction, not gross activity. |
| 8 | A, Receipt Share | **92 / 149 = 0.61745**, versus **6 / 9 = 0.66667** | Units-weighted share versus movement-count share; **149 is not Receipt Share**. |

## Free allowance and wake-up

Latest published Azure metric at **2026-12-01 19:00 UTC**: **94,410 free vCore-seconds remaining**. Data storage **421,986,304 bytes (402.44 MiB)**; allocated storage **452,984,832 bytes (432 MiB)**; configured cap **34,359,738,368 bytes (32 GiB)**. Unallocated headroom is **33,906,753,536 bytes (31.578125 GiB)**. This is storage capacity headroom, not a second time-based monthly balance; no separate free-storage-remaining metric is exposed. Hourly metrics can lag these reads.

`ordersops` changed from idle **Paused** to **Online** after the read-only connection returned `SELECT 1 AS ok = 1`. Two normal 40613 connection attempts preceded success. The existing transport's internal retry delays were 10 and 20 seconds; no outer 60-second retry was needed after success. The earlier probe requested max_rows=1 below the reader's minimum of 2 and failed at setup before token/connect; corrected to 2 without changing the image or guard. Original failed attempts are retained and charged. **No 42119, charge prompt, paid continuation or setting change.** `useFreeLimit=true`, `freeLimitExhaustionBehavior=AutoPause`, and idle auto-pause delay 60 minutes remained unchanged.

This supersedes the earlier paused-database blocker, which is retained in [demo-new-tickets-blocker.json](demo-new-tickets-blocker.json).

## Summary

| Ticket | Kind | Report value | Comparison | Expected verdict | First difference |
|---|---|---:|---:|---|---|
| DMT-01 | North receipts/date slice | 1,659 | 1,420 | Deviation | Silver -> Gold |
| DMT-02 | Coastal issues/date slice | 308 | 262 | Deviation | Silver -> Gold |
| DMT-03 | Central Component 7 | 266 | 133 | Deviation | Silver -> Gold |
| DMT-04 | One duplicated movement | 72 | 36 | Deviation | Silver -> Gold |
| DMT-05 | Saved visual date filter | 16 | 92 | As designed | Different date scopes |
| DMT-06 | Apparently missing movement | BLANK / 0 rows | 4 units | As designed | Date excludes the record |
| DMT-07 | Net versus gross activity | 35 | 149 | As designed | Measure definition |
| DMT-08 | Units versus record share | 0.6174496644 | 0.6666666667 | As designed | Ratio definition |

The four deviations are four filtered symptoms of **one existing rate-join defect**, not four independent planted faults. Four other questions test scope and definition differences. There are enough verified cases, so no additional faults were injected. No live latency/staleness fault is claimed.

## Proof conventions

Exact executed queries, all returned aggregate/record rows, timestamps, failed attempts, metadata hashes and the nine checked scopes are in [demo-new-tickets-proof.json](demo-new-tickets-proof.json). Query IDs below refer to `native_reads[].id` in that file. Observations are sequential, not a transactionally aligned snapshot or a universal freshness/identity attestation.

| Surface | Database | Object used in proof queries |
|---|---|---|
| Source app | ordersops | `[app].[stock_movements_round_two_20261003]` |
| Bronze | warehouse_bronze_e1b8e1 | `[dbo].[stock_movements_e1b8e1]` |
| Silver | warehouse_silver_e1b8e1 | `[dbo].[stock_movements_e1b8e1]` |
| Gold | warehouse_gold_e1b8e1 | `[dbo].[movement_values]` |
| Model | Warehouse Operations e1b8e1 | Activity; measures listed below |
| Report | Named visual | Recreated from its current binding and full stated scope |

Source uses sql-orderops-9696025.database.windows.net; Fabric SQL uses the existing configured analytics endpoint and the explicit database above. The model ID is 3484a2bc-98c5-4cef-be5c-a6215484075e. The fresh model binds Activity to Gold movement_values and joins warehouse/product dimensions on their native keys. No mapping by loose name was guessed.

The short SQL snippets below are readable narrowed equivalents for reproducing the numbers. Actual executed single SELECT batches are linked by ID, with byte-exact SQL and rows in the receipt. To check every stored layer, run the same WHERE/aggregation against each explicit database/object in the surface table. The executed batch already checked all four. Source/Bronze/Silver match in every one of the 54 day/warehouse/type discovery slices; the nine final scope comparisons also match across those three layers. Gold agrees with the exact scoped DAX results.

## DMT-01: Filtered join inflation

> In Inventory Health, on the Inventory Health page, Movement Units shows 1,659. I selected North, receipts only, and 10 to 14 September 2026, with all products included. The stock app totals 1,420 for the same selection. Where did the extra 239 units come from?

**Report / page / visual:** Inventory Health e1b8e1 / Inventory Health / Movement Units.

**Filters:** Date 10-14 September 2026 inclusive; Warehouse North; movement type RECEIPT; all products; no movement ID filter; every other filter cleared.

**Expected: Deviation.** First difference: **Silver -> Gold**. Gold joins movements to product rates on product alone. Component 7 has two matching rate versions, so nine movements contribute their units twice. The source, Bronze and Silver agree; the model carries the Gold result.

**Key numbers:** 1,420 -> 1,420 -> 1,420 -> 1,659 -> 1,659. Source/Silver have 67 rows; Gold/model have 76 rows representing the same 67 movement IDs. The extra 239 equals the once-counted Component 7 units in this slice.

**Executed proof IDs:** `discovery-1`, `discovery-2`, `discovery-3`, `discovery-4`, `discovery-5`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F01`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-14' AND warehouse_id=1 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity]),
    Activity[event_day] >= "2026-09-10", Activity[event_day] <= "2026-09-14", Locations[warehouse_name]="North", Activity[movement_type]="RECEIPT"
)
```


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F01 -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-14' AND warehouse_id=1 AND movement_type='RECEIPT';
```

**F01 -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-14' AND warehouse_id=1 AND movement_type='RECEIPT';
```

**F01 -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-14' AND warehouse_id=1 AND movement_type='RECEIPT';
```

## DMT-02: Filtered join inflation on outbound movements

> On Inventory Health, the Movement Units card on the Inventory Health page shows 308 when I select Coastal, issues only, and 15 to 18 September 2026. The stock app shows 262 units for those same movements. Why is the report 46 higher?

**Report / page / visual:** Inventory Health e1b8e1 / Inventory Health / Movement Units.

**Filters:** Date 15-18 September 2026 inclusive; Warehouse Coastal; movement type ISSUE; all products; no movement ID filter; every other filter cleared.

**Expected: Deviation.** First difference: **Silver -> Gold**. Two Component 7 rate matches duplicate two issue movements when Gold is built. Movement Units is an unsigned handled-units sum; this ticket compares unsigned units in both places, not receipts minus issues.

**Key numbers:** 262 -> 262 -> 262 -> 308 -> 308. Rows 13 -> 13 -> 13 -> 15 -> 15; distinct movement IDs remain 13. The extra 46 equals the Component 7 units in this slice before the join.

**Executed proof IDs:** `discovery-1`, `discovery-2`, `discovery-3`, `discovery-4`, `discovery-5`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F02`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-18' AND warehouse_id=3 AND movement_type='ISSUE';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity]),
    Activity[event_day] >= "2026-09-15", Activity[event_day] <= "2026-09-18", Locations[warehouse_name]="Coastal", Activity[movement_type]="ISSUE"
)
```


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F02 -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-18' AND warehouse_id=3 AND movement_type='ISSUE';
```

**F02 -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-18' AND warehouse_id=3 AND movement_type='ISSUE';
```

**F02 -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-18' AND warehouse_id=3 AND movement_type='ISSUE';
```

## DMT-03: Product/category slice doubles

> In Declared predicate fixture 20261001, on Saved predicate selections, I picked Central and Component 7 and left the date unrestricted. The page is receipts only. Handled Quantity - page and slicers shows 266, but the stock app gives 133 for the same receipts. Why has it doubled?

**Report / page / visual:** Declared predicate fixture 20261001 / Saved predicate selections / Handled Quantity - page and slicers.

**Filters:** Location slicer Central; Product slicer Component 7; retained page filter RECEIPT; Date All (the data spans 10-18 September 2026); companion card has no extra visual date filter. Do not use the extra-visual-predicate card.

**Expected: Deviation.** First difference: **Silver -> Gold**. All eight movements in this slice match both Component 7 rate versions. The extra 133 is introduced in Gold and carried into the model/card.

**Key numbers:** 133 -> 133 -> 133 -> 266 -> 266; eight movement IDs become 16 Gold/model rows.

**Executed proof IDs:** `single_select-1`, `single_select-3`, `single_select-5`, `single_select-7`, `discovery-5`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F03`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=2 AND product_id=7 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity]),
    Activity[event_day] >= "2026-09-10", Activity[event_day] <= "2026-09-18", Locations[warehouse_name]="Central", Items[product_name]="Component 7", Activity[movement_type]="RECEIPT"
)
```


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F03 -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=2 AND product_id=7 AND movement_type='RECEIPT';
```

**F03 -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=2 AND product_id=7 AND movement_type='RECEIPT';
```

**F03 -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=2 AND product_id=7 AND movement_type='RECEIPT';
```

## DMT-04: One movement duplicated

> In Inventory Health, on the Inventory Health page, I have narrowed Movement Units to movement 6: North, Component 7, receipts, 18 September 2026. The card gives 72 units, but that movement is only 36 units in the stock app. Has this one movement been counted twice?

**Report / page / visual:** Inventory Health e1b8e1 / Inventory Health / Movement Units.

**Filters:** Date 18 September 2026; Warehouse North; Product Component 7; type RECEIPT; movement 6; every other filter cleared. Movement 6 is an identifier, not a quantity.

**Expected: Deviation.** First difference: **Silver -> Gold**. The same movement ID appears twice in Gold, once for rate version 1 at unit cost 5 and once for rate version 2 at unit cost 11. Each row still carries 36 units. This is a rate-join duplication, not a duplicate source record.

**Key numbers:** 36 -> 36 -> 36 -> 72 -> 72; one source/Bronze/Silver row, two Gold/model rows, one distinct movement. Gold unit values are 36 and 36.

**Executed proof IDs:** `single_select-2`, `single_select-4`, `single_select-6`, `single_select-8`, `scoped_dax_and_refused_union-5`, `scoped_dax_and_refused_union-6`.

Reproduce scope `F04`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-18' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=7 AND movement_id=6 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity], "matching_rows", COALESCE(COUNTROWS(Activity),0)),
    Activity[event_day] >= "2026-09-18", Activity[event_day] <= "2026-09-18", Locations[warehouse_name]="North", Items[product_name]="Component 7", Activity[movement_id]=6, Activity[movement_type]="RECEIPT"
)
```


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F04 -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-18' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=7 AND movement_id=6 AND movement_type='RECEIPT';
```

**F04 -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-18' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=7 AND movement_id=6 AND movement_type='RECEIPT';
```

**F04 -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-18' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=7 AND movement_id=6 AND movement_type='RECEIPT';
```

## DMT-05: Saved visual date mismatch

> In Declared predicate fixture 20261001, on Saved predicate selections, North and Component 1 are selected and the page is receipts only. Handled Quantity - extra visual predicate shows 16, while Handled Quantity - page and slicers shows 92. I expected 92 for the full 10 to 18 September period. Why are these cards different?

**Report / page / visual:** Declared predicate fixture 20261001 / Saved predicate selections / Handled Quantity - extra visual predicate.

**Filters:** Location North; Product Component 1; page movement-type filter RECEIPT. No extra page/report date restriction. This card retains event day 15 September 2026; the adjacent Handled Quantity - page and slicers card does not. Comparator covers the full available 10-18 September period.

**Expected: As designed.** First difference: **Visual filter context; no stored-layer change for a common scope**. The smaller card has its own saved 15 September date predicate. The source and every stored/model layer return 16 for that narrow scope and 92 when that one date predicate is removed. The 76-unit difference is excluded scope, not missing loaded data.

**Key numbers:** 15 September: 16 in every layer, two movements. Whole period: 92 in every layer, six movements. Difference 76.

**Executed proof IDs:** `single_select-1`, `single_select-3`, `single_select-5`, `single_select-7`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F05_VISUAL`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity]),
    Activity[event_day] >= "2026-09-15", Activity[event_day] <= "2026-09-15", Locations[warehouse_name]="North", Items[product_name]="Component 1", Activity[movement_type]="RECEIPT"
)
```

Reproduce scope `F05_BASE`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity]),
    Activity[event_day] >= "2026-09-10", Activity[event_day] <= "2026-09-18", Locations[warehouse_name]="North", Items[product_name]="Component 1", Activity[movement_type]="RECEIPT"
)
```


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F05_VISUAL -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

**F05_VISUAL -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

**F05_VISUAL -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

**F05_BASE -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

**F05_BASE -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

**F05_BASE -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1 AND movement_type='RECEIPT';
```

## DMT-06: Missing record explained by date

> On Inventory Health, the Movement Units card on the Inventory Health page is blank when I look for movement 10 under North, Component 1, receipts, on 14 September 2026. I can find the movement in the stock app for 4 units. I expected those 4 units here. Did it fail to reach the report?

**Report / page / visual:** Inventory Health e1b8e1 / Inventory Health / Movement Units.

**Filters:** Report: date 14 September 2026; Warehouse North; Product Component 1; type RECEIPT; movement 10. Stock-app comparison: look up movement 10 with the date restriction removed; it belongs to 15 September. All other filters cleared.

**Expected: As designed.** First difference: **Report/date selection; no data loss between layers**. Movement 10 is present at every layer, with 4 units dated 15 September, so the selected 14 September excludes it. A blank SUM is not a missing ingestion record and is not an invented zero-valued row.

**Key numbers:** 14 September scope: zero rows in source/Bronze/Silver/Gold/model; model measure BLANK. Same movement on 15 September: one row and 4 units at every layer.

**Executed proof IDs:** `single_select-2`, `single_select-4`, `single_select-6`, `single_select-8`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F06_FILTERED`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-14' AND event_day <= '2026-09-14' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity], "matching_rows", COALESCE(COUNTROWS(Activity),0)),
    Activity[event_day] >= "2026-09-14", Activity[event_day] <= "2026-09-14", Locations[warehouse_name]="North", Items[product_name]="Component 1", Activity[movement_id]=10, Activity[movement_type]="RECEIPT"
)
```

Reproduce scope `F06_APP`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Handled Quantity], "matching_rows", COALESCE(COUNTROWS(Activity),0)),
    Activity[event_day] >= "2026-09-15", Activity[event_day] <= "2026-09-15", Locations[warehouse_name]="North", Items[product_name]="Component 1", Activity[movement_id]=10, Activity[movement_type]="RECEIPT"
)
```

Preserve BLANK: the raw DAX units value is null, while matching_rows is zero. Do not rewrite this as a physical row containing zero units. The separate ID lookup proves movement 10 is present on 15 September at every stored layer.


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F06_FILTERED -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-14' AND event_day <= '2026-09-14' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

**F06_FILTERED -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-14' AND event_day <= '2026-09-14' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

**F06_FILTERED -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-14' AND event_day <= '2026-09-14' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

**F06_APP -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

**F06_APP -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

**F06_APP -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-15' AND event_day <= '2026-09-15' AND warehouse_id=1 AND product_id=1 AND movement_id=10 AND movement_type='RECEIPT';
```

## DMT-07: Net versus handled-units definition

> In Inventory Health, on the Inventory Health page, Net Movement Units shows 35 for North and Component 1 over 10 to 18 September 2026. Both receipts and issues are included. The stock app adds those movement units up to 149, which is what I expected. Why is the net card so much smaller?

**Report / page / visual:** Inventory Health e1b8e1 / Inventory Health / Net Movement Units.

**Filters:** Date 10-18 September 2026 inclusive; Warehouse North; Product Component 1; movement type All (both receipts and issues); no movement ID filter; all other filters cleared.

**Expected: As designed.** First difference: **Semantic measure/visual definition, not a changed stored total**. The net card uses receipts minus issues: 92 - 57 = 35. The 149 app total is unsigned handled units: 92 + 57. Component 1 does not fan out, and stored totals agree throughout. Whether the business wants gross activity or net balance is an owner choice.

**Key numbers:** At every stored layer: handled 149, receipts 92, issues 57, nine movements. Model/cards: Movement Units 149; Net Movement Units 35; difference 114 = 2 x 57.

**Executed proof IDs:** `single_select-1`, `single_select-3`, `single_select-5`, `single_select-7`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F07_F08`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Quantity Balance]),
    Activity[event_day] >= "2026-09-10", Activity[event_day] <= "2026-09-18", Locations[warehouse_name]="North", Items[product_name]="Component 1"
)
```


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F07_F08 -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

**F07_F08 -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

**F07_F08 -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

## DMT-08: Units-weighted versus record-count share

> In Inventory Health, on the Inventory Health page, Receipt Share is about 0.62 for North and Component 1, with both movement types included from 10 to 18 September 2026. Six of the nine movements are receipts, so I expected about 0.67, or two-thirds. What is this share counting?

**Report / page / visual:** Inventory Health e1b8e1 / Inventory Health / Receipt Share.

**Filters:** Date 10-18 September 2026 inclusive; Warehouse North; Product Component 1; movement type All; no movement ID filter; all other filters cleared.

**Expected: As designed.** First difference: **Semantic ratio definition; stored rows/units agree across layers**. Receipt Share divides receipt units by handled units, not receipt record count by total record count. Thus 92 / 149 = 0.6174496644 (61.74496644%), whereas 6 / 9 = 0.6666666667 (66.66666667%). Component 1 has no join fan-out in this slice.

**Key numbers:** Receipts: six rows/92 units. Issues: three rows/57 units. All: nine rows/149 units. Model ratio 0.6174496644295302. Difference from count share is about 4.9217 percentage points.

**Executed proof IDs:** `single_select-1`, `single_select-3`, `single_select-5`, `single_select-7`, `scoped_dax_and_refused_union-5`.

Reproduce scope `F07_F08`:

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

```dax
EVALUATE CALCULATETABLE(
    ROW("visual_value", [Inbound Fraction]),
    Activity[event_day] >= "2026-09-10", Activity[event_day] <= "2026-09-18", Locations[warehouse_name]="North", Items[product_name]="Component 1"
)
```

The executed group rows also establish six RECEIPT rows and three ISSUE rows; count share is 6/9. The current measure is `DIVIDE([Inbound Quantity],[Handled Quantity])`, with Inbound Quantity selecting RECEIPT, so its units share is 92/149. No percent format was assumed: the ticket uses approximately 0.62; validate the card's display precision in the browser.


### Fabric SQL tabs for this ticket

The source query and model DAX are above. Run each block below in the named warehouse database. These are the same scoped read-only aggregates with the native table substituted; expected results are listed in **Key numbers**.

**F07_F08 -> Bronze; database `warehouse_bronze_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

**F07_F08 -> Silver; database `warehouse_silver_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[stock_movements_e1b8e1]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

**F07_F08 -> Gold; database `warehouse_gold_e1b8e1`**

```sql
SELECT COUNT_BIG(*) AS movement_rows,
       COALESCE(SUM(CAST(units AS bigint)), 0) AS units,
       COALESCE(SUM(CASE WHEN movement_type='RECEIPT' THEN CAST(units AS bigint) ELSE 0 END), 0) AS receipt_units,
       COALESCE(SUM(CASE WHEN movement_type='ISSUE' THEN CAST(units AS bigint) ELSE 0 END), 0) AS issue_units
FROM [dbo].[movement_values]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18' AND warehouse_id=1 AND product_id=1;
```

### Extra proof to show the cause, not just the totals

For tickets 1-4, run this in **warehouse_silver_e1b8e1** to show the two rate versions. It reads only the relevant product rows:

```sql
SELECT TOP (10) *
FROM [dbo].[product_rates_e1b8e1]
WHERE product_id = 7;
```

Then run this in **warehouse_gold_e1b8e1** for the single-movement demonstration (ticket 4). Both returned rows carry 36 units; inspect their rate/version fields alongside the notebook join:

```sql
SELECT TOP (10) *
FROM [dbo].[movement_values]
WHERE movement_id = 6 AND warehouse_id = 1
  AND product_id = 7 AND movement_type = 'RECEIPT'
  AND event_day = '2026-09-18';
```

For tickets 7-8, run this in **ordersops** to show why a count share and a units share differ:

```sql
SELECT movement_type, COUNT_BIG(*) AS movement_rows,
       SUM(CAST(units AS bigint)) AS units
FROM [app].[stock_movements_round_two_20261003]
WHERE event_day >= '2026-09-10' AND event_day <= '2026-09-18'
  AND warehouse_id = 1 AND product_id = 1
GROUP BY movement_type;
```

Expected saved result: RECEIPT = 6 rows / 92 units; ISSUE = 3 rows / 57 units. Show the semantic measures together in the model DAX window:

```dax
EVALUATE CALCULATETABLE(
    ROW("Handled units", [Handled Quantity],
        "Receipt units", [Inbound Quantity],
        "Net units", [Quantity Balance],
        "Receipt share", [Inbound Fraction],
        "Movement rows", COUNTROWS(Activity)),
    Activity[event_day] >= "2026-09-10",
    Activity[event_day] <= "2026-09-18",
    Locations[warehouse_name] = "North",
    Items[product_name] = "Component 1"
)
```

Expected: 149, 92, 35, 0.6174496644295302, 9. These presentation queries are readable reproductions from the recorded schema/scopes; this documentation edit did not execute them. Use the per-ticket queries for the other filter combinations.

## Native cause and validation

The freshly read Gold notebook contains:

```python
movements = spark.read.format('delta').load(paths['silver']+'stock_movements_e1b8e1')
valued = movements.join(rates, ['product_id'], 'left').withColumn('movement_value', F.col('units')*F.col('unit_cost'))
valued.write.format('delta').mode('errorifexists').save(paths['gold']+'movement_values')
```

This was **read, not executed or edited**. Silver rate rows for product 7 are (version 1, unit cost 5) and (version 2, unit cost 11). The join has no version/date discriminator. The proof read for movement 6 returns two Gold rows, both with units 36, one per rate version. Full baseline source/Bronze/Silver is 360 rows / 7,661 units; Gold/model is 406 rows / 8,765 units. These are background facts, not a ninth ticket or a run of any remaining confirmation case.

Fresh report metadata verifies the main card bindings: Movement Units -> Handled Quantity; Net Movement Units -> Quantity Balance; Receipt Share -> Inbound Fraction. Current measure formulas are SUM(units), receipts minus issues, and receipt units divided by handled units respectively. Fresh saved-predicate metadata verifies North and Component 1 slicer selections, RECEIPT page filter, and **2026-09-15** extra visual predicate. Older build notes said September 14; these tickets use the currently served definition.

All nine source/Bronze/Silver/Gold/model scope comparisons passed offline assertions against the saved successful read results. No expectation was inferred from an engine answer. No sealed HealthNet answers, ungraded HealthNet scenario or remaining R27 confirmation ticket was opened or run.

Four SQL UNION ALL proof attempts were refused by the existing SINGLE_SELECT_REQUIRED guard before dispatch; the successful replacement used ordinary single SELECTs. An unrelated application-model dimension-discovery query returned HTTP 400 and is retained as a failed probe; these tickets use the main model and make no claim that that other filtered path succeeded. No validator, engine, prompt, API, model, report, permissions or connection was changed.

Conservative physical charges: 116 for the raw query probes, including SQL guards/setup failures and a 20-request accounting correction; 13 actual metadata requests, all within the existing investigation allocation. Original counters and limits were preserved. All four probe reservations are terminal/settled; no ticket reservation or model call was created. Cloud job template/configuration/identity readbacks are unchanged. See [demo-injected-faults.md](demo-injected-faults.md): no new changes to undo.
