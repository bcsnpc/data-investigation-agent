# Admission policy change (qualification in progress)

Branch: no-hardcoding. Base commit: `07217bc1` (servicenow-connector), fast-forwarded before implementation. The deployed portal files from `06e5a8b6` and Teams files from `9d4b311a` were imported because the deployed components do not share one branch head. PR #445 targets demo-kit. No deployment or live smoke has happened yet.

## Completed source audit, before the correction pass

The following audit records the source at `bcc24f67`. It is not a claim that deployment or qualification is complete. Reads were local code/config/history only; no sealed answers were opened.

| Area | Finding and disposition |
| --- | --- |
| Live admission | Cloud exact-text eligibility, launcher estate-name exceptions, ticket-selected blueprints and saved intake were removed in the preceding commits. Shared authorization/mode/budget policy has no wording input. Evaluation's separate policy function still needs integration verification at the trusted runner boundary. |
| Examples and saved answers | Examples fill text only. Replay requires explicit saved-run selection. Saved matching cannot authorize live admission. |
| Channel routing | Teams, ServiceNow and portal use the shared installed-report resolver. Authentication identity allow-lists remain required; they are not ticket-text lists. |
| Deployment amounts | Monetary limits moved to validated deployment configuration, preserving approved values; ledger state was not reset. |
| Legacy display | `apps/demo-kit/demo.js:4` contains a hard-coded native-ID/database/model-name-to-layer dictionary, covering both practice and hospital installations. Remove the entire dictionary; use captured canonical layer labels and lineage bindings. Unknown bindings must stay unknown. |
| v5 display | `apps/demo-kit/v4.js` consumes `q.layer` and lineage nodes; no equivalent installation-name dictionary was found. Its producer, `scripts/investigator/demo_projection.py`, derives labels from captured context. Verify both renderers with renamed synthetic metadata. |
| Practice config | `installation.fixture_states` was removed in the preceding commit but only retained in git. Recover the exact records from the base into a separate fixture file; do not discard acceptance definitions. |
| Infra configs | `infra/estates/fixture.json`, `fixture-code-git.json`, and `fixture-lineage-proposer.json` still contain `fixture_states`, including arithmetic notes. Move each intact into the test/fixture area. |
| Acceptance consumers | `acceptance_context.state_definition` reads embedded states; known-domain checks load the infra manifest; fixture rebuild/apply tooling also consumes states. Give acceptance explicit fixture-file loading, retain state hashes, and keep ordinary estate loading free of expectations. |
| Guard coverage | Current literal guard omits `infra/estates` and frontend JavaScript. Extend coverage; add structural checks for expected-answer fields in all estate JSON, plus display-map guards. Generic verdict enums, technical configuration identifiers and approved budget values are not expected answers. |

The existing line-by-line inventory is `docs/no-hardcoding-literal-inventory.json` (3,302 matches at this checkpoint). Its zero runtime violations reflects the earlier, narrower guard, not completion of the newly expanded audit. Documentation, captured evidence, evaluation/build fixtures and regression assertions are retained outside live decision paths; the refreshed inventory must identify new violations and their disposition. No claim is made that a finite literal list detects every conceivable business constant.

Remaining correction pass: migrate fixture definitions with hash-preservation tests; remove the display dictionary; strengthen guards; rerun saved replays, full suite and eight image shards. Then stage and validate deployments before the two approved live practice checks. Frozen investigation images and HealthNet controls remain unchanged.

Normal live admission is based on authenticated authorization, the estate mode and the existing budget checks. Its shared policy deliberately has no ticket text, ID, expected value or verdict argument. Public APIs reject evaluation mode. Evaluation admission is a separate trusted-runner function requiring a sealed dataset version and ticket membership. Replay requires an explicitly selected saved-run identifier and never calls the live runner.

Practice fixture is live. HealthNet is evaluation_only: normal submissions receive ?This estate is reserved for testing.? Existing saved results remain readable. No sealed answers or remaining controls were opened or changed.

Removed: native HealthNet name special case; cloud exact-text allow-list; native ticket-specific spec selection; cloud qualified-blueprint selection; saved-intake bypass in ticket materialization and clarification; example-text routing in the portal; example preset fields copied into new live requests; UI estate-name special cases. Examples only populate question text.

Correction-pass implementation: all 29 state definitions across four configs moved verbatim to `tests/fixtures/estate-states/`. The migration receipt records original commit, source/destination and each unchanged state hash. `acceptance_context.with_fixture_states` loads them only when explicitly requested; known-domain acceptance uses the separate file. Legacy `dia demo` and fixture rebuild commands accept `--fixture-states PATH`; rebuild writes any generated states separately. Estate manifest validation now rejects embedded fixture states. The legacy renderer's installation-specific dictionary is removed; captured graph layer bindings supply labels and reset between runs. v5 retains its metadata-based projection. Unknown bindings do not receive guessed labels.

Focused correction checks: 57 tests passed, followed by 14 acceptance/display tests including exact migration hashes and arbitrary renamed display bindings. No live changes or model calls. Final full-suite, eight-shard and deployment results remain pending.

Additional qualification: 208 saved results passed explicit API replay admission and returned unchanged (none missing request metadata); 38 saved native outcomes retained classifications and recorded delivery-contract results; 152 demo tests passed. These are offline saved-evidence checks, not new model answers. The shared structured-call execution ceiling also reads deployment configuration now, retaining the approved three-dollar value; the deployed frozen worker remains unchanged. Earlier full-suite runs found stale error-name assertions, corrected without relaxing their budget-refusal checks.

Estate validation distinction: the configuration/schema checks pass in tests. Running `dia estate validate` without the required discovery snapshot correctly refuses `DISCOVERY_INCOMPLETE`; this is not new readiness proof and the requirement was not bypassed. Deployment retains the installed catalog and existing access.

Teams now calls the same metadata-based report resolver as the portal and ServiceNow. Saved matching only offers an explicit saved/live choice. Authentication allow-lists remain: they authorize people and service identities, not ticket wording.

Budgets are validated integer microdollars in config/deployment/admission.json. Demo stop remains 70 dollars, protected credit 8 dollars, conservative admission forecast 4 dollars and per-ticket limit 3 dollars. The demo cap field equals the existing effective 70-dollar hard admission bound; this grants no additional spend. ServiceNow retains forecast4/stop8/cap10. Teams retains forecast3.25/stop8/cap10. No ledger reset or permission expansion.

The literal inventory records file, line, match and disposition in no-hardcoding-literal-inventory.json. Generic verdict enums are not expected answers; numeric validator bounds and deployment budgets are not ticket expectations. The build guard checks known ticket identifiers/expected totals, full business-ticket prose, and removed content-selected configuration keys in runtime policy, routing, engine and estate configuration. It does not decrypt sealed answers. Documentation, grading/evaluation fixtures and regression assertions remain separate from live admission.

Literal inventory: 3,302 matching lines, zero runtime violations after removal. Each retained match has a file/line and disposition in the JSON inventory.

Verified so far:208 saved presentation replays;22 browser tests;55 ServiceNow channel tests;34 Teams tests;7 report routing tests. All used zero AI calls and zero estate reads. Further tests and deployment results will be appended after completion.
