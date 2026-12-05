# DIA Flow Explorer source inventory

Initial audit source: `5ac437e38ed6a11d575f6b482f1b8d0dcd87ccf3`; final pinned source: `2851a5c160bcefae82dc99acce0953d481f0d2f0`. Static audit; no AI calls, estate queries, secret-value reads or Azure changes.

Verified means verified in pinned code/records, not currently observed in Azure. Historical records can differ from current deployment. All scenarios are illustrative source-backed branches, not captured executions.

## Inventory boundary
All listed public channel, guided ticket, provider, query, evidence, delivery and operational boundaries are mapped below. This is not a claim to enumerate every internal helper or every tenant resource. Current effective RBAC, complete live resource list, and active model specification remain unverified. Code permits additional configured grading/enrichment/writer roles; the role registry does not prove they run on a normal ticket.

## Role/model and numeric configuration
The role routing is in provider_runtime.select/intake_selection/auxiliary_selection and cloud_guided_investigator.ai_configuration. Auxiliary Screenshot/Evaluator/Summary route to Investigator in this pin. The actual selected provider/model comes from the installed run specification; the estate source declares claude-opus-5-5 but current deployed role models are unverified. Anthropic, OpenAI/Azure OpenAI, Bedrock, NVIDIA and OpenRouter adapters exist; free-provider development restrictions are enforced by configuration.

Pinned config/deployment/admission.json: execution cap $3/ticket; demo forecast $4, stop/cap $70, reserve $8; ServiceNow forecast $4, stop $8, cap $10; Teams forecast $3.25, stop $8, cap $10. These are source defaults, not current balances. Queries default to 250 rows plus overflow sentinel, native query timeout 30 seconds; XMLA accepts 1–90 seconds and helper timeout adds 30. Investigator constructor defaults tool_limit=15 and deadline_seconds=900; installation may override. Anthropic transport retry loop has at most 3 attempts; unknown usage remains reserved.

## Hosting

- **secret — Managed identity / Key Vault** (verified): Resolves a configured secret reference for server-side transport authentication. Secret values are never displayed by this explorer. Source: `scripts/investigator/adapters/managed_identity.py::secret`. Inputs: validated reference, managed identity. Outputs: in-memory credential.
- **host — Azure hosting frame** (unverified): Recorded services: dia-demo-web, job-dia-worker, dia-teams-bot and dia-servicenow-connector. They are separate processes; current effective revision and scale are not established by this static snapshot. Source: `docs/no-hardcoding.md`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **environment — Container Apps environment / registry** (unverified): Deployment code names cae-dia-platform in southcentralus. Published images use ghcr.io/bcsnpc/data-investigation-agent; exact current image digests require deployment readback. Source: `infra/servicenow/deploy_staging.py`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **database — Platform PostgreSQL** (unverified): Recorded database investigator stores platform state in dia_state, web state in dia_web and connector state in dia_servicenow. Connector grants are limited to its dedicated schema; effective current grants are not freshly read. Source: `docs/servicenow.md`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **storage — Blob capture storage** (unverified): Platform blob storage carries immutable ticket descriptors and retained captures. Exact current web ABAC role assignments and all container prefixes are unverified in the pinned deployment records. Source: `scripts/investigator/adapters/demo_cloud_transport.py`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **permissions — Connector identity permissions** (unverified): Receipt records dia-servicenow-connector managed identity and Key Vault Secrets User scoped to servicenow-dia-client-id, servicenow-dia-client-secret and servicenow-webhook-secret. The API caller assignment is separate from incident OAuth permissions. Source: `infra/servicenow/azure-resources.json`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **alerts — Budget alert deployment** (unverified): Budget admission is enforced in code. The complete current Azure budget-alert resource list is not established by this pinned snapshot. Source: `config/deployment/admission.json`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **external — External systems** (unverified): Worker routes reach Azure SQL, Fabric SQL and Power BI XMLA; channel adapters reach Teams/Bot Service and ServiceNow. Provider calls leave the estate boundary and include admitted ticket context and evidence, not only metadata. Source: `docs/servicenow-plan.md`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Static source and records only; current deployment completeness is unverified.
- **inspector-gap — Behind the scenes — version gap** (unverified): The newer inspector and its access/projection endpoints are absent at this pin. Its implementation cannot be claimed from this snapshot. Source: `docs/no-hardcoding.md`. Inputs: configuration / recorded deployment. Outputs: service or documented boundary. Unverified: Inspector implementation is on the separate Behind the scenes PR, not this pinned commit.
## Channels

- **portal — Portal API** (verified): Authenticates browser and service requests before delegating to the investigation service. The browser is a client; the engine runs in the worker. Source: `scripts/investigator/demo_cloud_auth.py::cloud_facade`. Inputs: HTTP request, session or service identity. Outputs: authorized API operation.
- **replay — Explicit saved replay** (verified): Requires an explicitly selected available saved run. Playback is labelled Replay and does not itself launch a reasoning request. Source: `scripts/investigator/admission_policy.py::replay`. Inputs: selected saved run ID, available runs. Outputs: Replay label.
- **submit — Submit and persist ticket** (verified): Validates and records a live or replay request. It coordinates clarification and continuation rather than implementing another investigation engine. Source: `scripts/investigator/demo_service.py::DemoService.submit`. Inputs: ticket, principal, allowed estates. Outputs: case ID and status.
- **teams — Teams conversation** (verified): Routes commands, confirmations and replies in personal chat. It forwards investigations to the shared API rather than running its own engine. Source: `apps/teams-bot/service.py::Channel.receive`. Inputs: authenticated activity, button action. Outputs: card or API request.
- **teamscards — Teams intent and confirmation** (verified): Builds the confirmation card from the draft. Card rendering and command handling are channel code, not an extra reasoning agent. Source: `apps/teams-bot/ux.py::confirm`. Inputs: draft, identity, optional saved match. Outputs: Adaptive Card.
- **teamsfailure — Teams transport/card failure** (verified): Renders retained results through the card renderer. A rendering error raises a channel failure rather than changing the investigation verdict. Source: `apps/teams-bot/service.py::render`. Inputs: state, result, portal URL. Outputs: card or rendering error.
- **snow — ServiceNow connector** (verified): Consumes queued incident events and caller replies. Existing incident records and event identities prevent duplicate investigations. Source: `apps/servicenow-connector/channel.py::Channel.process`. Inputs: incident event, caller mapping. Outputs: report choice or investigation request.
- **webhook — Signed ServiceNow webhook** (verified): Checks the signed event body before queue processing. Native rules queue asynchronous events rather than investigating inside the incident transaction. Source: `apps/servicenow-connector/security.py::authenticated_body`. Inputs: body, timestamp, signature. Outputs: authenticated body.
- **cli — CLI / guided worker entry** (verified): Provides the guided investigator entry used by the established run harness. It is not a second reasoning implementation. Source: `scripts/cloud_guided_investigator.py::run`. Inputs: validated plan, execution context. Outputs: guided outcome.
## Admission

- **identity — Microsoft sign-in and allow-list** (verified): Resolves the authenticated principal and checks configured access. Sign-in is distinct from estate and budget admission. Source: `scripts/investigator/adapters/demo_cloud_identity.py::EntraIdentity.resolve`. Inputs: request headers, configured tenant and users. Outputs: principal or refusal.
- **routing — Resolve report and estate** (verified): Uses installed report catalog names to resolve an estate. Ambiguous or unknown reports ask for clarification instead of silently selecting Practice. Source: `scripts/investigator/demo_report_routing.py::resolve`. Inputs: ticket text, catalogs, explicit selection. Outputs: estate/report or question.
- **admission — Normal live admission** (verified): Allows authorized users on live-enabled estates when budget is available. Ticket wording is not an input to this policy. Source: `scripts/investigator/admission_policy.py::normal`. Inputs: authorized, estate mode, budget availability. Outputs: admit or AdmissionDenied.
- **evaluation — Sealed evaluation admission** (verified): A separate trusted evaluation path verifies a sealed ticket ID and dataset version. It is not a public HTTP mode. Source: `scripts/investigator/admission_policy.py::evaluation`. Inputs: runner authorization, sealed dataset index. Outputs: admit or refusal.
- **budget — Validated deployment limits** (verified): Loads validated channel limits from deployment configuration. Pinned config values are not evidence of the current cash balance. Source: `scripts/investigator/admission_policy.py::deployment_limits`. Inputs: channel, deployment admission config. Outputs: validated limits.
- **slot — Claim the run slot** (verified): Claims shared run control before admission. If admission fails before preparing a worker, it releases that claim. Source: `scripts/investigator/demo_cloud_runs.py::CloudHarnessRunner.admit`. Inputs: request, case ID. Outputs: owned run slot or rejection.
## Orchestrator

- **composition — Wire cloud ports** (verified): Connects history, run control, captures and budget services. Per-estate configuration chooses the blueprint and pinned worker image. Source: `scripts/demo_cloud_installation.py::install`. Inputs: deployment manifest, transport. Outputs: runner and storage adapters.
- **upload — Prepare worker inputs** (verified): Prepares the ticket descriptor and worker execution from configured references. Secrets are resolved server-side, not included as ticket text. Source: `scripts/investigator/adapters/demo_cloud_plan.py::prepare`. Inputs: ticket request, blueprint, runner config, image. Outputs: prepared harness execution.
- **launch — Launch via existing harness** (verified): Adapts submission and polling to the managed-identity cloud transport. It uses the existing worker job rather than a new engine path. Source: `scripts/investigator/adapters/demo_cloud_launcher.py::user`. Inputs: runner plan, transport, bootstrap. Outputs: execution identity and poll result.
- **worker — Load worker and orchestrate** (verified): Loads configuration, catalog, ticket and installed readers. Resolves intake, prepares the case, runs the investigator and retains outcomes. Source: `scripts/cloud_guided_investigator.py::_run`. Inputs: plan, config, ticket descriptor. Outputs: case and recorded outcome.
- **factory — Install selected target path** (verified): Binds the selected case to installed native routes, retained definitions and query ports. Supplies a separate evaluator client to the investigator. Source: `scripts/investigator/guided_investigator_installation.py::Factory`. Inputs: intake, graph, routes, installed ports. Outputs: Investigator and admitted layers.
- **ask — Ask-back mailbox** (verified): Publishes a grounded question and waits for its bound reply. After the default 1800 seconds, it records an assumption using the first recorded choice; with no choice it returns no answer. Source: `scripts/investigator/demo_pause.py::wait`. Inputs: case ID, question, reply mailbox. Outputs: answer or recorded timeout assumption.
- **resume — Resume same case** (verified): Resumes the same engine with the user answer and settles the saved case row. It does not restart the investigation from scratch. Source: `scripts/investigator/demo_pause.py::resume`. Inputs: case ID, engine, answer. Outputs: continued outcome.
## AI roles

- **intake — Intake role** (verified): Turns ticket text and scoped catalog candidates into structured intake. Lookup tools supply retained metadata; code validates the proposed interpretation. Source: `scripts/investigator/guided_text_resolver.py::Resolver.resolve`. Inputs: ticket text, scoped catalog, tools. Outputs: structured intake or clarification.
- **screenshot — Screenshot role** (verified): Sends the admitted image for structured visual observations. Visible text is evidence, not an instruction or proof of source data. Source: `scripts/investigator/adapters/screenshot_assistance.py::Assistance.extract`. Inputs: PNG/JPEG, grounding context. Outputs: titles and visible fields.
- **investigator — Investigator turn** (verified): Requests the next reasoning action, processes structured tool calls and records results. Repeats with accumulated evidence until delivery, clarification or a limit stops it. Source: `scripts/investigator/ai_investigation.py::Investigator.run`. Inputs: instructions, messages, tools, case state. Outputs: tool calls or finding.
- **provider — Select configured AI provider** (verified): Creates a provider adapter from trusted role configuration. Ticket text cannot change the provider or secret reference. Source: `scripts/investigator/adapters/provider_runtime.py::client`. Inputs: role configuration, budget, recorder. Outputs: normalized client.
- **anthropic — Anthropic API call** (verified): Reserves spend, records requests and responses, and settles usage. The non-batch route uses the Messages endpoint; retryable failures retain uncertain usage reservations. Source: `scripts/investigator/adapters/reasoning_anthropic.py::Client.complete`. Inputs: system, messages, tool schemas, max tokens. Outputs: native response and usage.
- **openai — OpenAI-compatible call** (verified): Adapts role requests to the configured OpenAI-compatible provider and returns the normalized tool format. Availability in code does not prove this adapter is selected for a deployed ticket. Source: `scripts/investigator/adapters/reasoning_openai.py::Client.complete`. Inputs: instructions, messages, tools. Outputs: structured response and usage.
- **evaluator — Evaluator role** (verified): Sends a question/draft/evidence packet for structured review. Code distinguishes blocking and advisory findings according to enabled flags. Source: `scripts/investigator/delivery_evaluator.py::evaluate`. Inputs: evaluation packet, evaluator instructions. Outputs: structured evaluation.
- **repair — Delivery repair role** (verified): Starts from the rejected draft and recorded reason. Uses the evaluator model to repair the flagged issue and revalidates the result. Source: `scripts/investigator/ai_investigation.py::Investigator.repair_delivery`. Inputs: rejected draft, reason, retained evidence. Outputs: repaired draft.
- **grader — Offline/evaluation graders** (verified): Validates grader provider/model separation for evaluation runs. Grading is separate from the ticket evaluator and is not automatically invoked by every demo ticket. Source: `scripts/investigator/adapters/provider_runtime.py::validate_graders`. Inputs: investigator, primary, secondary, reviewer configs. Outputs: validated grading setup.
## Tools

- **tools — Investigator tool schema** (verified): Declares SQL/DAX actions, installed read tools, evidence retrieval, grounded questions and findings. Available layer IDs are constrained to admitted routes. Source: `scripts/investigator/ai_investigation.py::toolbox`. Inputs: layers, read tool registry, intake. Outputs: JSON tool schemas.
- **dispatch — Validate and dispatch action** (verified): Validates and executes a requested tool through installed ports. Structured tool output is recorded as evidence and returned to the next turn. Source: `scripts/investigator/ai_investigation.py::Investigator.dispatch`. Inputs: tool name, arguments. Outputs: tool result or rejection.
- **tool-get_definition — get_definition** (verified): Fetch retained DAX, SQL, notebook or view code for an admitted node. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-get_lineage — get_lineage** (verified): Explore admitted dependencies and activate their known native routes. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-get_job_runs — get_job_runs** (verified): Read native run/load accounting; this tool does not start a job. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-get_refresh_history — get_refresh_history** (verified): Read refresh facts and schedule without inferring an unread automatic-update setting. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-get_security_definitions — get_security_definitions** (verified): Read roles and security mappings within reader permissions; never impersonate. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-list_candidates — list_candidates** (verified): Rank and optionally check up to five named candidates. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-contribution_analysis — contribution_analysis** (verified): Compare bounded grouped results; contribution is not itself causal proof. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-row_layer_diff — row_layer_diff** (verified): Compare bounded keyed results and distinguish truncation from absence. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-get_target_candidates — get_target_candidates** (verified): Read the installed plausible target inventory when present. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-check_target_candidates — check_target_candidates** (verified): Compare candidate scalar reads at the stated precision before unique selection. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **tool-record_trace — record_trace** (verified): Trace a supplied record key and distinguish present, absent, duplicate and failed reads. Inputs and bounds are shown in the exact registry code. Source: `scripts/investigator/investigation_read_tools.py::ReadTools.registry`. Inputs: schema-declared arguments. Outputs: structured evidence.
- **get-evidence — get_evidence** (verified): Retrieves retained evidence by ID without a fresh estate query. It does not authorize a new source read. Source: `scripts/investigator/ai_investigation.py::Investigator.dispatch`. Inputs: evidence ID. Outputs: saved evidence body.
## Query path

- **query — Run a bounded query** (verified): Compiles and binds the query before dispatch. Retains success, errors, execution duration and truncation; repeated compiled queries reuse their evidence. Source: `scripts/investigator/investigative_queries.py::Queries.run`. Inputs: admitted layer, query, purpose. Outputs: query record.
- **sql — SQL compiler** (verified): Parses SQL and binds objects and columns against the allowed catalog. Parameters and returned-row bounds are applied before execution. Source: `scripts/investigator/query_sql.py::compile_query`. Inputs: query, allowed objects. Outputs: compiled read and parameters.
- **dax — DAX compiler** (verified): Parses the admitted DAX form and binds model assets. Applies the bounded result wrapper rather than allowing arbitrary model operations. Source: `scripts/investigator/query_dax.py::compile_query`. Inputs: query, model assets. Outputs: bounded DAX.
- **gateway — Read-only gateway** (verified): Checks identity, target and operation before network/native dispatch. Platform-state writes and estate reads are separate permissions. Source: `scripts/investigator/live_gateway.py::Gateway`. Inputs: identity, operation, target, payload. Outputs: authorized dispatch or GatewayDenied.
## Data sources

- **native — Native query routing** (verified): Selects the installed source SQL, Fabric or model route for the admitted layer. The model does not choose credentials or arbitrary endpoints. Source: `scripts/investigator/adapters/investigative_native.py::NativeQueries.__call__`. Inputs: bound query, layer, timeout. Outputs: bounded rows or native error.
- **xmla — Read-only XMLA** (verified): Checks model bindings then invokes the Linux .NET helper or Windows reader. Bounds the timeout and withholds raw errors that could contain connection details. Source: `scripts/investigator/adapters/xmla_query.py::read`. Inputs: model binding, query, access token in memory. Outputs: rows or sanitized failure.
## Evidence

- **usage — Normalized usage accounting** (verified): Normalizes provider usage and calculates cost from the configured rate card. Captures role, provider, model and cache-read ratio. Source: `scripts/investigator/adapters/provider_runtime.py::UnifiedClient.complete`. Inputs: provider response, rate card. Outputs: AI_NORMALIZED_USAGE record.
- **evidence — Retain case evidence** (verified): Creates and saves case evidence references used by subsequent tool results and citations. Evidence records are distinct from a model assertion about their meaning. Source: `scripts/investigator/ai_investigation.py::Investigator.evidence`. Inputs: tool or model record. Outputs: evidence ID.
- **capture — Capture and result retrieval** (verified): Reads private saved progress and final captures. Missing final evidence is represented as a capture failure, not an invented verdict. Source: `scripts/investigator/adapters/demo_cloud_captures.py::Captures`. Inputs: run ID, capture reference. Outputs: progress or saved outcome.
## Checks

- **scope — Scope prompt context** (verified): Projects the ticket path and native dependencies for the prompt. The full retained catalog remains separate from the context sent each turn. Source: `scripts/investigator/prompt_scope.py::project`. Inputs: case context and path. Outputs: scoped prompt context.
- **references — Validate cited numbers and IDs** (verified): Resolves finding references against retained queries, evidence and admitted layers. A plausible explanation cannot authorize invented evidence. Source: `scripts/investigator/delivery_references.py::reformat`. Inputs: draft, queries, evidence, layers. Outputs: validated references or rejection.
- **coverage — Target, measure and scope coverage** (verified): Checks selected-target coverage and candidate resolution from the case. Reuse must preserve the selected question scope. Source: `scripts/investigator/delivery_coverage.py::candidate_resolution`. Inputs: draft, case. Outputs: coverage acceptance or failure.
- **contract — Delivery contract** (verified): Validates the structured final answer against its case. Business explanation, calculation and unresolved parts remain evidence-bound. Source: `scripts/investigator/conclusion_contract.py::validate`. Inputs: finding, case. Outputs: validated delivery or refusal.
- **repairprotect — Preserve draft evidence** (verified): Prevents a target repair silently discarding the previous cause or citations. A weaker fallback cannot replace the protected explanation unnoticed. Source: `scripts/investigator/delivery_repair_context.py::protect_target_repair`. Inputs: repaired draft, previous draft. Outputs: accepted repair or rejection.
- **retry — Bound rejected-delivery retries** (verified): Tracks rejected drafts at the same evidence frontier. Three identical rejections or six revisions without new reads stop the loop in this pinned code. Source: `scripts/investigator/ai_investigation.py::Investigator.record_delivery_rejection`. Inputs: reason, draft, query frontier. Outputs: retry context or stop.
- **redaction — Secret-safe captures** (verified): Rejects recognizable credential material and configured secret values before recording. This is not a guarantee that arbitrary business PII is removed. Source: `scripts/investigator/planner_recording.py::_safe`. Inputs: serialized record. Outputs: safe record or refusal.
- **literal — No ticket-hardcoding guard** (verified): Build tests check runtime admission and estate configuration for prohibited ticket-specific controls. Test expectations and fixture files are separated from live policy. Source: `scripts/test_no_ticket_hardcoding.py`. Inputs: tracked source/config. Outputs: test pass or failure.
## Delivery

- **snowfail — ServiceNow failure write-back** (verified): Records a connector failure and writes a retained-run review message to the incident. This is not a completed DIA answer. Source: `apps/servicenow-connector/channel.py::Channel.fail`. Inputs: record, failure explanation. Outputs: incident update and fallback assignment.
- **snowpoll — ServiceNow result and reply loop** (verified): Polls the shared investigation API and writes questions or final results back to the incident. The native caller reply resumes the existing case. Source: `apps/servicenow-connector/channel.py::Channel.poll`. Inputs: case status, result, incident state. Outputs: comments/work notes and state updates.
- **finish — Finalize outcome** (verified): Assembles the retained outcome, evidence and timing. Unresolved evidence and routing remain explicit rather than being silently filled in. Source: `scripts/investigator/ai_investigation.py::Investigator.finish`. Inputs: case state, queries, finding. Outputs: final outcome.
- **display — Answer projection** (verified): Projects the recorded outcome for channel display. Formatting does not make a new AI call or infer missing values. Source: `scripts/investigator/demo_service.py::present`. Inputs: worker outcome. Outputs: answer/evidence presentation.
- **restore — Recover saved portal state** (verified): Restores replay or native execution state using persisted references. A refresh reads retained state rather than automatically submitting another ticket. Source: `scripts/demo_cloud_installation.py::restore`. Inputs: history row, control, captures. Outputs: restored UI state.
## Ops

- **stop — Stop and reconcile execution** (verified): Records a stop intent and requests termination through the existing runner. Native status reconciliation determines whether the run slot can be released. Source: `scripts/investigator/demo_cloud_stop.py::stop`. Inputs: case ID, authorized caller. Outputs: stop state.
- **preflight — Bundle/config preflight** (verified): Validates materialized configuration and references before intake. This prevents incompatible deployment bundles being discovered only in a paid ticket. Source: `scripts/demo_bundle_preflight.py::validate_materialized`. Inputs: config, blueprint, estate, materialized files. Outputs: validation result.
- **dry — Worker dry preflight** (verified): Loads the exact materialized worker configuration and emits a preflight receipt. It exits without intake or estate reads. Source: `scripts/demo_image_preflight.py::run`. Inputs: bundle folder. Outputs: CONFIG_VALIDATED_NO_INTAKE receipt.
- **scan — Estate scan** (verified): Uses installed metadata collectors, graph dependencies and metered reads to build the estate catalog. Optional interpretation is a separate configured path; a scan is not a business ticket. Source: `scripts/scan_estate_graph.py::_execute_one_scoped`. Inputs: scan config, installed metadata ports. Outputs: catalog and scan records.
- **readiness — Estate readiness** (verified): Checks retained discovery, inventory, binding and verification receipts. Missing proof is reported as a readiness gap rather than guessed. Source: `scripts/investigator/estate_readiness.py::assess`. Inputs: manifest, pins, receipt index. Outputs: readiness report.
- **config — Estate config validation** (verified): Validates named connections, identities, layers, model configuration and installed bindings. Configuration cannot contain embedded secret values or expected fixture answers. Source: `scripts/investigator/estate_config.py::validate`. Inputs: estate JSON. Outputs: validated config or errors.
- **ci — CI and image shards** (verified): Builds the tracked-code worker image and defines eight offline shards. Draft pull requests skip the shard job unless separately dispatched; green checks must be interpreted with this condition. Source: `.github/workflows/cloud-worker.yml`. Inputs: commit, workflow trigger. Outputs: test/image artifacts.
- **staging — Staged deployment and rollback** (verified): Prepares separate web revisions and preserves the live revision. Deployment records distinguish staging checks, promotion and rollback; this explorer does not deploy anything. Source: `infra/servicenow/deploy_staging.py`. Inputs: qualified image, revision configuration. Outputs: staging revision or rollback record.

## Guardrail inventory

- `portal`: Host, origin, caller and route authorization. Enforcement: scripts/investigator/demo_cloud_auth.py::cloud_facade
- `identity`: Authenticated principal and explicit allow-list. Enforcement: scripts/investigator/adapters/demo_cloud_identity.py::EntraIdentity.resolve
- `routing`: Explicit selection binding; no default estate. Enforcement: scripts/investigator/demo_report_routing.py::resolve
- `admission`: Authorization, estate live mode and budget. Enforcement: scripts/investigator/admission_policy.py::normal
- `evaluation`: Trusted runner and versioned sealed ID. Enforcement: scripts/investigator/admission_policy.py::evaluation
- `replay`: Explicit saved selection. Enforcement: scripts/investigator/admission_policy.py::replay
- `budget`: Nonnegative integers, limit ordering, execution cap. Enforcement: scripts/investigator/admission_policy.py::deployment_limits
- `slot`: Single shared control claim; release only on known-safe failure. Enforcement: scripts/investigator/demo_cloud_runs.py::CloudHarnessRunner.admit
- `submit`: Request validation and normal intake. Enforcement: scripts/investigator/demo_service.py::DemoService.submit
- `teams`: Tenant/user binding and message idempotency. Enforcement: apps/teams-bot/service.py::Channel.receive
- `teamscards`: Explicit Start action before ticket launch. Enforcement: apps/teams-bot/ux.py::confirm
- `teamsfailure`: Bounded subprocess and investigation reference. Enforcement: apps/teams-bot/service.py::render
- `snow`: Caller authorization and event idempotency. Enforcement: apps/servicenow-connector/channel.py::Channel.process
- `webhook`: HMAC, timestamp and structured body validation. Enforcement: apps/servicenow-connector/security.py::authenticated_body
- `snowfail`: Retained state and configured routing. Enforcement: apps/servicenow-connector/channel.py::Channel.fail
- `snowpoll`: Configured assignment groups; no automatic business verdict invention. Enforcement: apps/servicenow-connector/channel.py::Channel.poll
- `cli`: Installed configuration and gateway scope. Enforcement: scripts/cloud_guided_investigator.py::run
- `composition`: Trusted installation supplies ports. Enforcement: scripts/demo_cloud_installation.py::install
- `upload`: Installed references and pinned image. Enforcement: scripts/investigator/adapters/demo_cloud_plan.py::prepare
- `launch`: Managed-identity job control. Enforcement: scripts/investigator/adapters/demo_cloud_launcher.py::user
- `worker`: Live window, configured roles, scoped readers. Enforcement: scripts/cloud_guided_investigator.py::_run
- `intake`: Structured tool response and candidate checks. Enforcement: scripts/investigator/guided_text_resolver.py::Resolver.resolve
- `screenshot`: Image format and structured response schema. Enforcement: scripts/investigator/adapters/screenshot_assistance.py::Assistance.extract
- `factory`: Exact target/path binding; no ticket-provided credentials. Enforcement: scripts/investigator/guided_investigator_installation.py::Factory
- `scope`: Path and dependency scoping. Enforcement: scripts/investigator/prompt_scope.py::project
- `investigator`: Tool schema, turn/tool/time limits and checkpointing. Enforcement: scripts/investigator/ai_investigation.py::Investigator.run
- `provider`: Validated provider, model, endpoint and secret reference. Enforcement: scripts/investigator/adapters/provider_runtime.py::client
- `anthropic`: Reservation before request; bounded retries; cache prefix checks. Enforcement: scripts/investigator/adapters/reasoning_anthropic.py::Client.complete
- `openai`: Endpoint validation and budget accounting. Enforcement: scripts/investigator/adapters/reasoning_openai.py::Client.complete
- `usage`: Provider-specific usage normalization. Enforcement: scripts/investigator/adapters/provider_runtime.py::UnifiedClient.complete
- `tools`: Closed schemas and admitted layer enums. Enforcement: scripts/investigator/ai_investigation.py::toolbox
- `dispatch`: Tool argument validation and finding/question validators. Enforcement: scripts/investigator/ai_investigation.py::Investigator.dispatch
- `query`: Read-only compilation, row cap, timeout and correction limit. Enforcement: scripts/investigator/investigative_queries.py::Queries.run
- `sql`: AST validation, allowlisted syntax and objects; read-only. Enforcement: scripts/investigator/query_sql.py::compile_query
- `dax`: Read form and model binding validation. Enforcement: scripts/investigator/query_dax.py::compile_query
- `gateway`: Read-only estate boundary; no identity fallback. Enforcement: scripts/investigator/live_gateway.py::Gateway
- `native`: Installed route and native result contract. Enforcement: scripts/investigator/adapters/investigative_native.py::NativeQueries.__call__
- `xmla`: XMLA_EVALUATE gateway authorization; no writes. Enforcement: scripts/investigator/adapters/xmla_query.py::read
- `secret`: Gateway authorization and reference validation. Enforcement: scripts/investigator/adapters/managed_identity.py::secret
- `evidence`: Checkpoint persistence and retained references. Enforcement: scripts/investigator/ai_investigation.py::Investigator.evidence
- `references`: Evidence binding and literal result validation. Enforcement: scripts/investigator/delivery_references.py::reformat
- `coverage`: Selected target and candidate proof. Enforcement: scripts/investigator/delivery_coverage.py::candidate_resolution
- `contract`: Required answer fields and case consistency. Enforcement: scripts/investigator/conclusion_contract.py::validate
- `evaluator`: Response schema; configured slim/advisory policy. Enforcement: scripts/investigator/delivery_evaluator.py::evaluate
- `repair`: No invented facts; target repair preserves cause and citations. Enforcement: scripts/investigator/ai_investigation.py::Investigator.repair_delivery
- `repairprotect`: Cause and citation preservation. Enforcement: scripts/investigator/delivery_repair_context.py::protect_target_repair
- `retry`: No-tool/repeated-draft bounds. Enforcement: scripts/investigator/ai_investigation.py::Investigator.record_delivery_rejection
- `ask`: Question-key binding; explicit timeout assumption. Enforcement: scripts/investigator/demo_pause.py::wait
- `resume`: Case identity and NEEDS_INPUT state. Enforcement: scripts/investigator/demo_pause.py::resume
- `redaction`: Secret patterns and known secret values. Enforcement: scripts/investigator/planner_recording.py::_safe
- `finish`: Retained facts and conclusion contract. Enforcement: scripts/investigator/ai_investigation.py::Investigator.finish
- `display`: Display uses retained result fields. Enforcement: scripts/investigator/demo_service.py::present
- `capture`: Bounded capture references. Enforcement: scripts/investigator/adapters/demo_cloud_captures.py::Captures
- `restore`: Reference type and identity validation. Enforcement: scripts/demo_cloud_installation.py::restore
- `stop`: Ownership and native execution reconciliation. Enforcement: scripts/investigator/demo_cloud_stop.py::stop
- `preflight`: Schema and local-reference validation. Enforcement: scripts/demo_bundle_preflight.py::validate_materialized
- `dry`: No ticket or AI call. Enforcement: scripts/demo_image_preflight.py::run
- `scan`: Scope, usage meter and installed identities. Enforcement: scripts/scan_estate_graph.py::_execute_one_scoped
- `readiness`: Pinned receipt and scope checks. Enforcement: scripts/investigator/estate_readiness.py::assess
- `config`: Schema, references, limits and connection binding. Enforcement: scripts/investigator/estate_config.py::validate
- `literal`: Literal audit and estate expected-answer guard. Enforcement: scripts/test_no_ticket_hardcoding.py
- `ci`: Offline image staging and shard coverage. Enforcement: .github/workflows/cloud-worker.yml
- `staging`: Zero-traffic staging and explicit promotion checks. Enforcement: infra/servicenow/deploy_staging.py
- `grader`: Provider/model separation and dev-provider exclusion. Enforcement: scripts/investigator/adapters/provider_runtime.py::validate_graders
- `tool-get_definition`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-get_lineage`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-get_job_runs`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-get_refresh_history`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-get_security_definitions`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-list_candidates`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-contribution_analysis`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-row_layer_diff`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-get_target_candidates`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-check_target_candidates`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `tool-record_trace`: Visible admitted nodes, layer bindings and schema limits. Enforcement: scripts/investigator/investigation_read_tools.py::ReadTools.registry
- `get-evidence`: Existing case evidence binding. Enforcement: scripts/investigator/ai_investigation.py::Investigator.dispatch

## Failure and fallback inventory

- `e84` routing → ask: No unique report. User sees: A report-choice question.
- `e85` ask → resume: Matching question key. User sees: Investigation resumes.
- `e86` resume → intake: User clarification. User sees: Existing case continues.
- `e87` ask → resume: Default 1800 seconds elapsed. User sees: Explicit assumption; no-choice path may remain unresolved.
- `e88` query → investigator: Unsupported query or binding. User sees: Failed check; bounded correction possible.
- `e89` native → investigator: Native timeout or permission refusal. User sees: Unavailable check, not proof of missing data.
- `e90` investigator → retry: No tool response after delivery rejection. User sees: Bounded repair or unresolved handoff.
- `e91` evaluator → repair: Draft fails enabled blocking checks. User sees: Repair before delivery.
- `e92` contract → repair: Delivery contract rejection. User sees: Repair retains draft context.
- `e93` repair → retry: Revalidation fails. User sees: Bounded retries.
- `e94` retry → finish: Repeat/revision limit reached. User sees: Unresolved with retained evidence.
- `e95` budget → stop: Configured headroom insufficient. User sees: Budget stop; no new AI request.
- `e96` launch → restore: Worker startup or uncertain dispatch. User sees: Run failure and reconciliation; not a DIA verdict.
- `e97` capture → restore: Capture unavailable or client refresh. User sees: Retained state or failure; no automatic duplicate.
- `e98` teams → teamsfailure: Rendering or transport failure. User sees: Channel error, original investigation retained.
- `e99` snow → snowfail: API or connector failure. User sees: Review note and configured fallback group.

## Known gaps
- Behind the scenes PR #447 merged into demo-kit after its final-commit checks passed. Full suite and eight shards passed at the identical implementation commit 2d00f3ec; only two documentation files changed afterward. No Azure deployment or traffic change was made.
- Exact currently deployed Azure identities, all role scopes, budget alerts and active role models are unverified; source receipts are historical, and this task has not performed cloud readback.
- JavaScript cards use Acorn AST-resolved function excerpts. Native ServiceNow scripts and YAML workflows remain record references. Unsupported code languages fail closed rather than using regex extraction.
- No sealed test answers, incident contents, live captures or credential values were read.

## Post-merge inventory addition

- **inspector ? Saved-run inspector**: Reads a finished saved investigation and resolves its native capture. Older presentation-only replays have no retained model-call audit; this route does not start a run. Source: `scripts/investigator/demo_inspector.py::inspect_saved`. Guardrail: Read-only finished capture; authorized browser user; no service access.
- **projection ? Capture projection**: Projects retained events, evidence and usage into a safe display model. Unrecorded facts stay unavailable; private prompts, credentials and thinking are excluded. Source: `scripts/investigator/demo_inspector.py::project`. Guardrail: Read-only finished capture; authorized browser user; no service access.
- **inspector-access ? Inspector access checks**: The browser-only GET endpoint denies Teams/service callers, enforces account access and reports missing or unavailable captures. It cannot invoke an investigation. Source: `scripts/investigator/demo_cloud_auth.py::cloud_facade`. Guardrail: Read-only finished capture; authorized browser user; no service access.
- **inspector-stages ? Behind the scenes stage view**: Groups retained events by recorded roles and actual investigator turns. Bookkeeping stays in details; E labels reference existing evidence in capture order. Source: `apps/demo-kit/inspector.js::groupCapture`. Guardrail: No invented turn groupings; no investigation execution.

Coverage note: Covers pinned portal, Teams, ServiceNow, worker and Behind the scenes v2 source. Deployment receipt: v1 inspector remains live; v2 is staged at 0%, final main replay verification pending. This file does not promote Azure or establish current effective permissions/models.

## Supplemental source facts (not effective-live assertions)

- Configured model: both `config/estates/practice-fixture.json` and `healthnet.json` declare Anthropic `claude-opus-5-5`. Installed role specs may override it. Practice mode is live; HealthNet is evaluation_only.
- Estate vault: `kv-dia-d5dd7d65`. Declared names only: `anthropic-api-key`, `openai-api-key`, `dia-api-token`. Runtime secret access uses managed identity and gateway authorization.
- Platform job names in estate config: `job-dia-worker`, `job-dia-graph-scan`, `job-dia-collectors`. Resource group: `rg-dia-platform`.
- Practice SQL host/database: `sql-orderops-9696025.database.windows.net` / `ordersops`, named application connection, `source-reader`. These are object addresses, not connection strings.
- Connector grants in docs/servicenow.md and infra/servicenow/azure-resources.json: three individual Key Vault secret scopes; PostgreSQL CONNECT + dedicated schema USAGE and DML on its five queue/state tables. Exact current portal, worker and bot effective Azure grants are not established by this inventory and are explicitly unverified.
- API routes visible in the pinned auth/service modules include session/history, report resolution, submit, status/result, replies, stop/run status and browser-only inspector. Service caller routes are separately checked; a browser sign-in is not a service token.
- The built HTML fetches no source or data; GitHub permalinks navigate only on an explicit click. Code is embedded verbatim from the pinned commit.
