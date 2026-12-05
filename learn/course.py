"""Course editorial plan. References are resolved against PIN, never live HEAD."""
PIN='2851a5c160bcefae82dc99acce0953d481f0d2f0'
PATHS=['Foundations','The agent','Knowing an estate','Safety and operations']
# module: path, title, conceptual teaching notes, four source boundaries + focused assertions.
MODULES=[
(0,'DIA in one picture','A ticket is a request to explain a discrepancy, not permission to modify data. Follow the boundary from an authenticated channel into admission, a worker, bounded reads, evidence and a checked answer. An AI role is a call with a particular instruction and output contract; it is not automatically a separately hosted service. The current Investigator owns its next action. Older ledger/frontier code is retained and must not be mistaken for the current tool loop.',[
 ('worker','Follow the ten-step lifecycle','test_round23_reasoning.LoopTests.test_ai_chooses_queries_not_frontier_and_repeats_use_stored_evidence'),
 ('composition','Read Python through the composition root','test_admission_policy.AdmissionPolicyTests.test_normal_has_no_content_input'),
 ('investigator','Distinguish a role from a running process','test_round23_reasoning.LoopTests.test_completed_triage_is_given_to_model_without_an_extra_lookup'),
 ('finish','Read an outcome and run your first assertion','test_round23_reasoning.LoopTests.test_budget_stop_not_mistaken_for_empty_query')]),
(0,'Hosting and deployment','The web app accepts requests; the worker job executes investigations. Managed identities and configuration connect them to storage and services. A source declaration is not proof of effective cloud permissions. The dated Azure deployment snapshot verifies revision traffic and selected grants; balances and untested data-plane permissions remain unverified. Staging and rollback are operational controls, distinct from reasoning correctness.',[
 ('launch','Separate the web app from the worker job','test_investigator_harness.HarnessTests.test_submit_failure_retains_safe_diagnostics_and_never_repeats_start'),
 ('secret','Understand Key Vault and managed identity','test_catalog_gateway.CatalogGatewayTests.test_cloud_reader_is_configured_without_claiming_authentication_or_calling_cli'),
 ('capture','Separate PostgreSQL state from Blob captures','test_demo_saved_replay.SavedRetryTests.test_failure_then_success_is_consumed_once_in_recorded_order'),
 ('preflight','Validate before staging and rollback','test_admission_policy.AdmissionPolicyTests.test_budget_config_validation')]),
(0,'Channels','Portal, Teams and ServiceNow are entry and presentation layers around the shared investigation service. They should not decide the technical cause. Caller authentication, explicit confirmation and idempotency are separate from reasoning. A saved answer must be labelled rather than silently substituted for a new live run.',[
 ('portal','Enter through the portal and API','test_admission_policy.AdmissionPolicyTests.test_replay_requires_selection'),
 ('teamscards','Confirm a Teams ticket before starting','test_teams_channel.IntentAndCards.test_confirm_missing_fields_and_explicit_start'),
 ('snow','Process a ServiceNow incident safely','test_servicenow_channel.ServiceIdentityTests.test_exact_machine_and_configured_caller'),
 ('snowpoll','Return an answer without resolving the incident blindly','test_servicenow_channel.ServiceIdentityTests.test_no_teams_state_stop_or_other_caller')]),
(1,'Admission and budgets','Admission answers whether execution is authorized, not whether a ticket is familiar. Normal mode uses identity, estate mode and available budget. Evaluation is bound to a trusted runner and sealed dataset version. Replay requires an explicit saved run. Amounts are validated configuration; reservations and uncertain usage must not be confused with confirmed provider cost.',[
 ('admission','Admit any wording under the normal policy','test_admission_policy.AdmissionPolicyTests.test_normal_has_no_content_input'),
 ('evaluation','Separate live, evaluation-only and replay','test_admission_policy.AdmissionPolicyTests.test_evaluation_requires_trusted_runner_and_versioned_seal'),
 ('budget','Validate caps and stop before a read','test_round23_reasoning.LoopTests.test_budget_stop_not_mistaken_for_empty_query'),
 ('slot','Keep one execution and account for uncertainty','test_round23_reasoning.LoopTests.test_unknown_pending_request_is_not_reissued_on_resume')]),
(1,'The orchestrator','The orchestrator passes explicit data between stages and persists progress. It is the control plane around model calls, not another unconstrained model. Each Investigator turn proposes an action; dispatch and validation decide what can run. A checkpoint binds the case and context so a resumed process does not casually repeat an uncertain operation.',[
 ('worker','Follow orchestration and hand-offs','test_round23_reasoning.LoopTests.test_completed_triage_is_given_to_model_without_an_extra_lookup'),
 ('investigator','Replay recorded turns through the real loop','@recorded'),
 ('ask','Pause for a missing user fact','test_demo_v4.PauseTests.test_free_text_mailbox_reply_bound_to_exact_question_and_idempotent'),
 ('resume','Resume the same case, not a new ticket','test_demo_v4.PauseTests.test_engine_resume_preserves_queries_evidence_and_usage_without_reinitializing')]),
(1,'AI roles and providers','Intake resolves what the user is asking, investigation selects checks, and the evaluator reviews the proposed delivery. Their instructions and schemas differ even when the provider is shared. The adapter turns a role request into a provider payload, reserves cost and records usage. A fake transport in these labs is not an AI call and proves wiring rather than answer quality.',[
 ('intake','Identify each role and its contract','test_round23_reasoning.LoopTests.test_delivery_tool_schema_matches_scalar_numbers_and_layer_id_renderer'),
 ('scope','Inspect the scoped context and definitions','test_ledger_investigator.JustInTimeTests.test_ordinary_tool_context_contains_summary_and_id_not_raw_definition'),
 ('anthropic','Build an Anthropic call without sending it','test_round23_reasoning.ProviderTests.test_standard_native_tool_call_body_and_investigator_budget'),
 ('usage','Track tokens, reservations and provider failures','test_round23_reasoning.ProviderTests.test_provider_failure_keeps_charge_uncertain')]),
(1,'Intake and target resolution','A report name is not always unique. Resolution uses catalog containment, the supplied page/visual and the user\'s chosen scope. Numbers, dates and record identifiers are different claims. A missing figure is not zero. Ask-back is justified only when available candidate checks cannot decide; it must not silently choose another report.',[
 ('routing','Resolve the estate and report boundary','test_round23_intake_queries.IntakeTests.test_wrong_report_page_or_visual_never_substituted'),
 ('intake','Preserve numbers and comparison meaning','test_demo_engine_fixes.DemoFixesTests.test_generic_comparison_preserves_precision_and_does_not_bind_source'),
 ('tool-check_target_candidates','Check candidates before asking','test_round23_reasoning.LoopTests.test_asking_before_checks_rejected'),
 ('screenshot','Treat screenshots as input, not query evidence','test_round23_reasoning.ProviderTests.test_screenshot_model_audit_omits_image_and_personal_values')]),
(1,'Tools and the query path','The model proposes a tool call. The consumer validates its arguments, binds SQL/DAX to admitted objects and sends only permitted reads through the gateway. A row cap limits returned rows; it does not mean SUM sees only that many source rows. A rejected query, a timeout and a successful BLANK result are distinct states.',[
 ('tools','Read the tool registry and dispatch contracts','test_round23_reasoning.LoopTests.test_delivery_tool_schema_matches_scalar_numbers_and_layer_id_renderer'),
 ('sql','Compile accepted and rejected SQL','test_round23_intake_queries.IntakeTests.test_investigative_convert_is_read_only_and_legacy_capability_unchanged'),
 ('dax','Compile accepted and rejected DAX','@dax'),
 ('gateway','Authorize the exact route and bounded read','test_catalog_gateway.CatalogGatewayTests.test_exact_compiler_catalog_keeps_user_table_guards_and_no_sys_authority')]),
(1,'Evidence','Evidence is retained observation with identity and provenance, not an attractive sentence. Citing an ID must resolve to the original successful query or definition. Reusing a result is valid only for the same target and scope. A later successful retry does not rewrite the earlier failure; both remain inspectable.',[
 ('evidence','Create a deterministic evidence reference','@evidence'),
 ('references','Bind a citation to its actual query','test_delivery_references.ReferenceTests.test_exact_query_roles_are_reformatted_without_mutating_input'),
 ('coverage','Reuse only the same target and scope','test_saved_target_delivery.SavedTargetDeliveryTests.test_scope_changes_refuse_reuse'),
 ('query','Retain retry occurrences and supersession','test_demo_saved_replay.SavedRetryTests.test_failure_then_success_is_consumed_once_in_recorded_order')]),
(1,'Checks, evaluator and repair','Code checks and AI evaluation are separate gates. Code can reject a nonexistent citation or a mismatched target without asking a model. Evaluation reviews whether the supported explanation answers the question. Repair should start from the rejected draft and retain its cause and citations, changing what was flagged. Exhaustion or uncertainty must not manufacture a confident answer.',[
 ('contract','Pass and fail the delivery contract','test_saved_target_delivery.SavedTargetDeliveryTests.test_both_original_portal_drafts_pass_code_without_rewriting_cause'),
 ('evaluator','Separate evaluator judgment from code checks','test_slim_delivery_evaluator.SlimEvaluatorTests.test_raw_all_checks_preserved_but_only_question_blocks'),
 ('repairprotect','Repair without losing the correct cause','test_saved_target_delivery.SavedTargetDeliveryTests.test_target_repair_keeps_portal_cause_and_citations'),
 ('retry','Bound repair attempts and keep a handoff','test_round23_reasoning.LoopTests.test_query_rejection_can_be_corrected_and_error_retained')]),
(2,'Scan, catalog and lineage','Scanning collects native metadata within an authorized boundary. A graph edge is supported by a report definition, model binding or transformation code; names alone are not proof of lineage. Permission gaps are observations, not permission to elevate. Static snapshot extraction in this course does not establish current estate readability.',[
 ('scan','Scan a saved metadata snapshot','@scan'),
 ('tool-get_lineage','Read dependencies instead of guessing links','test_round23_intake_queries.IntakeTests.test_catalog_dependencies_and_measure'),
 ('tool-get_definition','Keep exact native definitions','test_demo_v4.ProjectionTests.test_exact_excerpt_uses_retained_native_span'),
 ('readiness','Distinguish configured from observed readiness','test_catalog_gateway.CatalogGatewayTests.test_cloud_reader_is_configured_without_claiming_authentication_or_calling_cli')]),
(2,'Estate configuration','An estate describes installation facts: connections, layers, modes, bindings and role references. It must not encode a ticket\'s expected answer. Multiple named SQL connections allow each layer to resolve to the right database. Validation is offline structure and completeness checking; it is not proof that a live credential currently works.',[
 ('config','Validate the estate schema offline','test_estate_manifest.ManifestTests.test_fixture_and_unimplemented_estate_validate_without_transport'),
 ('admission','Apply estate modes without text matching','test_admission_policy.AdmissionPolicyTests.test_reserved_estate_message'),
 ('readiness','Check declared bindings before execution','test_estate_manifest.ManifestTests.test_closed_keys_missing_roles_audits_scopes_and_references_fail_named'),
 ('config','Keep expected answers out of config','test_no_ticket_hardcoding.NoTicketHardcodingTests.test_estate_answer_guard_checks_nested_fields_not_only_known_totals')]),
(3,'Guardrails','Guardrails are executable boundaries. Read-only syntax validation does not replace authorization; authorization does not establish the truth of a conclusion. Ticket data, screenshots, query results and native code are untrusted inputs. The enforcement inventory links each explicit raise/assert site and each inventoried safety boundary to pinned code; completeness of effective external policy remains unverified.',[
 ('gateway','Read-only syntax plus object authorization','@sql_reject'),
 ('webhook','Authenticate a channel request','test_servicenow_channel.ServiceIdentityTests.test_no_teams_state_stop_or_other_caller'),
 ('references','Refuse invented or failed evidence','test_delivery_references.ReferenceTests.test_failed_query_still_cannot_support_a_successful_finding'),
 ('redaction','Redact before displaying captured content','test_demo_inspector.InspectorTests.test_sensitive_values_never_reach_projection')]),
(3,'Failures and fallbacks','Failure is part of the result, not permission to silently start again. A timeout, policy refusal, unknown pending model call and failed delivery require different treatment. Retry must preserve identity and scope. An unresolved handoff should state established facts and missing evidence, rather than inventing a cause or implying a failed run answered the ticket.',[
 ('query','Keep errors distinct from empty results','@query_error'),
 ('investigator','Do not repeat an uncertain model operation','test_round23_reasoning.LoopTests.test_unknown_pending_request_is_not_reissued_on_resume'),
 ('snowfail','Show a run failure rather than a false verdict','test_demo_inspector.InspectorTests.test_unknown_historical_cost_is_not_reported_as_zero'),
 ('ask','Handle ask-back timeout explicitly','test_demo_v4.PauseTests.test_timeout_uses_recorded_candidate_and_emits_assumption')]),
(3,'History, replay and Behind the scenes','Replay consumes retained data and must be labelled. It can prove behavior against a recording, not current data correctness. Behind the scenes projects recorded events and code references; it must not invent a model call or duration that was not captured. Historic raw evidence is retained while safe presentation hides sensitive fields.',[
 ('replay','Select a saved answer explicitly','test_admission_policy.AdmissionPolicyTests.test_replay_requires_selection'),
 ('capture','Consume saved reads in recorded order','test_demo_saved_replay.SavedRetryTests.test_other_scope_never_reuses_a_saved_response'),
 ('projection','Project captured roles and values safely','test_demo_inspector.InspectorTests.test_only_captured_events_and_specialized_roles'),
 ('inspector','Separate missing capture from zero activity','test_demo_inspector.InspectorTests.test_replay_without_audit_does_not_invent_ai_steps')]),
(3,'Testing','A useful regression reproduces the failing invariant and tests its negative control. Mocked transport means the real consumer is exercised with controlled external behavior; it does not mean an estate was verified. Shards divide work, not correctness criteria. Keep expected values in fixtures and tests, never in live admission or reasoning.',[
 ('config','Run one named test and explain its assertions','test_admission_policy.AdmissionPolicyTests.test_normal_has_no_content_input'),
 ('dry','Run a small test shard without a container','@shard'),
 ('repairprotect','Add a scope-sensitive regression','test_saved_target_delivery.SavedTargetDeliveryTests.test_scope_changes_refuse_reuse'),
 ('budget','Prove the lab safety boundary','@safety')]),
(3,'Tools around the product','Grading, fixtures and deployment helpers surround the product but do not belong to normal ticket reasoning. Graders need a defined rubric and controlled answers; synthetic fixture success is not a production accuracy score. Operator scripts may write or deploy and therefore are read as source only here. Optional live work is an explicit user action, never an automatic lab.',[
 ('grader','Keep grading outside the demo loop','test_admission_policy.AdmissionPolicyTests.test_evaluation_requires_trusted_runner_and_versioned_seal'),
 ('display','Render a saved result for Teams and ServiceNow','@render'),
 ('preflight','Inspect operator tooling without running it','@hardcoding'),
 ('stop','Plan read-only Azure checks and explicit live work','test_admission_policy.AdmissionPolicyTests.test_obsolete_saved_intake_never_changes_new_ticket')])]
