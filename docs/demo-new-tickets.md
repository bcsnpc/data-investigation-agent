# Eight filtered demo tickets, verified without DIA

Verified December 1, 2026. **Eight new tickets, zero ticket runs, zero LLM API calls, zero injections.** All use Practice. HealthNet was neither queried nor changed; remaining R27 controls were not changed. These are owner-validation tickets, not engine scores. No ticket was submitted to the demo API or installed as an already-tested preset.

The values are fresh SQL/DAX observations. Current report definitions, model measures/relationships/partitions and the Gold notebook were fetched read-only. Report values below are **DAX recreations of the named visual under the stated filters**, not claims of screenshots or browser-observed pixels. Filters were not saved back to reports. Warehouse is an existing slicer; in the declared-predicate report, Location and Product are existing slicers. Other explicit field restrictions are query/filter-pane scopes, not invented new controls. Validate their UI availability and display rounding before demo use. Clear personal bookmarks, cross-highlights and unlisted filters.

The portal's exact report name is **Inventory Health e1b8e1**; tickets use its plain label **Inventory Health**. [Open Inventory Health](https://app.powerbi.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60/reports/692f3ead-d1d1-4f7f-984b-51e54f3e7497). [Open Declared predicate fixture 20261001](https://app.powerbi.com/groups/149f8d99-1c66-4a0a-9624-759be002bb60/reports/2bc1cb2d-9230-4b8f-b7dc-c9f6b2151995).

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

**Report / page / visual:** Inventory Health / Inventory Health / Movement Units.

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

## DMT-02: Filtered join inflation on outbound movements

> On Inventory Health, the Movement Units card on the Inventory Health page shows 308 when I select Coastal, issues only, and 15 to 18 September 2026. The stock app shows 262 units for those same movements. Why is the report 46 higher?

**Report / page / visual:** Inventory Health / Inventory Health / Movement Units.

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

## DMT-04: One movement duplicated

> In Inventory Health, on the Inventory Health page, I have narrowed Movement Units to movement 6: North, Component 7, receipts, 18 September 2026. The card gives 72 units, but that movement is only 36 units in the stock app. Has this one movement been counted twice?

**Report / page / visual:** Inventory Health / Inventory Health / Movement Units.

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

## DMT-06: Missing record explained by date

> On Inventory Health, the Movement Units card on the Inventory Health page is blank when I look for movement 10 under North, Component 1, receipts, on 14 September 2026. I can find the movement in the stock app for 4 units. I expected those 4 units here. Did it fail to reach the report?

**Report / page / visual:** Inventory Health / Inventory Health / Movement Units.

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

## DMT-07: Net versus handled-units definition

> In Inventory Health, on the Inventory Health page, Net Movement Units shows 35 for North and Component 1 over 10 to 18 September 2026. Both receipts and issues are included. The stock app adds those movement units up to 149, which is what I expected. Why is the net card so much smaller?

**Report / page / visual:** Inventory Health / Inventory Health / Net Movement Units.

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

## DMT-08: Units-weighted versus record-count share

> In Inventory Health, on the Inventory Health page, Receipt Share is about 0.62 for North and Component 1, with both movement types included from 10 to 18 September 2026. Six of the nine movements are receipts, so I expected about 0.67, or two-thirds. What is this share counting?

**Report / page / visual:** Inventory Health / Inventory Health / Receipt Share.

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
