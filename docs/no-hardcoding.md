# Admission policy and deployment audit

Branch: no-hardcoding. Base commit: `07217bc1` (servicenow-connector), fast-forwarded before implementation. The deployed portal files from `06e5a8b6` and Teams files from `9d4b311a` were imported because the deployed components do not share one branch head. PR #445 targets demo-kit. Offline qualification and staged deployment are complete; the two approved live checks finished (results below).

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

Final literal inventory: 3,310 matching lines, zero runtime violations after removal. Each retained match has a file/line and disposition in the JSON inventory.

Verified so far:208 saved presentation replays;22 browser tests;55 ServiceNow channel tests;34 Teams tests;7 report routing tests. All used zero AI calls and zero estate reads. Further tests and deployment results will be appended after completion.

Final qualification at 051164b0: CI47261334655 passed all eight offline image shards and the complete repository suite (6,508 passed,64 skipped). Published channel runtime source9523d680 differs from that tested commit only in documentation, an explicit replay-check helper and the corrected budget-error test assertion. Web revision dia-demo-web--no-hardcoding-1203 staged at zero traffic; promotion and live checks pending. Frozen worker images unchanged.

Deployment: web revision no-hardcoding-1203 passed staging and main authentication, unauthenticated401, saved-result rendering and explicit Replay checks. Actual Teams and ServiceNow managed-identity session/history calls returned200 on both hosts. Promoted100%; rollback remains dia-demo-web--admission-report-1203b. Teams and ServiceNow revisions no-hardcoding-1203 are Healthy; both API endpoints now use main. ServiceNow readiness true and processing enabled. Teams has no /health route (404 is not a readiness assertion); native revision health and authenticated service calls are the checks. Portal owner-wording run5bea5d11ae504ccab5416ca6de974f85 asked which report; operator selected Inventory Health e1b8e1 from the real choices, as identified in docs/demo-new-tickets.md. No preset intake or wording eligibility was used. Live result pending.


Rollback command (recorded old revision, no identity changes):

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--admission-report-1203b=100 dia-demo-web--no-hardcoding-1203=0 dia-demo-web--teams-budget70=0
```

The existing approved `servicenow-staging` callback remains for staging; no app-registration changes were needed. The earlier Teams staging label remains on its previous zero-main-traffic revision; the bot now calls the main URL. No new grants or secrets were created.

Evaluation boundary: the public API accepts only live and explicitly selected replay. The separate evaluation policy is tested for trusted runner authorization and versioned sealed-ticket membership. Existing frozen evaluation controllers were neither changed nor run; integration of this helper into their next unfrozen revision remains unverified. This deployment does not expose an evaluation override to portal, Teams or ServiceNow callers.

Live metadata-only policy readback: HealthNet Operations resolves to the HealthNet estate and returns `This estate is reserved for testing.`; no HealthNet investigation was submitted. A direct POST without the browser's required CSRF headers returned403; the same authorized browser request with the normal headers returned200 and that policy message.


Final inventory dispositions: 3,210 documentation/evidence/fixture/build/evaluation-tooling matches, 98 audit-signature or regression-assertion matches, and two explicit example-text matches. All 3,310 entries include file and line in `docs/no-hardcoding-literal-inventory.json`; none are runtime violations. The detector is a finite known-literal guard plus structural estate-oracle checks, not a claim of semantic proof over arbitrary future constants.

Portal live smoke: the owner's new wording was admitted, asked for the report, and ran once after the explicit documented report choice. Case `5bea5d11ae504ccab5416ca6de974f85`: Unresolved, 302.183 seconds, six AI calls, $0.973386 actual provider usage. It read the upstream and downstream totals but drafted no supported cause; the unchanged evaluator rejected delivery. This is successful arbitrary-wording admission, **not a successful investigative answer**. No engine fix or rerun was made.

ServiceNow incident `INC0010010` received the same normalized wording (first sentence in Short description, remainder in Description). It offered the portal's saved answer or Run live. The operator explicitly chose Run live, then chose the same report through the numbered ask-back. New case `36b3c187e2614c6ebc7732efb1d4eb59` finished: Deviation, 189.614 seconds, six AI calls, $1.076995. Customer-visible answer and engineering work notes were read back on the incident, and its reservation settled to the actual cost. The incident remains In Progress for the human repair handoff; DIA did not resolve it automatically.


## Final live checks

| Channel | Result | Engine time | AI calls | Actual USD |
| --- | --- | ---: | ---: | ---: |
| Portal | Unresolved: draft did not explain the cause; evaluator rejected it | 302.183 s | 6 | 0.973386 |
| ServiceNow | Deviation: duplicate rate-version join explains the extra units | 189.614 s | 6 | 1.076995 |
| Total | Two live investigations, no retries | | 12 | 2.050381 |

Both admitted the owner's previously unseen wording without a text allow-list, then asked for the ambiguous report. The ServiceNow submission preserved the same wording with a paragraph break between Short description and Description. It offered the saved portal result first; Run live was explicitly selected. Neither outcome was substituted or silently replayed. These are admission/channel checks, not a claim of identical stochastic answers or a newly graded accuracy score. Actual spend exceeded the approximate $1.50 estimate by $0.550381, stayed within existing approved limits, and no additional run was admitted.

The ServiceNow answer reconciled upstream 7,661 to Gold/model/report 8,765, attributing the extra 1,104 units to duplicated product-rate versions. The portal had relevant evidence but did not deliver that cause. This investigation-quality difference is retained for follow-up; no prompt, evaluator or reasoning repair was made during these checks.

Runtime images are recorded in `docs/no-hardcoding-verification.json`. Screenshots and full retained smoke results are local under `.local/no-hardcoding/`; no secrets or plaintext sealed answers were added. Main traffic remains on `dia-demo-web--no-hardcoding-1203`; both channel revisions use the same suffix and the main API. No merge or tag.

Post-check ServiceNow ledger readback: committed USD4.931191. With the unchanged USD8 stop and USD4 admission forecast, the next ServiceNow live run will be refused (USD0.931191 short of the forecast). No cap was raised or reservation reset. A further live ServiceNow run needs an owner-approved budget change.

## Final portal confirmation — 4 December 2026

This supersedes the earlier portal outcome above; the original results remain recorded. After the generic scope-bound evidence reuse and draft-preserving repair fixes, the owner approved one replacement portal run following a $0 deployment-bundle preflight. Case `8f936d22d5d54bffb42d4d41ebf6d428` used the same owner wording and the explicit Inventory Health e1b8e1 ask-back choice.

| Item | Final live result |
| --- | --- |
| Verdict | DEVIATION |
| Checked totals | Gold/model 8,765 versus source/Bronze/Silver 7,661; gap 1,104 |
| Cause | The Gold movement-to-rate join matches multiple rate versions and duplicates units |
| Investigation time | 288.022 seconds (4m 48s) |
| Portal admission to completion | 331.61 seconds, including startup and report choice |
| Actual Anthropic cost | $0.898622 |
| AI calls | 6: 2 intake, 3 investigator, 1 evaluator |
| Draft disposition | First draft delivered; zero repairs |

The first draft passed the blocking question gate, but was **not unconditionally evaluator-approved**. The unchanged slim evaluator passed question, target and numerical support; it retained an advisory unsupported-claim finding for the uncited model-to-Gold Direct Lake binding (`approved=false`, `blocking_rejection=false`, `would_reject=true`). The cause and numerical reconciliation were delivered without repair. See [the complete live confirmation and deployment record](saved-delivery-live-confirmation.md).

The preceding startup-only attempt failed schema validation before intake, made zero AI calls and cost $0. The compatible deployment bundle then passed the exact-worker dry preflight before staging promotion; no guard or permission was relaxed.

For the PR #445 merge, the deployed web revision stays `dia-demo-web--delivery-a1ad5fb0d`. This documentation/merge operation performs no deployment, new live run or change to `main`. Teams and ServiceNow remain on their existing revisions.
