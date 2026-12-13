# DIA architecture facts for a presentation

Audit date: 2 December 2026. Audited source: `demo-cloud`, commit `dc97e7784c3dc016b19ba20f7e9e10de763b524e`, plus the local demo manifest, its referenced run specifications and saved native definitions. This document is published on `demo-kit`.

Scope: static reading of code and configuration only. No ticket, test suite, model call, estate query or live cloud inspection was run for this document. “Configured” does not mean independently verified in the running deployment. Anything not established by these sources is **unverified**. Saved native definitions establish their captured version, not today's live contents.

## 1. What happens to a ticket

The browser talks to the demo web application; the web application launches the existing guided-investigation worker. It does not implement a second investigation engine. Replay renders recorded events/results without starting an investigation or calling an AI provider.

The local demo manifest pins the worker to:

`ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:a38bbe90efc6a0f07a462122017613e1897a17429ab4455b8867486bb1a9bebc`

The referenced Practice and HealthNet specifications configure Anthropic **`claude-opus-5-5`** for INTAKE, INVESTIGATOR, SCREENSHOT, EVALUATOR and SUMMARY. That is the literal configured identifier, not an independently checked provider model listing. Intake and investigator cascades are disabled in those specifications. A configured SUMMARY route does not mean every ticket makes a separate summary call.

| Step | Code or AI? | Inputs, outputs and code's responsibility |
|---|---|---|
| Authentication and submission | Code only | Validate the signed-in tenant/user, host and origin; accept ticket text and optional screenshot; record the investigation and prepare its input descriptor. Provider credentials remain server-side. |
| Portal report/page/visual clarification | Code only | Match ticket words against catalog names and containment. Ask for an explicit selection when unresolved. Choices come from real catalog candidates. The response is appended as a confirmed selection, not an answer to the business question. |
| Intake extraction | Code + AI when invoked | Opus receives the ticket and admitted candidate/metadata context. It returns structured interpretation/selection rather than executable authority. Code validates the structure, target constraints and supplied filters/comparison. Some prepared examples use saved intake, so there is no universal intake-call count. |
| Screenshot interpretation | Code + AI, optional | Opus receives the admitted screenshot and grounding context. The worker verifies the pinned screenshot hash and enforces a 1 MiB file bound on this path. Structured screenshot findings feed target selection; they do not replace estate evidence. |
| Target/path setup | Code, with AI-assisted selection | Catalog objects, explicit user choices, native bindings and upstream dependencies determine the available path. Candidate reads can help disambiguate. Code controls which tools and objects are available. |
| Investigation loop | Code + AI | Opus receives instructions, scoped catalog/schema/triage context, definition references and accumulated evidence. It proposes a tool action or a structured finding. Code validates and dispatches the action, records the result, updates the case and calls the model again as needed. |
| Definitions | Code retrieval; AI interpretation | Report/model definitions, DAX expressions and notebook/pipeline text can be returned to the model as evidence. The model-facing representation can use references and reversible aliases; `get_evidence` retrieves retained bodies. Native code is evidence, not an instruction to execute it. |
| Queries | AI proposal; code enforcement/execution | The model can propose aggregate queries or bounded record/breakdown queries. SQL/DAX compilation, object binding, read-only checks, gateway policy, budget admission and execution are code. Query values, columns, errors and evidence references return to the case/model. |
| Proof and delivery checks | Code + AI | Code checks contracts, known evidence references and other enabled checks. The separate Opus evaluator receives the question, draft and evidence/definitions and returns structured findings. The configured slim evaluator can block an answer that does not answer the exact question; wording/completeness/unsupported-claim review is not equivalent to the deterministic read-only boundary. Behavior also depends on enabled flags. |
| Delivery repair | Code + AI when needed | A bounded repair call receives the rejected draft, reason and saved evidence, and must return structured `repair_delivery`. It is instructed not to invent facts. Code revalidates the target, contract and evidence IDs. This is additional paid reasoning, not merely HTML formatting. |
| Final delivery | Code + AI-authored content | The structured finding contains verdict, explanation, evidence, undecided facts and routing. Code persists it; the UI projects captured fields into the answer, number trail, activity and developer handoff. UI templates do not make new AI calls. |
| Ask-back during investigation | Code-managed pause around an engine question | The question/options come from the grounded case. The worker publishes a question and polls the reply mailbox. A reply resumes the same case. After 1,800 seconds without a reply, the helper selects the first recorded candidate and emits an explicit assumption; with no choices it returns no answer. This timeout behavior must not be described as a confirmed user choice. |

**Example-specific configuration exists:** the cloud launcher compares ticket text with qualified example text and selects its corresponding prepared blueprint; saved intake can bypass portal clarification for such examples. This is preset routing, not a hardcoded final finding. It would be inaccurate to claim that the demo has no ticket-specific configuration whatsoever.

### How much data reaches a model?

The query proposal row budget is **250**, with an extra row requested as an overflow sentinel: SQL can contain `TOP 251`, and DAX is wrapped with `TOPN(251, ...)`. This bounds returned rows, not the number of underlying records an aggregate scans. `SUM` over a million qualifying records can still return one row.

Both aggregates and individual records/breakdowns are supported. There is no “aggregates only” guarantee. Evidence presentation can compact repeated keys and alias identifiers without changing values; full bounded evidence can be fetched. The UI's five-row preview is not the AI's row limit. An unconditional end-to-end 250-row limit for every metadata/definition tool is **unverified**; the SQL/DAX query compiler limits should not be generalized to all tools.

The investigation prompt uses `prompt_scope.project`, admitted paths, triage and definition references. This does not prove every historical demo call contained only the ideal minimal scope. Actual prompt sizes and scoping effectiveness require capture inspection and are **unverified** in this audit.

Sources: `scripts/demo_cloud_installation.py`, `scripts/cloud_guided_investigator.py`, `scripts/investigator/{demo_conversation,demo_pause,guided_investigator_installation,ai_investigation,delivery_evaluator,model_case_presentation,prompt_scope,proposal_limits}.py`.

## 2. Secrets and information boundaries

Secrets are resolved by server-side adapters, not passed as model tool arguments or browser configuration. The configured vault is **`kv-dia-d5dd7d65`**. References include `anthropic-api-key`, `openai-api-key`, `dia-api-token` and the separate web authentication secret `demo-web-entra-client-secret`. A secret name/version is not its value.

The worker's managed identity obtains provider credentials through the configured Key Vault reference and obtains tokens/federated estate credentials in connector code. The web identity has a separately recorded grant to its authentication secret. PostgreSQL connections use managed-identity tokens and TLS verification. Provider keys/tokens belong in transport authentication, not the prompt or evidence body.

The recording code excludes HTTP headers/client credentials and checks for known credential values and recognizable secret patterns. This is a defensive check, **not proof that arbitrary user text, screenshots or native definitions can never contain sensitive information**.

Presentation claims to avoid:

- **“No identities or connection information reaches AI.”** Unverified. Catalog/security evidence can contain names, identifiers and endpoint/object addresses. Those are different from secret credentials.
- **“No full tables ever reach AI.”** Not guaranteed: a small table fits the row bound, and a notebook definition can contain inline seed data. The practice build notebook does contain synthetic seed rows.
- **“Only metadata leaves Azure.”** False for live AI reasoning: admitted query results, ticket text and potentially screenshots/definition excerpts also go to the provider.
- **“All PII is automatically removed.”** Unverified. No universal PII exclusion can be established from the inspected boundaries.

DIA's estate operations are read-only. It necessarily writes its own platform state, usage ledger, ticket inputs, replies and captures; “DIA never writes anything” would be inaccurate.

Sources: `scripts/investigator/planner_recording.py`, `adapters/{reasoning_anthropic,reasoning_openai,demo_cloud_database}.py`, `config/estates/practice-fixture.json`.

## 3. One query, end to end

1. **Propose:** the investigator model submits a structured SQL/DAX tool request with its target and requested scope.
2. **Compile and bind:** code parses the query, resolves referenced objects/columns against admitted assets and rejects unsupported forms. SQL uses an AST and allowlists, rather than trusting the model's description of the query as read-only. The SQL compiler limits joins/select complexity, parameterizes values and applies the result cap. Supported safe functions include `RIGHT` and other approved string functions.
3. **Enforce policy:** the gateway checks the requested identity, operation, destination/object scope and budget. Read-only queries do not authorize DDL, DML or procedure execution. Metadata reads have an explicitly supported route; “metadata” does not grant arbitrary execution.
4. **Authenticate and execute:** the native connector chooses the configured SQL/Fabric/semantic-model route and obtains credentials server-side. The AI does not choose a new credential. Timeouts are connector/deadline controlled; the XMLA adapter accepts a query timeout of 1–90 seconds and bounds its helper process to that timeout plus 30 seconds. A single universal SQL timeout for every deployed route is **unverified** here.
5. **Retain evidence:** the executed query, target, result/error and supporting metadata are retained in the case/capture system with evidence IDs. Native definitions can also be stored in the snapshots sink. IDs bind later citations to retained evidence; an ID alone does not establish a business conclusion.
6. **Return to reasoning:** the model receives the bounded result or error and an evidence reference, with fuller retained evidence available through the evidence tool. Code validates references in the eventual finding. The UI displays a projection of the same retained evidence.

Sources: `scripts/investigator/{query_sql,query_dax,ai_investigation}.py`, `scripts/investigator/adapters/xmla_query.py`, `scripts/cloud_guided_investigator.py`.

## 4. Today's typical ticket numbers

| Requested measurement | Finding under this audit's restrictions |
|---|---|
| AI calls per ticket | **Unverified** — requires today's saved usage/captures. |
| Input/output tokens, including cached input | **Unverified** — cannot infer from configured model or query count. |
| Executed queries | **Unverified** — varies by path and retries. |
| End-to-end time | **Unverified** — includes startup, waiting, reads, reasoning and publication. |
| Actual cost | **Unverified** — no ledger or provider usage was read. |

No “typical” measured numbers are invented. Configuration is not measurement: the estate config declares a $3 per-ticket model limit and 100 requests per ticket, while the referenced prepared specifications contain `max_requests: 40`. Different layers of admission exist; these must not be presented as today's actual usage or as one interchangeable limit. Replay makes no new model call, although rendering a saved live run can display that original run's historical cost.

## 5. Cloud architecture recorded in configuration

**Live deployment/effective permissions are unverified:** this section describes the deployment receipt and code, without contacting Azure or Microsoft Fabric.

| Component | Recorded configuration / boundary |
|---|---|
| Web application | Azure Container App **`dia-demo-web`**, in `rg-dia-platform`, public HTTPS hostname `dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io`. Recorded web image digest `298f32ef7652fd1c99b3d4b5b5317c01e018164d75a819ec68b8118c7f96033e`. Python web container listens on 8080 as UID 10001. |
| Worker | **`job-dia-worker`**, launched through the existing harness and a digest-pinned image. It reads prepared input and publishes capture/result events. Current CPU, memory, execution timeout and actual running revision are **unverified** by this audit. |
| Other jobs | Estate config names **`job-dia-graph-scan`** and **`job-dia-collectors`**. The web checks competing graph executions; that is not permission to start/stop that job. Current schedules are **unverified**. |
| Web identity | **`id-dia-demo-web`**, principal `494c1d97-04de-47f9-a24c-7fd54ee9e06f`; separate from the worker and estate investigator. Worker-launch role is scoped to `job-dia-worker`. Exact full launcher action list is **unverified** in this report. Additional graph-job permission is `Microsoft.App/jobs/executions/read`, scoped only to `job-dia-graph-scan`. |
| Web blob access | Storage **`diaplatformd5dd7d65`**, container **`captures`**. Input Creator is scoped/conditioned to `demo-kit/inputs/*`, using `blobs/add/action` with `Blob.Write.WithTagHeaders`; the intended boundary is new inputs, no overwrite/delete. Capture Reader is conditioned to `demo-kit/runner/*`, including the list-prefix condition. Effective live enforcement is **unverified**. |
| Web Key Vault access | Recorded **Key Vault Secrets User** grant on the single `demo-web-entra-client-secret` resource, not a claimed grant to all estate/provider secrets. |
| Worker identity | Managed-identity client `4a0140cc-f1b5-4b08-852d-8fcab6c130e8`, principal `21e3405b-57e9-4581-834e-971b465f80ec`. Its secret references use platform tenant `aeb4d0a9-e637-4a7e-8efc-63cf0c3827df`. Complete live Azure role assignments are **unverified**. |
| Estate identities | Config separates `source-reader` in the platform tenant from `investigator-reader` in Fabric tenant `dff91047-ebc2-4657-8dbe-5af328d57780`. Intended Fabric access is read-only/Viewer plus model Build where granted. Exact current workspace, item, RLS and SQL grants are **unverified**; Build is not a substitute for checking RLS or a working query route. |
| PostgreSQL | **`pg-dia-d5dd7d65.postgres.database.azure.com`**, database **`investigator`**. `dia_state` holds shared accounts/reservations/usage/documents; `dia_web` holds web application state, including `investigations` and `run_control`. |
| Worker PostgreSQL grants | Grant script gives CONNECT, USAGE on `dia_state`, SELECT on named state tables, INSERT/UPDATE on documents/reservations/usage, UPDATE of `state_accounts.violated` only, and INSERT on named read-batch/allocation/acknowledgment tables. It is not a database-owner grant. |
| Reply mailbox | Web may execute `dia_web.send_worker_reply(text,text)`. The restricted security-definer function writes only the reply namespace in `dia_state.state_documents`, validates key/body, accepts an identical existing reply and refuses replacing it. PUBLIC execute is revoked. No general ledger-write permission follows from this function. |
| Storage beyond web scope | Worker configuration references **`snapshots`** for retained definitions as well as capture storage. Complete container inventory, lifecycle policies and worker role scopes are **unverified**. |
| Sign-in | Entra application **`dia-demo-web`**, app ID `222a5627-5b53-49d3-a28b-fdf7fbf0b87f`; Microsoft sign-in via `/.auth/login/aad`. Code enforces allow-list, host and same-origin checks. Recorded initial user is **leelamounika14@gmail.com**; current effective membership is **unverified**. |
| Cost controls | Recorded Azure budget **`dia-demo-web-10`** alerts the owner at $10. An Azure budget alert is not a spending shutdown. Model/request admission is implemented separately by the runner/ledger. |

**Network crossings:** browser ↔ Azure web; web ↔ Azure management/Blob/PostgreSQL/Entra; worker ↔ Key Vault/Blob/PostgreSQL/Entra, Azure SQL and Fabric/Power BI; worker ↔ **`https://api.anthropic.com/v1/messages`** for configured live reasoning. Count-token requests can use `/v1/messages/count_tokens`. Anthropic calls leave Azure for an external AI service. Microsoft service endpoints are also remote HTTPS/database connections; private-network routing is **unverified**. OpenAI's supported adapter uses `https://api.openai.com/v1`, but it is not the selected live demo reasoning provider in these specifications.

Sources: `docs/demo-cloud-resources.json` (deployment configuration receipt), `infra/demo-web/proposed-reply-mailbox.sql`, `infra/platform/sql/grant-worker-state.sql`, `scripts/investigator/demo_cloud_*.py`, `scripts/investigator/adapters/demo_cloud_*.py`.

## 6. AI outside the ticket flow

The repository contains independent grading/review workflows, enrichment, provider benchmarking and other model tooling. Grading is separate from the in-ticket delivery evaluator: graders judge a saved outcome against an expected answer; the delivery evaluator judges a draft during the run. Test-specific grading configuration can select different models/providers.

The inspected demo launcher does **not** automatically start independent grading, enrichment or a benchmark when a user submits a ticket. Screenshot interpretation and delivery repair/evaluation can be part of that ticket and incur model usage. UI formatting, lineage rendering and replay do not require a new AI call. A current universal model assignment for every historical grader/writer/smoke configuration is **unverified**; it would be misleading to label them all Opus or all part of demo cost.

Sources: `scripts/round25_grader_pool.py`, `scripts/investigator/free_dev_grading.py`, `scripts/investigator/adapters/enrichment_anthropic.py`, demo installation and worker routing code.

## 7. Ordersops practice estate

### Names and physical layout

Workspace: **`investigator-fixture-83139e71cbdf6a50`**, ID `149f8d99-1c66-4a0a-9624-759be002bb60`.

Source application database: **`ordersops`** on **`sql-orderops-9696025.database.windows.net`**. The demo source binding names **`app.stock_movements_round_two_20261003`**. Complete current database schemas/table inventory and source row counts are **unverified**; the estate config is an admitted-object map, not a complete database inventory.

| Layer/item | Saved native name and objects |
|---|---|
| Bronze | **`warehouse_bronze_e1b8e1`**, item `09ba0ef9-7342-4179-a49e-1fc8adf48d82` |
| Silver | **`warehouse_silver_e1b8e1`**, item `ba24d52c-fcf9-4f1f-a377-f4d38547d887` |
| Gold | **`warehouse_gold_e1b8e1`**, item `b0ab76f7-20c7-410e-90e4-2c4eb104059a` |
| Bronze and Silver tables in build code | `warehouse_locations_e1b8e1`, `inventory_products_e1b8e1`, `product_rates_e1b8e1`, `stock_movements_e1b8e1`, `purchase_orders_e1b8e1`, `inventory_adjustments_e1b8e1` |
| Gold tables in build code | `movement_values`, `warehouse_locations`, `inventory_products`, `purchase_orders`, `inventory_adjustments` |

Despite the **`warehouse_`** names, the saved build code uses **lakehouse Delta tables** and Spark/OneLake paths. Do not present the prefix as proof that these items are native Fabric Warehouses. They expose SQL analytics access for reads.

### How data is built

The saved notebook content for item **`7ccafe59-0460-4c8a-a691-bfdfa75a2b25`** contains inline synthetic `source_rows`. Its current visible notebook display name is **unverified** from the inspected source.

1. Create Spark DataFrames from the seeded rows and declared schemas.
2. Write them to Bronze Delta tables with `errorifexists`.
3. Read Bronze, apply `dropDuplicates()`, and write Silver with `errorifexists`.
4. Read Silver movements and rates; left-join on **`product_id` only**.
5. Compute `movement_value = units * unit_cost`; write Gold `movement_values`.
6. Copy the other listed Silver dimension/supporting tables into Gold.

**Important distinction:** this notebook does not read `ordersops` to populate its seeded Bronze tables. The separate application-load path is represented in estate configuration by other items, including `stock_movements_round_two_20261003`, `load_run_audit` and a `Movements` model. Its complete current pipeline/notebook names, schedules and step definitions are **unverified** here. Do not describe the entire practice estate as one continuously synchronized SQL → Bronze pipeline.

### Semantic model

Model: **`Warehouse Operations e1b8e1`**, ID `3484a2bc-98c5-4cef-be5c-a6215484075e`.

The saved TMDL shows a **Direct Lake** partition for `Activity` over Gold `movement_values`. Tables include `Activity`, `Locations`, `Items`, `SupplierOrders`, `CountAdjustments` and `RoundTenCalculated`; the partition/storage mode of every table is **unverified**, so “every table is Direct Lake” is not asserted. The saved `Activity.event_day` is a string column.

| Measure | Definition in saved metadata |
|---|---|
| Handled Quantity | `SUM(Activity[units])` |
| Inbound Quantity | Handled Quantity restricted to `movement_type = "RECEIPT"` |
| Outbound Quantity | Handled Quantity restricted to `movement_type = "ISSUE"` |
| Inbound Fraction | `DIVIDE([Inbound Quantity], [Handled Quantity])` |
| Quantity Balance | Inbound Quantity minus Outbound Quantity |
| Extended Value | Sum of `movement_value` |
| Average Unit Value | Extended Value divided by Handled Quantity |
| Activity Entries | `COUNTROWS(Activity)` |

### Reports used by the eight-ticket demo

| Report and page | Visuals/bindings |
|---|---|
| **`Inventory Health e1b8e1`** — **`Inventory Health`** page; report `692f3ead-d1d1-4f7f-984b-51e54f3e7497` | Movement Units → Handled Quantity; Receipt Share → Inbound Fraction; Net Movement Units → Quantity Balance; Movement Value → Extended Value; Activity by warehouse table. Saved control definitions include Warehouse, Product, movement type, date and movement ID filtering. |
| **`Declared predicate fixture 20261001`** — **`Saved predicate selections`**; report `2bc1cb2d-9230-4b8f-b7dc-c9f6b2151995` | `Handled Quantity - page and slicers`; `Handled Quantity - extra visual predicate`. The page has a receipts predicate; the second visual has an additional date predicate. Location/Product/date controls and an **`Unfiltered control`** page are present in saved definitions. |

Internal suffix **`e1b8e1`** is part of several native names, even when the UI shortens them. The workspace also has its own suffix. Always distinguish a report's native item name, a page title and a card title.

### Faults versus intended behaviors

| Demo tickets | Mechanism established in code/definitions |
|---|---|
| 1–4 | Different filtered views of the **same join fan-out defect**, not four independent injected faults. Gold joins movements to rates by product ID without selecting the applicable rate version. Product 7 has two rate versions in seed data, so its movement rows can be duplicated in Gold and in the measure over those rows. |
| 5 | Additional visual-level date predicate versus the broader page/slicer scope. This is a declared filtering difference, not proof of a broken load. |
| 6 | Movement/date selection can exclude a record. A blank selected card and that record's unfiltered units are different scopes; matching row presence is not proof that a filtered card displays those units. Exact current record/date values are **unverified** without data reads. |
| 7 | Net movement (receipts minus issues) versus an unsigned handled total. This is a measure-definition comparison. |
| 8 | Receipt Share uses **units**, not movement counts. A quantity denominator must not be displayed as the share itself. |

The core defect is visible directly in the notebook's join code. Exact current filter-specific totals and the state of every historical injection are **unverified** in this code/config-only audit. No new faults were injected. A complete “every injected fault ever applied to the practice estate” inventory cannot be certified from these definitions alone; historical injection journals and restore evidence would be needed.

Sources: `config/estates/practice-fixture.json`; saved native code `.local/demo-kit/filtered-tickets/notebook-metadata/notebook-content.py`; saved TMDL `.local/demo-kit/filtered-tickets/model-metadata/definition/tables/`; report definitions in `docs/demo-report-controls/readback/`. These local native snapshots are source material, not newly executed checks.
