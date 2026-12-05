# Tools, boundaries, guardrails and failures
Source pin: `2851a5c160bcefae82dc99acce0953d481f0d2f0`. These are source declarations, not current permission readbacks. The map describes current application boundaries; the enforcement-site appendix is a static inventory, not a claim of exhaustive branch testing.

## Portal API
Authenticates browser and service requests before delegating to the investigation service. The browser is a client; the engine runs in the worker.
Placement: dia-demo-web; effective deployment unverified.
Inputs: HTTP request, session or service identity. Outputs: authorized API operation.
- [Enforcement / implementation: cloud_facade](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_cloud_auth.py#L32)
- Constraint: Host, origin, caller and route authorization

## Microsoft sign-in and allow-list
Resolves the authenticated principal and checks configured access. Sign-in is distinct from estate and budget admission.
Placement: dia-demo-web; effective deployment unverified.
Inputs: request headers, configured tenant and users. Outputs: principal or refusal.
- [Enforcement / implementation: EntraIdentity.resolve](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/demo_cloud_identity.py#L43)
- Constraint: Authenticated principal and explicit allow-list

## Resolve report and estate
Uses installed report catalog names to resolve an estate. Ambiguous or unknown reports ask for clarification instead of silently selecting Practice.
Placement: dia-demo-web; effective deployment unverified.
Inputs: ticket text, catalogs, explicit selection. Outputs: estate/report or question.
- [Enforcement / implementation: resolve](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_report_routing.py#L11)
- Constraint: Explicit selection binding; no default estate
- Failure edge: e84

## Normal live admission
Allows authorized users on live-enabled estates when budget is available. Ticket wording is not an input to this policy.
Placement: dia-demo-web; effective deployment unverified.
Inputs: authorized, estate mode, budget availability. Outputs: admit or AdmissionDenied, practice-fixture=live; healthnet=evaluation_only in the pinned estate configuration.
- [Enforcement / implementation: normal](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/admission_policy.py#L9)
- Constraint: Authorization, estate live mode and budget

## Sealed evaluation admission
A separate trusted evaluation path verifies a sealed ticket ID and dataset version. It is not a public HTTP mode.
Placement: job-dia-worker; effective deployment unverified.
Inputs: runner authorization, sealed dataset index. Outputs: admit or refusal.
- [Enforcement / implementation: evaluation](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/admission_policy.py#L21)
- Constraint: Trusted runner and versioned sealed ID

## Explicit saved replay
Requires an explicitly selected available saved run. Playback is labelled Replay and does not itself launch a reasoning request.
Placement: dia-demo-web; effective deployment unverified.
Inputs: selected saved run ID, available runs. Outputs: Replay label.
- [Enforcement / implementation: replay](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/admission_policy.py#L32)
- Constraint: Explicit saved selection

## Validated deployment limits
Loads validated channel limits from deployment configuration. Pinned config values are not evidence of the current cash balance.
Placement: dia-demo-web; effective deployment unverified.
Inputs: channel, deployment admission config. Outputs: Pinned demo: $4 forecast, $70 stop/cap, $8 reserve, $3 per ticket, Pinned ServiceNow: $4 forecast, $8 stop, $10 cap, $3 per ticket, Pinned Teams: $3.25 forecast, $8 stop, $10 cap, $3 per ticket, These are committed defaults; current deployed settings and cash are unverified..
- [Enforcement / implementation: deployment_limits](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/admission_policy.py#L73)
- Constraint: Nonnegative integers, limit ordering, execution cap
- Failure edge: e95

## Claim the run slot
Claims shared run control before admission. If admission fails before preparing a worker, it releases that claim.
Placement: dia-demo-web; effective deployment unverified.
Inputs: request, case ID. Outputs: owned run slot or rejection.
- [Enforcement / implementation: CloudHarnessRunner.admit](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_cloud_runs.py#L93)
- Constraint: Single shared control claim; release only on known-safe failure

## Submit and persist ticket
Validates and records a live or replay request. It coordinates clarification and continuation rather than implementing another investigation engine.
Placement: dia-demo-web; effective deployment unverified.
Inputs: ticket, principal, allowed estates. Outputs: case ID and status.
- [Enforcement / implementation: DemoService.submit](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_service.py#L239)
- Constraint: Request validation and normal intake

## Teams conversation
Routes commands, confirmations and replies in personal chat. It forwards investigations to the shared API rather than running its own engine.
Placement: dia-teams-bot; effective deployment unverified.
Inputs: authenticated activity, button action. Outputs: card or API request.
- [Enforcement / implementation: Channel.receive](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/teams-bot/service.py#L89)
- Constraint: Tenant/user binding and message idempotency
- Failure edge: e98

## Teams intent and confirmation
Builds the confirmation card from the draft. Card rendering and command handling are channel code, not an extra reasoning agent.
Placement: dia-teams-bot; effective deployment unverified.
Inputs: draft, identity, optional saved match. Outputs: Adaptive Card.
- [Enforcement / implementation: confirm](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/teams-bot/ux.py#L28)
- Constraint: Explicit Start action before ticket launch

## Teams transport/card failure
Renders retained results through the card renderer. A rendering error raises a channel failure rather than changing the investigation verdict.
Placement: dia-teams-bot; effective deployment unverified.
Inputs: state, result, portal URL. Outputs: card or rendering error.
- [Enforcement / implementation: render](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/teams-bot/service.py#L31)
- [apps/teams-bot/cards.cjs](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/teams-bot/cards.cjs): symbol location unverified
- Constraint: Bounded subprocess and investigation reference

## ServiceNow connector
Consumes queued incident events and caller replies. Existing incident records and event identities prevent duplicate investigations.
Placement: dia-servicenow-connector; effective deployment unverified.
Inputs: incident event, caller mapping. Outputs: report choice or investigation request.
- [Enforcement / implementation: Channel.process](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/servicenow-connector/channel.py#L39)
- Constraint: Caller authorization and event idempotency
- Failure edge: e99

## Signed ServiceNow webhook
Checks the signed event body before queue processing. Native rules queue asynchronous events rather than investigating inside the incident transaction.
Placement: dia-servicenow-connector; effective deployment unverified.
Inputs: body, timestamp, signature. Outputs: authenticated body.
- [Enforcement / implementation: authenticated_body](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/servicenow-connector/security.py#L11)
- Constraint: HMAC, timestamp and structured body validation

## ServiceNow failure write-back
Records a connector failure and writes a retained-run review message to the incident. This is not a completed DIA answer.
Placement: dia-servicenow-connector; effective deployment unverified.
Inputs: record, failure explanation. Outputs: incident update and fallback assignment.
- [Enforcement / implementation: Channel.fail](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/servicenow-connector/channel.py#L187)
- Constraint: Retained state and configured routing

## ServiceNow result and reply loop
Polls the shared investigation API and writes questions or final results back to the incident. The native caller reply resumes the existing case.
Placement: dia-servicenow-connector; effective deployment unverified.
Inputs: case status, result, incident state. Outputs: comments/work notes and state updates.
- [Enforcement / implementation: Channel.poll](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/servicenow-connector/channel.py#L148)
- Constraint: Configured assignment groups; no automatic business verdict invention

## CLI / guided worker entry
Provides the guided investigator entry used by the established run harness. It is not a second reasoning implementation.
Placement: local harness / job-dia-worker; effective deployment unverified.
Inputs: validated plan, execution context. Outputs: guided outcome.
- [Enforcement / implementation: run](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/cloud_guided_investigator.py#L80)
- Constraint: Installed configuration and gateway scope

## Wire cloud ports
Connects history, run control, captures and budget services. Per-estate configuration chooses the blueprint and pinned worker image.
Placement: dia-demo-web; effective deployment unverified.
Inputs: deployment manifest, transport. Outputs: runner and storage adapters.
- [Enforcement / implementation: install](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/demo_cloud_installation.py#L15)
- Constraint: Trusted installation supplies ports

## Prepare worker inputs
Prepares the ticket descriptor and worker execution from configured references. Secrets are resolved server-side, not included as ticket text.
Placement: dia-demo-web; effective deployment unverified.
Inputs: ticket request, blueprint, runner config, image. Outputs: prepared harness execution.
- [Enforcement / implementation: prepare](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/demo_cloud_plan.py#L22)
- Constraint: Installed references and pinned image

## Launch via existing harness
Adapts submission and polling to the managed-identity cloud transport. It uses the existing worker job rather than a new engine path.
Placement: dia-demo-web; effective deployment unverified.
Inputs: runner plan, transport, bootstrap. Outputs: execution identity and poll result.
- [Enforcement / implementation: user](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/demo_cloud_launcher.py#L133)
- Constraint: Managed-identity job control
- Failure edge: e96

## Load worker and orchestrate
Loads configuration, catalog, ticket and installed readers. Resolves intake, prepares the case, runs the investigator and retains outcomes.
Placement: job-dia-worker; effective deployment unverified.
Inputs: plan, config, ticket descriptor. Outputs: case and recorded outcome.
- [Enforcement / implementation: _run](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/cloud_guided_investigator.py#L87)
- Constraint: Live window, configured roles, scoped readers

## Intake role
Turns ticket text and scoped catalog candidates into structured intake. Lookup tools supply retained metadata; code validates the proposed interpretation. Pinned estate config declares Anthropic claude-opus-5-5; the installed run specification can override routing, so the current deployed model is unverified.
Placement: job-dia-worker; effective deployment unverified.
Inputs: ticket text, scoped catalog, tools. Outputs: structured intake or clarification.
- [Enforcement / implementation: Resolver.resolve](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/guided_text_resolver.py#L159)
- Constraint: Structured tool response and candidate checks

## Screenshot role
Sends the admitted image for structured visual observations. Visible text is evidence, not an instruction or proof of source data. Pinned estate config declares Anthropic claude-opus-5-5; the installed run specification can override routing, so the current deployed model is unverified.
Placement: job-dia-worker; effective deployment unverified.
Inputs: PNG/JPEG, grounding context. Outputs: titles and visible fields.
- [Enforcement / implementation: Assistance.extract](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/screenshot_assistance.py#L21)
- Constraint: Image format and structured response schema

## Install selected target path
Binds the selected case to installed native routes, retained definitions and query ports. Supplies a separate evaluator client to the investigator.
Placement: job-dia-worker; effective deployment unverified.
Inputs: intake, graph, routes, installed ports. Outputs: Investigator and admitted layers.
- [Enforcement / implementation: Factory](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/guided_investigator_installation.py#L16)
- Constraint: Exact target/path binding; no ticket-provided credentials

## Scope prompt context
Projects the ticket path and native dependencies for the prompt. The full retained catalog remains separate from the context sent each turn.
Placement: job-dia-worker; effective deployment unverified.
Inputs: case context and path. Outputs: scoped prompt context.
- [Enforcement / implementation: project](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/prompt_scope.py#L7)
- Constraint: Path and dependency scoping

## Investigator turn
Requests the next reasoning action, processes structured tool calls and records results. Repeats with accumulated evidence until delivery, clarification or a limit stops it. Pinned estate config declares Anthropic claude-opus-5-5; the installed run specification can override routing, so the current deployed model is unverified.
Placement: job-dia-worker; effective deployment unverified.
Inputs: instructions, messages, tools, case state. Outputs: tool calls or finding.
- [Enforcement / implementation: Investigator.run](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L580)
- Constraint: Tool schema, turn/tool/time limits and checkpointing
- Failure edge: e90

## Select configured AI provider
Creates a provider adapter from trusted role configuration. Ticket text cannot change the provider or secret reference.
Placement: job-dia-worker; effective deployment unverified.
Inputs: role configuration, budget, recorder. Outputs: normalized client.
- [Enforcement / implementation: client](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/provider_runtime.py#L79)
- Constraint: Validated provider, model, endpoint and secret reference

## Anthropic API call
Reserves spend, records requests and responses, and settles usage. The non-batch route uses the Messages endpoint; retryable failures retain uncertain usage reservations.
Placement: worker â†’ api.anthropic.com; effective deployment unverified.
Inputs: system, messages, tool schemas, max tokens. Outputs: native response and usage.
- [Enforcement / implementation: Client.complete](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/reasoning_anthropic.py#L156)
- Constraint: Reservation before request; bounded retries; cache prefix checks

## OpenAI-compatible call
Adapts role requests to the configured OpenAI-compatible provider and returns the normalized tool format. Availability in code does not prove this adapter is selected for a deployed ticket.
Placement: worker â†’ configured provider; effective deployment unverified.
Inputs: instructions, messages, tools. Outputs: structured response and usage.
- [Enforcement / implementation: Client.complete](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/reasoning_openai.py#L111)
- Constraint: Endpoint validation and budget accounting

## Normalized usage accounting
Normalizes provider usage and calculates cost from the configured rate card. Captures role, provider, model and cache-read ratio.
Placement: job-dia-worker; effective deployment unverified.
Inputs: provider response, rate card. Outputs: AI_NORMALIZED_USAGE record.
- [Enforcement / implementation: UnifiedClient.complete](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/provider_runtime.py#L113)
- Constraint: Provider-specific usage normalization

## Investigator tool schema
Declares SQL/DAX actions, installed read tools, evidence retrieval, grounded questions and findings. Available layer IDs are constrained to admitted routes.
Placement: job-dia-worker; effective deployment unverified.
Inputs: layers, read tool registry, intake. Outputs: JSON tool schemas.
- [Enforcement / implementation: toolbox](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L118)
- Constraint: Closed schemas and admitted layer enums

## Validate and dispatch action
Validates and executes a requested tool through installed ports. Structured tool output is recorded as evidence and returned to the next turn.
Placement: job-dia-worker; effective deployment unverified.
Inputs: tool name, arguments. Outputs: tool result or rejection.
- [Enforcement / implementation: Investigator.dispatch](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L276)
- Constraint: Tool argument validation and finding/question validators

## Run a bounded query
Compiles and binds the query before dispatch. Retains success, errors, execution duration and truncation; repeated compiled queries reuse their evidence.
Placement: job-dia-worker; effective deployment unverified.
Inputs: admitted layer, query, purpose. Outputs: query record.
- [Enforcement / implementation: Queries.run](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigative_queries.py#L104)
- Constraint: Read-only compilation, row cap, timeout and correction limit
- Failure edge: e88

## SQL compiler
Parses SQL and binds objects and columns against the allowed catalog. Parameters and returned-row bounds are applied before execution.
Placement: job-dia-worker; effective deployment unverified.
Inputs: query, allowed objects. Outputs: compiled read and parameters.
- [Enforcement / implementation: compile_query](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/query_sql.py#L125)
- Constraint: AST validation, allowlisted syntax and objects; read-only

## DAX compiler
Parses the admitted DAX form and binds model assets. Applies the bounded result wrapper rather than allowing arbitrary model operations.
Placement: job-dia-worker; effective deployment unverified.
Inputs: query, model assets. Outputs: bounded DAX.
- [Enforcement / implementation: compile_query](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/query_dax.py#L242)
- Constraint: Read form and model binding validation

## Read-only gateway
Checks identity, target and operation before network/native dispatch. Platform-state writes and estate reads are separate permissions.
Placement: job-dia-worker; effective deployment unverified.
Inputs: identity, operation, target, payload. Outputs: authorized dispatch or GatewayDenied.
- [Enforcement / implementation: Gateway](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/live_gateway.py#L92)
- Constraint: Read-only estate boundary; no identity fallback

## Native query routing
Selects the installed source SQL, Fabric or model route for the admitted layer. The model does not choose credentials or arbitrary endpoints.
Placement: job-dia-worker; effective deployment unverified.
Inputs: bound query, layer, timeout. Outputs: bounded rows or native error.
- [Enforcement / implementation: NativeQueries.__call__](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/investigative_native.py#L32)
- Constraint: Installed route and native result contract
- Failure edge: e89

## Read-only XMLA
Checks model bindings then invokes the Linux .NET helper or Windows reader. Bounds the timeout and withholds raw errors that could contain connection details.
Placement: worker â†’ Power BI XMLA; effective deployment unverified.
Inputs: model binding, query, access token in memory. Outputs: rows or sanitized failure.
- [Enforcement / implementation: read](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/xmla_query.py#L24)
- Constraint: XMLA_EVALUATE gateway authorization; no writes

## Managed identity / Key Vault
Resolves a configured secret reference for server-side transport authentication. Secret values are never displayed by this explorer. Pinned estate vault: kv-dia-d5dd7d65; declared names: anthropic-api-key, openai-api-key, dia-api-token. These are references, not values.
Placement: worker â†’ Key Vault; effective deployment unverified.
Inputs: validated reference, managed identity. Outputs: in-memory credential.
- [Enforcement / implementation: secret](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/managed_identity.py#L105)
- Constraint: Gateway authorization and reference validation

## Retain case evidence
Creates and saves case evidence references used by subsequent tool results and citations. Evidence records are distinct from a model assertion about their meaning.
Placement: job-dia-worker; effective deployment unverified.
Inputs: tool or model record. Outputs: evidence ID.
- [Enforcement / implementation: Investigator.evidence](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L264)
- Constraint: Checkpoint persistence and retained references

## Validate cited numbers and IDs
Resolves finding references against retained queries, evidence and admitted layers. A plausible explanation cannot authorize invented evidence.
Placement: job-dia-worker; effective deployment unverified.
Inputs: draft, queries, evidence, layers. Outputs: validated references or rejection.
- [Enforcement / implementation: reformat](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/delivery_references.py#L22)
- Constraint: Evidence binding and literal result validation

## Target, measure and scope coverage
Checks selected-target coverage and candidate resolution from the case. Reuse must preserve the selected question scope.
Placement: job-dia-worker; effective deployment unverified.
Inputs: draft, case. Outputs: coverage acceptance or failure.
- [Enforcement / implementation: candidate_resolution](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/delivery_coverage.py#L122)
- Constraint: Selected target and candidate proof

## Delivery contract
Validates the structured final answer against its case. Business explanation, calculation and unresolved parts remain evidence-bound.
Placement: job-dia-worker; effective deployment unverified.
Inputs: finding, case. Outputs: validated delivery or refusal.
- [Enforcement / implementation: validate](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/conclusion_contract.py#L30)
- Constraint: Required answer fields and case consistency
- Failure edge: e92

## Evaluator role
Sends a question/draft/evidence packet for structured review. Code distinguishes blocking and advisory findings according to enabled flags. Pinned estate config declares Anthropic claude-opus-5-5; the installed run specification can override routing, so the current deployed model is unverified.
Placement: job-dia-worker; effective deployment unverified.
Inputs: evaluation packet, evaluator instructions. Outputs: structured evaluation.
- [Enforcement / implementation: evaluate](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/delivery_evaluator.py#L94)
- Constraint: Response schema; configured slim/advisory policy
- Failure edge: e91

## Delivery repair role
Starts from the rejected draft and recorded reason. Uses the evaluator model to repair the flagged issue and revalidates the result. Pinned estate config declares Anthropic claude-opus-5-5; the installed run specification can override routing, so the current deployed model is unverified.
Placement: job-dia-worker; effective deployment unverified.
Inputs: rejected draft, reason, retained evidence. Outputs: repaired draft.
- [Enforcement / implementation: Investigator.repair_delivery](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L379)
- Constraint: No invented facts; target repair preserves cause and citations
- Failure edge: e93

## Preserve draft evidence
Prevents a target repair silently discarding the previous cause or citations. A weaker fallback cannot replace the protected explanation unnoticed.
Placement: job-dia-worker; effective deployment unverified.
Inputs: repaired draft, previous draft. Outputs: accepted repair or rejection.
- [Enforcement / implementation: protect_target_repair](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/delivery_repair_context.py#L14)
- Constraint: Cause and citation preservation

## Bound rejected-delivery retries
Tracks rejected drafts at the same evidence frontier. Three identical rejections or six revisions without new reads stop the loop in this pinned code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: reason, draft, query frontier. Outputs: retry context or stop.
- [Enforcement / implementation: Investigator.record_delivery_rejection](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L720)
- Constraint: No-tool/repeated-draft bounds
- Failure edge: e94

## Ask-back mailbox
Publishes a grounded question and waits for its bound reply. After the default 1800 seconds, it records an assumption using the first recorded choice; with no choice it returns no answer.
Placement: job-dia-worker; effective deployment unverified.
Inputs: case ID, question, reply mailbox. Outputs: answer or recorded timeout assumption.
- [Enforcement / implementation: wait](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_pause.py#L23)
- Constraint: Question-key binding; explicit timeout assumption
- Failure edge: e85
- Failure edge: e87

## Resume same case
Resumes the same engine with the user answer and settles the saved case row. It does not restart the investigation from scratch.
Placement: job-dia-worker; effective deployment unverified.
Inputs: case ID, engine, answer. Outputs: continued outcome.
- [Enforcement / implementation: resume](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_pause.py#L57)
- Constraint: Case identity and NEEDS_INPUT state
- Failure edge: e86

## Secret-safe captures
Rejects recognizable credential material and configured secret values before recording. This is not a guarantee that arbitrary business PII is removed.
Placement: job-dia-worker; effective deployment unverified.
Inputs: serialized record. Outputs: safe record or refusal.
- [Enforcement / implementation: _safe](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/planner_recording.py#L32)
- Constraint: Secret patterns and known secret values

## Finalize outcome
Assembles the retained outcome, evidence and timing. Unresolved evidence and routing remain explicit rather than being silently filled in.
Placement: job-dia-worker; effective deployment unverified.
Inputs: case state, queries, finding. Outputs: final outcome.
- [Enforcement / implementation: Investigator.finish](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L768)
- Constraint: Retained facts and conclusion contract

## Answer projection
Projects the recorded outcome for channel display. Formatting does not make a new AI call or infer missing values.
Placement: dia-demo-web; effective deployment unverified.
Inputs: worker outcome. Outputs: answer/evidence presentation.
- [Enforcement / implementation: present](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_service.py#L48)
- Constraint: Display uses retained result fields

## Capture and result retrieval
Reads private saved progress and final captures. Missing final evidence is represented as a capture failure, not an invented verdict.
Placement: dia-demo-web â†’ Blob storage; effective deployment unverified.
Inputs: run ID, capture reference. Outputs: progress or saved outcome.
- [Enforcement / implementation: Captures](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/demo_cloud_captures.py#L15)
- Constraint: Bounded capture references
- Failure edge: e97

## Recover saved portal state
Restores replay or native execution state using persisted references. A refresh reads retained state rather than automatically submitting another ticket.
Placement: dia-demo-web; effective deployment unverified.
Inputs: history row, control, captures. Outputs: restored UI state.
- [Enforcement / implementation: restore](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/demo_cloud_installation.py#L49)
- Constraint: Reference type and identity validation

## Stop and reconcile execution
Records a stop intent and requests termination through the existing runner. Native status reconciliation determines whether the run slot can be released.
Placement: dia-demo-web; effective deployment unverified.
Inputs: case ID, authorized caller. Outputs: stop state.
- [Enforcement / implementation: stop](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_cloud_stop.py#L23)
- Constraint: Ownership and native execution reconciliation

## Bundle/config preflight
Validates materialized configuration and references before intake. This prevents incompatible deployment bundles being discovered only in a paid ticket.
Placement: job-dia-worker; effective deployment unverified.
Inputs: config, blueprint, estate, materialized files. Outputs: validation result.
- [Enforcement / implementation: validate_materialized](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/demo_bundle_preflight.py#L13)
- Constraint: Schema and local-reference validation

## Worker dry preflight
Loads the exact materialized worker configuration and emits a preflight receipt. It exits without intake or estate reads.
Placement: job-dia-worker; effective deployment unverified.
Inputs: bundle folder. Outputs: CONFIG_VALIDATED_NO_INTAKE receipt.
- [Enforcement / implementation: run](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/demo_image_preflight.py#L10)
- Constraint: No ticket or AI call

## Estate scan
Uses installed metadata collectors, graph dependencies and metered reads to build the estate catalog. Optional interpretation is a separate configured path; a scan is not a business ticket.
Placement: job-dia-graph-scan; effective deployment unverified.
Inputs: scan config, installed metadata ports. Outputs: catalog and scan records.
- [Enforcement / implementation: _execute_one_scoped](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/scan_estate_graph.py#L263)
- Constraint: Scope, usage meter and installed identities

## Estate readiness
Checks retained discovery, inventory, binding and verification receipts. Missing proof is reported as a readiness gap rather than guessed.
Placement: job-dia-worker; effective deployment unverified.
Inputs: manifest, pins, receipt index. Outputs: readiness report.
- [Enforcement / implementation: assess](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/estate_readiness.py#L360)
- Constraint: Pinned receipt and scope checks

## Estate config validation
Validates named connections, identities, layers, model configuration and installed bindings. Configuration cannot contain embedded secret values or expected fixture answers.
Placement: job-dia-worker; effective deployment unverified.
Inputs: estate JSON. Outputs: validated config or errors.
- [Enforcement / implementation: validate](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/estate_config.py#L14)
- Constraint: Schema, references, limits and connection binding

## No ticket-hardcoding guard
Build tests check runtime admission and estate configuration for prohibited ticket-specific controls. Test expectations and fixture files are separated from live policy.
Placement: CI; effective deployment unverified.
Inputs: tracked source/config. Outputs: test pass or failure.
- Constraint: Literal audit and estate expected-answer guard

## CI and image shards
Builds the tracked-code worker image and defines eight offline shards. Draft pull requests skip the shard job unless separately dispatched; green checks must be interpreted with this condition.
Placement: GitHub Actions; effective deployment unverified.
Inputs: commit, workflow trigger. Outputs: test/image artifacts.
- Constraint: Offline image staging and shard coverage

## Staged deployment and rollback
Prepares separate web revisions and preserves the live revision. Deployment records distinguish staging checks, promotion and rollback; this explorer does not deploy anything.
Placement: Azure Container Apps; effective deployment unverified.
Inputs: qualified image, revision configuration. Outputs: staging revision or rollback record.
- Constraint: Zero-traffic staging and explicit promotion checks

## Offline/evaluation graders
Validates grader provider/model separation for evaluation runs. Grading is separate from the ticket evaluator and is not automatically invoked by every demo ticket.
Placement: evaluation runner; effective deployment unverified.
Inputs: investigator, primary, secondary, reviewer configs. Outputs: validated grading setup.
- [Enforcement / implementation: validate_graders](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/adapters/provider_runtime.py#L136)
- Constraint: Provider/model separation and dev-provider exclusion

## get_definition
Fetch retained DAX, SQL, notebook or view code for an admitted node. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## get_lineage
Explore admitted dependencies and activate their known native routes. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## get_job_runs
Read native run/load accounting; this tool does not start a job. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## get_refresh_history
Read refresh facts and schedule without inferring an unread automatic-update setting. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## get_security_definitions
Read roles and security mappings within reader permissions; never impersonate. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## list_candidates
Rank and optionally check up to five named candidates. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## contribution_analysis
Compare bounded grouped results; contribution is not itself causal proof. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## row_layer_diff
Compare bounded keyed results and distinguish truncation from absence. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## get_target_candidates
Read the installed plausible target inventory when present. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## check_target_candidates
Compare candidate scalar reads at the stated precision before unique selection. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## record_trace
Trace a supplied record key and distinguish present, absent, duplicate and failed reads. Inputs and bounds are shown in the exact registry code.
Placement: job-dia-worker; effective deployment unverified.
Inputs: schema-declared arguments. Outputs: structured evidence.
- [Enforcement / implementation: ReadTools.registry](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/investigation_read_tools.py#L194)
- Constraint: Visible admitted nodes, layer bindings and schema limits

## get_evidence
Retrieves retained evidence by ID without a fresh estate query. It does not authorize a new source read.
Placement: job-dia-worker; effective deployment unverified.
Inputs: evidence ID. Outputs: saved evidence body.
- [Enforcement / implementation: Investigator.dispatch](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/ai_investigation.py#L276)
- Constraint: Existing case evidence binding

## Azure hosting frame
Recorded services: dia-demo-web, job-dia-worker, dia-teams-bot and dia-servicenow-connector. They are separate processes; current effective revision and scale are not established by this static snapshot. Config also names job-dia-graph-scan and job-dia-collectors in rg-dia-platform.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## Container Apps environment / registry
Deployment code names cae-dia-platform in southcentralus. Published images use ghcr.io/bcsnpc/data-investigation-agent; exact current image digests require deployment readback.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## Platform PostgreSQL
Recorded database investigator stores platform state in dia_state, web state in dia_web and connector state in dia_servicenow. Connector grants are limited to its dedicated schema; effective current grants are not freshly read.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## Blob capture storage
Platform blob storage carries immutable ticket descriptors and retained captures. Exact current web ABAC role assignments and all container prefixes are unverified in the pinned deployment records.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## Connector identity permissions
Receipt records dia-servicenow-connector managed identity and Key Vault Secrets User scoped to servicenow-dia-client-id, servicenow-dia-client-secret and servicenow-webhook-secret. The API caller assignment is separate from incident OAuth permissions.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## Budget alert deployment
Budget admission is enforced in code. The complete current Azure budget-alert resource list is not established by this pinned snapshot.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## External systems
Worker routes reach Azure SQL, Fabric SQL and Power BI XMLA; channel adapters reach Teams/Bot Service and ServiceNow. Provider calls leave the estate boundary and include admitted ticket context and evidence, not only metadata. Practice named application connection uses sql-orderops-9696025.database.windows.net / ordersops under source-reader. No connection string is embedded in this explorer.
Placement: recorded deployment; effective deployment unverified.
Inputs: configuration / recorded deployment. Outputs: service or documented boundary.
Status note: Static source and records only; current deployment completeness is unverified.

## Saved-run inspector
Reads a finished saved investigation and resolves its native capture. Older presentation-only replays have no retained model-call audit; this route does not start a run.
Placement: dia-demo-web; effective deployment unverified.
Inputs: saved investigation ID, authorized user. Outputs: safe inspector projection or refusal.
- [Enforcement / implementation: inspect_saved](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_inspector.py#L276)
- Constraint: Read-only finished capture; authorized browser user; no service access

## Capture projection
Projects retained events, evidence and usage into a safe display model. Unrecorded facts stay unavailable; private prompts, credentials and thinking are excluded.
Placement: dia-demo-web; effective deployment unverified.
Inputs: saved investigation ID, authorized user. Outputs: safe inspector projection or refusal.
- [Enforcement / implementation: project](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_inspector.py#L129)
- Constraint: Read-only finished capture; authorized browser user; no service access

## Inspector access checks
The browser-only GET endpoint denies Teams/service callers, enforces account access and reports missing or unavailable captures. It cannot invoke an investigation.
Placement: dia-demo-web; effective deployment unverified.
Inputs: saved investigation ID, authorized user. Outputs: safe inspector projection or refusal.
- [Enforcement / implementation: cloud_facade](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/scripts/investigator/demo_cloud_auth.py#L32)
- Constraint: Read-only finished capture; authorized browser user; no service access

## Behind the scenes stage view
Groups retained events by recorded roles and actual investigator turns. Bookkeeping stays in details; E labels reference existing evidence in capture order.
Placement: browser; effective deployment unverified.
Inputs: safe projected capture. Outputs: stages and evidence labels.
- [apps/demo-kit/inspector.js](https://github.com/bcsnpc/data-investigation-agent/blob/2851a5c160bcefae82dc99acce0953d481f0d2f0/apps/demo-kit/inspector.js): symbol location unverified
- Constraint: No invented turn groupings; no investigation execution