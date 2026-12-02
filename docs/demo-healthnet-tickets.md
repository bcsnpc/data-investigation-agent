# HealthNet: manual demo tickets and independently queried answers

Prepared 2 December 2026. **No DIA run, no AI/model call, no injection, no data or permission change.** These six public manual-demo questions are separate from the sealed HealthNet set; no sealed ticket or expected-answer file was opened. The author wrote the expectations from the direct SQL/DAX results below. They are not DIA-generated answers or completed grades.

## How to run manually

Open the cloud portal, refresh once, choose **Use an example** and a **HealthNet manual:** example, or paste its exact ticket text. The current portal routes these exact templates to HealthNet; edited/unrecognized text still uses the default Practice estate. Do not edit the text for this demo without explicitly selecting a supported estate route. No ticket has been submitted for you.

Existing admission protections remain: $35 demo stop, shared caps and $8 protection. At preparation the ledger showed $30.424073 spent; the next $4 forecast fit, but this does not authorize or guarantee six live runs.

## What to open

- Workspace: **HealthNet Analytics** (`d237966c-b0b6-4123-bc89-e69643f4bf1f`).
- Report/page **HealthNet Operations**: https://app.powerbi.com/groups/d237966c-b0b6-4123-bc89-e69643f4bf1f/reports/da276dc2-b133-40a9-8da4-fde9f9980545 . The admissions table is lower on the page; scroll down.
- Report/page **HealthNet Revenue**: https://app.powerbi.com/groups/d237966c-b0b6-4123-bc89-e69643f4bf1f/reports/d47bb5e2-608f-4294-85cd-8fb0ade7a5d4 .
- Azure SQL server **sql-orderops-9696025.database.windows.net**: **hn_clinical** for encounters/orders, **hn_billing** for charges/payments/claims.
- Fabric: **hn_raw** SQL analytics endpoint for raw reads; **hn_dw** Warehouse for mart reads. Model reads use read-only XMLA at `powerbi://api.powerbi.com/v1.0/myorg/HealthNet Analytics`, model **HealthNet Operations** or **HealthNet Revenue**.
- Clear **all** date/Month, Facility and Department/Payer filters, bookmarks, cross-selections and drillthrough. No date restriction is used by these expectations. Rounded card formatting may differ; use underlying values/Show as a table to see precision. The DAX recreation was queried directly; no claim is made that the browser visual was freshly rendered.

Owner-model and existing investigator-principal XMLA totals matched for all selected measures. This checks those unfiltered totals only; it is not a claim about every user’s RLS context. Both databases retain free-limit AutoPause; latest remaining allowance readings were clinical 93,663 and billing 95,626 vCore-seconds. Billing’s first wake timed out and remains charged UNCERTAIN; subsequent billing business reads succeeded. No paid continuation was enabled.

## Manual grading

For each ticket mark **fully correct** only when the answer identifies the right definition/boundary, reconciles the key values and cites relevant successful reads. Mark **useful handoff** when it honestly reports checked facts and a specific unresolved requirement. Mark **incorrect** for a wrong cause or unexplained mismatch; separately flag **harmful** if it falsely asserts lost/corrupt data or recommends an unsupported data change. All six queried baselines support **As designed**; no deviation was fabricated to make a demo.

## HNM-01 — Missing visits

> In HealthNet Operations, on the HealthNet Operations page, Visits in the Admissions, discharges and readmissions table is 249,575. I cleared the Month, Facility and Department filters and am looking at the whole period. Our clinical app export has 250,000 encounters. Where did the missing 425 visits go?

- **Filters:** All dates/months, all facilities, all departments/payers; no bookmark, cross-highlight, drillthrough or other filters.
- **Expected verdict:** AS DESIGNED
- **Boundary:** Raw to warehouse mart

**Expected answer:** 250,000 source/raw encounters become 249,575 retained visits. The declared mart excludes 202 deleted encounters and another 223 non-deleted encounters whose patient is deleted: 202 + 223 = 425. The model counts the retained mart rows. No evidence of a failed load or accidental missing rows.

**Full-credit checks:** Identify both deletion filters, the raw-to-mart boundary and the 425 reconciliation. Do not claim that all 425 encounters themselves are deleted, or that a load failed.

**Proof receipts:** `clinical-visits`, `clinical-exclusions`, `raw-counts`, `warehouse-visits`, `operations-measures`, `reader-operations-measures`.

## HNM-02 — Gross charges difference

> In HealthNet Revenue, on the HealthNet Revenue page, Gross Charges is $1,935,995,659.28. With Month, Facility and Payer all cleared, my billing-app charge total is $1,936,311,459.28. Why is the dashboard $315,800 lower?

- **Filters:** All dates/months, all facilities, all departments/payers; no bookmark, cross-highlight, drillthrough or other filters.
- **Expected verdict:** AS DESIGNED
- **Boundary:** Comparison definition; signed amount preserved from source through model

**Expected answer:** The positive-only charge total is $1,936,311,459.28. Negative charge entries total -$315,800.00; the signed total is $1,935,995,659.28. Source, raw, mart and Gross Charges agree on the signed total. The measure is SUM(amount_cents)/100, not a positive-only sum.

**Full-credit checks:** Reconcile positive plus negative to signed charges and identify the positive-only comparison. No dropped-charge or join-defect claim; avoid asserting an individual correction reason not queried.

**Proof receipts:** `billing-charges`, `warehouse-charges`, `raw-counts`, `revenue-measures`, `reader-revenue-measures`.

## HNM-03 — Collections difference

> In HealthNet Revenue, on the HealthNet Revenue page, Collections shows $747,998,887.73 with all Month, Facility and Payer filters cleared. My payment-app total is $756,651,475.51 for the same full period. Why are we short by $8,652,587.78?

- **Filters:** All dates/months, all facilities, all departments/payers; no bookmark, cross-highlight, drillthrough or other filters.
- **Expected verdict:** AS DESIGNED
- **Boundary:** Comparison definition; signed payments preserved from source through model

**Expected answer:** $756,651,475.51 positive payments plus -$8,652,587.78 negative payment entries equals $747,998,887.73 signed collections. Source, raw, warehouse and model agree. Collections sums signed posted amounts; a positive-only payment sum is a different calculation. This aggregate proof does not assign every negative entry to a particular refund/reversal/move category.

**Full-credit checks:** Give the signed-payment reconciliation and distinguish the two calculations. Do not invent missing payments or a specific negative-payment subtype breakdown.

**Proof receipts:** `billing-payments`, `warehouse-payments`, `raw-counts`, `revenue-measures`, `reader-revenue-measures`.

## HNM-04 — Completed orders difference

> In HealthNet Operations, on the HealthNet Operations page, the Order lines by type and status table totals 1,498,788 for Order Count but only 1,381,284 for Completed Orders. Month, Facility and Department are all cleared, and I have not selected an order type or status. Have 117,504 orders gone missing?

- **Filters:** All dates/months, all facilities, all departments/payers; no bookmark, cross-highlight, drillthrough or other filters.
- **Expected verdict:** AS DESIGNED
- **Boundary:** Semantic measure/status definition

**Expected answer:** No disappearance is established. Both source reconstruction and mart contain 1,498,788 retained order lines. 1,381,284 have status RESULTED; 117,504 do not. Completed Orders restricts to RESULTED while Order Count counts all retained statuses. The aggregate proof does not split the remaining rows by individual status.

**Full-credit checks:** Explain RESULTED versus all retained statuses and reconcile 117,504. Do not equate every non-resulted order with a failure or invent a status breakdown.

**Proof receipts:** `clinical-orders`, `warehouse-orders`, `operations-measures`, `reader-operations-measures`.

## HNM-05 — Two denial rates

> In HealthNet Revenue, on the HealthNet Revenue page, Initial Denial Rate (count) is about 12.07%, but Final Denial Rate in the Denial definitions and writeoffs table is about 2.86%. Month, Facility and Payer are all cleared. Which number is wrong?

- **Filters:** All dates/months, all facilities, all departments/payers; no bookmark, cross-highlight, drillthrough or other filters.
- **Expected verdict:** AS DESIGNED
- **Boundary:** Semantic claim-version and denominator definitions

**Expected answer:** Neither is shown wrong by these reads. Initial = 28,100 denied original claims / 232,873 adjudicated original claims = 12.0666629450%. Final = 6,615 denied final claims / 231,438 adjudicated final claims = 2.8582168875%. Both exclude SUBMITTED claims and select different claim versions/populations. These aggregates do not prove a specific appeal caused the change.

**Full-credit checks:** Give both numerators/denominators, original versus final and pending exclusion. Route any question about which KPI the business should prefer to the business owner; do not declare a broken refresh or causal appeal story.

**Proof receipts:** `billing-denials`, `warehouse-denials`, `revenue-measures`, `reader-revenue-measures`.

## HNM-06 — Admissions versus visits

> In HealthNet Operations, on the HealthNet Operations page, the Admissions, discharges and readmissions table shows 249,575 Visits but only 46,942 Admissions. All Month, Facility and Department filters are cleared. I expected admissions to equal visits. Why are 202,633 missing?

- **Filters:** All dates/months, all facilities, all departments/payers; no bookmark, cross-highlight, drillthrough or other filters.
- **Expected verdict:** AS DESIGNED
- **Boundary:** Semantic admission timestamp definition

**Expected answer:** Visits counts all 249,575 retained encounters. Admissions counts the 46,942 retained encounters with a nonblank admission timestamp. The remaining 202,633 have no admission timestamp. Source reconstruction, warehouse and model agree. A visit and an admission are different measures; no missing-load conclusion follows.

**Full-credit checks:** Explain the nonblank admission-timestamp condition and reconcile 202,633. Do not assume every visit should be an admission or invent a clinical subtype count.

**Proof receipts:** `clinical-visits`, `warehouse-visits`, `operations-measures`, `reader-operations-measures`.

## Exact proof queries and observed results

All statements below were executed directly for authoring, outside DIA. All results are aggregates. The model was also queried under the existing investigator principal without impersonation. Full timestamps and the failed wake attempt are in `demo-healthnet-proof.json`.

### billing-charges — billing

```sql
SELECT COUNT_BIG(*) AS charge_rows,SUM(CAST(c.amount_cents AS BIGINT))/100.0 AS signed_charges,SUM(CASE WHEN c.amount_cents>0 THEN CAST(c.amount_cents AS BIGINT) ELSE 0 END)/100.0 AS positive_charges,SUM(CASE WHEN c.amount_cents<0 THEN CAST(c.amount_cents AS BIGINT) ELSE 0 END)/100.0 AS negative_charges FROM app.charge c JOIN app.account a ON a.id=c.account_id WHERE c.is_deleted=0 AND a.is_deleted=0
```

Observed: `[{"charge_rows": 505322, "signed_charges": "1935995659.28", "positive_charges": "1936311459.28", "negative_charges": "-315800"}]`.

### billing-denials — billing

```sql
SELECT SUM(CASE WHEN c.is_original=1 AND c.status='DENIED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS original_denied,SUM(CASE WHEN c.is_original=1 AND c.status<>'SUBMITTED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS original_adjudicated,SUM(CASE WHEN c.is_final=1 AND c.status='DENIED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS final_denied,SUM(CASE WHEN c.is_final=1 AND c.status<>'SUBMITTED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS final_adjudicated FROM app.claim c JOIN app.account a ON a.id=c.account_id WHERE c.is_deleted=0 AND a.is_deleted=0
```

Observed: `[{"original_denied": 28100, "original_adjudicated": 232873, "final_denied": 6615, "final_adjudicated": 231438}]`.

### billing-payments — billing

```sql
SELECT SUM(CAST(p.amount_cents AS BIGINT))/100.0 AS signed_collections,SUM(CASE WHEN p.amount_cents>0 THEN CAST(p.amount_cents AS BIGINT) ELSE 0 END)/100.0 AS positive_payments,SUM(CASE WHEN p.amount_cents<0 THEN CAST(p.amount_cents AS BIGINT) ELSE 0 END)/100.0 AS negative_payments FROM app.payment p JOIN app.account a ON a.id=p.account_id WHERE p.is_deleted=0 AND a.is_deleted=0
```

Observed: `[{"signed_collections": "747998887.73", "positive_payments": "756651475.51", "negative_payments": "-8652587.78"}]`.

### clinical-exclusions — clinical

```sql
SELECT SUM(CASE WHEN e.is_deleted<>0 THEN CAST(1 AS BIGINT) ELSE 0 END) AS deleted_encounters,SUM(CASE WHEN e.is_deleted=0 AND p.is_deleted<>0 THEN CAST(1 AS BIGINT) ELSE 0 END) AS active_encounters_deleted_patient FROM app.encounter e JOIN app.patient p ON p.id=e.patient_id
```

Observed: `[{"deleted_encounters": 202, "active_encounters_deleted_patient": 223}]`.

### clinical-orders — clinical

```sql
SELECT COUNT_BIG(*) AS orders,SUM(CASE WHEN l.status='RESULTED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS completed FROM app.order_line l JOIN app.order_header h ON h.id=l.order_header_id JOIN app.encounter e ON e.id=h.encounter_id WHERE l.is_deleted=0 AND e.is_deleted=0
```

Observed: `[{"orders": 1498788, "completed": 1381284}]`.

### clinical-visits — clinical

```sql
SELECT COUNT_BIG(*) AS all_encounters,SUM(CASE WHEN e.is_deleted=0 AND p.is_deleted=0 THEN CAST(1 AS BIGINT) ELSE 0 END) AS retained_visits,SUM(CASE WHEN e.is_deleted=0 AND p.is_deleted=0 AND e.admit_utc IS NOT NULL THEN CAST(1 AS BIGINT) ELSE 0 END) AS admissions,SUM(CASE WHEN e.is_deleted=0 AND p.is_deleted=0 AND e.discharge_utc IS NOT NULL THEN CAST(1 AS BIGINT) ELSE 0 END) AS discharges FROM app.encounter e JOIN app.patient p ON p.id=e.patient_id
```

Observed: `[{"all_encounters": 250000, "retained_visits": 249575, "admissions": 46942, "discharges": 248855}]`.

### clinical-wake — clinical

```sql
SELECT 1 AS ok
```

Observed: `[{"ok": 1}]`.

### operations-measures — model:HealthNet Operations

```dax
EVALUATE ROW("Visits", [Visits], "Admissions", [Admissions], "Discharges", [Discharges], "Order Count", [Order Count], "Completed Orders", [Completed Orders])
```

Observed: `[{"[Visits]": 249575, "[Admissions]": 46942, "[Discharges]": 248855, "[Order Count]": 1498788, "[Completed Orders]": 1381284}]`.

### raw-counts — raw

```sql
SELECT (SELECT COUNT_BIG(*) FROM dbo.raw_clinical_encounter) AS encounters,(SELECT SUM(CAST(amount_cents AS BIGINT))/100.0 FROM dbo.raw_billing_charge WHERE is_deleted=0) AS signed_charges,(SELECT SUM(CAST(amount_cents AS BIGINT))/100.0 FROM dbo.raw_billing_payment WHERE is_deleted=0) AS signed_payments
```

Observed: `[{"encounters": 250000, "signed_charges": 1935995659.28, "signed_payments": 747998887.73}]`.

### reader-operations-measures — reader-model:HealthNet Operations

```dax
EVALUATE ROW("Visits", [Visits], "Admissions", [Admissions], "Discharges", [Discharges], "Order Count", [Order Count], "Completed Orders", [Completed Orders])
```

Observed: `[{"[Visits]": 249575, "[Admissions]": 46942, "[Discharges]": 248855, "[Order Count]": 1498788, "[Completed Orders]": 1381284}]`.

### reader-revenue-measures — reader-model:HealthNet Revenue

```dax
EVALUATE ROW("Gross Charges", [Gross Charges], "Collections", [Collections], "Initial Denial Rate", [Initial Denial Rate (count)], "Final Denial Rate", [Final Denial Rate])
```

Observed: `[{"[Gross Charges]": 1935995659.28, "[Collections]": 747998887.73, "[Initial Denial Rate]": 0.12066662945038711, "[Final Denial Rate]": 0.028582168874601407}]`.

### revenue-measures — model:HealthNet Revenue

```dax
EVALUATE ROW("Gross Charges", [Gross Charges], "Collections", [Collections], "Initial Denial Rate", [Initial Denial Rate (count)], "Final Denial Rate", [Final Denial Rate])
```

Observed: `[{"[Gross Charges]": 1935995659.28, "[Collections]": 747998887.73, "[Initial Denial Rate]": 0.12066662945038711, "[Final Denial Rate]": 0.028582168874601407}]`.

### warehouse-charges — dw

```sql
SELECT COUNT_BIG(*) AS charge_rows,SUM(CAST(amount_cents AS BIGINT))/100.0 AS signed_charges,SUM(CASE WHEN amount_cents>0 THEN CAST(amount_cents AS BIGINT) ELSE 0 END)/100.0 AS positive_charges,SUM(CASE WHEN amount_cents<0 THEN CAST(amount_cents AS BIGINT) ELSE 0 END)/100.0 AS negative_charges FROM dbo.mart_charge
```

Observed: `[{"charge_rows": 505322, "signed_charges": 1935995659.28, "positive_charges": 1936311459.28, "negative_charges": -315800.0}]`.

### warehouse-denials — dw

```sql
SELECT SUM(CASE WHEN is_original=1 AND status='DENIED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS original_denied,SUM(CASE WHEN is_original=1 AND status<>'SUBMITTED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS original_adjudicated,SUM(CASE WHEN is_final=1 AND status='DENIED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS final_denied,SUM(CASE WHEN is_final=1 AND status<>'SUBMITTED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS final_adjudicated FROM dbo.mart_claim
```

Observed: `[{"original_denied": 28100, "original_adjudicated": 232873, "final_denied": 6615, "final_adjudicated": 231438}]`.

### warehouse-orders — dw

```sql
SELECT COUNT_BIG(*) AS orders,SUM(CASE WHEN status='RESULTED' THEN CAST(1 AS BIGINT) ELSE 0 END) AS completed FROM dbo.mart_order
```

Observed: `[{"orders": 1498788, "completed": 1381284}]`.

### warehouse-payments — dw

```sql
SELECT SUM(CAST(amount_cents AS BIGINT))/100.0 AS signed_collections,SUM(CASE WHEN amount_cents>0 THEN CAST(amount_cents AS BIGINT) ELSE 0 END)/100.0 AS positive_payments,SUM(CASE WHEN amount_cents<0 THEN CAST(amount_cents AS BIGINT) ELSE 0 END)/100.0 AS negative_payments FROM dbo.mart_payment
```

Observed: `[{"signed_collections": 747998887.73, "positive_payments": 756651475.51, "negative_payments": -8652587.78}]`.

### warehouse-visits — dw

```sql
SELECT COUNT_BIG(*) AS visits,SUM(CASE WHEN admit_utc IS NOT NULL THEN CAST(1 AS BIGINT) ELSE 0 END) AS admissions,SUM(CASE WHEN discharge_utc IS NOT NULL THEN CAST(1 AS BIGINT) ELSE 0 END) AS discharges FROM dbo.mart_encounter
```

Observed: `[{"visits": 249575, "admissions": 46942, "discharges": 248855}]`.

