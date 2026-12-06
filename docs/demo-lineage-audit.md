# Demo lineage audit

2026-12-01. All 27 saved completed investigations (four qualified examples plus today's attempts). Read-only local captured metadata; no new estate/model calls. Generated before display graph construction. Retained edges prove declared dependencies, not execution freshness.

The quantity path contains visual -> Handled Quantity -> Activity -> movement_values -> notebook step -> Silver movements/rates -> Bronze. The independent source read does not itself prove a Bronze/source dependency. Application-load and HealthNet paths have their own native binding/SQL-code edges. Missing links below remain not traced; equal totals are not lineage.

## Saved run 0473659fd52241879b4402364d541eca

| From | To | Link | Source |
|---|---|---|---|
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | COLUMN units | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 094d865e6aeb4efa821edc3096725ccc

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 0a42e4e459d042b8a4cb813019cd7cb4

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 344e73c0caf74e9fba146096e232bf09

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 53207535926e45c4807126761eec530f

| From | To | Link | Source |
|---|---|---|---|
| COPY_ACTIVITY copy_account | TABLE app.account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| TABLE mart_payment | TABLE dbo.mart_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_billing_payment | COPY_ACTIVITY copy_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.core_payer_plan_history | PROCEDURE dbo.sp_core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| VISUAL Collections | MEASURE Collections | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/d47bb5e2-608f-4294-85cd-8fb0ade7a5d4/part/definition%2Fpages%2F6b9a38b13db8504d9590%2Fvisuals%2Fdbd86cdffc5d5db0b174%2Fvisual.json |
| MEASURE Collections | COLUMN amount_cents | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |
| COPY_ACTIVITY copy_payment | TABLE app.payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COLUMN amount_cents | COLUMN amount_cents | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.mart_payment | PROCEDURE dbo.sp_mart_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.raw_billing_account | COPY_ACTIVITY copy_account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_account | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_core_payer_plan_history | TABLE dbo.ref_payer_group_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| MEASURE Collections | TABLE mart_payment | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |

Estate-config/admitted connections: HealthNet Revenue, hn_billing, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: No retained upstream dependency is declared for this object..

## Saved run 5572de59f3044c06aa2e782a7091b66e

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 61349a920d75427790695f492fad9bb7

| From | To | Link | Source |
|---|---|---|---|
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | COLUMN units | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 688355ae31054cc6874fad7bd8b61ac7

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 6a1497db404540938dc99f570d9d7cc7

| From | To | Link | Source |
|---|---|---|---|
| COPY_ACTIVITY copy_account | TABLE app.account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| TABLE mart_payment | TABLE dbo.mart_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_billing_payment | COPY_ACTIVITY copy_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.core_payer_plan_history | PROCEDURE dbo.sp_core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| VISUAL Collections | MEASURE Collections | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/d47bb5e2-608f-4294-85cd-8fb0ade7a5d4/part/definition%2Fpages%2F6b9a38b13db8504d9590%2Fvisuals%2Fdbd86cdffc5d5db0b174%2Fvisual.json |
| MEASURE Collections | COLUMN amount_cents | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |
| COPY_ACTIVITY copy_payment | TABLE app.payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COLUMN amount_cents | COLUMN amount_cents | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.mart_payment | PROCEDURE dbo.sp_mart_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.raw_billing_account | COPY_ACTIVITY copy_account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_account | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_core_payer_plan_history | TABLE dbo.ref_payer_group_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| MEASURE Collections | TABLE mart_payment | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |

Estate-config/admitted connections: HealthNet Revenue, hn_billing, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: No retained upstream dependency is declared for this object..

## Saved run 74571afd66ef4415b0f1cf1c995b6601

| From | To | Link | Source |
|---|---|---|---|
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | COLUMN units | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 7d39a4d63b6142ef8ee2fdd8c1250ba0

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run 855dce2f2af84646bdd7c16978980542

| From | To | Link | Source |
|---|---|---|---|
| MEASURE 30-day Readmission % | COLUMN readmission_of | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| TABLE mart_encounter | BOUNDARY DirectLake bridge unresolved: expression is not a supported literal Sql.Database source. | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| MEASURE 30-day Readmission % | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| TABLE dbo.core_provider_department_history | PROCEDURE dbo.sp_core_provider_department_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_provider_department_history.sql |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_core_provider_department_history | TABLE dbo.ref_department_mapping | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_provider_department_history.sql |
| MEASURE Discharges | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| MEASURE Admissions | COLUMN admit_utc | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.core_provider_department_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| COLUMN readmission_of | COLUMN readmission_of | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| MEASURE 30-day Readmission % | COLUMN admit_utc | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| MEASURE Discharges | COLUMN discharge_utc | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| VISUAL Admissions, discharges and readmissions | MEASURE Discharges | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| VISUAL Admissions, discharges and readmissions | MEASURE Admissions | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| MEASURE Admissions | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| MEASURE Visits | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| COPY_ACTIVITY copy_department | TABLE app.department | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.raw_clinical_department | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| VISUAL Admissions, discharges and readmissions | MEASURE Visits | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| VISUAL Admissions, discharges and readmissions | MEASURE 30-day Readmission % | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_clinical_department | COPY_ACTIVITY copy_department | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.mart_encounter | PROCEDURE dbo.sp_mart_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| TABLE mart_encounter | TABLE dbo.mart_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| COLUMN admit_utc | COLUMN admit_utc | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| PROCEDURE dbo.sp_stg_patient | TABLE dbo.stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_stg_patient.sql |
| TABLE dbo.stg_patient | PROCEDURE dbo.sp_stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_stg_patient.sql |
| COLUMN discharge_utc | COLUMN discharge_utc | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |

Estate-config/admitted connections: HealthNet Operations, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: DirectLake bridge unresolved: expression is not a supported literal Sql.Database source.; No retained upstream dependency is declared for this object..

## Saved run ac6e9d0839e14482a72ced177dcca26b

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | COLUMN units | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| REPORT Application Load Support | PAGE Application Movements | CONTAINS | not recorded |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | not recorded |
| TABLE Movements | MEASURE Movement Units | CONTAINS | not recorded |
| PAGE Application Movements | VISUAL Movement Units | CONTAINS | not recorded |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | not recorded |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | not recorded |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | not recorded |
| PAGE Application Movements | VISUAL Movement records | CONTAINS | not recorded |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run aec5867db750412da53a6f0ce704e979

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run bb58e60c4d854292a95b6c53eb3c18dc

| From | To | Link | Source |
|---|---|---|---|
| COPY_ACTIVITY copy_account | TABLE app.account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| TABLE mart_payment | TABLE dbo.mart_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_billing_payment | COPY_ACTIVITY copy_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.core_payer_plan_history | PROCEDURE dbo.sp_core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| VISUAL Collections | MEASURE Collections | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/d47bb5e2-608f-4294-85cd-8fb0ade7a5d4/part/definition%2Fpages%2F6b9a38b13db8504d9590%2Fvisuals%2Fdbd86cdffc5d5db0b174%2Fvisual.json |
| MEASURE Collections | COLUMN amount_cents | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |
| COPY_ACTIVITY copy_payment | TABLE app.payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COLUMN amount_cents | COLUMN amount_cents | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.mart_payment | PROCEDURE dbo.sp_mart_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.raw_billing_account | COPY_ACTIVITY copy_account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_account | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_core_payer_plan_history | TABLE dbo.ref_payer_group_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| MEASURE Collections | TABLE mart_payment | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |

Estate-config/admitted connections: HealthNet Revenue, hn_billing, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: No retained upstream dependency is declared for this object..

## Saved run bd214970ed6f4d1da6218eab79b14fad

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | COLUMN units | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| REPORT Application Load Support | PAGE Application Movements | CONTAINS | not recorded |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | not recorded |
| TABLE Movements | MEASURE Movement Units | CONTAINS | not recorded |
| PAGE Application Movements | VISUAL Movement Units | CONTAINS | not recorded |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | not recorded |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | not recorded |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | not recorded |
| PAGE Application Movements | VISUAL Movement records | CONTAINS | not recorded |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run bed7c2fcfabd4fcd879fc4dcfcac2188

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run bf062b941f374bdd851763925dee264f

| From | To | Link | Source |
|---|---|---|---|
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| TABLE dbo.core_provider_department_history | PROCEDURE dbo.sp_core_provider_department_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_provider_department_history.sql |
| VISUAL Unique Patients | MEASURE Unique Patients | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/48b38369-2aac-427c-9c4b-a184fb464808/part/definition%2Fpages%2F4cdc0a1d8c82557f987c%2Fvisuals%2Fb31c0c780d7e53459cdd%2Fvisual.json |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| COLUMN mpi_patient_id | COLUMN mpi_patient_id | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/0ef2b1a3-c6b7-4623-b962-39fe12c84d06/part/model.bim |
| PROCEDURE dbo.sp_core_provider_department_history | TABLE dbo.ref_department_mapping | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_provider_department_history.sql |
| TABLE mart_encounter | TABLE dbo.mart_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/0ef2b1a3-c6b7-4623-b962-39fe12c84d06/part/model.bim |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.core_provider_department_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| MEASURE Unique Patients | COLUMN mpi_patient_id | COMPUTED_FROM | healthnet-native-metadata:a3b515396c7198cf2e08564ff35e481a68cad09f93023917f495e92940c12098 |
| MEASURE Unique Patients | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:a3b515396c7198cf2e08564ff35e481a68cad09f93023917f495e92940c12098 |
| COPY_ACTIVITY copy_department | TABLE app.department | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.raw_clinical_department | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_clinical_department | COPY_ACTIVITY copy_department | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.mart_encounter | PROCEDURE dbo.sp_mart_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| PROCEDURE dbo.sp_stg_patient | TABLE dbo.stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_stg_patient.sql |
| TABLE dbo.stg_patient | PROCEDURE dbo.sp_stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_stg_patient.sql |

Estate-config/admitted connections: HealthNet Productivity, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: No retained upstream dependency is declared for this object..

## Saved run bf903ffce11b4680ac95dc71da1a25b0

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run c525cdcebec542bf93edf9ed4c71a01e

| From | To | Link | Source |
|---|---|---|---|
| MEASURE 30-day Readmission % | COLUMN readmission_of | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| TABLE mart_encounter | BOUNDARY DirectLake bridge unresolved: expression is not a supported literal Sql.Database source. | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| MEASURE 30-day Readmission % | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| TABLE dbo.core_provider_department_history | PROCEDURE dbo.sp_core_provider_department_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_provider_department_history.sql |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_core_provider_department_history | TABLE dbo.ref_department_mapping | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_provider_department_history.sql |
| MEASURE Discharges | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| MEASURE Admissions | COLUMN admit_utc | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.core_provider_department_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| COLUMN readmission_of | COLUMN readmission_of | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| MEASURE 30-day Readmission % | COLUMN admit_utc | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| MEASURE Discharges | COLUMN discharge_utc | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| VISUAL Admissions, discharges and readmissions | MEASURE Discharges | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| VISUAL Admissions, discharges and readmissions | MEASURE Admissions | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| MEASURE Admissions | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| MEASURE Visits | TABLE mart_encounter | COMPUTED_FROM | healthnet-native-metadata:143fc962e05fcf9105d90ea4fa56aba334a1d44fa5c1f92d6188b8cfb5b488f6 |
| COPY_ACTIVITY copy_department | TABLE app.department | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| PROCEDURE dbo.sp_mart_encounter | TABLE dbo.raw_clinical_department | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| VISUAL Admissions, discharges and readmissions | MEASURE Visits | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| VISUAL Admissions, discharges and readmissions | MEASURE 30-day Readmission % | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/da276dc2-b133-40a9-8da4-fde9f9980545/part/definition%2Fpages%2F3fc0ec376e0750eeb84d%2Fvisuals%2F0e53e8d84f1c57a3b03a%2Fvisual.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_clinical_department | COPY_ACTIVITY copy_department | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.mart_encounter | PROCEDURE dbo.sp_mart_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_encounter.sql |
| TABLE mart_encounter | TABLE dbo.mart_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| COLUMN admit_utc | COLUMN admit_utc | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |
| PROCEDURE dbo.sp_stg_patient | TABLE dbo.stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_stg_patient.sql |
| TABLE dbo.stg_patient | PROCEDURE dbo.sp_stg_patient | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_stg_patient.sql |
| COLUMN discharge_utc | COLUMN discharge_utc | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/85e662ed-c4e6-41fb-9e43-be0c5a6aeeae/part/model.bim |

Estate-config/admitted connections: HealthNet Operations, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: DirectLake bridge unresolved: expression is not a supported literal Sql.Database source.; No retained upstream dependency is declared for this object..

## Saved run cabfdf0da3c6416ca8b73a108348687c

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run d91903b16ac44785b77efb0b2c8621cb

| From | To | Link | Source |
|---|---|---|---|
| COPY_ACTIVITY copy_account | TABLE app.account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| TABLE mart_payment | TABLE dbo.mart_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_billing_payment | COPY_ACTIVITY copy_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.core_payer_plan_history | PROCEDURE dbo.sp_core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| VISUAL Collections | MEASURE Collections | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/d47bb5e2-608f-4294-85cd-8fb0ade7a5d4/part/definition%2Fpages%2F6b9a38b13db8504d9590%2Fvisuals%2Fdbd86cdffc5d5db0b174%2Fvisual.json |
| MEASURE Collections | COLUMN amount_cents | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |
| COPY_ACTIVITY copy_payment | TABLE app.payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COLUMN amount_cents | COLUMN amount_cents | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.mart_payment | PROCEDURE dbo.sp_mart_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.raw_billing_account | COPY_ACTIVITY copy_account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_account | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_core_payer_plan_history | TABLE dbo.ref_payer_group_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| MEASURE Collections | TABLE mart_payment | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |

Estate-config/admitted connections: HealthNet Revenue, hn_billing, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: No retained upstream dependency is declared for this object..

## Saved run da673a83194f44ce8f154dba9d4b476a

| From | To | Link | Source |
|---|---|---|---|
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement Units | MEASURE Movement Units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | COLUMN units | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| MEASURE Movement Units | TABLE Movements | COMPUTED_FROM | d06d2b3daefe976c10cbcbf1f2e3e207c8256f81621d3e73ceedf036b04cc58a |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run e0b8a51e3c5a43babb6700e97dabc9e0

| From | To | Link | Source |
|---|---|---|---|
| COPY_ACTIVITY copy_account | TABLE app.account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| TABLE mart_payment | TABLE dbo.mart_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| TABLE dbo.raw_clinical_encounter | COPY_ACTIVITY copy_encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| TABLE dbo.raw_billing_payment | COPY_ACTIVITY copy_payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_clinical_encounter | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.core_payer_plan_history | PROCEDURE dbo.sp_core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| VISUAL Collections | MEASURE Collections | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/d47bb5e2-608f-4294-85cd-8fb0ade7a5d4/part/definition%2Fpages%2F6b9a38b13db8504d9590%2Fvisuals%2Fdbd86cdffc5d5db0b174%2Fvisual.json |
| MEASURE Collections | COLUMN amount_cents | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |
| COPY_ACTIVITY copy_payment | TABLE app.payment | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COLUMN amount_cents | COLUMN amount_cents | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/df6e3f67-deb6-4cb8-b15a-353176931679/part/model.bim |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.core_payer_plan_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.mart_payment | PROCEDURE dbo.sp_mart_payment | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| TABLE dbo.raw_billing_account | COPY_ACTIVITY copy_account | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/006744b8-2e01-4a39-b46b-6066330dfe1b/part/pipeline-content.json |
| COPY_ACTIVITY copy_encounter | TABLE app.encounter | COMPUTED_FROM | fabric://d237966c-b0b6-4123-bc89-e69643f4bf1f/db94b75c-7898-4cc8-94d3-33356b834948/part/pipeline-content.json |
| PROCEDURE dbo.sp_mart_payment | TABLE dbo.raw_billing_account | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_mart_payment.sql |
| PROCEDURE dbo.sp_core_payer_plan_history | TABLE dbo.ref_payer_group_history | COMPUTED_FROM | sql://i4iptx6c5nlundn6llzsrvlxqa-nsldpuvwwarudpej42leh5f7d4.datawarehouse.fabric.microsoft.com/hn_dw/part/dbo.sp_core_payer_plan_history.sql |
| MEASURE Collections | TABLE mart_payment | COMPUTED_FROM | healthnet-native-metadata:1961448c8769ddca85eaf2baf98e69ad554f1972ea7711561826447ea7dcbc38 |

Estate-config/admitted connections: HealthNet Revenue, hn_billing, hn_dw, hn_raw, hn_clinical.
Missing/current collection warnings: No retained upstream dependency is declared for this object..

## Saved run e43d3c5fe77e423bb3f63f00738e6549

| From | To | Link | Source |
|---|---|---|---|
| VISUAL Movement records | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COLUMN warehouse_id | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN warehouse_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| COLUMN product_id | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| VISUAL Movement records | COLUMN product_id | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/598e4fff-47c2-4991-90e5-269c0aa7c1ef/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2Fround23records%2Fvisual.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE Movements | TABLE dbo.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/0c89889c-6fe6-49ab-91e9-4b00a51070e6/part/model.bim |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| TABLE dbo.stock_movements_round_two_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| QUERY_STEP Explicit copy mapping | TABLE app.stock_movements_round_two_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | QUERY_STEP Explicit copy mapping | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE investigation_round_two_history_probe_20261003 | COPY_ACTIVITY e8fc7b29-f267-4696-8ab2-4fdd4f78b5b9 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/57e128c3-6ba0-4aaf-9464-81164ecdc782/part/copyjob-content.json |
| PIPELINE round_two_application_load_audited_20261003 | PIPELINE investigation_round_two_history_probe_20261003 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/b4871498-bd35-45be-916c-9a642568012c/part/pipeline-content.json |

Estate-config/admitted connections: Application load fixture 20261003, ordersops, round_two_bronze_20261003.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run f87c05123d5544c88bc50e240e61ae6b

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.

## Saved run fb7b88419b044d02b18a081cc30417df

| From | To | Link | Source |
|---|---|---|---|
| TABLE stock_movements_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| MEASURE Handled Quantity | COLUMN units | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| MEASURE Handled Quantity | TABLE Activity | COMPUTED_FROM | bc75062eae786c519c424e3e62736df988140a422b70d536a6c8b620bd1e30bf |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE product_rates_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | COLUMN units | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| VISUAL Movement Units | MEASURE Handled Quantity | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/692f3ead-d1d1-4f7f-984b-51e54f3e7497/part/definition%2Fpages%2F688de76fce97549d9756%2Fvisuals%2F25189fcc5fe05539b3b6%2Fvisual.json |
| TABLE product_rates_e1b8e1 | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| QUERY_STEP Declared notebook write | TABLE stock_movements_e1b8e1 | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| COLUMN units | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |
| TABLE Activity | TABLE movement_values | COMPUTED_FROM | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/3484a2bc-98c5-4cef-be5c-a6215484075e/part/model.bim |
| TABLE movement_values | QUERY_STEP Declared notebook write | DERIVED_IN_STEP | fabric://149f8d99-1c66-4a0a-9624-759be002bb60/7ccafe59-0460-4c8a-a691-bfdfa75a2b25/part/notebook-content.py |

Estate-config/admitted connections: warehouse_silver_e1b8e1, Warehouse Operations e1b8e1, warehouse_gold_e1b8e1, warehouse_bronze_e1b8e1, ordersops.
Missing/current collection warnings: No retained upstream dependency is declared for this object.; Owner definition refresh unavailable: MetadataUnavailable; Owner definition refresh unavailable: RuntimeError.
