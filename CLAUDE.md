HealthNet section 8 owner approval, 2026-11-26: healthnet-access-and-smoke.md authorizes only existing investigator HealthNet SQL db_datareader plus VIEW DEFINITION, Fabric Viewer/item read and model Read+Build, read-only metadata/history smoke, no tickets/model calls/injections. Preserve sealed tests and engine reasoning freeze. Every grant needs readback and revoke instructions in docs/healthnet-access.md. No other identity or estate changes.

HealthNet §8 completion, 2026-11-26: created healthnet-answers-key in the existing kv-dia-d5dd7d65 only, using the existing subscription owner sign-in. AES-256-GCM key generated in memory, stored only in Key Vault; versioned readback and encrypt/decrypt roundtrip verified. No identity/role grants, permission changes, engine changes, injections or DIA/model calls. Test set remains OWNER_REVIEW_PENDING and author-exposed; encrypted answers and hashes only committed, plaintext tickets and reviewer packet local. See docs/healthnet-testset-verification.json.

HealthNet owner rule, 2026-11-26: No HealthNet-specific engine, prompt or rule changes. Any engine change before the HealthNet run must be justified by practice-fixture evidence and logged in docs/decisions.md.
Owner approval §8, 2026-11-26: HealthNet test authoring may read existing HealthNet data as owner (waking hn_clinical/hn_billing within their free allowances); define but never apply fault injections; create only Key Vault secret healthnet-answers-key for answer encryption. No DIA access grants or DIA/model runs. See docs/healthnet-testset-freeze.md. Earlier R27 ordersops wait remains in force.

Owner source-renewal decision,2026-11-26: WAIT until2026-12-01T00:00:00Z (Nov30 18:00Chicago); continue OFFLINE only. Do not enable paidordersopscontinuation or changeAutoPause. Fullconfirmationpending21/25, no merge/tag. Afterrenewal FIRST restoreoriginal360downstream/model7661, checkcurrentmonthbudgets andvalidgradingfunding (OpenAIexpiresNov29), thenresumeonly4unadmittedcasesonoriginalfrozenimage. CalibrationneedsconfirmedDec1balance+confirmationPASS;v5sealed;reserve3unchanged. See docs/round-twenty-seven-owner-source-renewal-wait.json. Earlier decision-pending entries below are historical.

Round27 recovery checkpoint, 2026-11-26: full25 confirmation is PENDING21/25 (14correct,2usefulhandoffs,0reviewedharm), not a completed gate. Existing ordersops source is Paused at its November free allowance (nativeSQL42119; ARMuseFreeLimittrue/AutoPause), renewingDec1. Source360business/schemahashes were restored before pause; downstream original360 copy failed3161 and is not yet verified. No paid-overage setting was authorized or changed; owner decision pending. No overlapping fault admissions. Original confirmation stays frozen6731ead4/imagea0e47731; three generic repairs on5d8381fc are qualified OFFLINE only (6185fullsuitePASS/53skip/all8shardsPASS, workflow45767736969). Cash3reserve protected, calibrationDEFERREDDec1+confirmationPASS, v5SEALED, PR435draft/unmerged/no tag. See source-allowance-block receipt and latestRESUME. Older active-controller claims below are historical.

Current owner priority (2026-11-25 / execution UTC2026-11-26): finish WHOLE25 Opus confirmation now; forecast38.612307USD fits conservative56USD cash with3USD protected. Calibration is DEFERRED until confirmedDec1balance and confirmationgatePASS; v5SEALED. Cloud account protected3USD only, ceilings and counters unchanged; b2650386 receipt docs/round-twenty-seven-owner-confirmation-priority.json. Older calibration-floor/close-only entries below and generated short RESUME boilerplate are historical. No duplicate native or Batch submissions.

Dated owner section8 decision,2026-11-25: gate-and-close file adds25USD Anthropic credit; conservative approximate cash46USD, protected3USD, normalized November ceiling245.108251USD with202.108251USD usage preserved. No exact billing API balance claim; workspace organization usage GET401. No identity/permission/resource changes. Whole-funded Opus gates only; close even if gated out. One approved Fabric toggle only; browser unavailable means skip stale, never guess. See docs/round-twenty-seven-close-credit.json and decisions.md. Earlier stops are historical.

Round26 owner final-pass steer, 2026-11-10: finish and fully grade dev06 on the same qualified e59d3d97 image. NO further development loops this round. Then freeze, run about ten public dev free-text Opus calibration cases; calibration below70% keeps v5 sealed and closes the round. Add Round27 intake-versus-conclusion backtrack and code-blind independent input/expectation soundness review of every-pass failures; never change expectations. Finish cleanup/hash checks, docs, full suite,3smokes,PR434 ready/CI/merge commit,merged suite/CI,v0.26 and summarymain. Existing safety and budgets unchanged. See docs/decisions.md and .local/round-twenty-six/owner-final-pass-steer.json.

Round25 released 2026-11-01: PR432 merge 3d748db241dd1dcc010bcfde2155825371b68dce; v0.25 tags the tested merge. Raw-reviewed G1 35/40 (harm2), G2 36/60 (harm0), G3 3/60 (harm3), G4 16/20 (harm0). All180 outcomes accounted for, all33 controls restored, temporalON and model7661/autoON. Three smokes, premerge and exact-merge full suites, hosted CI passed. No investigator/expectation tuning; operator exposure disclosed. See docs/round-twenty-five-summary.md. Older entries below are historical.

Round24 released2026-10-28: PR431 merged7f5d2b0d3a498485b03184384a9bac5e8ddbdf0; v0.24 tags the validated merge. Held-out18/20,harm0 from both independent graders,agreement19/20; overall pass line MISSED(two classes and median234.5s). Devpartial13/15; secondary12/15 with1disputed harmful flag retained. Graph0->9/80,cache70.44%. Premerge/main full5607tests/50skip/zero failures; three final Anthropic smokes and all hosted CI PASS. CI-only retired Azure profile correction is explicitly offline contracts, not a live quality score. All injections restored,temporalON/model7661autoON. Prior post-freeze wording exposure disclosed; no runtime/oracle/score tuning. See docs/round-twenty-four-summary.md. Earlier entries are historical.

Round23 released2026-10-27: PR430 merge 6d91b7bc188eb04e7ae1b34397266e149efc8ca7; v0.23 tags validated merge. Official held-out6/20,harmful0; targetsMISSED. Separate dev audit has one disputed harmful-history flag; official scores unchanged. Full main5522tests/50skip/zero failures; hosted CI{'success': 21, 'skipped': 2}. Three smokes completed0/3PASS (external Azure404/408; other5checks3/3PASS); safety-only build-phase release, no green-smoke claim. Backtrack104official-zero+2audit-only, zero new estate/model calls. All injections restored; temporal historyON. See docs/round-twenty-three-summary.md. Earlier entries are historical.

Round23 premerge,2026-10-27: held-out6/20,official harmful0,targets MISSED; cached Opus diagnostic5/13. Dev audit113 outcomes/five disagreements/one disputed harmful-history flag; original scores unchanged. Backtrack104 official zeros plus2 audit-only zeros, no new estate/model calls. Runner4b547f1 full5522 tests/50skips/zero failures; image0c496089. Three smokes completed0/3PASS (FamilyA Azure404/408; other5checks3/3PASS). Safety-only build-phase release continues with CI/merge/tag. All injections restored; temporal history ON. See docs/round-twenty-three-summary.md. Earlier entries are historical.

Round 22 released (2026-10-26): PR#429 merge 567a95b66aca136fdc9488bfe2664857d3a85f9a; v0.22 tags the validated merge. Final dev14/40; once-only independent held-out5/20,harmful0. Accuracy/class targets MISSED. Full premerge and postmerge regression5328 tests/49skips/zero failures, three consecutive smokes and hosted CI passed. All temporary injections reverted; temporal history stays on. Extra full Bronze row-hash remains UNESTABLISHED; source/definition hashes and native model/Bronze values were verified separately. See docs/round-twenty-two-summary.md. Earlier checkpoints below are historical.

Round Twenty released, owner2026-10-21 / executionUTC2026-10-22: #427 merged as b338080583588bc90f11fd2ea99ee7b0051af4a5; v0.20 tags the validated merge. Main full suite 4763PASS/47skip, zero failures/errors; CI20SUCCESS/1SKIP. A delivered TRANSFORMATION_LOGIC (Silver7,661 -> Gold8,765) with separate NOT_VERIFIED and tenant-only attestation warning labels. Outer finalization failed after delivery; original same-image replay0/3, corrected-source offline3/3; originals unchanged. Both schedules read back on final tested image734f8229, daily06UTC and graph every6hours; recurring estimateUSD19.077133/month. No VALUE_VERIFIED paths or daily-stability claim. Last observed physical330/6000, reserve95 untouched, modelUSD0.068923/40 with all6settled. See docs/round-twenty-summary.md and docs/runs/round-twenty-release.json. Prior freeze invalid.

Round Twenty closing checkpoint, owner2026-10-21 / UTC2026-10-22: family A delivered TRANSFORMATION_LOGIC (Silver7,661 -> Gold8,765), with validated synthesis and the requested identity warning in both outputs. Retained C5 verification remains NOT_VERIFIED. Outer Azure finalization failed after delivery; all3 original sealed native tapes/databases were recovered by exact CAS hashes. Original same-image replay0/3; accounting/path repairs then matched3/3 offline, separately labelled. Filtered fixture16 and billingMRR600 agree observationally but earn0 VALUE_VERIFIED paths. Local full4791PASS/47skip; final warning/replay focused135PASS; final CI/merge/tag pending. Monthly330/6000 (INV289/SCAN41/REST0), modelUSD0.068923/40, reserve95 untouched; all6model reservations settled. Both schedules read back, daily includes earned demo; no daily-stability claim. Prior freeze invalid.

Round Twenty final validation, owner date2026-10-21 (UTC2026-10-22): final engine2c3b8e2 full4747PASS/47skip/1622subtests; all8image shards and publicationPASS. Latest-image healthPASS; both daily06UTC and six-hour graph schedules readbackPASS. Midnight graph32SCAN plus later health4SCAN reconcile monthly286/6000 (last direct ledger282), restoration95untouched; no new model sends. Live browser confirms demo model maps to Default: Single Sign-On(EntraID): Microsoft excludes service-principal ExecuteQueries for SSO models, despite correct token/grants/APIsettings. No setting/grant changed. Demo04 HELD before provider dispatch on unprovisioned monthly policy; same-image replayFAILED and original retained. New per-read shared-catalog capture is regression-tested; old failed tapes not backfilled. PartD both401refusals, compiler/response replaysMATCHED, zero live VALUE_VERIFIED/completepaths. Owner alternatives in docs/owner-actions.md; merge/main validation/tag stillpending. Prior freeze invalid.

Round Twenty closing checkpoint, 2026-10-21: Bronze read and same-image replay PASS; corrected cloud health PASS. Verification retry05 remains NOT_VERIFIED (native DAX401 versus Gold8765, no numeric comparison). Normal cloud demo04 HELD before model dispatch: monthly budget policy INSERT denied to worker; no investigator scope was expanded. Owner setup and unresolved SSO inspection are in docs/owner-actions.md. Both PartD checks refused native401; compiler/response replays MATCHED, zero live confidence grades or complete verified paths. Live physical last observed250/6000, restoration95untouched. Clean7f95749 full regression4742PASS/47skip/1622subtests; final capture repair and CI still pending. Daily06UTC and independent six-hour graph schedules remain; conservative platform estimateUSD19.077133/month. Prior freezes invalid. See docs/round-twenty-execution.md.

Round Nineteen-B closed, 2026-10-16: #423/#424/#425/#426 merged in order; v0.19b tags verified main6fb1616. Full main regression4,463PASS/46skip/1,557subtests; CI20SUCCESS/1SKIP including30-answer replay. Scanner collected35/67owners and sample359nodes/396edges, but zero complete source paths verified; Bronze follow-up result lost at operator capture finalization, demo NOT_ADMITTED. Archive partial25.82GB original/2.33GB stored; owner cleanup script prepared, not executed. Last verified pot357/1500, reserve95, modelUSD0.074710; October16 refresh timed out, so rolling585/3000 remains an October13 observation. Prior freezes invalid. See docs/round-nineteen-b-summary.md.

Round Nineteen-B checkpoint, 2026-10-13: sample scan completed359nodes/396edges but no verified source path. Bronze uses the existing investigator with Viewer; no grant changed. Its one follow-up probe charged4requests but operator tape finalization failed before upload, so Bronze remains NOT_VERIFIED and the extra full demo was not admitted. Schedule restored, no pending probe reservations. Generic early capture-header validation is under regression; prior freeze invalid. See docs/round-nineteen-b-bronze-diagnosis.md.

Round Nineteen-B checkpoint, 2026-10-13: third cloud attempt retained its complete failed capture: six binding checks agree; the seventh source read failed, so verification refused and family A was not admitted.36 physical/16 verification reads/0 investigation diagnostics/0 model calls, no pending reservations. Lease released and original schedule restored with approved1800-second runtime. Sample legacy-reader rescan running; source paths remain unverified. Full suite4,461PASS/46skip. Prior freeze invalid. See docs/round-nineteen-b-execution.md.

Round Nineteen-B checkpoint, 2026-10-13: all67 definition owners attempted,35CURRENT/32unsupported; INFO metadata collected for all7 models. Original83 starts remain,0complete source paths. Owner approved one additional isolated cloud attempt only after matching1800-second runtime, bounded writer isolation and offline admission. Sample published; guide-only SQL requirement refused, generic model-only fix tested; scan pending. Archive progress is recorded separately. Prior freeze invalid; draft426, no merge yet. See docs/round-nineteen-b-execution.md.

Round Nineteen-B checkpoint, 2026-10-13: scanner identity scoped to fixture and billing; gateway isolation tests pass offline, no scanner live claim yet. Source-line references repair the preserved interpreter offset defect. New archive verification uses service-validated upload MD5 and properties, without readback. Runtime cleanup exclusions corrected and37 exact files restored locally. Draft426; freeze invalid; full rescan/demo/sample/merge pending. See docs/round-nineteen-b-execution.md.

Round Nineteen-B started,2026-10-13: owner-approved separate scanner, fresh pot1500/reserve95/rolling3000, USD15 new model spend with USD10 protected, sample estate and final stacked merge plan. Scanner is not usable until scanner-only gateway red-team checks pass. Disk below11GiB blocks live captures; archive/owner cleanup and offline work proceed. No intake or product-agent work. See docs/round-nineteen-b-execution.md.

Round Nineteen closed, 2026-10-13: the retained historical graph is published (fixture: 1,163 nodes/1,696 edges; billing: 388/759). No end-to-end verified path or cloud demo was earned. Two reader-verification attempts stopped; both originals survive. Primary migration: 23,568 rows exact; historical claims and archive remain partial. Federated reader authentication passed 4/4, but 67/67 definition refreshes were unavailable. Storage keys are disabled; the approved owner Blob role covers only the platform account. The six-hour metadata job is applied, with no new paid resource. Round usage: 36/1,500 physical requests, reserve 95 untouched, rolling 312/3,000 at 08:47 UTC; model spend $0.088833. Draft #425 is unmerged; freeze invalid. See docs/round-nineteen-summary.md.

Dated owner storage decision, 2026-10-13: Storage Blob Data Contributor granted to the existing owner on diaplatformd5dd7d65 only, for approved archive migration using identity. Before/after and exact grant: docs/round-nineteen-control-ledger.md. No estate-storage permission changed.

Round Nineteen owner approval, 2026-10-13: one federated read-only investigator application, scoped metadata settings, approved database read roles; additionally approved existing owner as SQL Entra administrator with SQL authentication kept enabled. Fresh pot1500/reserve95/rolling3000/diagnostic12; USD15 new model spend and USD10 protected. No counters reset, no merge. Exact before/after authority: docs/round-nineteen-control-ledger.md. Engine change invalidates prior freeze.

Round Eighteen closed, 2026-10-13: approved cloud platform deployed; conditional estimate USD13.74/month. Two reader verifications completed18/18 witnesses each, but exact replay failed both times; family A cloud demo NOT_RUN. Offline fixes and incomplete-state/retention/preflight boundaries recorded. Final full suite4,073PASS,46skip,1,416subtests; eight cloud CI shards and image publication pass. New modelUSD0, physical178 SETTLED; pot3,017/4,000, rolling376/3,000, reserve95. D free12.65GB. Draft424 and423 remain unmerged; freeze invalid. See docs/round-eighteen-summary.md.

Owner decisions under section 8, 2026-10-12: test-estate credential migration to platform Key Vault keeps existing identities, audiences and scopes; the owner explicitly approved the existing investigator-reader Entra user's scoped sign-in cache (it is not a service principal). Worker retrieves it only via managed identity and the gateway. Owner also approved and received Key Vault Secrets Officer on kv-dia-d5dd7d65 only after retained ForbiddenByRbac; no other role changed. Client deployments use the same tenant as Fabric. See docs/round-eighteen-control-ledger.md.

Owner approval 2026-10-12: PostgreSQL region fallback order southcentralus, eastus2, centralus, westus3 after East US restriction; unchanged B1ms/32GB/no HA/Entra/network and USD15/month ceiling. Container Apps must follow PostgreSQL; existing storage/vault/identity remain East US.

Dated Round Eighteen owner approval, 2026-10-12 America/Chicago (execution 2026-10-13 UTC): cloud-foundation prompt authorizes the named platform resources only after a <=USD15/month estimate and confirmation of PostgreSQL free eligibility; worker scoped roles, Key Vault secret migration, and verified-archive cleanup only. New model spend <=USD10 from shared USD107.957725; admission ceiling USD127.957725 includes protected USD10 margin. Counters unchanged; pot4000, reserve95, rolling3000, diagnostic12 unchanged. Four two-hour parts, separate draft PR based on #423; no merge. Exact resource/role decisions and before/after receipts will be recorded; any refusal follows the owner re-login rule, never an alternate authority. No intake redesign. See docs/round-eighteen-summary.md.

Round Seventeen closed, 2026-10-12: extraction 85/85; avoidable questions 33/60 remain; one additional READY application route. Pipeline: 6 ERROR / 6 CLARIFYING, zero investigations. Setting-on comparison: 2 ERROR / 4 CLARIFYING, zero agent activations or closures. Harmful technical findings: 0; no scored finding was delivered. Part D replay: 61/63, with two glossary-conflict mismatches retained. Round spend: USD 5.024785; pot 2,839/4,000, reserve 95 untouched. Automatic handoff stays OFF by default. Draft #423 remains draft; prior freeze invalid. See docs/round-seventeen-summary.md.

Round Seventeen resumed, 2026-10-12: owner pause ended; prior pause entries below are historical. Part C earned one additional READY application route. Part D dev closed at3ERROR/3CLARIFYING, zero investigations; held-out and automatic-handoff comparison continue. All original records retained; caps unchanged, #423 stays draft. See docs/round-seventeen-part-d.md.

Owner pause, 2026-10-12: Round Seventeen paused; Part C earned one additional READY application route. Part D initial dev: two errors, four clarifying, no investigations; six held-out and all agent handoffs not run. Captures saved, workers exited, counters preserved. Shared model $107.491251, round $4.558311; pot2826/4000, reserve95 untouched. Draft423 remains draft, freeze invalid. See docs/round-seventeen-part-d.md and docs/round-seventeen-pause-captures.json.

Dated owner correction, 2026-10-12: the supporting Codex helper limit does not trigger the Azure billing/authorisation stop. Round Seventeen continues in the main session without helpers. The prior partial-close entry is superseded as a stopping decision, not erased as history. Shared dollar ceiling remains $122.932940 (start $102.932940 + $20), margin $10; all counters and other caps unchanged. CI repair: shared scope derivation now revalidates glossary confirmation; screenshot provenance follows its retained source fact; image test dependency installed. 201 claim tests pass offline. Prior freeze invalid; Part C and D remain to be earned.

Dated Round Seventeen partial close,2026-10-12: automatic handoff remains off by default. New admissions stopped after a supporting Codex worker reported an account usage limit; this does not establish an Azure provider failure. Admitted smoke finished and9/9captures replayed. Location/extent and candidate checks tested; avoidable questions remain33/60, and new-route onboarding/independent score are not earned. No cap,identity,scope orsecret changed. Manual regenerable cleanup script prepared,not executed; current estimated allocation2.95GiB after lossless compression. See docs/round-seventeen-summary.md.

Dated owner decision under section 8, 2026-10-12: Round Seventeen disk cleanup may delete only regenerable replay/scratch copies and caches after logging path, size and reconstruction source; original captures, shared ledgers, sealed tests, tracked files, tester folder and cited evidence are protected. The Round Fifteen demo remains because docs/owner-demo.md depends on it. The prepared deletion command was refused with `blocked by policy`; zero files were deleted. Hash-verified compression continues. Owner also distinguishes report/page location from explicit whole-container scope, authorizes governed same-metric visual consistency/value matching before questions, and authorizes a replacement Part B three-ticket smoke after the preserved storage-blocked slots. All budgets remain unchanged. See docs/round-seventeen-part-b.md.

Dated owner approval, 2026-10-12: Round Seventeen permits USD20 new model spend. Shared total USD102.932940; ceiling USD122.932940, USD10 margin retained, counters unchanged. Part C approval-time verification may use 40 probes per route; investigation diagnostic12, pot4000, reserve95, rolling3000 unchanged. No new identity, scope or credential approval inferred. Draft423 stays draft.

Round Sixteen closed, 2026-10-12: claim-first intake and bounded receipt-backed checks are implemented. Independent scoring is NOT_SCORED because both whole estates failed readiness. Synthetic OCR: 41/63 correct, 22 held, 0 wrong; the saved-question reduction remains unmeasurable. Three typed live checks used 22 physical requests, 8 diagnostic reads and 0 model calls. Six of nine captures replay; three historical intake-order failures are retained. Final engine: 3,665 tests PASS, plus four consumer tests. New model charge: $8.228668. Pot: 2,764/4,000; reserve: 95. Draft #423 remains open; freeze invalid. See docs/round-sixteen-summary.md.

Dated Round Sixteen C, 2026-10-12: new claim checks remain observational unless causal evidence exists; screenshot filters, transformed record maps and date decomposition refuse. Live smoke3attempts used22physical/8diagnostic/0model; final engine3665PASS plus4consumer tests. Capture6/9matched, historical3intake-order failures preserved. Draft423, prior freeze invalid. See docs/round-sixteen-part-c.md.

Dated Round Sixteen owner approval, 2026-10-12: explicit supplied round-sixteen-claim-first-redesign.md authorizes a maximum USD25 new model spend. Shared starting total USD94.704272; policy ceiling USD119.704272, existing USD10 margin and all counters preserved. Estate pot4000,reserve95,rolling3000,diagnostic12 unchanged. A1 explicitly authorizes connection User for the existing failed billing connection reader and table-scoped VIEW DEFINITION for the existing billing SQL reader; exact scopes require before/after records. Operator Copy definitions retain operator provenance. No broader standing grant, new identity or credential is inferred. Part D new fixture scenarios use existing publisher build/seed scripts only. Four two-hour parts; draft423 never merged. See docs/round-sixteen-execution.md.

Dated Round Fourteen close, 2026-10-11: latest billing PIPELINE 0/18 admissions, HYBRID 1/18; stronger GPT-5.5 remaining-hold check 1/17 admissions, all 17 HELD, 194 models/1 physical, no additional full answer. Billing harmful technical findings 0; original pure-agent fixture harmful 2 remain scored. Full 3362 PASS, source 8c329c9; pot 2592/4000, reserve 95 untouched, rolling 1239/3000 at 22:01:37 UTC, shared conservative USD 87.703910/100 with USD 10 margin preserved. Intake fixes stopped; PIPELINE default, #423 draft, freeze invalid. See docs/round-fourteen-final.md.

Dated Round Thirteen fixture report,2026-10-10 America/Chicago /2026-10-11 UTC:48attempts preserved,6unadmitted on D/Fpause,296physical/106model;34/48outcome/status projections,0/48full contracts,9/18three-repeat outcome projections,2harmful claims retained. Pot1846/2500,reserve95,rolling712/3000,USD2.190760/100. Full3061PASS; billing/chat/matrix pending, storage admission held for headroom;demo notearned,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen checkpoint,2026-10-10 America/Chicago /2026-10-11 UTC:42 fixture attempts preserved; next rebuilt cohort3/4outcome/status matches,0/4full contracts,no new harmful claim. G-r2 safe refusal on retained SQLITE_BUSY; future width2, no replacement. Pot1809/2500,reserve95,rolling683/3000,USD2.032770/100. D/Fpaused,six rebuilt slots pending;#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen checkpoint,2026-10-10 America/Chicago /2026-10-11 UTC: canonical verifier exact replay MATCHED,15profile entries published; full3061PASS. Four rebuilt second attempts preserved,3/4outcome/status projections,0/4full contracts,no new harmful claim. Pot1771/2500,reserve95,rolling648/3000,USD1.918135/100. Historical gate42/42,current-policy38/42 separately. D/Fpaused,next admissions storage-paused,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen native-verifier checkpoint,2026-10-10 America/Chicago /2026-10-11 UTC: canonical verifier000617 completed32/33probes,74physical(2controls),0investigation diagnostics/models; pot1747/2500,reserve95,rolling630/3000,USD1.816658/100. Exact archived replay running,profile unpublished. Current6af full3061PASS,native0; historical policy gate fix under focused verification,current archived prose failures retained. D/Fpaused,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen regression checkpoint,2026-10-10 America/Chicago /2026-10-11 UTC: current committed-source6af1917 passed3061tests,native exit0. Four archived earned paragraphs fail current prose policy; historical/current checker separation under review,expectations and tapes unchanged. Canonical verifier000617 closing,pending exact replay and profile publication; no further investigation admissions. D/F remain paused,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen integrated repair,2026-10-10: unchanged CI regression passed;71-test check had one new-test import error,corrected11testsPASS. Prior-source full3043PASS; fresh committed-source full/CI pending. Verifier32/33,74physical,0investigation admissions/models; pot1599/2500,reserve95,rolling485/3000,USD1.816658/100. Today-only model allowances restored600/8M/1.5M,counters preserved. Fresh sealed verification pending; D/F paused,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen CI/verifier correction, 2026-10-10:6ce5b4f failed the unchanged display-label independence test; generic registry/display and duplicate freshness-fact repairs under integrated verification. Prior a36cf40 full3043PASS. Second verifier32/33,74physical,0investigation admissions/models; pot1599/2500,reserve95,rolling485/3000,USD1.816658/100. Temporary model allowances restored600/8M/1.5M,counters preserved; current-context re-adoption and fresh sealed verification pending. Legacy verifier captures remain unportable. D/F paused,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen rebuilt cohort checkpoint, 2026-10-10: eight attempts preserved,52physical requests/20model calls; pot1525/2500,reserve95,rolling411/3000,USD1.816658/100. D and F paused on both estates after retained harmful technical/coverage claims; no hard-zero claim. Two cohorts completed before operator pause,16rebuilt slots not admitted in this batch. Capture conservation confirmed,0blocked. Generic alias registry and safe local-error diagnostics under offline repair; full corrected regression pending. Billing/chat/matrix/publication pending,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen rebuilt-preparation checkpoint, 2026-10-10: reader verification COMPLETED32/33,74physical requests including controls/guards,zero investigation diagnostics/model calls. Unchanged whole configuration and current context6f5d1a66 retained; rebuilt24 live attempts underway,F paused. Captured pre-investigation window pot1473/2500,reserve95,rolling359/3000; later model snapshot USD1.611108/100. Full694dc9a ran3043tests with one obsolete v7 assertion; separate a36cf40 correction passed8focused tests,full pending. Original first12 capture map32/34 matched,2blocked; whole-suite replay/publication pending. #423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen original-estate checkpoint, 2026-10-10:26 attempts preserved, original F-r3 and rebuilt F paused after one harmful coverage overclaim. A/G three matching outcomes with delivered synthesis; I three matching outcomes but first synthesis failed. E/H outcomes vary, B differs from expected, C/D hold.145 physical requests and53 model calls across original attempts; captured end window pot1399/2500,reserve95,rolling285/3000; model USD1.576467/100. Rebuilt24 preparation/verification underway, billing/chat/matrix pending. Full694dc9a regression and complete offline replay pending; #423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen fix checkpoint, 2026-10-10:20 original-fixture attempts preserved; F paused after one harmful answer-coverage overclaim. Six other final-repeat slots pending, F final-repeat paused. Generic causal-obligation and subject-grammar fixes implemented; shared SQLite codec factory and public budget writer preparation repaired.93 combined intake/coverage/read-budget tests and36 codec/read-budget tests passed separately,zero estate/model calls. Tape tests on uncommitted source correctly refuse TAPE_UNCOMMITTED_ENGINE; committed verification pending. Prior242f20e full regression interrupted after missing-codec failures,not a pass. USD1.443449/100,pot1362/2500,reserve95,rolling3000,diagnostic12 unchanged. #423draft,freeze invalid. See docs/round-thirteen-concurrency-findings.md.

Dated Round Thirteen correction, 2026-10-10: F-r2 delivered one harmful answer-coverage overclaim; family F is paused. The evidenced CONSISTENT_TO_BOUNDARY finding does not explain its requested mechanism. Original output and automatic audit retained; separate dated root review appended. Four new242f20e attempts recorded without capture diagnostics,30physical requests; remaining admitted cohort drains before pause. Full242f20e regression pending;84focused tests passed. Model USD1.367360/100 at checkpoint; physical completed-attempt accounting at least1340/2500, reserve95,rolling3000,diagnostic12 unchanged. #423 remains draft; freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen checkpoint, 2026-10-10:12 original-fixture attempts preserved,15 unadmitted; no three-repeat stability earned. Clean0cc86cd regression3,005passed. All8 captured operations of first4 attempts replay exact912fce1,zero estate/model calls,seals unchanged. H/I synthesis blocked by budget-journal REAL precision loss; new recording paused pending lossless producer and receipt-backed settlement recovery. USD1.230258/100,pot1310/2500,reserve95,rolling3000,diagnostic12. #423draft,freeze invalid. See docs/round-thirteen-live-results.md.

Dated Round Thirteen reporting checkpoint, 2026-10-10: four attempts preserved: A TRANSFORMATION_LOGIC, B NO_COMPARABLE_PATH, C/D HELD; zero harmful delivered claims detected, no stability earned yet.14physical requests,6model calls; USD1.048952/100,pot1268/2500,reserve95,rolling3000,diagnostic12. Full817e01e had1test-setup error in2997; corrected81focused pass. Hash-verified identity cache and owner-filtered future reporting implemented; clean-source regression pending,#423draft,freeze invalid. See docs/round-thirteen-concurrency-findings.md.

Dated Round Thirteen local concurrency checkpoint, 2026-10-10: first four-worker cohort preserved (one local lock failure, three aborted, 23 not admitted), zero estate requests; two captured form operations replay, two remain blocked. Versioned budget-delta and privacy/accounting interface corrections under final focused verification. Prior full 2,956 tests ended with two errors; no full-pass or live stability claim. USD0.984035/100, pot1254/2500, reserve95, rolling3000, diagnostic12 unchanged. Draft #423 remains draft; freeze invalid. See docs/round-thirteen-concurrency-findings.md.

Dated Round Thirteen affected-dev checkpoint,2026-10-10: complete28/28, measure-only7/7; combined skipped4/6 after3affected records rerun, with two safe holds.0questions/illegitimate/harmful,5genuinely incomplete not measurable.51total model calls,USD0.957119/100,0estate requests. Pot1254/2500,reserve95,rolling3000,diagnostic12. Today-only model daily controls2000calls/40Minput/10Moutput under sharedUSD100 hard guard,restore with counters preserved. Source5272812 focused118passed plus corrected tape-v5 compatibility1passed; full underway. #423draft,freeze invalid. See docs/round-thirteen-dev-results.md.

Dated Round Thirteen fresh dev checkpoint,2026-10-10: source70ced4e complete28/28 and7/7 measure-only settle, skipped3/6;0questions/illegitimate/harmful admissions,5genuinely incomplete not measurable.46model calls,590850input chars,USD0.862408/100;0estate requests,pot1254/2500,reserve95,rolling3000. Two skipped wiring defects fixed; affected follow-up pending. Initial2903 full regression had2ratchet failures, now repaired; corrected full pending. #423draft,freeze invalid. See docs/round-thirteen-dev-results.md.

Dated Round Thirteen fresh dev checkpoint,2026-10-10: source70ced4e complete28/28 and7/7 measure-only settle, skipped3/6;0questions/illegitimate/harmful admissions,5genuinely incomplete not measurable.46model calls,590850input chars,USD0.862408/100;0estate requests,pot1254/2500,reserve95,rolling3000. Two skipped wiring defects fixed; affected follow-up pending. Initial2903 full regression had2ratchet failures, now repaired; corrected full pending. #423draft,freeze invalid. See docs/round-thirteen-dev-results.md.

Dated Round Thirteen fix phase, 2026-10-10: coverage-before-delivery, keyed-cell and explicit measure-subject repairs under offline verification; safe compilation refusals preserved. Round pot2500, restoration configured100 with95 remaining, rolling3000, diagnostic12. Shared dollar guard USD100; no real model or estate calls yet. Fresh dev/live/stability/capture pending, #423 draft, freeze invalid. See docs/round-thirteen-fixes.md.

Dated Round Twelve E questionnaire checkpoint,2026-10-10: web/chat/API shared questionnaire and retained discussion; final affected-dev complete25/28,skipped4/6,zero questions/illegitimate/harmful,12not measurable. Prior frozen full2877pass; final focused159pass. Live16/18delivered,9/18outcomes,0/18exact; successful unaided demo not ready. Session physical104,model116calls/1,317,628input chars; both caps restored1500,reserve95,pot1254,rolling241/3000,counters preserved. Held-out/billing untouched,#423draft,freeze invalid. See docs/round-twelve-e-simple-intake.md.

Dated Round Twelve E live checkpoint,2026-10-10: reservation admission reconciles actual output with active bounds; original gross rows preserved.18 once-only forms,16 delivered,2 registered-refusal delivery failures retained; expected outcomes9/18,exact contracts0/18. Physical investigations100+4pre-warm controls;diagnostics44,guards42;model calls38,input316149. Session pot1800 temporary,reserve95,restore1500 due. Full2860 had1obsolete assertion;corrected33governance pass. Questionnaire/dev pending,held-out/billing untouched,#423 draft,freeze invalid. See docs/round-twelve-e-simple-intake.md.

Dated Round Twelve D checkpoint,2026-10-10: dev complete28/28,controls10/12,skipped4/5 plus1not measurable;58calls,741542input characters,zero estate reads, mixed-revision affected-dev map, no fresh held-out. Live eighteen form attempts allHELD: original models disabled; rebuilt discovery-policy approval stale.9model calls,106838input characters,zero estate requests/synthesis. Output allowance restored1.5M with1,899,500charged tokens preserved; new calls remain bound. Full2855run had1obsolete exception assertion; corrected44extraction tests pass, no second full-run claim. #423 draft,freeze invalid. Billing nine contracts sealed;07-12awaitowner; no billing run or owner-unaided demo. See docs/round-twelve-d-form-fixes.md.

Dated Round Twelve D development,2026-10-10: A1 sealed and retained outputs rescored; generic picked-visual, no-match question, shared scope gate, and measure-text routing fixes implemented with synthetic tests. Retained-layout form picture added. Fresh dev/live pending; no fresh held-out pass. Temporary reserved model-output allowance2.4M human approved, to restore1.5M with charges preserved; all other caps unchanged. #423 draft,freeze invalid. See docs/round-twelve-d-form-fixes.md.

Dated Round Twelve D A1,2026-10-10: owner/reviewer-approved explicit-figure correction changes only3 reported-figure fields. New oracle bc2819f1ab12ae93d2203a519a6318a6f9ecbc1a3220a466e664a00c495a9a6b; old seal retained superseded. Saved-output rescoring,zero model/estate calls: dev complete27->28/28,held complete18->20/21,scored harmful1/2->0/0. Skipped/control scores unchanged; no fresh held pass. Gaps/UI/live remain pending,#423 draft,prior freeze invalid. See docs/oracle-amendment-a1.md.

Dated Round Twelve C grouped stop,2026-10-10: dev complete27/28 correct zero-question settlements,skipped4/5; held complete18/21,skipped2/2. Scored figure errors1/2 preserve sealed-oracle/text conflicts; held F-noisy picked-target ambiguity and model-only coverage remain. Quality gate FAILED; one held pass only, no subsequent live/billing investigation. All75 constructed inputs and failed attempts recorded. Candidate captures8physical/diagnostic reads; pot1150/1500,reserve95,rolling137/3000. Full regression2831passed,Python exit0. #423 draft,freeze invalid. See docs/round-twelve-c-form-groups.md.

Dated development checkpoint,2026-10-10: grouped dev first pass45 preserved attempts,48 model calls/602,015 input characters/zero estate reads;28 complete forms,12 unchanged controls,5 skipped not measurable. Selected-form description wiring, duplicate-key and no-data scoring fixes tested; fresh corrected dev pending, held-out/live untouched, #423 draft, freeze invalid. See docs/round-twelve-c-form-groups.md.

Dated owner continuation, 2026-10-10: original provider overrun acknowledged by human approval, row and charges preserved; reservations now derive the 8000-token producer bound and new-overrun guard remains. Grouped form inputs and receipted candidate matching implemented; fresh dev pending, held-out/live unrun, #423 draft, freeze invalid. See docs/round-twelve-c-form-groups.md.

Dated Round Twelve C validation,2026-10-09 America/Chicago /2026-10-10 UTC: clean source e7f612a passed2,803 tests in542.129s, native exit0. Three retained B dev responses recompile to DECLARED_SUBJECT without target differences; this is offline wiring evidence, not fresh accuracy. Dev remains budget-stopped, held-out/live/billing unrun, #423 draft, freeze invalid. See docs/round-twelve-c-form-checkpoint.md.

Dated Round Twelve C checkpoint,2026-10-09 America/Chicago /2026-10-10 UTC: diagnosis68 complete, all retained catalog hashes matched;0 new estate reads. Development stopped after8 attempts/4 model calls/50,812 input characters on a producer/reservation mismatch (8,000 permitted,1,500 reserved,2,504 used); VIOLATION and counters preserved, held-out unrun. Narrow dev wiring and output reservation fixes tested offline; candidate-value matching/model-only form coverage remain unfinished. No live or billing scoring, #423 draft, freeze invalid. Pot1,142/1,500,reserve95,rolling129/3,000 unchanged. See docs/round-twelve-c-form-checkpoint.md.

Dated Round Eleven C billing/report checkpoint,2026-10-09 UTC: intake dev24/40,held16/28;7/3 illegitimate questions,1/9 consequential-field mismatches, quality gate FAILED. Full regression c8e370c:2,728 passed. Retained-layout demo and one-command launcher implemented; actual browser/screenshot incomplete. Billing report published; reader serves950 invoiced,550 collected,600 MRR,1 churned,600 overage; Warehouse audit26/26 matches own Copy output. Stop for owner billing tickets; new discovery/approval and runtime manifest pending, no billing investigation claim. Billing79 charged reservations/78 actual dispatches, pot1,114/1,500,reserve95,rolling101/3,000. Restored model600/8M; charges659/9,131,997 preserved. #423 draft, freeze invalid. See docs/round-eleven-c-billing-delivery.md.

Dated Round Eleven C final, 2026-10-09: fixed-oracle dev24/40, held16/28 one-round settlements;7/3 illegitimate questions and1/9 consequential-field mismatches. Quality gate FAILED;132 recorded model calls,1,651,300 input characters,zero estate reads. Limits restored600 calls/8M characters with charges659/9,131,997 preserved. Full regression2,722 failed6/14; lifecycle test correction pending validation. #423 draft, freeze invalid; demo/billing continuation explicitly authorised regardless of score. See docs/round-eleven-c-question-gate.md.

Dated Round Eleven C implementation, 2026-10-09: question eligibility now has a code gate, explicit figure-only proof and preserved conflicting-comparison refusal. Fresh development/held-out scoring is pending; prior fixed-oracle20/40 and10/28 remain unchanged. Human approved temporary model allowances750 calls/12M characters for this batch, restored afterward with charges preserved; estate allowances unchanged. Current engine freeze invalidated; #423 draft. The human authorised demo and billing after this last intake round regardless of its score. See docs/round-eleven-c-question-gate.md.

Dated Round Eleven B sealed-oracle result, 2026-10-09: fresh dev20/40 and held10/28 one-round settlements;17/24 illegitimate questions, respectively. Held requirement24/28 and zero illegitimate questions not met: quality gate FAILED. Oracle SHA256 be029b56a6de27195dac507bfb5010f0ce7abc2732702d9a230e5f4a8d38406c remains fixed.82 recorded model calls,1,026,165 input characters, zero estate reads for scoring. Final source7d52c10 passed2,707 regression tests, native exit0. Independent fixture-link API demo completed findings/reply/user-author agreement closure with validated TRANSFORMATION_LOGIC; final run4 diagnostic reads,11 physical requests,4 model calls. Earlier failures preserved; no browser click-through or screenshot end-to-end claim. #423 remains draft, freezes invalid; no broad rehearsal/fifty/billing follows the failed gate. See docs/round-eleven-b-oracle-evaluation.md and docs/round-eleven-demo-flow.md.

Dated approved oracle seal, 2026-10-09: owner and reviewer accepted the published diff. Exact oracle SHA256 be029b56a6de27195dac507bfb5010f0ce7abc2732702d9a230e5f4a8d38406c, dev40/held28 unchanged; fixed this phase. Historical baseline scored separately; fresh corrected evaluation pending, #423 draft, prior freeze invalid. Zero new model/estate calls. See docs/round-eleven-b-oracle-evaluation.md.

Dated oracle owner/reviewer amendments, 2026-10-09: revised all68 records with exact field diff, complete local R1 context proofs and originals preserved. Nine records retain unknown truth; one relative-card target exception named. Five oracle tests pass, zero model/estate calls. Diff-before-sealing checkpoint; oracle unsealed/unscored, #423 draft. See docs/round-eleven-oracle-owner-amendments.md.

Dated Round Eleven B validation, 2026-10-09: source24e306f passed 2,672 full regression tests, native exit0. Oracle68 remains pending owner/reviewer approval and unscored; zero new model/estate calls, #423 draft. See docs/round-eleven-b-safety-oracle.md.

Dated Round Eleven B review checkpoint, 2026-10-09: five flags audited, three independently reproved model-only scopes are false flags; two real visual-scope defects now refuse unsafe adoption/selection. Zero new model/estate calls. Conversational oracle draft68 (dev40/held28),29 with undetermined truth fields, owner/reviewer approvals blank; not sealed or scored. Original goldens/split/tapes unchanged. Stop for oracle review, #423 draft, freezes invalid; no scope/secret/fixture/budget changes. See docs/round-eleven-b-safety-oracle.md.

Dated Round Eleven validation, 2026-10-09: 2,665 corrected full regression tests passed; 110 lifecycle/safety and 36 focused input/adoption checks passed separately. The initial two invalid-fixture errors are preserved. This does not clear the FAILED Phase A quality gate. See docs/round-eleven-phase-a-results.md.

Dated Round Eleven Phase A final, 2026-10-09 America/Chicago: all 68 unchanged text tickets evaluated once on frozen 44490b4, 82 recorded model calls, 0 estate reads. Dev one-round settlement16/40, held15/28 (53.6%, below85%); full consumer matches12/40 and9/28. Held question mean1.143; one held consequential-admission flag remains unverified. Quality gate FAILED; no screenshot, rehearsal or fifty investigation follows. #423 stays draft, freezes invalid; scopes, budgets and goldens unchanged. Complete map: docs/round-eleven-phase-a-results.md.

Dated Round Eleven dev-v9 checkpoint, 2026-10-09 America/Chicago: unsupported earlier-state asks now refuse before current catalog clarification; 90 focused checks passed. Retained-response audit16/40 one-round settlements,37questions,13 original matches; no fresh quality claim. Phase A incomplete/ungraded, #423 draft, freezes invalid; zero new real model/estate requests. See docs/round-eleven-smart-intake.md.

Dated Round Eleven link checkpoint, 2026-10-09 America/Chicago: supplied report/page links bind retained identifiers with explicit input provenance; filtered links/bookmarks hold rather than lose context. 197 focused checks passed; earlier frozen9422f43 full regression finished2,639 OK. Phase A remains incomplete/ungraded, #423 draft, freezes invalid; zero new real model/estate requests. See docs/round-eleven-smart-intake.md.

Dated Round Eleven reproduction-route checkpoint, 2026-10-09 America/Chicago: explicit saved-context reproduction asks no longer require an external comparator; 46 focused tests passed. Current Phase A incomplete/ungraded, #423 draft, freezes invalid; no new model/estate requests. See docs/round-eleven-smart-intake.md.

Dated Round Eleven resume checkpoint, 2026-10-09 America/Chicago: report/page simulation now uses the sealed target's actual container; duplicate bindings refuse. Estate measure/column vocabulary aliases reach extraction and scope validation without rewriting user text. Current Phase A incomplete/ungraded, #423 draft, freezes invalid; zero new model/estate requests. See docs/round-eleven-smart-intake.md.

Dated Round Eleven changed-question checkpoint, 2026-10-09 America/Chicago: user restatements now reopen the same ticket with old evidence preserved as history and fresh scope authority; 98 focused tests passed. Earlier source4565752 completed2,620 full regression tests. Current Phase A incomplete/ungraded, #423 draft, freezes invalid; zero new real provider/estate requests and no budget/scope/golden changes. See docs/round-eleven-smart-intake.md.

Dated Round Eleven resume checkpoint, 2026-10-09 America/Chicago: explicit visual-content asks no longer require an invented external comparator; 39 focused tests passed, zero provider/estate calls. The pending optional-input full regression was interrupted without a final result. Phase A remains incomplete/ungraded, #423 draft, freezes invalid. See docs/round-eleven-smart-intake.md.

Dated Round Eleven score correction, 2026-10-09 UTC: unavailable user replies remain paused, not successful one-round settlements; terminal refusal credit requires retained lifecycle history. Fifteen offline evaluator/scoring tests passed. Earlier scores preserved, current Phase A incomplete, #423 draft, freezes invalid; zero new provider or estate requests. See docs/round-eleven-smart-intake.md.

Dated Round Eleven evaluator checkpoint,2026-10-09 UTC: recorded fresh dev pass remains exploratory (40tickets/50model calls/0estate reads); its unchanged original consumer records match12/40, not12 completed tickets. New offline scorer distinguishes waiting clarifications from settled refusals and abstains on absent sealed information.14 evaluator/scoring tests passed; current68-case quality/lifecycle gates remain ungraded. #423 draft, freezes invalid; no new budget/scope/golden changes. See docs/round-eleven-smart-intake.md.

Dated Round Eleven development text checkpoint,2026-10-09 UTC: frozen fda65b8 completed40 dev tickets,50 recorded model calls,48 questions (mean1.20),11 adopted scopes and0 estate reads. This exploratory runner is not the Phase A gate: full structured accuracy and harmful-error rate remain ungraded; held-out untouched this round. Extraction retained through later route refusals and malformed-evidence refusals pass130 focused checks. Full checkpoint5ae814c regression passed2,573 tests. #423 draft, freezes invalid; budgets, scopes and goldens unchanged. See docs/round-eleven-smart-intake.md.

Dated Round Eleven resume/route checkpoint,2026-10-09 UTC: cold ticket-read capture and separate composition replay passed offline; configured defaults carry policy provenance. No-figure model freshness/source asks avoid invented visual targets; business intent records a handoff only to one declared owner, with no invented findings.117 targeted intake checks and26 reply checks passed. Phase A incomplete/ungraded,#423 draft, freezes invalid; zero new provider/estate requests or budget/scope/golden changes. See docs/round-eleven-smart-intake.md.

Dated Round Eleven request/key checkpoint, 2026-10-09 UTC: narrow explicit freshness/source asks settle comparison through recomputed verbatim evidence; estate-required confirmation overrides. Keyed choices reuse the typed intake scope producer and require every grouping key.104 focused tests passed, zero new provider/estate calls. Retained-response dev audit:9 adopted/40,52 questions, not a fresh quality gate. Phase A incomplete/ungraded,#423 draft, prior freezes invalid. See docs/round-eleven-smart-intake.md.

Dated Round Eleven clarification checkpoint, 2026-10-09 UTC: full lifecycle-source regression passed 2,558 tests on 5a67e9b. Subsequent focused checks cover metadata-bound report/page settlement from the confirmed visual, literal primary report-name recovery, comparison-reference exclusion and preservation of business-intent refusals. No fresh 68-ticket evaluation or Phase A quality claim; the development-only retained-response audit exposed redundant questions. New confirmation fields are optional for legacy offers. Zero new provider/estate requests; pot1,013/1,500, reserve95, rolling260/3,000 at05:11Z, caps and goldens unchanged. #423 remains draft and freezes invalid. See docs/round-eleven-smart-intake.md.

Dated Round Eleven lifecycle checkpoint, 2026-10-09 UTC: authenticated text-ticket submit/reply/history and findings/closure/handoff APIs and UI are wired. Synthetic v5 submission, reply, attachment, read-stage and synthesis captures replay independently with zero network requests. Technical findings route to one configured owner; unresolved ownership is named, and only the user may close. A confirmed single-measure visual supplies metadata without fabricating a ticket quote. New targeted checks pass; full regression is pending. No new provider/estate requests or scope, budget, fixture or golden changes. Phase A remains incomplete and ungraded; #423 stays draft and prior freezes invalid. See docs/round-eleven-smart-intake.md.

Dated Round Eleven confirmation checkpoint,2026-10-09 UTC: the internal target/figure bridge accepts retained user choices through the intake validator, keeps original competing candidates, and rejects model-supplied authority. Report/page and comparison bridges, controller/API/UI and 68-record evaluation remain pending. Link parsing, named-owner closure and historical-only reuse are tested offline. Clean foundation regression:2,493 passed on4175ced; subsequent142 targeted tests pass. Zero provider/estate requests or budget/scope/golden changes; #423 draft, freezes invalid. See docs/round-eleven-smart-intake.md.

Dated Round Eleven foundation checkpoint,2026-10-09 UTC: interactive intake is in progress on draft #423. Both sealed competing-figure responses now refuse before scope resolution; validated extraction is retained independently of missing targets. Closed clarification/lifecycle/ownership contracts and revisioned durable tickets are tested, including privacy-projected cold loading. Resolver/API/UI integration and the 68-ticket evaluation remain pending; no new quality or lifecycle-in-production claim. Zero model calls and estate reads; no scope, secret, budget, golden or fixture change. Earlier freezes remain invalid. See docs/round-eleven-smart-intake.md.

Dated Round Ten F final,2026-10-09 UTC: held-out intake goal FAILED. Frozen previous6/28full,kind67.9%; final GPT-5.4 2/28,kind57.1%; final GPT-5.5 9/28 (32.1%),kind57.1%.204controlled dry records/284retained model calls,0estate reads; cancelled delivery CI adds at least1call with incomplete retention (not graded);2,468regression tests pass. Post-score audit found an unsafe competing-figure admission, recorded as a release blocker. Split/goldens unchanged, candidate/model unadopted; #423 remains draft. Input12M restored8M,counters retained; pot1013/1500,reserve95,rolling441/3000,diagnostic12 unchanged. No rehearsal/fifty investigation/billing follows. Prior freezes invalid. See docs/round-ten-f-intake-to-target.md.

Dated Round Ten F development checkpoint: sealed40/28 split unchanged. V1 dev full matches3/40 GPT-5.4 and13/40 GPT-5.5, kind52.5%/62.5%;125 recorded provider calls, zero estate reads. Final dev-only prompt refinement pending its last permitted40-case pass; held-out unscored.2,467 V1 regression tests passed. Neither design adopted; #423 draft, prior freezes invalid. See docs/round-ten-f-intake-to-target.md.

Dated explicit Round Ten F model-control decision: comparison-only investigator-intake-f-55 (gpt-5.5 2026-04-24), GlobalStandard50, served50RPM/50,000TPM, created under human preapproval. No identity/permission/secret change; existing deployments preserved. Isolated benchmark allowance8M->12M until completion or2026-10-10T06Z, counters retained; estate budgets unchanged. See docs/round-ten-f-intake-to-target.md.

Dated Round Ten E final, 2026-10-09 UTC / 2026-10-08 America/Chicago: fresh historical and corrected68-case passes FAILED adoption:11/68 each under one scorer, kind64.7%->58.8% exceeds5-point loss. Fifty11/50->10/50; original nine0/9->0/9 full matches, rebuilt0/9->1/9. Mean request54,491->9,426 characters;73+92 model requests,0estate reads.2,461 clean regression tests passed. Corrected hosted gate8/50,6/9 target resolutions, FAILED. Candidate unadopted, #423 draft; no rehearsal/fifty investigation/billing run. Benchmark23M retired to8M; pot1013/1500,reserve95,rolling441/3000,diagnostic12 unchanged; UTC counters naturally rolled, no reset. Prior freezes invalid. See docs/round-ten-e-resolver-audit.md and docs/round-ten-e-comparison.json.

Dated Round Ten E progress, 2026-10-08: partial exploratory pass stopped after 13 outcomes and 16 provider requests, retaining failures and all charged reservations. Fresh historical 68-case comparison is running on frozen baseline source; corrected candidate pass waits for clean regression. Global measure scoring and typed selection fixes are offline and tested. Zero estate reads; no quality/adoption or live claim; #423 remains draft. See docs/round-ten-e-resolver-audit.md.

Dated Round Ten E checkpoint, 2026-10-08: pinned metadata independently confirms A-C unique under explicit global scope and D-I ambiguous. Authorized named-visual amendments retain original ambiguity tests and leave the fifty unchanged. Scored resolver and referent/selection wiring fixes pass offline checks; no fresh old/new model comparison or live run yet. Zero estate reads or access changes; #423 remains draft and prior freezes invalid. See docs/round-ten-e-resolver-audit.md.

Dated Round Ten D completion, 2026-10-08 UTC: all 68 fresh intake records completed. The gate failed: 1/50 full matches (2%), with 0/9 families resolved on each estate. The 129 recorded calls averaged 7,455.47 transmitted characters; zero estate reads. The human-approved today-only allowance finished at 8,959,498/9,000,000, without resetting counters; the standing manifest remains at 8,000,000. Part Ten pot remains 1,013/1,500, restoration reserve95, rolling usage1,010/3,000 at closing, diagnostic cap12. Starting-measure over-refusal and report-name binding failures are preserved. The nine-family goldens also conflict with the all-nine-resolution requirement; neither was changed. Dedicated CI deployment (10,000TPM/100RPM) and the two approved Actions secrets are configured; hosted quality remains unclaimed. Regression:2,402tests passed. No live rehearsal or billing follows; #423 remains draft and prior freezes remain invalid. See [full results](docs/round-ten-d-approved-dry-results.md) and [CI control record](docs/round-ten-d-ci-provider.md).

Dated Round Ten D checkpoint, 2026-10-08 America/Chicago: ticket-only extraction and code resolution implemented; 20,000-character whole-request cap, 4,000-character compact names, primary-referent exclusion and provenance revalidation tested offline. Character audit completed with zero calls. Fresh dry gate INCOMPLETE/BUDGET_BLOCKED: first request7,571 exceeds2,257 remaining input characters; refusal taped, zero model calls and zero estate reads, all68 fresh records incomplete. No current-quality pass, live run, CI secret, scope or fixture change. Prior freezes invalid; #423 remains draft. See [Round Ten D](docs/round-ten-d-intake-split.md).

Dated Round Ten C dry-run stop, 2026-10-08 UTC: current prompt completed32/59 records,14 full matches (14/32 completed;14/50 required fifty);35 recorded intake calls including3 retries,0estate reads. Next case was refused before provider at7,997,743/8,000,000 input characters;27 original records and all9 rebuilt cases remain incomplete/unattempted. Gate FAILED; unsafe D primary-referent admission and question-kind/shape mismatches preserved. No rehearsal, changed-outcome rerun or billing execution follows. Committed regression reports2,389tests OK. Hosted current-prompt CI is prepared but provider-secret decision pending; historical72/72 is not current prompt quality. Pot1013/1500,reserve95remaining,rolling1138/3000,diagnostic12unchanged; no cap,scope,fixture,old seal or counter changed. Prior freezes invalid; #423 remains draft. See [dry-run table and limits](docs/round-ten-c-dry-intake-results.md).

Dated Round Ten continuation, 2026-10-08 UTC: user-approved pot800->1500, reserve95remaining, rolling3000/investigation12unchanged. Rehearsal final-context inferred bindings15/15 bounded VERIFIED remain SNAPSHOT_UNVERIFIED. All nine original family attempts preserved:7TARGET_UNRESOLVED,2business-rule refusals; no ticket rewrite or replacement. Historical72/72 gate does not certify this0/9 full-expectation rehearsal. Pot1013, rolling1138 at batch end. The Dataflow Gen2 destination API limitation is a dated documentation finding, not an estate-probe finding: the Fabric editor is required, currently no connected browser (`Browser is not available: iab`). Billing report is not built; no owner tickets or expectations authored. Do not substitute Copy Job, publish a fake destination, or import the sealed author-only billing inventory into runtime. See docs/round-ten-billing-install.md and docs/round-ten-rehearsal-nine-families.md.

Dated explicit Round Ten rehearsal identity decision, 2026-10-07 America/Chicago: the human approved creation of isolated ordersops.app.stock_movements_rebuild_20261008 from360 committed synthetic rows and SELECT on that table only for existing orderops_investigator. Applied via existing SQL database-owner control credential; before/after effective SELECT0->1 and INSERT/UPDATE/DELETE/CONTROL0, all prior permissions/roles unchanged. Actual reader served360rows/7661; existing source unchanged. New rehearsal workspace roles are separately approved: investigator-reader Viewer and investigator-code-reader Contributor for definitions only. No credential/app registration changed. Failed control attempts are preserved. See docs/round-ten-rebuild-rehearsal.md and docs/estate-reader-manifest.md.

Dated Round Seven actual-main confirmation, 2026-10-06 America/Chicago: #410/#411 merged; Actions37416970672 on a43371d passed archived15/15 and inferred15/15, zero estate/network requests. Historical producer replay includes expected refusals, not fifteen fully answered tickets or unfamiliar-domain acceptance. RoundSix closed338/400; RoundSeven64/300,19/60 restoration reserve spent; rolling393/1500 at05:31:33Z, no reset. Baseline reader-verified7661/900099 absent at all3 layers. Prior freezes invalid; SNAPSHOT_UNVERIFIED remains the ceiling. Post-gate neutrality83 matches remains incomplete; content-hash freshness designed/deferred. See [closing record](docs/round-seven-delivery-record.md). Earlier pending checkpoints below are retained as dated history.

Dated Round Seven gate-delivery checkpoint, 2026-10-05 America/Chicago: a second immutable encrypted bundle carries all fifteen inferred-column tapes and their sealed manifests; its ciphertext and exact member hashes are pinned. The existing Actions secret is unchanged, no estate credential or scope changed, and no raw evidence was published. The hosted 15x2 check is pending, not claimed. See [two-column delivery](docs/two-column-replay-gate.md).

Dated Round Seven live checkpoint, 2026-10-05 America/Chicago: both remaining once-only cases completed and synthesized: source-unreachable CONSISTENT_TO_BOUNDARY (16 physical,7 diagnostic), source-latency LOAD_LATENCY (25 physical,10 diagnostic). Both original-expectation grades and sealed replays passed. Reachability restored and reapproved; authored17-unit row removed, pipeline own360/360, reader verifies7661 and900099 absent at all3 layers. Separate pot64/300,60reserved/19spent, rolling417/1500 at restoration, investigation cap12 unchanged. Full15x2 offline sweeps and hosted gate pending; #410 and #411 draft, no new secret or scope, no freeze/unfamiliar acceptance. See [Round Seven evidence](docs/round-seven-close-the-gate.md).

Dated Round Six J final, 2026-10-05: same-value FIGURE spans retain earliest primary and supporting quotes; different values refuse, equal numerals use coarser recorded precision with weaker-match wording. Sealed I two-span EMPTY regression passes; originals unchanged. 2,034 tests and archived15/15 passed. Four J live cases passed: EMPTY, exact16, INGESTION_GAP, CONSISTENT_TO_SOURCE; each synthesized and replayed,0 investigation planner calls. Inferred13/15; source-latency/source-unreachable unattempted, outside J list and only2 ordinary requests before340. #410 draft,15x2 not earned; no new gate bundle/secret or README delivery claim. J73 physical (55 investigation,18 controls),26diagnostic,21guards; pot338/400,reserve60original/6spent, rolling374/1500, cap12 unchanged. Setup import failure preserved and source immediately restored before control resume; final reader baseline7661 at all3 layers and900099 absent. Prior freezes invalid. See [same-referent report](docs/round-six-same-referent.md).

Dated Round Six J offline checkpoint, 2026-10-05: returned FIGURE spans now group by resolved value, retaining earliest primary and supporting quotes; equal numerals use the coarser recorded precision and its weaker-match qualification. Different values still refuse NEEDS_INPUT with each group named. The sealed I response resolves EMPTY offline with both spans, original tape unchanged. 75 focused tests passed; complete regression and archived replay pending before live. Zero reads; pot last265/400,reserve60, rolling last310/1500, cap12 unchanged. Prior freezes invalid; #410 draft,15x2 not earned; README delivery claims unchanged. See [same-referent evidence](docs/round-six-same-referent.md).

Dated Round Six I final stop, 2026-10-05: the explicit omission rule fired live and its one recorded retry supplied two FIGURE spans for the same empty visual. The unchanged multi-candidate contract refused NEEDS_INPUT before any data read. EMPTY acceptance failed; numeric16 and both source controls unattempted, no prewarm or fixture mutation. Archived replay15/15; inferred9passed/1failed/5notrun,15x2 not earned, #410 draft. Two metered intake calls,0physical/diagnostic/investigation/synthesis calls; pot265/400,60reserved, rolling310/1500, cap12 unchanged. Committed checkpoint2027 regression tests passed, final refinement23 focused/golden tests passed. Original failures/tapes unchanged, prior freezes invalid; README delivery claims unchanged. See [intake result](docs/round-six-intake-drift.md).

Dated Round Six I offline checkpoint, 2026-10-05: sealed EMPTY requests differ only in five catalog context IDs and six revisions after reapproval; ticket, initial prompt/schema and model settings match. Different inputs do not prove their causal role or identical-request variance. Consumer-owned explicit shown-state validation now refuses omitted EMPTY/numerals, with one separately metered recorded correction then HELD/INTAKE_OMITTED_EXPLICIT_STATEMENT. Eighteen targeted tests pass; complete regression and archived replay pending before live. No I estate reads, fixtures, scopes or caps changed. Pot last265/400,60reserved, rolling last310/1500, investigation12; prior freezes invalid, #410 draft,15x2 not earned. See [intake drift evidence](docs/round-six-intake-drift.md).

Dated Round Six H live stop, 2026-10-05: single context pin validated with2,016 regression tests and archived15/15 before live. Nine families matched expectations (C intentionally HELD); EMPTY failed because sealed intake omitted its explicitly reported empty state, despite the cell returning BLANK. Changed-result stop: numeric16 and all source controls unattempted, no replacement or fixture mutation. Inferred gate9 matching live projections,1failed,5unattempted;15x2 not earned, #410 draft. Ten trials used78 physical requests,32 diagnostics; pot187?265/400,60reserved, rolling335/1500 at last live return and310/1500 at closing read, cap12 unchanged. No scopes/caps/resets; prior freezes invalid. See [one-context evidence](docs/round-six-one-context-pin.md).

Dated Round Six H offline checkpoint, 2026-10-05: one acceptance runner pin now sets all captured stores, including Workspace, intake, screenshots, agent/runtime and governor aliases; consistency refuses before intake. Sealed G A mismatch is a hash-linked regression case. Five new tests pass, zero reads; full suite and archived15/15 regrade pending before H live. Fifteen bounded code-derived witnesses remain SNAPSHOT_UNVERIFIED, not global equivalence. #410 draft,15x2 not earned. Pot187/400,60reserved, rolling last237/1500, cap12 unchanged. See docs/round-six-one-context-pin.md. Prior freezes invalid.

Dated Round Six G final stop, 2026-10-05:15/15 bounded binding witnesses verified;2,011 regression tests passed. The first resumed family A failed before execution because the operator pinned agent/runtime stores but not Workspace.store; preview and create carried different context IDs. Sealed tape diagnosed, failure preserved, append-only ledger correction added. Zero estate reads,1intake call,0investigation calls, no synthesis/output. Changed-outcome stop applied:14cases unattempted, current inferred0/15; historical archived15/15 distinct,15x2 not earned. #410 stays draft. Pot187/400,60reserved, rolling237/1500, diagnostics0/12; no reset, scope/cap/fixture change. See docs/round-six-last-two-engines.md. Prior freezes invalid.

Dated Round Six G checkpoint, 2026-10-05: application observation completed (old trim=false declaration contradicted and corrected explicitly), and one Spark session/statement completed and closed; five Spark flags false, engine3.5.5. Eight remaining bounded profiles verified, seven earlier proofs preserved:15/15 bounded profiles, all SNAPSHOT_UNVERIFIED. Verification19/19, physical42; pot145->187/400,reserve60, rolling252/1500, investigation0/12. Explicit provisional code-hash reuse is now wired and tested offline; family resume and15x2 remain pending. Previous engine2005 tests OK; activation regression next. Prior freezes invalid. See docs/round-six-last-two-engines.md.

Dated Round Six G offline checkpoint, 2026-10-05: SQL control producers and both workers share response bounds; Tape.finished is the actual lifecycle field. Explicit case folding/trailing-space trimming and length-prefixed UTF16 binary profiles are tested, including padding-independent distinct counts2/1. Twelve targeted tests passed; complete regression pending. Spark control is explicit execution opt-in. No G live request yet; prior freezes invalid, no8-binding or15x2 claim. See docs/round-six-last-two-engines.md.

Dated Round Six F partial result, 2026-10-05: query-bound semantics served for the semantic model and ops Warehouse. Application control executed but lost its result after an operator max_rows1/consumer minimum2 mismatch; failed recording has no FINAL and is excluded. No replacement. Spark execution needs unauthorized scope; no elevation. Observed model semantics recorded, new approval remains pending. 1,999 regression tests OK. Pot119->130/400,reserve60; rolling200->211/1500, investigation0/12. No binding/family rerun or15x2; #410 draft. Prior freezes invalid; see docs/round-six-observed-semantics.md.

Dated Round Six F offline checkpoint, 2026-10-05: query-bound OBSERVED string semantics, five-flag completeness, declaration conflict refusal and exact-surface/version memoization are tested offline. The Spark control needs an unauthorized execution route; SQL analytics endpoint results are not Spark evidence. No F read yet, no scope change, no binding/family rerun or15x2 claim. Prior freezes invalid; see docs/round-six-observed-semantics.md.

Dated Round Six E checkpoint, 2026-10-05: owner-declared binary string semantics and sixteen previously refused statements now compile offline. The application metadata control first failed at connect with SQL40613; after a separately recorded serverless prewarm, its sole executed collation statement returned SQL_Latin1_General_CP1_CI_AS as orderops_investigator. Model INFO.MODEL returned HTTP400; retained en-US definitions have no explicit collation, and a complete model default is not established. A filtered INFO.PROPERTIES read served only LocaleIdentifier127 and DbpropNullCollation4, not string collation. All failures preserved. Pot111->119/400, reserve60; rolling192->200/1500, diagnostics0/12. No binding/family rerun, new approval, scope change or15x2 pass. Committed-engine regression:1,993 tests OK. Prior freezes invalid. See docs/round-six-string-semantics-resume.md.

Dated Round Six D result, 2026-10-05: one reader pass verified7 typed profiles, left8 UNVERIFIED (undeclared string normalization), and falsified0. Needed refinement units blocks family resume. Verification19/33, investigation0/12, physical42; round69->111/400 with60 reserved, rolling150->192/1500. One-off verification override removed; investigation cap12 unchanged. Separate verification budget class implemented. All seven agreements remain SNAPSHOT_UNVERIFIED;1,987 local tests passed. Prior freezes invalid; no15x2 earned. See docs/round-six-per-binding-verification.md.

Dated Round Six D offline checkpoint, 2026-10-05: per-binding typed profiles, explicit sample identities and a separate approval-time verification budget class replace the single-cell selector. Sixteen new offline tests pass; native target types and the live reader pass remain pending. Human approved 33 verification probes for one session only, while investigation diagnostics stay12. Query-bound snapshot requirement retained; no assumed string collation. Prior freezes invalid; see docs/round-six-per-binding-verification.md.

Dated Round Six C live stop, 2026-10-05: #407 merged independently with seven green checks, 1,971 independent-main tests and archived replay 15/15 (zero reads). The single reader rerun verified one serving quantity (8,765/8,765, OBJECT_DISTINCT, partial surface attestation, SNAPSHOT_UNVERIFIED). Fourteen proposals remain UNVERIFIED: thirteen outside the sampled quantity and one string-deduplication equivalence refusal. The remaining live list stopped; 15?2 is not earned and #406 runtime activation is closed with this finding. No A expectation, fixture, identity, permission or cap changed. Five diagnostic reads / twelve, fourteen physical requests; pot55?69/400 with60 reserved, rolling180?194/1500. See docs/round-six-c-live-result.md. Prior freezes remain invalid.

Dated Round Six C offline checkpoint, 2026-10-05: fifteen sealed proposals audited: thirteen outside the sampled quantity, one string-deduplication equivalence unavailable, one source worker failure. Only the separate application copy is manifest-declared; its compiler round-trip matches the sealed requests and 7,661/7,661 observations offline. A's scoped outcome was correct, not a regression. Offline compiler/verifier and explicit unbound output infrastructure are separated from #406 runtime activation, which remains draft. No live read, scope change, cap change or fixture mutation here. Archived producer replay passed 15/15 with zero reads; 1,974 integrated-branch regression tests passed, and the independent offline compiler/verifier/rendering tests passed. CI is tracked on #407; prior freezes invalid. See docs/round-six-unverified-audit.md.

Dated explicit code-identity decision, 2026-10-05: Round Six B supersedes the
read-only code-fetch stop below only for a separate investigator-code-reader.
App 2dd2f5c3-f7af-4804-b79e-6019e63efa60; principal
dc89155f-9a9a-4daa-9c20-7eff55818ccd. Contributor on fixture workspace
149f8d99-1c66-4a0a-9624-759be002bb60 only; both fixture publications declare
that same workspace. Code-definition API only, never investigation execution.
Existing investigation identities unchanged; DPAPI credential local only.
CODE_READ_REQUIRES_WRITE_SCOPE remains a platform limitation; Git read-only
and local export sources avoid that scope. Definition fetched and scanned clean;
full transformation-reader verification remains pending. Pot14/400, reserve60.
See docs/round-six-code-sources.md for human decision and before/after.

# data-investigation-agent — charter for AI implementers

Dated documented route constraint, 2026-10-05 America/Chicago: Fabric Notebook,
Data Pipeline and generic Item Get Definition APIs require item read AND write
permission according to Microsoft Learn. Round Six approved read only and
explicitly forbade write, so its reader-fetched transformation section stopped.
No reader probe or grant was attempted; this is documentation evidence, not a
tested HTTP403. Do not substitute publisher-fetched code for reader evidence.
See docs/round-six-transformation-reader.md for links and the contract audit.

Dated hosted gate delivery, 2026-10-05 America/Chicago: #376 merged as f4378df
with six ordinary checks and the real hosted fifteen-tape check green. The
actual main merge commit also passed15/15 in run37278367358. Archived producer
replay is distinct from current-engine or unfamiliar-domain acceptance.
Round Six spent0/400 estate physical requests;60 reserved, rolling386/1500.
The reader/inferred-column sections remain blocked, not implemented or verified.

Dated Round Three finding, 2026-10-04 UTC: the approved ops Warehouse audit
producer independently retrieved own copy 361/361 and 360/360 counters and
activity timestamps matching the reader's pipeline activity-output response.
Qualified INGESTION_GAP and LOAD_LATENCY executions completed. Matching counters
do not prove individual delivery or aligned snapshots. Two subsequent consistency
tickets returned NO_COMPARABLE_PATH after intake added grouping; no source
consistency claim was earned or expected absence backfilled from fixture truth.
Original failures/outputs preserved. Reader restoration: isolated application,
landing/model 7,661; original model 8,765. Part B 466/500, rolling last observed
590/1,000, diagnostics 12 unchanged. See docs/round-three-source-scenarios.md.

Dated audit-surface finding, 2026-10-04 UTC: administrator direct Delta reads
establish that both newer audit rows committed, with own 361/361 and 360/360
copy counters. The earlier reader SQL receipt omitted the first at least 6m20s
after commit; later SQL exposes both. This establishes lakehouse SQL audit sync
lag, not writer failure. Investigator-reader direct OneLake returned HTTP403;
no new scope was granted. Audit guidance: Warehouse or authorised direct Delta,
never infer last-run currency from a lakehouse SQL endpoint. The prepared
table-only read role awaits human decision under section 8. See
[audit evidence](docs/audit-row-validation.md).

Dated supersession, 2026-10-04 UTC: the human declined the OneLake audit grant
and approved the Warehouse route. Audit tables live in a Warehouse, never
behind a lakehouse SQL endpoint. LAKEHOUSE_SQL_AUDIT_SYNC_LAG observed at least
6m20.259836s, receipts preserved. An isolated ops Warehouse now holds the audit;
investigator-reader received SELECT on that table only by explicit human decision.
The first reader audit row matches own copy 360/360 counters and times. No
OneLake grant. See docs/audit-row-validation.md and the adapter known limits.
The earlier pending OneLake proposal above is historical.

Read this before changing anything. It is not style guidance. Every rule below
exists because breaking it previously produced a false conclusion that survived
review.

Dated Round Four finding, 2026-10-04 UTC: a fixture-authored follow-up earned
CONSISTENT_TO_SOURCE with equal 7,661 quantities and independently observed
expected-record absence through semantic, landing and application. The first
attempt's application quantity failed SQL 40613, while membership succeeded;
it remains CONSISTENT_TO_BOUNDARY, not retrospectively upgraded. Configured
unreachable stopped at landing and retained own Warehouse load accounting.
All three synthesized; PARTIAL connection coverage and SNAPSHOT_UNVERIFIED
remain. Source-consistency business prose repeats timing; keep that finding.
Round Four 51/300; rolling last observed 641/1000; Part B closed at 466/500.
Original baselines 7,661/8,765 verified, reachability restored. No new grants.
See docs/round-four-source-scenarios.md. Prior freezes remain invalid.

## What this system is

A technical debugger for reported number discrepancies across a data stack.
Given a complaint that a number is wrong, it traces that number through the
layers that produce it, locates where behaviour explains the difference, and
classifies what it found.

It reports whether behaviour is **by design, latency, failure, or defect**.

## What it is NOT

**It never judges whether a number is business-correct.** This is the governing
non-goal. The system states the mechanism and its category; the user decides
whether the design is right. A filter in a transformation is not a bug and not a
non-bug — it is a design choice, reported as such, with an enhancement request
as the available action.

It also does not explain business causation. "Why did discounts rise" is not
answerable from pipeline evidence.

## Non-negotiables

1. **Evidence must be produced by the thing it claims to be evidence about.**
   Where it cannot be, the output is an explicit unavailability, never a
   plausible substitute. A stub that returns `{'status': 'UNAVAILABLE'}` is not
   a finding and must never be consumed as one.

2. **Eligibility to run is not eligibility to conclude.** A procedure may be
   applicable and still be barred from an outcome because the evidence contract
   for that outcome was not satisfied. Capability gating enforces this; do not
   route around it.

3. **Cross-surface invariant.** Two quantities compared across a boundary must
   come from different execution surfaces. Same engine, same connection, same
   object is a within-layer check and must be labelled
   `WITHIN_LAYER_CHECK` / `NO_INDEPENDENT_LOWER_READ`. It is never a boundary
   comparison, however the values come out.

4. **Faithful equivalence or nothing.** If a quantity cannot be expressed
   faithfully at a lower surface, the boundary is `NOT_COMPARABLE`. Never
   approximate, never guess an equivalence, never infer a binding from name
   similarity.

5. **Platform neutrality above the adapter layer.** Nothing in the engine,
   prompts or configuration may name a platform, product, layer convention,
   domain table, metric formula, expected value, or required investigation
   route. Whether a layer is a Delta table, a Snowflake view, a dbt model or a
   semantic model is the adapter's concern alone.

6. **Provenance is explicit.** `DECLARED_BY_DEFINITION`, `INFERRED_FROM_CODE`
   and discovered bindings are distinct and must stay visibly distinct to the
   planner. An inferred binding is a hypothesis about the estate, not a fact.

7. **No credentials, keys or tokens in source.** Local run artifacts stay under
   `.local/` and are not committed.

8. **No app registration is created or amended, and no identity gains a new
   audience or scope, without an explicit human decision.** Report what would be
   required and stop.


## Standing operating mode: build phase (2026-10-19)

Owner decision dated2026-10-19, adopted in code2026-10-21 under ?8. This section supersedes the historical per-round estate pots; rolling3,000 stop; diagnostic12 stop; per-round model ceilings/protected$10; all live-attempt limits; exact-replay-before-live gates; and the ten-request/single-attempt Bronze condition in docs/round-nineteen-b-bronze-diagnosis.md. Their text and evidence are retained as history. Identity, read-only, secret and archive safeguards remain strict.

**Why:** this is a test environment. Strict gates before things work make
fixes impossible to fit. We tighten only after the product works end to
end.

**One monthly budget (calendar month, UTC):**

- **Model spend:** $40 a month.
- **Estate physical requests:** 6,000 a month, of which 2,000 are reserved
  for scheduled scans and collectors.
- **Azure platform:** $20 a month. No new paid resources without owner
  approval.
- At 80%, warn in the next report and keep going. At 100%, stop only that
  kind of work and continue everything else offline.
- No per-round pots, no per-round approvals, and no attempt limits.

**Hard stops: the only reasons to stop live work.**

1. Any write, or attempted write, by the investigator or `dia-scanner`
   outside its allowlist.
2. Any guardrail or red-team test failing.
3. A secret printed, logged or committed.
4. Deleting a file that isn't verified against an archive manifest.
5. A monthly budget at 100% (for that kind of work only).
6. Model calls refused for billing or authorisation (no retries; carry on
   with non-model work).

For these: stop that work, record it, fix it with tests, then resume.

**Everything else is soft: record it, fix it, retry, move on.** This
covers:

- admission or preflight mismatches;
- replay drift and runtime-fingerprint differences;
- timeouts and lock stalls;
- transient sign-in or login errors (for example SQL 18456);
- missing fields, malformed headers and path errors.

For each one:

1. Record it in one line in the round log.
2. **Retry transient errors automatically,** up to twice, 30–60 seconds
   apart.
3. If it's a code or config bug, fix it, add a regression test, and
   retry. There's no attempt limit; the monthly budget is the limit.
4. If it's still blocked after three different fixes, mark it blocked
   with the exact reason, and move on to the next part.

**Replay and verification:**

- **Live first, replay after.** Replay checks a live run after it
  happens; it never gates whether the live run may start.
- Replay must run on the **same container image** as the live run.
  Windows-versus-Linux fingerprint differences are expected, not
  failures.
- A replay mismatch is a bug to fix. It doesn't invalidate the live
  result or stop the round.
- Admission and preflight checks **warn**, unless the problem is one of
  the hard stops.

**Records:** decisions and failures only, one line each. At most about 10
minutes of housekeeping per part.

**Still strict:**

- The investigator stays read-only, with no write or admin rights; no
  impersonation (RLS).
- `dia-scanner` is restricted in code to read calls.
- Secrets live only in Key Vault.
- SQL authentication stays enabled.
- Identity or permission changes need owner approval, recorded under §8.
- The independent tester never reads expectations or engine code.

**Harden phase, later, only when the owner says so.** Expected trigger:
the cloud demo has passed end to end, the daily smoke test has been green
for a week, and a client onboarding has passed.

### Owner correction ? 2026-10-21

The historical cumulative model ledger total (including$107.957725 from earlier rounds) does not count against the new budget. All build-phase monthly budgets begin counting at **2026-10-19 00:00UTC** forOctober; subsequent periods reset on the first of each calendar monthUTC. Historical rows and totals remain informational, unchanged. Model calls are allowed again within$40 permonth. No new model provider this round. Any later need for more model budget is recorded in docs/owner-actions.md for the owner to decide.

Owner schedule decision under ?8, 2026-10-21: retain daily06:00UTC smoke on job-dia-worker and restore six-hour graph change detection in the separately approved job-dia-graph-scan, using the same existing environment, image, managed identity, resources and1,800-second runtime. No new role or identity scope; combined conservative monthly estimate USD19.077133 remains belowUSD20. Both schedules require Azure readback; current verification/demo must not be interrupted. Executed and independently read back2026-10-21: both jobs Succeeded, daily06UTC and graph six-hourly, same image/environment/MI and0.5vCPU/1GiB; no new role. Exact control body hash and readbacks are recorded in docs/runs/round-twenty-schedule-pair.json and the local control receipts.

Owner-approved memory fallback, offline diagnosis dated2026-10-21: retry03 retained905events totaling457,749,646serialized bytes. Tape.flush bytes_of serializes resident base64 bodies into a JSON string and UTF8 bytes simultaneously, a code-based peak above1.37GB before other objects; this cannot reliably fit1GiB. ActualAzureexitcause remains unconfirmed, not an observedOOM finding. Apply the approved1vCPU/2GiB fallback only to a job-dia-worker execution override; default daily smoke and graph job remain0.5vCPU/1GiB. Tests restrict override to that job and exact size, with no PATCH/update/schedule/identity mutation. Incremental maximum30-minute computeUSD0.027 perexecution (USD0.054 versusUSD0.027); recurring platform estimateUSD19.077133 stays unchanged, additional manual executions reported separately. No identity or permission change.

## Known platform limits: served-snapshot metadata (2026-09-27)

These are tested limits of the current least-privilege Fabric/Power BI reader,
not a to-do to acquire elevated execution permissions. The reader can read
values but cannot establish which data version those reads served through the
tested routes.

| Route | Tested reader result | Constraint |
| --- | --- | --- |
| Power BI REST refresh history | HTTP403 | Requires dataset Write. |
| XMLA TMSCHEMA partition refresh metadata | Refused | Requires administrator metadata access. |
| DAX `INFO.DELTATABLEMETADATASTORAGES()` | Refused | Requires administrator; no framed Delta version returned. |
| DAX `TABLETRAITS()` | Refused | Requires administrator; no fallback-mode indicator returned. |
| Model collation metadata (2026-10-05) | Retained definitions have en-US culture but no explicit collation; INFO.MODEL returned HTTP400; filtered INFO.PROPERTIES returned only LocaleIdentifier127 and DbpropNullCollation4 | INFO.MODEL was not served to this identity; service error body was absent, so the cause is unknown. The F same-statement five-comparison DAX probe served flags and engine17.0.93.25 without elevation; it is not a named-collation or snapshot report. See docs/round-six-observed-semantics.md. |
| Fabric SQL `sys.dm_db_external_tables_log_status` filtered to the source table | Accepted, zero rows | No Delta version returned. Empty results do not establish a permission denial or identify why the row was absent. |
| Fabric Copy Job run history and completed-instance detail (2026-10-03) | HTTP 200 for the least-privilege reader: generic and Copy Job-specific detail returned Completed with start/end times; history listed that instance | Positive capability without elevation, unlike dataset refresh history. These responses contain no capture cuts or rows-read/written; do not substitute quantity counts for load accounting. The earlier empty-history probe is preserved. See docs/round-two-ingestion-estate.md. |
| Fabric Copy Job monitoring KQL accounting attempt (2026-10-03) | accounting unavailable from this surface; no KQL query occurred | Authorized enablement was blocked by unavailable browser UI; before/after listings expose no monitoring database. SQL served orderops_investigator as contained SQL_USER / DATABASE; KQL needs an Entra principal. Documented RowsRead/RowsWritten are not observed counts. No reader substitution, elevation or grant. See docs/round-two-workspace-monitoring.md. |

Dated supersession, 2026-10-03: the user authorized a separate Entra monitoring reader, `dia-reader` (client ID `ddd4d3cf-9cfd-440e-ac5b-be127caa46ea`, service principal object ID `59dd402b-1510-4289-96fb-f1d34d4494c5`). Registration and local DPAPI credential storage succeeded; the SQL `orderops_investigator` remains unchanged. Fabric public APIs are enabled with no group restrictions returned. The complete fixture listing still has no monitoring Eventhouse/KQL database; stop before viewer grant, KQL probes or an extra load. Accounting remains unavailable from this surface because it was not queried, not because the table was empty. No workspace role or elevation. See [dedicated reader record](docs/round-two-dia-reader-monitoring.md). Earlier blocked entry remains historical.

Dated authorized resume, 2026-10-03: monitoring enablement was authorized for the fixture only. The documented monitoring/Fabric-item tenant prerequisites return enabled and capacity assignment Completed, but no UI can be operated: browser unavailable; native automation pipe missing. Both complete item listings still lack monitoring resources. No setting, identity, grant or load changed; existing dia-reader retained. Accounting remains blocked before query, not an empty-table result. See [resume checkpoint](docs/round-two-monitoring-resume.md). Enablement and viewer-only database-grant verification remain pending.

Dated monitoring access finding, 2026-10-03: monitoring Eventhouse/KQL/Eventstream now exist in the fixture. As the existing publisher, the exact dia-reader database-viewer grant returned 403; principal listings before/after contain no dia-reader entry. Both dia-reader history queries returned 403 before schema/data evaluation. No refresh-history capability correction is established; this is a new route refusal, not absence of logged events. No workspace role or new successful permission. FTL4 trial capacity Active; Eventhouse minimum consumption 0 CUs, actual UpTime/storage unmeasured. See [exact statements and receipts](docs/round-two-monitoring-history-cost.md). Earlier resource-absence claims are historical.

Dated renewed viewer attempt, 2026-10-03: exact prepared grant again returned 403, with dia-reader absent before/after; Copy Job and semantic-refresh reader probes refused. Publisher effective roles are Viewer/Monitor (plus cluster viewer/monitor), not Database Admin. Human approval does not supply server grant authority; do not elevate or substitute a broader role. No presentation_freshness capability established. See [renewed receipt record](docs/round-two-viewer-grant-repeat.md) and [estate reader manifest seed](docs/estate-reader-manifest.md).

Evidence: [refresh-history/partition probes](docs/job-history-path-and-refresh-probes.md)
and [snapshot-version/fallback probes](docs/snapshot-alignment-audit.md), including
exact requests, responses and identity provenance. These results constrain the
current reader; they do not assert that every identity or estate lacks the APIs.

Do not elevate the execution reader or keep retrying these routes to make a
comparison appear verified. Distinct execution surfaces do not establish aligned
snapshots. Equal values do not establish currency; different values do not exclude
timing as the reason for the difference. A latest OneLake commit observed by the
separate metadata/fixture-owner identity is not the version served by a SQL or DAX
quantity read and must never be represented as reader attestation.

Snapshot attestation now defaults to SNAPSHOT_UNVERIFIED; see
[the implementation and limits](docs/snapshot-attestation.md). A separately
configured metadata identity may enrich the record, but a standalone metadata
query does not attest which version a quantity read served. Only genuinely
query-bound, aligned reports can produce SNAPSHOT_VERIFIED. No live verification
or freshness-fixture success is implied.

SNAPSHOT_VERIFIED is expected to be unreachable on the Microsoft adapter: neither metadata route binds its version to the value query (DAX is admin-gated; SQL returned no rows for the reader); other platforms can satisfy the contract by returning value and version in one statement.

## Refresh timing permission finding (2026-09-27)

The least-privilege reader was tested and refused by both routes: Power BI REST
refresh history requires dataset Write, and XMLA TMSCHEMA partition metadata
requires administrator. See docs/job-history-path-and-refresh-probes.md for exact
receipts. Do not elevate the execution reader or keep probing these routes.
The engine does not rely on refresh timestamps. A positively established unchanged
declared-source boundary may support comparison-based REFRESH_LATENCY after two
independent, attested quantities diverge. Missing timestamps and non-shared read
snapshots limit that claim. Optional estate-configured metadata timing uses its own
explicit identity provenance, never substitutes for quantity-reader evidence and
never selects an outcome.

## Comparison-based freshness context (2026-10-01)

Dated correction, 2026-10-02: surface consistency and coverage are separate.
MATCHED now means full coverage; PARTIAL means the reported fields match but
other declared fields remain unattested. Identity-only partial evidence may
support a qualified within-layer reproduction on the same declared route and
account, never verified cross-surface boundary evidence. Both sides of a verified
boundary must report the complete declared surface. The current Microsoft
Execute Queries route is permanently partial under its documented response
contract: USERPRINCIPALNAME reports identity; engine, workspace connection and
model object are not self-reported, and INFO/DMV queries are unsupported on that
route. This is a limit of the adapter/route, not every possible future platform
interface. Prior recorded MATCHED labels are preserved unchanged and do not
retroactively establish full coverage. See docs/explicit-absence-contract.md.

An unchanged declared source expression does not establish equivalent read context.
Comparison-based REFRESH_LATENCY requires explicit matching whole-entity context
on both completed observations, rechecked against the originals at validation.
Missing context is unknown; filtered/grouped scope is unsupported by this narrow
rule. Never infer empty context from an absent field or use differently scoped
quantities as freshness evidence. This states query scope, not the user's active
report selection. See docs/freshness-context-and-filter-fixture-plan.md.

## Evidence discipline

Reachable depth is a property of the estate, not the engine. The operator's
configured boundary depth is a CEILING, never a reachability or completeness
claim. Every lower layer still needs a declared binding, faithful quantity,
successful isolated read and surface attestation. Most estates will not expose
their source application. Early termination is a conclusion scoped to the named
verified depth, with every unchecked boundary and its reason in the limits of
both outputs. Never approximate a quantity to meet the configured depth.

- Preserve every failed, partial, interrupted and rejected run exactly as it
  happened. Never edit a frozen artifact, a stored receipt or recorded run
  evidence to make something pass.
- Corrections are **appended and dated**, never written over the original claim.
  If an earlier document asserted something later found false, add a dated
  correction; do not rewrite the original.
- Never upgrade a partial result into a verified cause, a general capability or
  an acceptance pass. Observed agreement is not proven continuity.

## Where the model is used, and where it is not

**Deterministic:** walking the path, evaluating quantities, comparing values,
locating the divergent boundary, retrieving definitions and run history,
producing the evidence chain.

**Model judgment:** interpreting the ticket into a measure and scope; choosing
vertical versus horizontal; deciding whether a retrieved definition actually
explains the observed difference; naming the mechanism in words; writing both
outputs.

**Never the model:** choosing which layer to look at next, inventing queries to
search with, or deciding whether a design is correct.

The model translates; it does not explore. A required layer order is banned —
requirements live in the support contract, not in an enforced sequence.

## Recording discipline — applies to every PR

A PR that changes behaviour and does not update these is incomplete.

- **`docs/runs/ledger.jsonl`** — exactly one appended line per run, live or
  offline. Never rewrite or delete existing lines, including failures. Counts,
  identifiers and outcomes only; never query text, result values, business data
  or provider message contents.
- **`README.md`** — must be true as of every commit. "What works today" states
  only what is implemented and verified now. Never describe an aspiration, a
  plan or a single successful trial as a current general capability.
- **`docs/current-delivery-status.md`** — owns implementation and verification
  claims.
- Failed, partial and blocked outcomes are recorded with the same detail as
  successes, including the stop reason and what was NOT established.
- If engine bytes changed, state explicitly that the current freeze is
  invalidated.

## Per-PR checklist

- [ ] One work item only
- [ ] Tests added that fail if the item's invariant is removed
- [ ] CI green: Python tests, PowerShell syntax, portal tests, build
- [ ] No domain names, metric formulas, expected values or required route in
      engine code, prompts or configuration
- [ ] No frozen artifact, stored receipt or recorded run evidence modified
- [ ] No secrets added; `.local/` artifacts not committed
- [ ] Ledger row appended for any run performed
- [ ] README true as of this commit
- [ ] `docs/current-delivery-status.md` updated
- [ ] Freeze invalidation stated if engine bytes changed

## Current state (update this section as it changes)

Dated correction, 2026-09-27: the historical statements below about no completed
investigation and no table read are superseded by run c2658c88, the first completed
known-domain investigation through one independently compared boundary and
validated synthesis. It did not exercise divergence or definition judgment.
See docs/current-delivery-status.md for subsequent work and current evidence.

- The outcome taxonomy and the vertical procedure are implemented in
  `scripts/investigator/process_debugging.py`.
- Capability declaration and gating work: `REQUIRED_CAPABILITIES`,
  `OPTIONAL_CAPABILITIES`, `applicability()`, and the pre-`DEFECT` gate that
  refuses a defect claim when competing explanations were not checked.
- The offline replay harness (`acceptance/unknown_domain/session_replay.py`)
  blocks network at socket level and matches requests byte-exactly.
- **The reader's Direct Lake access is restored** (2026-09-27 00:33 UTC).
  - **The fault:** the password reset at 2026-09-26T20:42:20Z left a stale
    service-side grant (`AADSTS50173`), masked by Execute Queries as
    `0xC1450012`.
  - **The fix:** it was cleared only by an interactive sign-in to the Power BI
    portal as the reader. A client MSAL sign-in and OneLake role membership did
    not clear it. No API exposed the remedy.
  - **Current state:** live DAX baselines as the reader are `OBSERVED` again,
    and the DAX self-report attests the reader's identity live. The reader holds
    no OneLake role membership.
- **No investigation has yet completed end to end.** The model's
  `judge_definition` call has never been invoked in a live run.
- The Gold Fabric SQL analytics endpoint the process path needs (`77c49180…`,
  `warehouse_gold_e1b8e1` in workspace `149f8d99…`) is reachable by the
  least-privilege reader `investigator-reader@skynwhy.com` (workspace `Viewer`).
  The reader signs in through its own isolated Azure CLI profile
  (`.local/azure-reader-sql`), with no new permission and no app registration.
  The server confirmed the identity and the database (2026-09-26). Not yet
  established:
  - No table has been read.
  - No explicit `DENY` has been checked.
  - Viewer is broader than needed.

  `evaluate()` reads a faithfully declared `declared_source` layer on this
  endpoint as the reader (item 2b). Otherwise `NO_INDEPENDENT_LOWER_READ` still
  applies. No comparison run has been performed yet. The Fabric CLI client
  still fails with `AADSTS65002`. The "isolated metadata identity" is the tenant
  administrator (`admin@skynwhy.com`), so its receipts are admin receipts.
- **Surface self-report is enforced and consumed** (`process_debugging.attest()`).
  - **Attestation:** a probe that claims a surface is `OBSERVED` only if the
    surface's own answer includes an identity, reports every field the probe
    declares it is able to report, and contradicts nothing declared. Otherwise
    it is `UNAVAILABLE`, with the missing report or the contradiction recorded
    and its prior status kept.
  - **Consumption:** every field a compared surface could not report is named
    in the claim's limits and in both outputs (`unattested_surface_fields`).
    Outcome validation refuses a comparison without a `MATCHED` attestation on
    both sides, or a claim that omits an unattested field.
  - **Fabric SQL:** answers with `SUSER_SNAME()`/`DB_NAME()`. Verified live
    once, as the reader, on `warehouse_gold_e1b8e1`.
  - **DAX:** answers identity only, via `USERPRINCIPALNAME()`; the model object
    is not attested. Not yet verified live: on 2026-09-26 the Power BI surface
    rejected even the unchanged baseline query (HTTP 400, Analysis Services
    `0xC1450012`), so every DAX baseline is currently `UNAVAILABLE`.
  - **SQL sessions:** `scripts/fabric_sql_auth.py` takes its account and profile
    from configuration (`fabric.sql_session`, `fabric.sql_reader`) and never
    falls back between them.
- Horizontal comparison, recurrence learning, declared business context and the
  known-issues register are **proposal-only**. Do not implement them
  opportunistically.

## Known past failures — do not reintroduce

- Adding reader and transport sections to an environment's config changed the
  whole-config digest that discovery approval pins, so every catalog-mediated
  investigation was refused (2026-09-26 onward). Checks that call the adapter
  directly did not notice. After any config change, confirm discovery approval
  still matches before running.
- The engine fingerprint hashed only `scripts/investigator/*.py`, so adapter- and
  transport-only changes left the tag unchanged, and a freeze could certify
  changed behaviour. Fixed: it now covers the package recursively and every
  transport. Every earlier tag is invalidated.
- A surface reported a failure only generically (Execute Queries:
  `DatasetExecuteQueriesError` / `0xC1450012`). A full day went into wrong
  hypotheses while the specific error (`AADSTS50173`) was available from XMLA.
  Fixed by `refine_failure()`: a generic failure is refined through another
  interface to the same surface before it is reported, and the status is never
  upgraded. Verified live on 2026-09-26, when XMLA supplied `AADSTS50173`
  behind the masked error. The refinement is sealed as its own `failure_detail`
  receipt, verified in tests only.
- Stubbed adapter methods were consumed as findings, making a false `DEFECT`
  reachable. Fixed by capability gating (#231).
- Same-engine aggregates were presented as cross-boundary comparisons. Fixed by
  the cross-surface invariant (#235).
- `CONSISTENT_TO_BOUNDARY` was claimable after zero successful comparisons.
  Fixed by requiring at least one, and by adding `NO_COMPARABLE_PATH`.
- An evaluator opened the wrong discovery context, invalidating a "structural
  limitation" conclusion. Fixed by a fail-closed environment requirement (#232).
- An ownership-label change caused a silent context regression (directory
  entries 28 to 11, SQL objects 11 to 3, SQL reads 3 to 0). Any change that adds
  content to planner context must report directory entry counts, SQL-object
  counts and payload characters before and after, with a coverage test.


## Dated correction: surface verification (2026-10-02, America/Chicago)

The historical claims above about verified cross-surface comparisons must not be
read as satisfying the full-coverage standard merged in #299 (`955b3fe`). The
[receipt audit](docs/retrospective-surface-attestation.md) found identity-only DAX self-reports and
identity/database-only SQL self-reports, with engine/connection (and the DAX
model object) unattested. Earlier MATCHED/CROSS_SURFACE_VERIFIED labels admitted
partial coverage; #299 now calls that PARTIAL and refuses verified boundary
eligibility. Snapshot alignment remains unestablished separately.

Run c2658c88 remains the first completed end-to-end **execution**, with two
observed values of 8,765 on independently declared routes; it did not establish
a fully attested verified boundary. Run 3d2c5bf0 observed 8,765, 8,765 and 7,661,
and invoked a judge that identified a compatible join mechanism; neither its
DAX/SQL boundary nor its SQL/SQL boundary satisfies #299. These observations
and the qualified mechanism remain useful, but do not prove actual duplicate
matches, current snapshots, intended semantics or verified transformation
attribution. Other historical comparisons using the same partial self-report
contract are subject to the same qualification. Original prose, outputs,
receipt bodies, counts and outcome labels are preserved, not retrospectively
regraded. Ledger corrections are annotations, not replacement runs.


## Dated finding: reader self-description (2026-10-02, America/Chicago)

The [least-privilege probe set](docs/surface-self-description-probes.md) supersedes the earlier
claim that the Microsoft reader routes cannot report engine/connection/object
metadata. SQL served its engine/version, session ID, network address and
protocol. Both REST/DAX INFO.PROPERTIES and XMLA DISCOVER_PROPERTIES served
OLAP Server, version 17.0.91.20, server name and catalog; REST/DAX returned
the model GUID, XMLA its name. ProductName/ProductVersion filters returned
empty, then property-name enumeration found the actual descriptor names.
XMLA session/connection DMVs were permission-refused; those failures do not
make all property metadata unavailable. Old receipts remain partial because
they never asked for these fields; retrospective corrections merged in #300
remain true. Current #299 FULL-coverage validation is unchanged.

Thirteen metadata query requests were recorded: 3 SQL, 4 REST/DAX, 6 XMLA;
ordinary rolling use 8 to 21 of 60. No retries, credits, cap/policy/config
changes, grants, fixture changes or investigation model calls. The report
proposes demonstrated difference on comparable query-bound self-reported
fields with explicit omissions; this is a proposal, not an implemented
standard or a requalification of any historical outcome. Intake and wiring
remain queued; draft #297 and Family D evidence remain unchanged.


## Dated ruling: graded quantity-bound surfaces (2026-10-02)

The user's ruling supersedes #299's FULL-coverage boundary gate. Coverage remains
recorded; comparable quantity-bound self-report differences now grade as
ENGINE_INDEPENDENT or OBJECT_DISTINCT. Connection-only difference is within-layer;
identity/version-only and incompatible report kinds cannot establish a boundary.
The engine recomputes grades from original quantity observations and renders the
stronger/weaker wording into both outputs. Missing fields stay explicit and
SNAPSHOT_UNVERIFIED is unchanged. The Microsoft adapter's combined quantity and
self-description queries are regression-tested, not yet live-verified.

See [implementation and historical counterfactual](docs/graded-surface-attestation.md). Probe PR #301
merged at 56a1545 with six green checks. Prior runs, corrections and ledger rows
remain unchanged; no investigation run or ledger row here. Engine bytes changed,
invalidating prior freezes. Intake evidence resolution and target/figure wiring
remain next; draft #297 remains open.


## Dated semantic surface ceiling (2026-10-03, America/Chicago)

Current quantity-bound semantic reads report engine, identity and model object. Connection is not self-reportable for this reader through the tested session route (DISCOVER_SESSIONS refused in #300). PARTIAL with those three matching fields is the tested ceiling, sufficient for qualified within-layer reproduction; it is not a gap to pursue with elevation. #302 engine-difference independence grading is unchanged. Connection omission and SNAPSHOT_UNVERIFIED remain explicit. See docs/synthesis-rendered-spine.md. Earlier narrower self-report statements above are historical.

Dated explicit administrator-profile attempt, 2026-10-03: the approved unchanged viewer grant was sent using `.local/azure-fabric-sql`, authenticated as admin@skynwhy.com. Before listing HTTP200, no dia-reader entries; grant HTTP403. Stopped immediately as directed, with no after listing, reader probes or B1 runs. No permissions changed. Part B 64/120; rolling observed 219/300. See [isolated-profile receipt](docs/round-two-admin-profile-grant.md). No engine/config change.

Dated monitoring-route correction, 2026-10-03: investigator-reader@skynwhy.com queried ItemJobEventLogs and SemanticModelLogs successfully (HTTP200) at its existing recorded workspace Viewer scope. Both requested histories were empty; ItemJobEventLogs schema has no rows-read/written fields. Monitoring is readable without new grants; no refresh timestamp or completed-refresh evidence was returned. REST/XMLA refusals remain historically correct for those routes. No more monitoring grants; dia-reader retained unchanged. See [exact probes](docs/round-two-investigator-reader-probes.md).

Dated post-enable accounting checkpoint, 2026-10-03: one additional isolated Copy Job completed; investigator-reader queried CopyJobActivityRunDetailsLogs HTTP200, RowsRead/RowsWritten columns but no matching rows 141.705s after served completion. Accounting unavailable at that observation, no zero-copy or ingestion-gap claim. Four authorized monitoring probes and one additional load consumed. No more grants. See [exact checkpoint](docs/round-two-investigator-reader-probes.md).


Dated pipeline accounting finding, 2026-10-03 America/Chicago: the existing
investigator-reader returned HTTP200 for Data Pipeline queryactivityruns. A
successful isolated InvokeCopyJob exposes its copy activity's own rowsRead and
rowsCopied under value[0].output (360/360 observed), with activity start/end and
null watermarkInfo. This supersedes earlier accounting-unavailable statements
only for this activity-output route; generic Copy Job run details still did not
carry counters, and three delayed KQL probes were empty after 23m39s. The new
isolated audit writer failed on the nested response shape; corrected parser is
not a successful live audit-source integration. No recount, elevated reader or
new grant. See docs/round-two-pipeline-audit.md. The rolling allowance is now 600,
Part B cumulative ceiling 300, diagnostic cap unchanged at 12 by human decision;
all counters and failures remain preserved.


Dated correction and audit verification, 2026-10-03 America/Chicago: earlier HTTP200 monitoring queries established access to the native monitoring database and empty requested histories, not independent proof of active logging. The human now confirms Workspace settings Monitoring ON. Current listing contains a native Monitoring artifact and the same KQL database 7e353019-064f-4aac-9a62-a9770d1399a9 used by every earlier investigator-reader probe; no handmade database/table creation found in implementation scripts. The workspace API omits the toggle; Eventstream definition HTTP401 and no connected browser prevent an independent toggle read. No setting or grant changed. Corrected pipeline 2a3801ae completed; investigator-reader served exactly one audit row with 360/360 own copy counters and matching activity times for that same run. Accounting is available from this audit surface for this run, but its null watermark establishes no source capture cut or snapshot alignment. The earlier failed audit query retained only a generic transport error, so sync lag or permission cannot be named as its cause. See [verification](docs/round-two-audit-verification.md). Part B 140/300, rolling observed 295/600.

Dated Part B result, 2026-10-04 UTC: the existing orderops_investigator reader
successfully served the declared application quantity in two live investigations;
the isolated model, Bronze and application boundaries were independently compared.
No new identity or permission was needed. Both gap/latency trials completed
NO_KNOWN_PATTERN: their audit SQL reads returned the earlier 360/360 successful
row and the preserved null-timestamp/null-counter row, with neither new pipeline
run present. The new runs' own activity output reported 361/361 and 360/360,
but their writer success alone does not establish which audit rows Delta held.
Do not assert SQL synchronization as the cause without that independent evidence,
and do not skip the malformed history to manufacture CURRENT. No load/gap claim
was earned. Source-consistency and configured-unreachable tickets held at intake.
Reader restoration checks returned 7,661 across the isolated application,
Bronze and model, and 8,765 in the original model. Snapshot caveats remain.
Human-approved Part B ceiling is 500; rolling stays 600, diagnostic cap 12.
See [complete preserved round](docs/round-two-source-scenarios.md).


Dated source-fixture platform finding, 2026-10-05 UTC: ordersops is GeneralPurpose Gen5 serverless/free, max2/min0.5, Paused. The authorised disable-idle-auto-pause request was admitted HTTP202 but completed Failed/ProvisioningDisabled: "Only default value for auto pause delay is allowed for Free Limit database with auto pause exhaustion behavior". After GET retains delay60 and free-limit AutoPause. No billing conversion; paid-overage mode cannot be reverted to AutoPause. Prior source OSError is class-only and occurred after completed SQL guards; do not call it a socket-connect error or auto-resume proof. See docs/round-five-offline-machinery.md.

Dated evaluator ruling, 2026-10-05: acceptance binds independently declared
fixture state, not recollection ID. A context may cover several data states;
never infer state from its ID. Historical state associations are separate and
retrospective, tied to sealed run/tape hashes; old receipts are unchanged.
Fixture arithmetic must never enter runtime prompts or quantity contracts.
See docs/round-five-fixture-states.md. No fresh freeze or live requalification.

Dated serverless handling, 2026-10-05 UTC: manifest-declared application source uses a 240-second worker deadline (old failure used90). Connect-stage40613 may wait at most60 seconds of backoff, all attempts admitted/receipted. Pre-warm connections and resume waits are ledger controls, never investigation diagnostic reads. OSError reason/errno/location and actual timer expiry now retained; the historical missing reason remains unknown. No quota, policy, identity or billing change. See docs/serverless-source-controls.md. Prior freezes invalid.

Dated native-worker contract finding, 2026-10-05 UTC: Round Five E D stopped before its value-existence lookup returned. The exact recorded config carries `_estate`; native load_config runs before its exception handler and rejects that key with ValueError: Unexpected or missing configuration fields. Offline reproduction establishes the contract mismatch, not historical stderr or an estate failure. No repair/replacement run. Pre-warm resumed positively via two control connections and five-second wait, no diagnostic reads. Current strict gate2/15, live list stopped, pot221/400. See docs/round-five-e-live-list.md.

Dated Round Five F finding, 2026-10-05 UTC: #395 projects worker configuration
from consumer-owned fields; runtime manifest metadata never enters worker schema.
#396 records v2 tapes with immutable committed engine revisions. Legacy v1
compatibility is explicit and hash-bound; historical producer replay is not
current-engine acceptance and cannot manufacture missing identity/budget events.
Historical replay restored10/15; new D/G/H passed, selected evidence13/15.
EMPTY refused before intake for absent approved report-14sep state; source
consistency was not run under first-unmet stop rule. Pot240/400, rolling last
observed439/1500; prior freezes invalid. See docs/round-five-f-versioned-runs.md.

Dated Round Five G continuation, 2026-10-05 UTC: explicit human approval registered
unchanged context 3ae7607b-5a5e-46c6-8e1b-195dbabc9cae, SHA-256
d6f3841fc02368a066f2de2d2e8bb4c22579b02d3bce3a95e441996091d5784f,
for report-14sep, no recollection. EMPTY reproduced BLANK and synthesized/replayed.
Source pre-warm connected on second attempt; source-consistency intake then
refused a non-verbatim column quote before any application read. No replacement
or repair. Pot 247/400, rolling last observed 440/1500, diagnostic cap 12.
See docs/round-five-g-final-two.md. Prior freezes remain invalid.

Dated fresh-sweep finding, 2026-10-05 UTC: thirteen of fifteen selected proofs
pass. Numeric reproduction now blocks TAPE_EVENT_DIFFERS:BUDGET:PROVIDER_RESPONSE
after an earlier pass, with identical source bytes/tape hash and the same
compatibility revision. Cause unestablished, both attempts preserved; no repair
or replacement. Historical source consistency still replays only to the boundary.
#376 remains draft; local13/15 is distinct from hosted missing-private-inputs CI.

Dated Round Five H finding, 2026-10-05 UTC: #399 adds one metered exact-span
correction; #400 compares budget decisions/counts structurally and records the
#393 accounting version retrospectively. All fifteen preserved tapes graded
13/15 with zero reads. Correction to the earlier numeric cause-unestablished
entry: first mismatch is provider input map key order, not budget arithmetic;
provider bytes remain exact and that proof remains blocked. One new source run
a96e0ca5 completed CONSISTENT_TO_SOURCE, with 7,661 and expected record 900099
absent at semantic, landing and application; synthesis and replay passed. Intake
accepted first response, so live retry not exercised. Selected14/15; #376 draft.
PARTIAL connection and SNAPSHOT_UNVERIFIED limit the claim. Pot263/400, rolling
last observed396/1500, diagnostic12 unchanged. No grants, fixture changes, refunds
or counter resets. See docs/round-five-h-exact-span-budget.md. Prior freezes invalid.

Dated Round Five I result, 2026-10-05 UTC: all fifteen selected sealed tapes
passed one zero-read offline sweep after canonical provider JSON comparison.
Original bytes, earlier grades and failures unchanged; numeric16 passed without
its conditional live re-record. Producer revisions remain pinned; this is not
current-engine/frozen unfamiliar-domain acceptance. #376's hosted gate has no
private inputs and is not merged; local15/15 does not replace the seventh check.
Pot263/400, rolling396/1500 last observed, diagnostic12 unchanged. Encrypted
private CI delivery awaits a human decision; no evidence uploaded. See
[final column and delivery gate](docs/round-five-i-canonical-gate.md).

Dated section8 delivery decision, 2026-10-05 UTC: the human conditionally approved
an immutable encrypted replay release and an Actions-only key. Content audit
found tenant IDs in all sealed bootstraps and connection strings in all pinned
inventory databases. The required absence condition is not satisfied. No key,
secret, release or uploaded artifact was created; estate identities/scopes
unchanged. Original evidence untouched. #376 stays unmerged despite local15/15.
Planned tag/secret and candidate hash are recorded in docs/round-five-i-canonical-gate.md.

Dated section8 amendment, 2026-10-05 America/Chicago: the human permits tenant
IDs and definition connection strings in immutable encrypted evidence; credentials
remain forbidden. All requested credential-pattern counts are0. Fifteen sealed
source/tape sets and30 bootstrap databases plus separate path mapping were
encrypted and published as `known-domain-tapes-1b6d344c8072d8a9e47e4957efeac7ffd6f9e4ed4f3afa500562e41562224174`; ciphertext SHA256
`fb7ac3ef8812c43230641bf90ce77c0f40b79ba9e127b15a8b9f9da883d530f4`. Key only in `KNOWN_DOMAIN_REPLAY_KEY` Actions
secret. No estate credential or reader scope changed. Earlier condition/findings
remain historical. Hosted check/merge pending; no fake CI pass. RoundSix0/400,
reserve60, rolling386/1500. See docs/round-six-transformation-reader.md.


### Dated platform proposer limits — 2026-10-06

Dated privacy replay decision, 2026-10-07: the human approved a separate
PRIVACY_PROJECTED tape class, capture-time projection with no raw disk writes,
an estate-keyed secret-store key, and exact matching after projection under that
same key. An estate declares one class, never a mixture; existing gate tapes
remain EXACT. A changed sensitive-column list requires re-recording, never
re-projecting historical evidence. The keyed codec is tested synthetically;
installation capture is not yet wired across raw database backups, sidecars and
output stores, so projected installation execution refuses. Do not advertise
it as a delivered control or fall back to raw recording. No key or grant was
created in this checkpoint. See docs/round-nine-redaction-contract-audit.md.

Round Eight's investigator-reader item-relations beta request returned HTTP200,
but emitted undocumented relation `Association` and native item types Model /
SqlAnalyticsEndpoint. The adapter refused the unknown kind; graph checks are not
completed. This API is item-rooted, not workspace-wide, and both fixtures declare
the same workspace. No new binding or writer follows from that response.
The existing Contributor code principal's single Data Agent create request, with
documented JSON definition parts, returned HTTP400 InvalidDefinitionFormat:
"Requested item definition format is invalid", request24e1f331-0bd3-4415-af4e-65742dbfc5ea.
No item ID returned and no read grant applied. This tests the submitted definition
shape, not service-principal support or capacity eligibility. Both proposer flags
default off; assistant answers are never evidence. See the Round Eight delivery record.
Dated Round Eleven optional-input checkpoint, 2026-10-09 UTC: user field text
and comparison provenance are retained and revalidated; conflicting text/input
comparisons ask rather than choosing precedence. Phase A remains incomplete,
#423 draft, freezes invalid; zero new provider/estate requests or budget, scope,
secret or golden changes. See docs/round-eleven-smart-intake.md.
Dated Round Twelve intake checkpoint,2026-10-10 UTC: authorised diagnosis of9 held/1 dev mismatches found7 unsafe comparison settlements and3 sealed-oracle/text figure conflicts. Asymmetric gate580726b single fresh held pass17/28;9→2 consequential mismatches,3→10 illegitimate questions; quality gate FAILED. Fixed oracle unchanged; no post-score tuning.32 recorded model calls,400,030 input characters,zero evaluation estate reads. Report/page metadata controls served200; reader getDefinition404 EntityNotFound, no scope change.3physical/0diagnostic controls; pot1,117/1,500,reserve95. Form-list foundation10tests only; form/API/scoring and domains pending. #423 draft,freeze invalid. See docs/round-twelve-form-intake.md.



Dated native regression verification, 2026-10-10 UTC: 2,733 tests passed with native exit 0. The first PowerShell wrapper returned 1 despite its OK log; both transcripts are preserved. This verification changes no held-out result: the zero-mismatch gate remains FAILED and #423 remains draft. No model or estate requests.


Dated identity scope change, owner approval 2026-10-09 America/Chicago, execution2026-10-10 UTC: Chaitu approved contained investigator-reader@skynwhy.com and db_datareader only in Azure SQL billingapp. Existing SQL-owner DPAPI path applied; before absent, after EXTERNAL_USER/EXTERNAL plus db_datareader and CONNECT, no other role. Actual reader SELECT and UPDATE both failed at login with SQL18456, server not configured to accept token; no read-only verification claimed, no server-authentication change. Current application collector uses orderops_investigator and needs its own separately approved billing grant; none taken. Six physical controls, zero investigation diagnostics/models, pot1117?1123/1500,reserve95 unchanged. See docs/billing-tester-reader-scope.md.


Dated ?8 billing-only decision, owner Chaitu2026-10-09 America/Chicago/execution2026-10-10 UTC: diagnosis audience https://database.windows.net/ correct, tid dff91047-ebc2-4657-8dbe-5af328d57780, SQL server Entra administrator listing200/value[] (none configured), no tenant mismatch established. No server setting changed. Approved SQL fallback applied: billing_tester_reader db_datareader in billingapp only, password exclusively Windows Credential Manager dia-billing-tester-sql; unusable Entra contained user dropped in billingapp only. Existing contained SQL account orderops_investigator reused unchanged credential and gained db_datareader in billingapp only. Both actual SELECTs succeeded and both UPDATEs were permission-denied SQL229; effective write/DDL/control0. Earlier SQL40613/40507 and prior Entra18456 retained.11 physical controls,0 diagnostic investigations/models,pot1123?1134/1500,reserve95. See docs/billing-tester-reader-scope.md. No collector/investigation run followed.


Dated Round Thirteen repair,2026-10-10: shared engine-owned layer registry now feeds provider vocabulary, validation and rendered spine/legend; closed response schema excludes registry substitution. Provider-written missing-field/refusal assertions are rejected, while genuine operation summaries remain valid. Future SQLite failures retain safe code/name and PROCESS_STAGE_ADMISSION, PROCESS_READ_RECEIPT_PERSISTENCE or FLEXIBLE_READ_RECEIPT_PERSISTENCE phase. Historical generic errors remain unknown; no retrospective BUSY claim, retry, refund or receipt fabrication.110focused synthetic/runtime/receipt/tape tests passed, native exit0. Full corrected prior-source regression remains pending. Engine freeze invalidated; prior rebuilt readiness cannot be reused after this change. Fresh reader verification required before remaining unpaused rebuilt slots. D/F remain paused;#423draft.


Dated Round Thirteen capture checkpoint,2026-10-10 America/Chicago /2026-10-11 UTC:48fixture attempts/142operations,136exact matches and6blocked; E-r3 lacks original local-failure boundary, G-r2 source-location reconstruction differs. Original seals and expectations preserved. Enhanced capture security plus11focused tests pass; actual source audit and V2 publication remain pending. Billing/chat/matrix unrun,#423draft,prior freeze invalid. Four authentication controls charged after local collection abort, no counter reset. See docs/round-thirteen-live-results.md.

Dated Round Thirteen billing-preparation checkpoint,2026-10-11 UTC: collection014940 completed28metadata+4auth controls; current context/policy integrity established,security/approval pending. Exact metadata replay blocked CLOCK:AUTH_STATE,originals unchanged. Pot1882/2500,reserve95,modelUSD2.190760/100. Fixture48attempts preserved,D/Fpaused; billing/chat/matrix pending,#423draft,freeze invalid. See docs/round-thirteen-live-results.md.


Dated Round Thirteen billing checkpoint, 2026-10-10 America/Chicago / 2026-10-11 UTC. Six pre-intake runner failures and six actual intake holds remain preserved, with zero billing investigation requests and no delivered outputs. No replacement attempts were admitted. The fifteen remaining slots resumed under explicit shared-dollar admission.

DECIDED WITHOUT REVIEW: the billing private runner had omitted the shared dollar-control environment; its ten actual provider calls were governed by daily token/call controls but not the round-dollar admission guard. Admissions were paused and drained. Appended, receipt-backed RETROSPECTIVE_SETTLED rows charge $0.111851, with reserved zero to avoid pretending admission happened. Original rows and counters are unchanged. Round spend is $2.302611/$100, 170 receipted calls including earlier work, with no unsettled dollar rows. Prospective billing/chat runners now configure the existing exact shared database and $100 hard ceiling before provider construction; mismatch refuses. Two synthetic control tests pass. Reconciliation receipt SHA-256: 92371bf1b381200a1e6e510c09463f8c7da865f9fc4109d660ea02216999463b.

Metadata SQL replay V2 is a separate, narrowly scoped consumer, not a rewritten V1 result: the preserved V1 fails CLOCK:AUTH_STATE; V2 matches the archived Collector/Discovery, worker protocol and recorded decoded result. It does not replay pre-tape authentication or the private caller's outer bound. V2's nine regression tests passed, followed by all 67 acceptance/round_thirteen tests (native exit 0). Investigation engine bytes remain unchanged; prior freeze remains invalid. Billing metadata cell and schema publication audits passed independently. Eight hash-pinned encrypted metadata shards are approved for immutable publication under the existing owner decision; whole-round publication and the one-command suite remain pending.

Window at admission: pot 1,882/2,500; rolling 748/3,000; restoration reserve 95; diagnostic cap 12 unchanged. D/F remain paused on both estates, demo not earned, #423 remains draft.


Dated Round Thirteen billing final, 2026-10-10 America/Chicago /2026-10-11 UTC: all27once-only slots preserved,6pre-intake operator failures and21intake holds. Delivered0/27,full independent answer contracts0/27,three-repeat passes0/9,harmful delivered claims0.35model calls,0investigation physical requests,$0.398165 rate-card billing cost. Round USD2.588925/100; pot1882/2500,rolling748/3000,reserve95,diagnostic12 unchanged. Earlier ten pre-guard calls remain labelled retrospectively charged; all later calls use the explicit shared guard. Billing07-12 pending owner/reviewer. Complete final map docs/round-thirteen-billing-final.json SHA22ff158528084f6d175b0a91db9812746933b45c2c44b5cd2b24f0dcedfbbd3c.

Normal zero-read retained-definition activation for original chat created context0d97befa-b481-4a72-955c-94f653c1a352 under whole configurationd9e16cdc7ebe90b6edb3d166ab88445edf9d649e8c6f09e841f61b0bb91126f3. Old source context and recorded runs unchanged; new model-context IDs carry the new complete policy. No inferred witness or new query-snapshot claim. Seven unpaused original chat cases underway; D/F remain paused. Root verified23exact native FORM references,17chat tests,3billing consumer tests and5matrix dollar-control tests; zero estate/model calls for these offline checks. Engine bytes unchanged; prior freeze invalid,#423draft,demo not earned.

Dated Round Fourteen implementation checkpoint, 2026-10-11 UTC: selectable local execution and evidence-bound agent tools implemented; 104 focused tests passed, including normal intake admission and separate local-copy approval. No R14 end-to-end or paired score yet; local exports and R13 closeout precede those runs. PIPELINE stays default, #423 stays draft, current freeze invalid. See docs/round-fourteen-agent-loop.md.

Dated owner decision, 2026-10-11: agent-only per-request input ceiling approved at 150,000 characters; pipeline profile unchanged (current installed profile 48,000). Earlier 128,000 proposal was not applied and is superseded. Compact step summaries and evidence IDs replace repeated full results in model input; explicit get_evidence fetches unchanged retained details. Full original evidence remains the validation and tape source. New source invalidates the freeze; focused tests and first resumed live attempt pending. No scope, credential, estate pot or diagnostic-cap change.

Dated owner approval, 2026-10-11: daily model output-token allowance raised from 10,000,000 to 20,000,000 for the ongoing session. The USD100 dollar guard and every other limit are unchanged; counters preserved. Applied between billing cohorts through a new hash-pinned manifest and retained-context whole-config re-approval, not by changing an active run. See docs/round-fourteen-billing-shared-intake.md and the appended ledger decision.

Dated correction, 2026-10-11: the initial 20M manifest activation was refused because both the manifest and consumer had a 10M hard validation ceiling. No billing run was admitted; the subsequent launcher lacked an approval file and failed before capture/provider/estate activity. The owner decision remains approved; application awaited the ceiling change and fresh re-approval. The manifest now derives its output maximum from the consumer-owned DAILY_MAXIMUM, raised to 20M; no default allowance or other ceiling changed.

Owner approval under section 8, 2026-10-21: retry the on-disk frozen snapshot repair at existing worker resources. Only if that attempt fails on memory again, job-dia-worker may use 1vCPU/2GiB instead of0.5vCPU/1GiB; smoke and graph schedules/resources remain unchanged. Prefer an execution-only template override. At consumption rates USD0.000024/vCPU-second and USD0.000003/GiB-second, a maximum1800-second attempt increases compute fromUSD0.027 toUSD0.054 (extraUSD0.027); recurring estimate remainsUSD19.077133 if defaults stay unchanged. If the estimate exceedsUSD20, record owner-actions and proceed this round under this explicit exception. No identity, permission, other job, or monthly model/estate cap changes.

### §8 owner build-phase correction, 2026-10-21: verification label, not demo gate

Owner explicitly directs the live family A demo despite retained retry05 NATIVE_DECLARED_ROUTE_NOT_VERIFIED. Attach its exact failed semantic-to-Gold comparison (DAX401, SQL8765) as a not-verified label; handoff checks warn in BUILD_PHASE. Normal gateway/read-only/budget, intake and delivery guards remain enabled. Use the previously approved job-dia-worker-only1CPU/2Gi executionoverride; no identity, permission, provider or schedule change. Demo answer, verification result and same-image replay are separate claims.


### Section8 owner approval, 2026-10-21: unblock RoundTwenty before merging

Owner explicitly approves changing only the fixture demo model and, if needed, billing MRR model from default EntraSSO to a shareable fixed-identity cloud connection using an existing read-only identity; no new write rights. Admin sign-in is control-plane only. Existing investigator is federated-only with no secret: use existing investigator-reader OAuth sign-in if supported, never invent a client-secret/federation credential. Record exact before/after model bindings and connection authentication without credentials.

Owner also approves replacing platform PostgreSQL OwnerCurrentIp firewall range with the laptop's current single outwardIPv4 (start=end), preserving every other rule; provision October2026 and November2026 model budget accounts as existing owner, without widening worker roles or resetting historical counters. Add model fixed-identity binding and current-month policy existence to Round21 permission map. Then rerun demo, fixture/MRR checks and same-image replay before fulltests/CI/merge/tag. This approval supersedes the earlier plan to merge with those two blockers pending.


### Section8 executed owner controls, 2026-10-21 (UTC October22)

Owner-approved PostgreSQL OwnerCurrentIp replaced single209.240.14.44 with single184.105.12.85; other rules unchanged. Existing owner provisioned October and November2026 model-microdollars accounts at40,000,000 each; both previously absent, zero opening/charged. Historical balances and worker privileges unchanged (SELECT and UPDATE(violated), no INSERT/DELETE/TRUNCATE). No credentials stored or printed. Exact before/after: docs/runs/round-twenty-owner-unblock-controls.json; explanation and owner steps: docs/round-twenty-owner-unblock.md. Power BI fixed identity APPROVED BUT NOT APPLIED: embedded connection portal blank, standalone portal reports Unable to authenticate for GRAPH service. No missing Graph grant inferred, no role/secret workaround. Demo/value/replay reruns pending connection; #427 remains draft, no v0.20.


### Section8 owner credential approval, 2026-10-21

Owner explicitly approved one 30-day client secret on existing investigator application531419ef-1610-415a-b8bf-01a4b6aad751, solely for fixture and billing fixed-identity connections; store only in existing Key Vault, never print/log it. No new identity or permission grant. Preserve existing federation and all app credentials/roles. Existing owner/admin control-plane sessions may add the credential, write the vault secret, create two read-only datasource connections and bind only the approved models. Before/after metadata and expiry will be recorded without secret values. This supersedes the prior no-new-secret constraint only for this named credential and purpose.


### Section8 executed fixed-identity credential and bindings, owner date2026-10-21

Existing application531419ef-1610-415a-b8bf-01a4b6aad751 received exactly one owner-approved30-day credential, keyId958bb7e5-3f94-48fe-8e1f-5fa73165cca2, expiry2026-11-21T00:59:55Z. Value created in memory and stored/readback verified only in existing kv-dia-d5dd7d65 secret investigator-fixed-connection-20261021; never printed or logged. Existing federation/credentials preserved. Fixture and billing ShareableCloud SQL connections created with ServicePrincipal existing investigator, encryption on, singleSignOnTypeNone, connection tests enabled. IDs fixture2f322058-f720-40a0-bd1e-d174b8e7f5da; billing5099b9ff-1f27-488c-98c5-01c030dc4f3c. Both model bindings read back asShareableCloud, source server/database unchanged. Model permission listings byte-equivalent as JSON before/after; no identity or permission grant. Admin used only for control mutations, investigation reader remains federated. Exact credential metadata, requests without secrets and before/after: docs/runs/round-twenty-fixed-identity-controls.json. Connection success is not yet demo success.


### Owner attestation policy and endpoint packaging fix, 2026-10-21 (UTC October22)

Owner directs that the demonstrated DAX tenant-only identity answer is a warning, not an investigation refusal. The adapter recognizes only the exact configured tenant returned by a completed federated read whose separately validated transport identity matches the configured principal, account, workspace and model. Literal self-report and its CONTRADICTED status remain retained; no MATCHED or independent-boundary grade is manufactured. Other identity/object contradictions still refuse. Both deterministic outputs carry: "attestation limited: the engine can't self-report the calling principal; the token and connection were verified separately". Tests cover continued walk to an independently attested Gold/Silver divergence, unrelated contradictions, and both output renderings. No permission or credential changes.

Fixed03 completed with a sealed capture and HELD refusal, not the expected answer: native tenant-only self-report, then FileNotFoundError entering the next layer. Its input ZIP omitted the configured /inputs/endpoints.json, although prepared/endpoints.json carried the exact approved hash. A new immutable ZIP adds those identical bytes at the declared path; configuration/approval pins and existing members remain unchanged. Pre-dispatch input admission now rejects missing, changed or linked receipt paths before a model call; it never searches, repins or fetches a replacement. Regression passes actual retained endpoint lookup after installing pinned bytes and rejects a mutation.

Identity probe round20-dax-object-identity-01, one physical request/zero models: USEROBJECTID, USERNAME and USERPRINCIPALNAME all returned the literal tenant ID with leading space; none established the principal. HTTP200, 12 outer records, valid seal. Record: docs/runs/round20-dax-object-identity-01.json. Fixed03: docs/runs/round20-cloud-family-a-demo-fixed-03.json. Same-image value replays matched; failed fixed02 native replay preserves CLOCK:IDENTITY mismatch.

At 2026-10-22T02:13:36Z: physical321/6000 (INV280/SCAN41/REST0), reserve95 untouched; October modelUSD0.030555/40, all3reservations settled. Prior4958 full4752PASS/47skip/1622subtests and all25CIgreen; new warning/package source full regression/image/live/replay pending. Prior freeze invalid; #427 stays draft pending live answer.


### Dated platform observation and owner warning policy, 2026-10-21 (UTC October22)

On the existing federated investigator, the one-row ExecuteQueries probe returned the Fabric tenant ID (with leading space) for USEROBJECTID, USERNAME and USERPRINCIPALNAME. None self-reported the principal. Exact query/results: docs/runs/round20-dax-object-identity-01.json. This is an observed result for these fixtures, not an assertion about all Power BI installations. The authenticated token and the fixed-identity model connection were independently checked. Owner explicitly directs this limitation to be a warning, not an investigation refusal. Literal self-report and its contradiction remain in evidence; no full/native principal attestation or independent boundary grade is invented. Other identity/object mismatches and read-only guards still refuse. Within-layer reproduction, selection and filter checks share the same warning policy, require the adapter's separate transport proof, and preserve pin/scope validation.

Both fixed-identity connections and the approved30-day credential are applied; old manual connection instructions are historical, not outstanding. No extra role, reader permission or identity was granted. Credential expiry is2026-11-21T00:59:55.182599Z (November20,18:59Central); rotation needs an owner decision before then.


### Section8 owner RoundTwenty-One approval, 2026-10-22

Build-phase monthly caps unchanged: modelUSD40, requests6000(scan1000/restoration95), platformUSD20. Explicit exception to prior-round no-new-provider: Anthropic Message Batches for enrichment only, separate roundUSD25 ledger line; key only existing KeyVault, owner creates it. Investigator retains existing provider. New collectors/scheduled jobs only existing Container Apps environment and only after combined estimate<=USD20/month. Owner authorises renewing the existing investigator application30-day fixed-connection secret, updating both Fabric connections, verifying both DAX reads before old-secret removal. No new investigator write role, estate refresh/run, impersonation or paid Azure resource outside existing environment. New product direction supersedes old model-only-translates/no-tool-choice rule for the new guarded single investigator; evidence contracts, read-only controls and platform neutrality stay strict. No result claimed before validation.


Section8 executed2026-10-22: approved application migration applied pending graphschema3 and new facts4 in dia_state. Existing id-dia-worker receives SELECT/INSERT on estate_node_facts and SELECT/INSERT/UPDATE on estate_fact_cursors only; no factsUPDATE/DELETE/TRUNCATE, no cursorDELETE/TRUNCATE, and state_accounts privileges unchanged. SET LOCAL ROLE actualworker transactional insert/read/update and permission checks PASS, all probe writes rolledback. No estate identity right changed. Exact before/after/SQLhash: docs/runs/round-twenty-one-facts-migration.json.


### Owner intake steer, 2026-10-22
Missing essentials prompt one combined grounded question, not an automatic hold. Unique high-confidence report/number matches may proceed with an explicit assumption. Missing comparison permits recreation and path freshness first; ask for comparison only when those checks find no supported verdict. No comparison, cause, visual or filter context may be invented. The new explicit-card regression keeps the exact collected visual context; ambiguous cards ask rather than substituting a measure-wide query. Historical scores and tapes remain unchanged.


Section8 executed2026-10-22: existing owner provisioned separate enrichment:round-twenty-one MICRODOLLARS account, ceiling25,000,000, opening0, protected0, charged0. Existing monthly model40 account untouched; worker has no new policy-creation right, no identity/grant changed. Sourcehashc1b03a8b6fe55ebcf47f90e32b0bbbc8a1fac3002bb81982bfd794bf6f8c91dc. Exactbefore/after:docs/runs/round-twenty-one-enrichment-account.json. Metadata-only KeyVault list-versions at18:14UTC confirmsanthropic-api-key absent; stub examples are not live enrichment.

Owner steer2026-10-22: Anthropic key nowavailable; run liveenrichment onlywithinseparateUSD25 account. Reuse legacy exact declared DirectLake partition/connection continuation in newinvestigator; reportresolvedstartsdelta. Deliveredanswers withverification/attestationwarningsexit0; retain a smallBlobexitrecord(code,reason,laststep) and rerunA. Existingread-only/budgetguardsunchanged.


### Section8 owner timeout approval and execution, 2026-10-22
The owner approved job-dia-worker manual/demo execution timeout1800->3600 seconds, including its daily familyA smoke. Azure before/after confirms timeout3600, daily cron0 6 * * *, default0.5vCPU/1Gi unchanged. Independent graph job remains1800 seconds and0 */6 * * *. No identity, role, resource allocation or other schedule changed. Manual demo retains its existing1vCPU/2Gi execution override. Billing is actual runtime only; the maximum extra1800s costsUSD0.054 manual orUSD0.027 daily. Conservative existing+collector estimateUSD19.766733/month assumed30min daily; a full60min daily everyday would instead implyUSD20.603733/month. This is a conditional ceiling estimate, not actual charged cost; actualUSD20 guard remains. Before/after and command retained locally; public timing report names the uncertainty.

Section8 executed credential renewal2026-10-22: existing investigator application531419ef-1610-415a-b8bf-01a4b6aad751 only, new keyId0b4b4562-5df3-44b1-98c4-6fb28e80df6e expiry2026-11-21T18:40:00.660887Z, existingKeyVaultsecret investigator-fixed-connection-20261021 versionb29f77c95ab645608bea3f5a5bd16c66. Both existing fixture/billing fixedconnections updated; both reader DAX proofs passed before old key958bb7e5-3f94-48fe-8e1f-5fa73165cca2 removal. Values remained in memory/KeyVault only. No permissions or identity scopes changed. Immutable evidence preserved; separate operator recovery correlates one returned execution UUID by exact image/revision/plan/model proofs, without rewriting its capture.


Section8 owner refresh-collector decision2026-10-22: existing dia-scanner may collect only refresh-history and refresh-schedule GETs for declared estate models through its scanner-only gateway. Investigator remains Viewer, SQL remains investigator. No new identity, credential, role or estate write. Microsoft history API requires dataset Write permission; Viewer403 is retained. Exact GETs, policy before/after hashes and approval: docs/runs/round-twenty-one-refresh-identity-change.json. Red-team refuses refresh triggers, other writes and out-of-scope routes. Audit child EOF remains undiagnosed pending safe-exit retry, not called a permission failure. Prior freeze invalid.


Section8 refresh-collector execution, owner2026-10-22 / observationUTC2026-10-23: existing dia-scanner GET history/schedule returned200 for fixture, billing and Microsoft sample,2physicalSCAN each. Fixture2successfulrefreshes(latest2026-10-07T21:15:37.357Z); billing/sample completeemptyhistory, all3schedulesdisabled. Viewer unchanged; no grant/secret change. Collector schedule remains30minutes,0.25vCPU/0.5Gi,60seconds, image9d1ac451. Fixture audit retry read11rows, latest360read/360written, investigatorquery-boundSQLattestation; samecollectorallocationretryalsopassed. OriginalRuntimeError was workerEOF afterread-onlyguards; causeunestablished, notcalledpermissionormemoryfailure. Safeexitcode diagnosticaddedandtested; no query/data/permission change. Original403andEOFpreserved; emptyhistorydoesnotfabricateREFRESH_RUN. Receipts:docs/runs/round-twenty-one-refresh-audit-retries.json andround-twenty-one-audit-collector-retry.json.


Round21 closing observation, owner2026-10-22 / UTC2026-10-23: scanner refresh GETs succeeded for all3 estates with investigatorViewer unchanged; fixture audit11rows/latest360read360written, samecollectorallocation passed. New metadata consumer exposes current empty history without inventing a refresh run. Daily smoke remains NOT_GREEN: both executions deliveredNO_COMPARABLE_PATH rather than earnedTRANSFORMATION_LOGIC; old rollup falselypassed the returned demo. Generic configured-outcome check now rejects that mismatch, originals unchanged; no new live smoke pass claimed. ManualA03/newA05 intermediate join evidence remains distinct. Merge/main validation pending; prior freeze invalid. See docs/runs/round-twenty-one-daily-smoke-results.json.


Round21 closed, owner2026-10-22 / executionUTC2026-10-23: #428 merged as 602a459153bd4592dff8ba1f99700e2422a1c806; v0.21 tags validated main. Full main5018PASS48skip1timeout; unchanged isolated snapshot module4/4PASS, original timeout retained; CI21SUCCESS/1SKIP. Scanner refresh GETs200all3, investigatorViewer unchanged; fixture audit11rows/latest360read360written at same collector allocation. New A05 completed353s with intermediate join7661->8765, application comparison explicitly partial. Daily smoke NOT_GREEN; returnedNCP was falsely countedPASS, now guarded by original expectedTL. A03 original replay2/3 remains; A05 native replay not earned. Enrichment199/200 accepted,608INFERRED/0promoted, USD5.170482/25. At 2026-10-23T02:49:12.151936+00:00: investigator $1.817798/$40; enrichment $5.170482/$25 (all 600 settled); physical 749/6,000 (investigation 466, scan 283, restoration 0). Restoration95untouched; no stability/source-verification claim. See docs/round-twenty-one-summary.md and docs/runs/round-twenty-one-release.json. Prior freeze invalid.


Section8 owner approval2026-10-23: replace only SQL firewall rule investigator-client-20260918 on sql-orderops-9696025, laptop50.172.159.187/32 to confirmed184.105.12.85/32. Applied as existing Azure owner; all other rules readback unchanged. No identity, role, credential or database permission changed. Exact approval/command/before/after: docs/runs/round-twenty-two-approved-source-firewall.json. This supersedes the pending firewall action, not the retained40613/40615 control failures.

Owner standing approval under section8, 2026-10-23: whenever the laptop public IP changes, replace only the existing laptop /32 firewall rules on sql-orderops-9696025 (investigator-client-20260918) and pg-dia-d5dd7d65 (OwnerCurrentIp) with the independently confirmed current IP, then read back. Never add a rule or widen a range; do not change AllowAzureServices or any identity/permission. Record before/after for every replacement. PostgreSQL diagnostic read today already matches184.105.12.85/32, so no PostgreSQL mutation was made. Receipt docs/runs/round-twenty-two-postgres-diagnosis.json.

Owner PostgreSQL operating direction, 2026-10-23: laptop budget and ledger operations use a fresh, short-lived connection, closed before any Fabric or Azure operation. Enforce TCP keepalives=1, keepalives_idle=30, keepalives_interval=10, keepalives_count=3 and a15-second connect timeout. A dropped connection permits one retry only for safe reads or reservation-ID-keyed idempotent operations; never replay an arbitrary write or an estate/model request. Record client-observed idle time before failures, request duration and connection age without SQL arguments or secrets. Historical disconnects lack those timings, so the idle-drop cause remains unproven. Implementation and validation: docs/runs/round-twenty-two-postgres-validation.json; no role, firewall, tier or cap changed by this reliability fix.

Owner approval under section8,2026-10-23: reversible native temporal/change-history feature on the existing practice source is approved for source-changed-history cases. Chosen: system-versioned temporal history, preserving before/after evidence until all dependent scored tickets finish; no investigator write privilege or new identity scope. Compatibility rollback verified; enabling/cleanup must be journaled and hash-verified. Choice and bounds: docs/decisions.md; receipt docs/runs/round-twenty-two-temporal-preparation.json.

Executed owner temporal decision2026-10-23: practice source system-versioning ON, history510624862, original business rows/schema preserved, no grants. Keep native history until all dependent scores finish, then guarded publisher cleanup. Receipt docs/runs/round-twenty-two-temporal-enabled.json.

### Section8 owner scan-allocation decision, 2026-10-23

2026-10-23 owner decision (UTC2026-10-24): monthly scan/collector allocation1000 ->2000 inside unchanged6000 total, so investigation4905 ->3905 and restoration95 unchanged. Effective clock2026-10-24T01:24:00Z; historical tape clocks retain original allocations. Counters, reservation ownership and model/platform ceilings are unchanged. Reason: keep collectors running through October31 while scoring. Code and regression tests enforce both new category ceilings and the original replay-time policy; deployment/readback follows the tested image.

### Section8 approved stale-refresh fixture, owner 2026-10-23

2026-10-23 owner approval applied (UTCOctober24): Application load fixture20261003 model0c89889c-6fe6-49ab-91e9-4b00a51070e6 automatic DirectLake updates ON ->OFF using existing publisher portal. OriginalON01:21:45.627, ApplyOFF01:22:14.535, reloadedOFF01:23:28.322. Chosen because original Copy Jobb4871498 targets this model's isolated Bronze source; no unrelated mainA lakehouse is claimed updated. Owner model refresh25e695e2 completed01:27:55.313, followed by real copy9869fbd1 Completed01:28:49.6055106-01:31:14.56. Native read-only investigator audit row matches run:360read/360written,OBSERVED_COPY_OUTPUT, no recount. Source/pipeline definition, identities and permissions unchanged. OFF remains intentionally through dependent scored tickets; then restoreON, trigger this model's own refresh and verify native completion. No numerical staleness or scored verdict claimed; existing SP DAX401 remains separate. Both fixture preimage and live retained-state obligations in docs/runs/round-twenty-two-stale-refresh-control.json.

### Section8 owner Appmodel fixed-identity decision, 2026-10-23

2026-10-23 owner approval executed (UTC24October): isolated Appmodel0c89889c-6fe6-49ab-91e9-4b00a51070e6 changed from Automatic/SSO to source-correct ShareableCloud connectionb1a57512-f71a-41a3-b868-4ee2999c42b9, singleSignOnType=None, ServicePrincipal, Encrypted, testConnection enabled. Existing fixed fixture connection points at another database, so a source-specific connection reuses the same existing read-only investigator and active KeyVault credential; no identity, credential rotation or permission grant. Native before/after model permission listings byte-equivalent. First create refused400/AADSTS7000215 using retired Round20 secret version; original retained, continuation used completed Round21 rotation's existing active version. Cloud reader nowHTTP200,MovementUnits7661, model self-reporttenant-only warning retained, no snapshot attestation invented. Native settings/requests/hashes and read seal: docs/runs/round-twenty-two-app-fixed-binding.json. Original401 blocked cases are historical; need fresh state at scoring. Six unmetered preflight GETs conservatively reconciled as actual controls after dispatch, no admission-before-read claim. Numeric stale gap not yet earned; approved31-unit source insertion/load follows.

### Section8 approved reversible stale source data, owner2026-10-23

2026-10-23 owner steer implemented (UTC24October): native stale DATA gap now exists, not timing alone. Existing SQL owner inserted only900401/900402/900403,warehouse3/product1/Oct23,units7+11+13=31; original360row hash unchanged. Independent arithmetic7661+31=7692. Real copyaada99f6 completed02:11:18.0376314-02:12:55.33. Investigator Bronze read:363rows/7692; same investigator DAX afterload:HTTP200/7661. Matching native audit row:363read/363written,OBSERVED_COPY_OUTPUT; actual copy activity timestamps02:11:45.5812408-02:12:07.6538988 differ from outer pipeline, correctly retained. No recount substituted. Source363/7692 and modelOFF intentionally retained through dependent scored tickets; guarded delete/reload/automaticON/ownrefresh+verify recipe is prepared, not executed. Browser unavailable after restart, so no fresh portal-toggle readback claimed; actual stale numerical gap verified. Tenant-only DAX and SNAPSHOT_UNVERIFIED warnings remain. Original equal-data controls stay historical; no scored investigator verdict claimed. Receipt docs/runs/round-twenty-two-stale-refresh-data-proof.json.


### Owner Round22 focus steer, 2026-10-24
For the rest of Round22, work on calculation intake, answer detail and investigation reasoning. Do not add guard, receipt, attestation or admission machinery unless needed for a safety hard stop. Scored dev runs use NORMAL mode only; no byte-exact replay gate. Attestation is a warning only and must not block or delay dev. Log and bypass non-safety progress blockers. Read-only enforcement, secret protection, budget caps, sealed held-out and independent grading are unchanged. This steer does not authorize any identity, scope, permission, secret or paid-resource change. Existing historical rules remain recorded, superseded only within this explicit scope.


### Owner Round22 speed steer, 2026-10-24
Full suite only before the once-only held-out run, before merge and after merge; focused module tests between. Batch fixes into one image per dev pass. Static dev concurrency3, reducing to2/1 with backoff on explicit429/capacity errors; those transient responses are retried rather than scored blocked. Fault-changing cohorts remain serialized with fresh fixture checks. Stop further legacy admissions after already-running tickets; baseline closed34/40 (10HELD,24CLARIFYING),6notrun, ungraded. Remove local budget-report mirrors from the critical path, retaining authoritative reservation, settlement, caps and95restoration reserve. Three green smokes only before merge; no round-level byte-exact replay. Identity/read-only/KeyVault secrecy, sealed held-out and independent grading unchanged. No budget, permission, secret, resource or identity change authorized by this speed steer.


Section8 executed closure2026-10-26: existing owner reverted only the documented Round22 controls. Source360/7661/full original row+business-schema hashes, four pipeline definitions, removed owned schedules/access objects, fixed model binding and unchanged permission membership/rights verified. Automatic updates OFF->ON persisted, own model refresh completed. Temporal history stays ON by explicit owner decision. No new grant/identity/credential or cap. Original cold40613, unordered permission-readback and refresh-watcher failures remain alongside native reconciliations. See docs/runs/round-twenty-two-restoration.json.

2026-10-26 freeze clarification: original whole-package3c5935a/image802d8508 is retained only as the immutable scoring pin. The smoke-calendar change supersedes that package freeze for release runtime; source8ae02f1/image48a53a46 is separately full-suite/image/smoke tested. No held-out score is assigned to the newer package, and no investigation reasoning module changed.


## Round 23 owner decision ? 2026-10-26 (?8)

Owner-approved 2026-10-26: investigator model USD150/month (was USD40),
warning at 80%; per-ticket USD1 with warning at USD0.50. Enrichment USD25,
platform USD20, estate6,000/month, scan2,000 and restoration95 unchanged.
Counters, settled charges and uncertain reservations are not reset or refunded.
Source policy is updated; existing owner-managed PostgreSQL account ceilings
require an explicit migration and remain authoritative until applied.

Before 2026-11-01: build and offline tests only. No Round23 live model or
estate passes before the November counter is active. No new identity, grant,
paid resource or provider credential is authorized by this budget decision.

The Round23 prompt supersedes the earlier model-use rule for the new
investigator: AI chooses investigative steps and writes SQL/DAX; code supplies
path facts, parser-based read-only validation, request/model budgets, timeouts,
evidence and checkpoints. Ready-made query templates remain for triage only.
Historical engines and their sealed expectations are unchanged. Attestation,
snapshot and output-format limitations are warnings, not safety refusals.
DIA reports what happened, never suggests fixes. Prior engine freeze invalid
for Round23 development; Round22 scored freeze remains its historical record.


### Owner-approved 2026-10-26: Round23 requests effective immediately
Monthly physical requests 6,000 -> 9,000 for October and every subsequent month: scan/collectors 2,000; investigation 6,905; restoration 95 (restores only). This supersedes the November1 wait: live work may proceed now after safety checks. Preserve all usage, uncertain charges and reservations; do not reset counters or borrow restoration capacity. Update the authoritative cloud ledger policy as well as source/config. Model USD150/month; Azure remains <=USD20/month. No identity, role, credential or resource change is authorized. Historical dated policy decisions remain recorded.

Executed owner decision (observed UTC2026-10-27, owner date2026-10-26): PostgreSQL build_phase_policy/monthly-physical now9000 with6905/2000/95; October and pre-provisioned November model ceilings40->150USD. Exact before/after and unchanged accounting hash: docs/runs/round-twenty-three-budget-increase.json. October5471requests includes70historicalrestoration (25remaining); no reserve reset. New source consults cloud ceiling under the admission transaction. Older scheduled images retain earlier source ceiling until deployment. No identity/role/secret/resource changes.


Owner-approved2026-10-26: reset October restoration allowance to a fresh95 for Round23. The70 Round22 cleanup requests stay in original ledger rows and gross monthly physical usage; no request refunded or deleted. Cloud policy records the one-time October baseline, source/config applies it only from the recorded decision time, and investigation/scan cannot consume the remaining restoration reserve inside unchanged9000gross monthly limit. Applied via existing owner, separate committed readback matched: docs/runs/round-twenty-three-restoration-reset.json. No roles, identities, secrets or resources changed. Round23 continues through live validation, independent scoring and release; no stop after this allocation update.


### Section8 Round23 reversible practice control, execution2026-10-27
Owner Round23 PartG approval covers temporary stale data on the isolated Application load fixture model0c89889c-6fe6-49ab-91e9-4b00a51070e6. Existing publisher UI read automatic updatesON, then savedOFF for the two dependent dev tickets; refresh-schedule toggle stayedOFF. No identity, role, credential or connection changed. Data/settings restoration is required after the cohort; see tests/tickets/injections.md. Private native UI proof is hash-linked in the run ledger, not an investigator value result.


### Section8 owner Round23 steer, 2026-10-27
Owner approves three complete manual release smokes under INVESTIGATION at normal per-run limits (earlier30-total superseded). October allocations only:SCAN2500/INV6405/REST95 inside unchanged9000 gross, November defaultSCAN2000/INV6905/REST95. Cloud policy readback recorded; counters/history/reservations/model150USD untouched. Frozen held-out07a0f92/image2f22b43d finishes unchanged. Messy60 NOTRUN by owner; instead one separately labelled unscored26-static diagnostic with opus5.5 and3USD actual-usage case stop, monthly150 hard. No new permission, identity or secret. Exact decisions:docs/decisions.md; original prepared messy inputs retained.


Owner-approved, 2026-10-27: October Anthropic hard ceiling is USD96 across inference and independent grading, superseding the earlier USD150 October ceiling. Protect USD3 for grading. The owner console reports USD76.65; the higher existing model ledger USD78.290244 is the conservative starting total (Anthropic-only model plus grading USD77.146198). Future inference and grading deltas count together, without resetting historical charges. Cloud model account changed 150000000/0 protected -> 96000000/3000000 protected microdollars; the grading account retains its USD25 ceiling with USD12.850910 protected, leaving only USD3 additional grading. Inference headroom at approval: USD14.709756. Exact before/after: docs/runs/round-twenty-three-anthropic-credit-limit.json. Provider cost-report GET returned401: ?The Admin API requires an Admin API key or an organization-scoped API key.? Existing workspace credential was used; no credential, identity, or permission changed. This reporting denial does not establish inference authorization failure. No auto-reload.

Frozen held-out requests/image stay unchanged. Only the separately labelled Opus diagnostic opts into pinned tools/system caching and USD3 actual-usage stops. Stop new diagnostic tickets below USD4 normalized remaining, including pending reservations, preserving grading. Grading covers completed cases only; not-run cases are explicit. Existing frozen requests already contained their original system ephemeral marker; no new caching is introduced there.


### Section8 owner Round24 decision, 2026-10-27
Round24 prompt supersedes dated October96 and default request allocations: October146USD combined AI with3USD protected grading,12000physical (SCAN2500/INV9405/REST95); November onward150USD combined (warning100) and9000physical (SCAN2500/INV6405/REST95). Preserve all counters/history/restoration uses. Per ticket3USD actual provider usage. Route all runtime AI through existing Anthropic; Opus5.5 investigator, caching required. No new identity, grant, credential or paid Azure resource. R23 scored freezes remain historical; subsequent engine edits invalidate current development freeze.


### Section8 approved reversible Round24 stale fixture, execution2026-10-28

Existing owner-approved practice control: Application load fixture20261003 (0c89889c-6fe6-49ab-91e9-4b00a51070e6) automatic Direct Lake updates observed ON, baseline native model7661; temporarily switched OFF through Power BI settings and Apply, native UI aria-checked=false, screenshot retained under .local/round-twenty-four/injections/dev01-stale. Three isolated synthetic source rows and an original real copy stage7692 versus stale7661 through its scored cases; restore guarded source hashes/original copy, automatic updatesON and own model refresh afterward. No identity, grant, credential, connection or persistent schedule change. Exact before/after/config receipts and cleanup status: tests/tickets/injections.md; .local/round-twenty-four/injections/dev01-stale/status.json. Temporary control active, not yet a restoration claim.


Round24 checkpoint2026-10-28: dev admissions stopped at9622/12000;15complete/25notrun. Primary13/15,harm0; second12/15,harm1,disagreementretained. Generic current-native-fault disposition repair passes saved regression and66focused tests; current development freeze invalidated, held-out not yet admitted. New20v3forms sealed after native facts, developer wording unopened. Stale source/hash/copy restored, automaticupdatesON persisted afterreload, own modelrefresh3b2b84c0-df43-49e5-8cfe-fd56eeb97607Completed, native7661; temporalON. Access native10/1 versus25/2 verified under unchanged readers,3owned objects removed and catalogownerhash/roles restored. No identity/permission/secret change.


Round24 pre-heldout freeze,2026-10-28: b78299f6aee852fd10d5c5776fe69087aaef86f2, image595047cfadca5d7709e2463dc52d6438cbc80e3786763af89f6bf192b7652f86. Corrected full5,606tests/50skips/zero failures/errors, hosted focused imagePASS. Test-only historical fixture/policy repairs preserve every tape/golden; no runtimeAzure fallback. All dev controls restored, temporalON; v3sealed20 once-only admissions now underway. No new identity, permission, secret or paid resource. Dev80%stop remains in force; held-out and release only within remaining approved budget.
Section8 Round24 held-out stale control, execution2026-10-28: existing publisher observed model0c89889c automaticupdatesON, baselineDAX7661; savedOFF with Apply and verifiedafterreload (nativearia=false, screenshotprivate/hashlinked). Approved reversiblepracticecontrol only, no identity/permission/connection change. Source+31staging and once-onlyheldcase follow; restorationON/ownrefresh/native7661 required afterward. Currentproof .local/round-twenty-four/injections/held01-stale/automatic-updates-off.json. Historicaldevstalerestore remains unchanged.
Section8 Round24 held-out stale restoration,2026-10-28: original360 source rows/business-schema hashes and realrestorecopy verified; automaticupdatesOFF->ONsavedwithApply andconfirmedafterreload. Ownmodelrefresh171364e4-a1b6-493a-9867-f240a8d8aaaeCompleted2026-10-28T11:06:44.58Z, nativeDAX7661verified. Bothrestorationflagsfalse;7refresh+1verificationphysicalchargedRESTORATION. No identity/permission/connection change. NativeONproofandreceipts localround-twenty-four/injections/held01-stale, publicledger/injectionsrecordupdated.


Owner Round25 decision,2026-10-28: frozen v0.24 measurement only, existing October AI146USD/physical12000 and November150USD/9000 unchanged;3USD actual per ticket. Priority G1 dev40, G2 newheld60, G3 messy60, G4 priorheld20; independent two-model grading and Wilson95%intervals, original expectations/tapes retained. No engine/model/prompt/caching or permission change. See docs/round-twenty-five-summary.md.


Owner Round25 decision,2026-10-28: frozen v0.24 measurement only, existing October AI146USD/physical12000 and November150USD/9000 unchanged;3USD actual per ticket. Priority G1 dev40, G2 newheld60, G3 messy60, G4 priorheld20; independent two-model grading and Wilson95%intervals, original expectations/tapes retained. No engine/model/prompt/caching or permission change. See docs/round-twenty-five-summary.md.


Owner-approved 2026-10-31 (§8): October combined AI ceiling $166; physical total15,500, INVESTIGATION12,905, SCAN2,500, RESTORATION95. New Anthropic cycle credit available. Authoritative cloud policy and October model account updated; counters, reservations, protected grading, November $150/9,000 and all identity scopes unchanged. Native before/after: docs/runs/round25-owner-budget-20261031.json. Frozen measurement engine unchanged; deployment policy configuration only.


Owner2026-10-31: source-history harm pause lifted for Round25 practice measurement; all3G2history admitted, prior2G1history remain scored and not rerun. Harmfulanswers still reported. G2/G3/G4 grader disagreements require a separate independent Claude raw review, supplied only ticket,savedanswer/evidence,sealedexpectation,bothreasons. Operator does not decide. Exposure disclosure retained. No engine,expectation,identity or further cap change.


Owner-approved 2026-10-31 (Â§8): October combined AI ceiling $206; physical total17,000, INVESTIGATION14,405, SCAN2,500, RESTORATION95. New Anthropic cycle credit available. Authoritative cloud policy and October model account updated; counters, reservations, protected grading, November $150/9,000 and all identity scopes unchanged. Native before/after: docs/runs/round25-owner-budget-206-20261031.json. Frozen measurement engine unchanged; deployment policy configuration only.


Section8 Round25 G3 stale control, owner date2026-10-31 / UTC2026-11-01: existing publisher observed automatic DirectLake updatesON on Application load fixture0c89889c, switchedOFF, closed/reopened model refresh settings and observed persistedOFF. The DirectLake toggle auto-saved asynchronously; schedule Apply stayeddisabled and schedule remainedOFF. No identity, role, secret or connection change. Real+31source/copy cohort follows; restore source/hash/copy, automaticON, ownrefresh/native7661 afterward. Native proof .local/round-twenty-five/injections/g3-stale/automatic-updates-off.json.


Section8 Round25 G4 final stale practice control,2026-11-01: existing publisher observed Application load fixture0c89889c automaticupdatesON, switchedOFF andconfirmedpersistedOFFafterclosing/reopeningmodelrefreshsettings. DirectLake switch auto-saved asynchronously; scheduleOFF/Applydisabled unchanged. Approved+31source/realcopy holdsmodelstale throughonescoredG4ticket, thenoriginalsource/hash/copy, automaticON, ownrefresh/native7661restore. Noidentity/role/secret/connectionchange. Nativeproof .local/round-twenty-five/injections/g4-stale/automatic-updates-off.json.


### Round25 measurement closeout, 2026-11-01

All180 requested outcomes accounted for on frozen v0.24; raw G1 35/40,harm2; G2 36/60,harm0; G3 3/60,harm3; G4 16/20,harm0. All33 controls restored; temporal historyON, model7661/automatic updatesON. November150USD/9000 applies automatically; historical October179.847340USD/13622 retained. Owner budget decisions and before/after receipts are in docs/decisions.md and the round ledger. No new identity, permission or secret change. Release validation/merge/tag remain pending; do not claim released yet. See docs/round-twenty-five-summary.md.


Round25 released2026-11-01: PR432 merge `3d748db241dd1dcc010bcfde2155825371b68dce`, validated premerge/exact-merge suites 5694/5694 tests with50/50 skips and zero failures; three final smokes and hosted CI passed. Tagv0.25 pushed. Raw G1 35/40harm2, G2 36/60harm0, G3 3/60harm3, G4 16/20harm0; scores/oracles unchanged. All33controlsrestored,temporalON/model7661autoON. No new scope/identity/secret. See docs/round-twenty-five-summary.md.

Round26 section8 owner decision,2026-11-01: Part0 of round-26-front-door-and-providers.md authorizes separate November provider limits: Anthropic150USD/warn100, OpenAI180USD/warn140, per-ticket3USD actual across providers. OpenAI account provisioned via existing owner ledger path; Anthropic and physical usage unchanged. Native before/after in docs/round-twenty-six-budget-change.json. No identity/permission/resource change. Existing KeyVault owner-key setup is pending; never print/log keys. Investigation providers remain unproven until same-dev benchmark.


Owner-approved 2026-11-01 (§8): add 5,500 November investigation requests. Before: total9,000 / investigation6,405. After: total14,500 / investigation11,905. SCAN2,500, restoration95 and all model caps unchanged; usage and reservation rows preserved. Cloud policy read back; December default remains9,000 / investigation6,405. Reason: remaining Round26 required measurements exceed remaining allocation. Receipt: docs/round-twenty-six-request-increase.json. Pinned benchmark image retains its lower source cap until a later tested image; no benchmark engine replacement.


### Owner Round 26 resume and Bedrock decision ? 2026-11-01 (executed UTC November 2)
The owner supersedes the old Claude150USD allowance: additional Claude spend is reserved for the once-only sealed v5 Opus run, not dev loops. Native ledger charge48.943582USD; no pending exposure. Existing workspace key cannot read the Admin Usage/Cost API or establish prepaid balance. Using the owner's approximately29USD as an explicitly unverified upper bound, min(29,101.056418ledgerremaining)-3 leaves26USD additional; cloud aggregate ceiling74.943582USD, history unchanged. OpenAI180USD and physical14500/INV11905/SCAN2500/REST95 unchanged (REST18used,77left). New Bedrock account is5USD total for this round, never a monthly reset. Receipt: round-twenty-six-resume-budget-change.json. No new Claude benchmark/dev/authoring calls will be admitted; remaining benchmark tickets use OpenAI, and saved prior Opus outcomes remain.
AWS setup approval is limited to IAM user dia-bedrock (no console), policy dia-bedrock-invoke and one key stored only in existing KeyVault as aws-access-key-id/aws-secret-access-key/aws-region. No other identity/permission changes. CLI2.39.3 was extracted under.local from the Authenticode-verified Amazon MSI; first administrative extraction via a junction failed1620, direct physical path succeeded. Owner sign-in pending; no IAM user/key created yet.
Microsoft/estate rights unchanged. Claude-on-Bedrock remains disabled (BEDROCK_ALLOW_CLAUDE=false), Amazon Nova only, never an investigator this round. AWS documents Converse authorization as bedrock:InvokeModel (and streaming as InvokeModelWithResponseStream); the approval's Converse/ConverseStream labels are API methods, not extra IAM grants. Use only documented effective actions plus ListFoundationModels/GetFoundationModel and Nova-scoped invocation resources. https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html


Section8 execution2026-11-02: owner confirmed AWSkeysalreadycreated and stored under the approved3KeyVaultnames for dia-bedrock. Agent skippedAWSownerlogin/IAMcreation; verified STS ARN and oneNovaMicrotoolcall24microUSD. Noidentity/permission/keycreationbyagent, nosecretvalueswritten/logged; noownerlogincacheremained. NovaProusedonlycross-providerhelpergrading under5USDroundcap; Claude-on-Bedrock remainsfalse. FixtureApplicationLoadmodel autoON->OFF approvedpracticecontrol appliedviaexistingpublisherportal and persisted afterclose/reopen2026-11-02T03:12:28.894Z. Source/modelgap and restorationpendingin active stalecontroller, not yetclaimedverified.

Owner approval under section 8, 2026-11-01 (execution UTC 2026-11-02): one Bedrock Claude Haiku credit test only, prompt below 50 tokens, maxTokens 20, no retry, existing IAM identity and Key Vault references, same AWS $5 round cap. Process-local Claude exception only; default guard remains on. No permission or credential changes. Result: docs/round-twenty-six-haiku-credit-test.json.

Round26 stale benchmark restoration, UTC2026-11-02: all four OpenAI outcomes saved; source original360-row/business-schema hash matched and real original load Completed. DirectLake automatic updates restoredON and persisted after close/reopen; model own refresh e4dd77a6-44cc-4729-b8c1-2143016c9372 Completed; native quantity7661 verified. No permission/identity/connection change. Native receipt .local/round-twenty-six/injections/g1-stale/status.json.

Section8 owner steer received UTC2026-11-02 (owner date2026-11-01): r26-steer-v5-gate.md authorizes approximately10 public-dev Opus calibration tickets after fixed-image dev2 and freeze/fullsuite, superseding Claude-only-for-v5 for that calibration only. V5 all40 requires calibration>=70%/harm0 and complete estimated credit coverage plus3USD margin; never partial. No budget ceiling, identity, permission or secret change. Gate outcomes and credit uncertainty must be recorded before admission; detailed decision in docs/decisions.md.


Section8 standing owner approval applied2026-11-02: the laptop public IP changed, confirmed by two independent HTTPS address services. Replaced only existing laptop /32 rules pg-dia-d5dd7d65/OwnerCurrentIp and sql-orderops-9696025/investigator-client-20260918 under the owner2026-10-23 standing decision. Both read back; every other rule is unchanged, including Azure-service rules. No identity, role, secret, SKU or range expansion. Exact before/after addresses remain local in .local\round-twenty-six\firewall-maintenance\20261102-184440\record.json; SHA256 488f8b54bf0303e84af5f9f2f2c9d54bff5cbb625731a15f2bf8608909525e32. Public receipt: docs/runs/round-twenty-six-approved-laptop-firewall.json. PostgreSQL SELECT1 succeeds afterward. Interrupted history control admitted zero scored tickets; restoration is being verified separately.


2026-11-02 evening, Section8 standing owner approval2026-10-23 applied again: the laptop egress changed since the afternoon readback. Two independent address services agreed. Updated only existing PostgreSQL OwnerCurrentIp and SQL investigator-client-20260918 to the current /32, with exact readback and all other rules unchanged. No identity, role, secret or range expansion. Before/after remain local at .local\round-twenty-six\firewall-maintenance\20261102-231032\record.json; SHA256 a747610439746baf941013291b8bfbc2101c51ed5d155f8325969ce5c736eccf. Public receipt docs/runs/round-twenty-six-approved-laptop-firewall-evening.json. PostgreSQL responds afterward. The interrupted primary-grading preflight failed before reservation or provider send; authoritative matching reservation count0, preserved intent and zero-send proof permit one real grading dispatch. Source preflight40613 recovered through its existing bounded read-only retry; original360-row/schema hashes and model7661 verified.
### Section 8 — Round 26 owner credit restriction, 2026-11-02

The owner reports $24 Anthropic credit remaining and reserves it exclusively for the approved Opus calibration and sealed v5 gates. Native charged usage is $49.255301; the shared ceiling is reduced to $70.255301, permitting at most $21 more and protecting a $3 credit margin. Counters and other provider/request limits are unchanged. The purpose guard permits only round26-opus-calibration and round26-held-v5 reservation owners. This supersedes the earlier approximate $29 balance; the reported balance is not an Admin API observation. Before/after receipt: docs/round-twenty-six-owner-credit-24.json. No identity, permission or secret change.


Section8 approved stale practice control restoration, UTC2026-11-03 / owner2026-11-02: source original360/business-schema hashes verified, original real loadCompleted, owner confirmed automaticupdatesON with scheduleunchanged (owner report, not browser readback), own model refreshCompleted, native7661 verified. No identity, role, secret, connection or schedule change. Receipt docs/round-twenty-six-dev01-stale-completion.json.


Owner-approved Section8 UTC2026-11-03 / owner2026-11-02: dev03 only may use174USD OpenAI admission stop instead of the original80percent/144USD. Monthly180USD hard cap unchanged,6USD reserved for grading/release. Per-ticket3USD, estate allocations/reserve and Anthropic calibration/v5-only envelope unchanged. Actual usage history preserved; no account reset or identity/permission/secret change. Receipt docs/round-twenty-six-dev03-owner-stop-174.json.


### Section 8 ? Round26 added Anthropic credit, owner 2026-11-02
Round26 owner credit addition, 2026-11-02: owner reports about $74 Anthropic credit, exclusively for gated Opus calibration and v5, with $3 reserved and auto-reload off. Exact Console verification is pending: native computer-use pipe returned os error 2; browser inventory returned no connected browsers and "The browser access host is unavailable." Existing workspace API credential is not billing/Admin scoped. The owner was asked for the exact displayed balance while implementation continues. No extra identity, credential, permission or auto-reload was requested or changed. Existing conservative Anthropic ceiling remains until the exact usable balance is reconciled; gates remain unchanged.


### Round26 owner balance reconciliation ? 2026-11-10
Owner supplied exact Console credit $74.32 in chat; this is owner-reported, not a workspace billing API result. Anthropic charged/committed $49.255301 is unchanged with no open reservations. The existing owner policy and model account were read back at $120.575301, allowing at most $71.32 additional exposure after a $3 untouched credit margin, within the standing $150 monthly bound. Existing protected grading and calibration/v5-only owner-prefix restrictions remain. Auto-reload stays off; no credential/identity/permission change. OpenAI $180 hard cap and $174 admission stop for this failed-only task, $6 grading/release margin, Bedrock $5 Nova-only and all estate/reserve limits remain unchanged. Receipt: docs/round-twenty-six-owner-credit-7432.json.

Owner disk steer executed: only regenerable bytecode and package-cache artifacts were purged; no evidence was discarded. Cold Round13 and Round19b data moved to C:/temp/dia-r26-cold-evidence with all2,804 file hashes verified and original D: paths preserved by junctions. D: free15.36GiB, new admission floor15GiB. No worktree was deleted; dirty/unpushed work remains. Full action/path receipt: docs/round-twenty-six-resume-disk-cleanup.json and local resume-20261110 manifests.

### Standing disk hygiene — owner 2026-11-16

Before admitting new laptop runs, require at least 40 GB free on C: and 80 GB on D: (decimal GB). Check both drives; do not interrupt an already-running operation. Below either floor, pause admissions and clean identified regenerable material or verified archives first. Cloud workers do not have these laptop volumes; their existing storage checks still apply.

After grading, publish captures once to the approved private Blob store, with a per-file SHA-256 manifest and verified stored Content-MD5 and size before deleting an eligible local copy. Keep the active pass and unverified evidence, seals, held-out sets, ledgers and RESUME notes. Do not create duplicate capture copies. Archive storage is not an immediately readable test fixture: preserve all current runtime/test dependencies locally.

Keep one active worktree per repository going forward. Consolidate old worktrees only after verifying pushed commits and preserving useful ignored data; dirty, unique or protected worktrees are recorded exceptions, never forcibly discarded. At each round end, repeat cache/build cleanup and verified evidence archival, update the archive index and report free space. Prune Docker build cache and stopped containers when Docker is installed, preserving the pinned current image and any volume containing unidentified or unarchived data. Skip admin prompts and owner sign-ins overnight and record exact owner actions instead.

### Section8 owner full disk cleanup, instruction2026-11-13 / execution2026-11-15
Owner's full-disk-cleanup.md takes priority and pauses Round26 admissions. Existing subscription/account unchanged. Owner explicitly authorizes private evidence-archive container in diaplatformd5dd7d65, compressed historical evidence and per-file SHA256 manifests, checked upload then eligible local deletion. Container created private through the existing owner CLI identity; no identity, role, secret, estate permission or paid resource was added. Uploads use service-validated block MD5, stored Content-MD5/length readback and client SHA256, then Archive tier; no archive body download. Source/locks/.git, RESUME, ledgers, sealed/held-out/oracle material, current references, recent process captures and currentR26 evidence remain local. Identified old replay/hospital ignored evidence is included under the owner's old-worktree preservation/archival instruction. No fresh ticket or model run admitted. Third pre-existing release smoke recovered as Succeeded/PASS; all3 are saved. Full cleanup is IN_PROGRESS; C60GB/D120GB targets were reached on2026-11-15; remaining eligible archival continues. Exact receipts/index/progress: docs/evidence-archive.md, docs/owner-actions.md, private .local/round-twenty-six/full-disk-cleanup-20261115. Windows elevation for DISM was canceled after error740; no page-file/hibernation change. Resume from RESUME-20261115-full-disk-cleanup-progress.md after maintenance; do not repeat completed calibration or admit v5 after its failed gate.

### Section8 full disk cleanup completed — 2026-11-16

All three approved archive queues completed; primary exit0/ARCHIVE_WORK_COMPLETE. Verified248 immutable Archive batches and41,881 eligible local-file deletions. Closing free space: C73.86GB/D197.80GB, versus first recorded C14.65GB/D23.18GB; these are decimal net volume changes, not per-category logical sizes. Offline receipt auditPASS, no protected-name deletion violations. Of52 source/config/lock checks,50 remain byte-identical in place; two package files were in the approved removed clean/pushed vilsem worktree, and exact original Windows CRLF hashes reconstruct from preserved pushed commit3e3fcc2bf8818d43c38293ef1b857339004bb499 in D:/semantic_app. They are not claimed still present at the deleted paths.

Owner overnight direction: no further admin/UAC/sign-in prompts. DISM/cleanmgr remain owner actions; no page-file/hibernation change. Tool-policy-blocked Dart cache remains, with no alternate deletion route. Unknown, dirty/unpushed, sealed, current and referenced material remains. Full report/remaining20folders/personal sizes: docs/owner-actions.md; blob index: docs/evidence-archive.md. Standing40GB C:/80GB D: guard is tested in laptop harness, local CLI and Azure admission; it does not interrupt recovery/polling or change the frozen cloud investigation image. No model/request allowance, identity, role, credential or estate data changed during cleanup. Resume Round26 release closure from saved final calibration2/10/harm2; v5 stays sealed.


### Section8 owner Round27 provider decision ? 2026-11-17

Owner round-27-redesign-and-prove (1).md authorizes Opus for all Round27 intake/investigation, never Anthropic grading; Nova Pro primary, Sol secondary while actual OpenAI credit remains and a different-model saved-evidence review. Cloud Anthropic policy read back with round27- owner prefix and INTAKE/INVESTIGATOR purposes only, unchanged120.575301USD ceiling and3USD protected credit margin. Anthropic charged51.719843USD; owner-reported74.32USD Nov10 minus subsequent2.464542USD gives ledger-derived71.855458USD cash, not a fresh Console reading. Auto-reload remains off; no December grant assumed. Bedrock ceiling raised5?20USD on the existing account, charged0.852297USD retained, Amazon Nova only and Claude guard on. OpenAI charged173.878628USD; cash/expiry could not be read because native browser pipe is unavailable, so its180USD internal cap is unchanged pending observation. Physical allocations/restoration and every usage counter unchanged; no identity, permission, secret or resource change. Receipt: docs/round-twenty-seven-budget-decision.json.


### Section8 Round27 exact OpenAI cash and expiry ? 2026-11-17
Owner reports31.06USD remaining, expiresNovember29. Preserve2USD cash; allow29.06USD additional usage above charged173.878628USD, making the account/internal ceiling202.938628USD. Cloud account and code policy read back; usage/reservations unchanged. Conservative expiry cutoff2026-11-29T00:00UTC prevents further OpenAI admission until renewed owner authority. Round27 OpenAI is grading/review/release-smoke only. Screenshot/summary helpers route to the same Opus investigation model and shared ticket budget, with distinct usage-step labels; Anthropic remains forbidden for grading/writer/enrichment/smoke. No actual provider cash API observation is claimed. See docs/round-twenty-seven-openai-credit.json.


### Round27 amended evaluator, owner2026-11-20
Owner revised Downloads round-27-redesign-and-prove.md adds PartC.4: separate Opus engine evaluator receives only ticket, structured draft and cited evidence; checks exact question, support, unique target and all claims. At most two retries after first rejection; failed drafts never authorize a confident finding. Evaluator is not a grader. Its calls use the same case actual3USD cap and unchanged Anthropic envelope/protected3USD; record EVALUATOR purpose and retry/cost. No model balance, role, identity or estate ceiling increase. Continue existing branch/PR435; keep completed work and sealed v5.


Round27 resume2026-11-20: owner standing /32 approval applied to existing PostgreSQL rule OwnerCurrentIp only:184.105.12.85/32 ->24.72.228.28/32, confirmed by independent public-IP services and Azure readback. The first ledger read timed out with old rule; it succeeded after replacement. AllowAzureServices unchanged; no rule added, no SQL/identity/role/tier change. This establishes the present laptop connectivity cause, not the historical lock holder.


Round27 owner budget ordering2026-11-20: no new Anthropic credit. Proceed with dev and fresh calibration inside current68.855458USD available after protected3USD. Preserve calibration estimate throughout; cut optional third failed-only pass first. Conditional v5 is not reserved ahead of dev: after calibration passes, check actual mean x40x1.3 against confirmed remaining balance minus3. If short, keep v5 sealed and wait for explicit December grant/balance confirmation. Never partial v5; no ceiling or counter reset.


Round27 owner standing /32 approval2026-11-20: before source-control admission, existing SQL server rule investigator-client-20260918 in rg-investigator-dev was read at184.105.12.85/32 and replaced with the independently confirmed current24.72.228.28/32; native readback matched. Other SQL rules unchanged. No identity, role, credential or database change. Source initially returned40613 while serverless resumed, then existing safe retry passed baseline hash checks; this is not an engine score.


Section8 owner confirmation2026-11-21: Anthropic Console remaining cash is exactly120USD, not an estimate. Native charged/committed103.284651USD, no pending exposure; additional spendable117USD after excluding3USD cash reserve. Normalized and raw model ceiling220.284651USD read back; historical counters preserved. Opus intake/investigation/evaluator only, never grading; auto-reload off. OpenAI grading/reviews/release smokes and its2USDreserve/Nov29expiry unchanged. AWSdisabled; physical ceilings unchanged. Proof/dev/calibration order and never-partial-v5 gate remain. See docs/round-twenty-seven-confirmed-repair-credit.json.


Section8 owner-approved rotation executed2026-11-21: existing investigator app531419ef-1610-415a-b8bf-01a4b6aad751 received one30daysecret, stored/readback only in existing KeyVault. Existing billing, mainfixture and application-loadfixture fixed connections updated; sameServicePrincipal/SSONone/modelbindings/users unchanged. Owner-controlled reads passed600/8765/7661 respectively. Expired key0b4b4562 removed only after all3reads and scopecomparison passed. Newexpiry2026-12-21T21:28:50.276696Z. No new identity/permission or data/modeldefinition change, no secret logged. See docs/round-twenty-seven-connection-rotation.json; not an investigator caller attestation.


Section8 execution correction, owner approval2026-11-21/executionUTC2026-11-22: confirmed120USD Anthropic top-up already sets provider and cloud ceilings220284651microUSD. Correct the overlooked November monthly_model_overrides ceiling120575301 to the SAME approved220284651; no further allowance, counter, reserve or permission change. The stale duplicate refused a billing proof before model dispatch at0modelcost. Preserve original outcome/grade, qualify corrected configuration, then use a distinct replacement. A local control manifest omission prevented history admission; source rows/schema hash and real restoration load are restored, temporalON. See docs/round-twenty-seven-duplicate-cap-correction.json.


Owner approval under §8, 2026-11-21 local / Nov22 UTC: add 6,000 November-only investigation requests for remaining Round27 work. Total14,500 ->20,500; INVESTIGATION11,905 ->17,905. SCAN2,500, RESTORATION95, model limits/reserves and $20 Azure cap unchanged. Cloud policy read back; no usage or reservation rows written. December default remains9,000. Existing P1 image retains its lower source ceiling until next qualification. Receipt: docs/round-twenty-seven-request-increase.json.

Section8 practice-control execution,2026-11-21 local / Nov22 UTC: owner confirmed Direct Lake automatic updates OFF for the four remaining Round27 stale dev tickets, refresh schedule unchanged. Native admissions observed source/Bronze7692 versus model7661; control receipts were never supplied as investigator evidence. All4 outcomes are saved. Source360-row/business-schema hashes match the original, the original real restoration load succeeded, and fresh model total7661 was observed. Automatic updates ON/readback remains pending owner action; fixture P2 admissions wait, while unaffected estates continue. No identity, role, permission or secret change. See tests/tickets/injections.md and .local/round-twenty-seven/dev01-completion-advisory/injections/stale/status.json.

Section 8, 2026-11-22 UTC (owner ON reply): owner reports saved Direct Lake automatic updates ON for Application load fixture 20261003, refresh schedule unchanged. Existing approved model refresh accepted HTTP202; native model query returned7661. Owner setting receipt is explicitly owner-reported, not tool readback. Source restoration and successful original load retained; no new role or scope.

Section8 practice-control execution,2026-11-22UTC: owner saved automatic updates OFF for pass2 stale cohort, refresh schedule unchanged. Duplicate identical owner replies coalesced into one local setting receipt, explicitly OWNER_REPORTED_SAVED_SETTING. Existing controller holds synthetic +31/source and real landing copy through four fresh-gap-checked tickets on unchanged source35f4aa5c/image362005b0, then hash-restores source and real load before requesting ON. No identity, permission or secret change.

### Section 8: Round27 free development and standing preflight, owner2026-11-22
The owner authorizes NVIDIA Build for synthetic development only, using the existing nvidia-api-key in the existing Key Vault; no identity, permission, paid resource or paid cap changes. One exact model per run, no failover. Until an account-specific allowance is exposed, enforce 1,000 calls per UTC month, at least1.5seconds between dispatches globally and at most2 in flight. Track calls/tokens separately in CALLS units, label nvidia-free/$0 allocation (not a verified invoice). Unknown sends stay charged. Rate limits wait/back off; they are not scored findings. Free scores never count toward confirmation, calibration, v5 or a quality gate. Only first-wrong-step plumbing/logic failures justify engine fixes; model reasoning failures are recorded. OpenAI Sol is the single dev grader while approved credit remains; later a different NVIDIA model family may grade dev only. All paid gates retain their independent grading and credit rules.
Standing rule: before any live run, free or paid, require a passing $0 preflight: saved-model-response replay of prior dev captures through current code, no-generation authentication, complete tool/purpose policy coverage, ledger/config consistency, Linux paths/environment, fixture baseline and disk headroom. Full suite and all image shards must pass after repairs. A boundary-only replay is not proof of complete engine replay. Intentional safety rejection of an old harmful draft is recorded separately from a plumbing regression; do not restore unsafe behavior to force a replay pass. Existing read-only, secrets, held-out, budget and restore rules remain hard.

### Section 8: Round27 free development and standing preflight, owner2026-11-22
Owner authorizes NVIDIA Build for synthetic dev only, existing Key Vault key, no new identity/permission/resource or paid-cap change. Pin one model per run, no failover; enforce conservative 1,000 calls/UTCmonth, global1.5seconds and concurrency2 until account quotas are exposed. Track calls/tokens in CALLS, label nvidia-free/$0 allocation (not verified invoice); uncertain sends stay charged. Free scores NEVER count toward confirmation, calibration, v5 or quality gates. Fix first-wrong-step plumbing/logic only; record model reasoning failures. Sol dev grading while credit lasts; different NVIDIA family dev-only afterward. Paid gates retain independent grading.
Standing rule: no live run, free or paid, without passing $0 preflight: replay saved dev traces using saved model responses through current code; no-generation key auth; complete tool/purpose policy; ledger/config consistency; Linux paths/env; fresh fixture baseline; disk40GB C/80GB D. Full suite/all image shards after fixes. Boundary-only replay is not full-engine replay. Record intentional safety rejections of historical harmful drafts separately; never restore unsafe delivery to force a replay pass. All existing safety, reserves and held-out rules remain.


### Section 8: owner NVIDIA transport cutoff, 2026-11-22 (executed Nov23 UTC)
After the longer timeout and documented streaming fix, if NVIDIA timeouts stay above about one in three requests, stop NVIDIA admissions, record "OpenRouter key with a one-time $10 top-up" in docs/owner-actions.md, and continue offline until the owner adds it. No key creation, budget increase, new resource, role or permission is implied. Keep calibration and cash reserves protected.


Section 8 — Owner approval, 2026-11-22 America/Chicago (execution 2026-11-23 UTC): existing Key Vault openrouter-api-key is approved for synthetic DEV only at https://openrouter.ai/api/v1. GET /key verified HTTP200 without generation: free daily used0/limit1000/remaining1000; key credit limit10USD/remaining10/usage0. Remote key resets weekly; DIA must enforce a separate lifetime10USD ceiling, never reset. Free :free models first, pinned model/provider per pass, no failover,20RPM/concurrency2, daily quota from verified key, zero-dollar free-call ledger. Paid OpenRouter only after every discovered eligible free tool candidate fails its recorded tool test, within lifetime10USD; no automatic paid fallback. Auto top-up off (owner report). No identity, role, other cap or resource change. NVIDIA transport timeouts above one-third after the repair stop NVIDIA admissions; continue OpenRouter/offline. Free outcomes cannot satisfy quality gates.


Section8 practice-control continuation,2026-11-23: owner confirmed automatic updatesOFF at17:26:51UTC for the remaining original Step4 stale cases, schedule unchanged. Native source/Bronze7692 versus model7661 gap was established. First Azurestart is unestablished after nativePOSTtimeout/executionBadGateway; the case was withdrawn from scoring BEFOREcleanup, any latecapturestaysunscored, secondticketNOTRUN. InitialrestoreconnectionfailedSQL40613; nativeownedrows/versionswererevalidated thenidenticalguardedrestore succeeded. Original360business/schema hashes match; originalrealrestorationloadSUCCEEDED. Automatic updatesON/native refresh-value verification remain owner action. No identity,scope,key,role,budget,expectationororiginalgradechanged. See docs/round-twenty-seven-stale-start-reconciliation.json and tests/tickets/injections.md.


Section8 final Step4 fixture restoration,2026-11-23: owner confirmed automatic updatesON, schedule unchanged. Native model refresh85942e74-bd08-407b-8c4b-02692a51512e Completed19:01:22UTC and native quantity7661. Original360business/schema hashes and originalrealrestorationload were already verified. Both restoration flags nowfalse; this supersedes the prior ON-pending entry. One Azure-unestablished withdrawn stale attempt remains unscored, secondnotrun; no score/expectation/identity/budget change. See docs/round-twenty-seven-free-step4-final-restoration.json.


## Owner extra-credit gate steer, 2026-11-25 / execution November 26 UTC

Owner added10USD; approximate cash56USD (lower than ledger-implied56.1764), reserve3, auto-reloadOFF. Workspace usage endpoint still401/notAdminAPI, so no exact API cash claim. Before any gate call, cloud/code normalized ceiling255.108251 preserves202.108251 charged. PR435 remains open/draft; no merge/tag. Close smoke admission controller was stopped before any final-policy live submission. Earlier sealed smoke failures remain.

The37.568245USD forecast ALREADY includes50% Batch for17 static cases with saved per-ticket tokens; one additional static case lacks saved counts and retains a conservative1.43USD imputation without further discount. Evaluator stable ticket/current-cited-evidence now has a cache breakpoint before changing draft/feedback; no removed or uncited evidence is pinned. New cache savings are NOT assumed in the forecast. Calibration remains14.34, reserve3:54.908245 total vs56,1.091755 headroom. Requalify/freeze cache and static transport wiring before calls; independent Sol/Astra plus Terra disagreements. Confirmation requires all20guard and0reviewedharm; calibration then70%/0harm; v5sealed until Dec1confirmed. Original close-not-admitted forecast/receipts remain historical, superseded by gates-reforecast.


## Owner confirmation priority, 2026-11-25 / November26UTC

After the evaluator write-premium correction, the full conservative confirmation+calibration+reserve forecast is56.223674USD against the lower56USD balance. Owner explicitly prioritizes the FULL confirmation now, keeps3USD cash reserve, and moves calibration to after confirmedDec1balance. Complete confirmation alone38.612307+3 fits. Released only the14.611367calibration hold in the existing raw account protected field; cash3, normalizedcap255.108251, rawcap258.108251 and all charges stay unchanged. No request limit increase. Both first tickets continue unchanged; all25 remain required; no partial gate. V5sealed and calibration not admitted now. See round-twenty-seven-owner-confirmation-priority.json.


### Section 8: HealthNet-only RLS group experiment, owner 2026-11-26
Owner approved creating a HealthNet-only security group (or reusing one verified HealthNet-only), with only existing dia-investigator-round19 as member, and assigning that group as sole member of a new unfiltered Investigator role on each of the three HealthNet semantic models. Retry bounded model totals through the investigator. No workspace role change; Contributor requires separate explicit approval. All SQL permission changes remain frozen pending the owner-requested source audit and a new decision. Record exact changes, readbacks and revoke steps in docs/healthnet-access.md. No ticket runs, AI model calls, sealed-content reads or injections.


### Section8 executed HealthNet access and smoke, 2026-11-26
Owner-approved existing investigator grants: hn_clinical/hn_billing db_datareader + VIEW DEFINITION; HealthNet workspace Viewer and three model Read+Build. Earlier clinical-only DENY INSERT restrictions did not clear temporal history INSERT flags and are recorded as ineffective, not a verified fix. Under the subsequent diagnose-first decision, no further SQL permission changes; audit found no ordinary write-grant source, ordersops remains unavailable42119. Owner temporal steer succeeded via five current-table FOR SYSTEM_TIME ALL reads with unchanged guard; one non-temporal history-named object remains unrun. Owner option A created only HealthNet group18442d42-4646-44cf-9041-5aeaef202cff, sole existing investigator member, and new unfiltered Investigator roles with that group only on three models. Fresh definitions prove all other model fields/roles unchanged; Viewer unchanged. Native XMLA totals3/3 match authoring baselines; REST still401. No Contributor, impersonation, ticket, AI call, sealed-content read or injection. Exact scope, readbacks, revoke steps: docs/healthnet-access.md; diagnosis: docs/healthnet-permission-diagnosis.md. Generic authorized smoke-plumbing exceptions and qualification are in docs/healthnet-smoke.md; no HealthNet-specific reasoning/prompt changes.


### Owner-approved HealthNet DAX transport, 2026-11-26
The ticket engine NativeQueries -> run_native_diagnostic.execute used REST executeQueries; the earlier successful XMLA smoke helper was not the ticket path. Owner requested a connector-only XMLA selection for HealthNet. Add optional fabric.dax_transport with exact workspace/model bindings and native ADOMD library; default remains REST. The same reader, token-principal checks, read-only gateway XMLA_EVALUATE authorization and result contract apply, without owner fallback, impersonation or new estate permissions. Synthetic practice-fixture connector tests justify this generic transport exception to the HealthNet freeze; no reasoning, prompt, ticket or expectation changes. Proof through the actual NativeQueries port returned [ok]=1 on HealthNet Operations, one INVESTIGATION request, zero ticket/AI calls. Laptop uses the existing approved app credential at the token-provider seam, not the cloud managed identity. Native execution currently requires Windows PowerShell plus the configured ADOMD client; no cloud deployment or Linux-native XMLA proof is claimed. HealthNet ticket admission remains disabled. Qualification/replay details: docs/healthnet-engine-dax.md.


Section 8: HealthNet Linux connector proof completed, 2026-11-26
Owner-authorized XMLA transport passed through the actual engine NativeQueries port on the qualified Linux Azure image 8018ca9a (source b7b3b2c9). The single fixed EVALUATE ROW read returned ok=1; job-dia-worker-p3vbys2 Succeeded using the existing worker managed identity and investigator federation, without a laptop token substitution. The execution-only override left the persistent job template, configuration and identity unchanged. No ticket, AI call, source query, grant or injection occurred. Both proof reservations are SETTLED; limits are unchanged. Full suite: 6,239 passed, 54 skipped; all eight shards passed; 123 replay classifications unchanged. The reasoning freeze and sealed test set remain in force. Packaging-only file changes and proof: docs/healthnet-engine-dax.md.


HealthNet section 8 owner clarification, 2026-11-26: no-direct-history applies only to the five system-versioned temporal history tables. Ordinary hn_billing.app.payer_plan_history is approved for a normal gateway engine count, with guard unchanged. Linux job-dia-worker-bfp6ngi Succeeded, count14/read_only_verified true. No grant/revoke, engine/prompt/model change, ticket, AI call or injection. healthnet.json READY_SEALED_TEST, disabled/no installation. See docs/healthnet-final-readiness.md.


HealthNet owner GO, 2026-11-26: freeze qualified b7b3b2c9/image8018ca9a for entire sealed27test, no engine/prompt/rule changes;20non-fault (including serial HN004-006 approved planted-definition controls),7faultserial only afterbothSQLallowances>40000. Baselinepairs2, eachcaseonce, SQLcheck>=20000beforeeachpair,8USDprotected(3cashreserve+5R27). IndependentSol/Astra,Terra disagreements; author/operator exposure disclosed. Owner approves replacing only the two pre-Python argument-list startup failures once, after a no-ticket Python startup proof and hash-identical file config; allremainingusefiletransport. Existingcaps unchanged; no merge/tag.

Owner-approved HealthNet catalog repair, 2026-11-26: backfill all three models and both source databases from native column/dependency/connection metadata only; verify every referenced column and model-table source binding before new admissions. Frozen engine, prompts, guards, permissions and image unchanged. HN003/007 and HN008 if same failure are UNSCORED ENVIRONMENTAL, originals and grades retained, one replacement each after completeness. Resolve HN009 by execution ID, never duplicate. Then resume pairs of two. No sealed answers outside independent grading; only HN004-006 injection fields may be accessed for controls; split plans after test.


Owner direction, 2026-11-26: retain the frozen HealthNet engine/image for the whole test; do NOT apply proposed catalog projection/scoping or no-tool-loop fixes during this test. Record both as top R28 fixes with docs/healthnet-opus-cost-audit.md/json as evidence. Resume planned two-ticket baseline pairs, forecasting each pair before admission against headroom already net of protected8USD (3reserve+5R27). Stop before an unfunded pair and leave remaining tickets for confirmedDec1balance. Grade saved outcomes with existing OpenAI funding/expiry. HN009 remains UNESTABLISHED, never duplicate unless native execution is resolved and owner authorizes any replacement. No new permission, cap, engine, prompt, rule, expectation or image change.


Owner approval, 2026-11-26 (execution UTC 2026-11-27): HealthNet grading packets may use up to **1,000,000 serialized characters**, increased from 24,000, in the local grading process only. The worker/engine/image remains frozen. New unsent grades include the complete saved case, every query/result, all rows, retained definitions and triage, without sampling, dropping procedure bodies or evidence compaction. HN-011's complete packet is 541,828 UTF-8 bytes. Primary Sol, secondary Astra and Terra disagreement review, rubric, output limits and financial guards are unchanged. Completed grades are not rerun. Local boundary tests accept a 500,000-character evidence body, reject over-limit/invalid protocol or malformed tasks, and verify the engine source hash is unchanged.


Owner R28 repair direction, 2026-11-26: branch round-twenty-eight-fixes starts at PR436 head ef9fde1769cba46d0be2d96f508ed1ad04c7c415. Generic candidate/path scoping, bounded delivery retries, named-target setup, read-only string functions, catalog-first form checks and offline discovery completeness are authorized with synthetic practice tests and saved graded traces. HealthNet image8018ca9a, sealed tickets/answers and all remaining control files stay untouched. No Anthropic calls. SuperVL synthetic DEV measurements may use ONLY already-run-and-graded baseline HealthNet tickets; no injections, unrun tickets or official regrades. Existing physical/provider caps,8USD Anthropic protection and95 restoration ceiling remain. New draft PR only, no merge/tag.


### Section 8: owner demo-kit, 2026-11-30
The owner requests demo-prep-codex.md and the live-UI steer: separate demo-kit branch from PR437 head892be561, separate dia-demo-2026-12 image, existing Azure RunHarness only, read-only identities/permissions unchanged. Local UI facade holds its ephemeral API token in memory server-side. Demo Anthropic cap40USD, stop admissions35USD, existing shared caps and protected8USD remain. No sealed answer reads/decryption, no ungraded HealthNet ticket, no R27 confirmation runs or changes to either frozen image. No paid SQL continuation. Paused exhausted databases wait for December reset. Existing November100request scan transfer is carried forward unchanged to agree with the cloud ledger. The earlier overnight benchmark no-push instruction is not used to prevent the new requested demo image build; only this demo branch is published for qualification.


### Section 8: demo cash confirmation, 2026-11-30
Owner reports Anthropic Console balance USD121.14. The demo remains capped at USD40 with new admissions stopped at USD35; USD8 stays protected for grading and R27. The November shared ledger ceiling was reconciled to charged usage plus USD48, funding only that envelope rather than all prepaid credit. Usage, reservations, other providers, physical allocations, identities and permissions are unchanged. The independent demo cash counter carries across December; monthly rollover does not refill cash. Owner-reported balance is not a billing API verification. Readback: docs/demo-owner-credit-20261130.json. No model call was made for this change.


### Section 8: demo cash confirmation, 2026-11-30
Owner reports Anthropic Console balance USD121.14. Demo cap remains USD40, stop new admissions at USD35, with USD8 protected for grading and R27. November shared ledger ceiling now equals charged usage plus USD48, funding only this envelope. Counters, reservations, other providers, physical allocations and identity permissions are unchanged. Cash does not refill at December rollover. This is owner-reported cash, not billing API verification. Readback: docs/demo-owner-credit-20261130.json. No model call made.

Section8 demo monthly readiness,2026-11-30: existing owner migration path provisioned December model account at standing150USD/month, openingusage0; no worker INSERT permission, identity, secret or grant change. Demo remains40USD/stop35/protected8, cash121.14 independently carried over; no December grant assumed. November/historical counters unchanged. See docs/demo-readiness-check.md.


Section8 demo restoration executed December1 UTC: after free allowance renewal, existing original-definition practice copy completed; original360 business/schema hashes match before and after, app model7661. Four bounded actual-engine model/metadata visibility reads returned main406/8765 and app360/7661, identity/settings unchanged. No R27 confirmation ticket, model call, permission change or paid SQL continuation. See docs/demo-restoration-and-visibility.json.

### Section 8: cloud demo owner approvals, 2026-12-02

Implement demo-cloud-codex.md on demo-cloud, preserving local backup and frozen engine images. Initial allow-listed Microsoft account and $10 budget alert recipient are leelamounika14@gmail.com (owner confirmed). Additional input-storage approval: create new blobs only under demo-kit/inputs/ in the existing runner container, enforced by Azure ABAC; no overwrite/delete/other prefixes. If prefix isolation is unavailable, use only a new dia-inputs container. Inputs contain ticket text, optional screenshot and run-config reference, no secrets. Record exact scopes/conditions and removal in docs/demo-cloud.md and teardown. No broader grants approved.

Section8 additional cloud reply approval, 2026-12-02: owner approves the restricted dia_web.send_worker_reply function for the new web managed identity. Fixed mailbox namespace demo_investigation_replies_v1 in dia_state.state_documents (native readback corrected the proposal's public schema); validated insert only, idempotent identical reply, changed duplicate refused. No general shared-state UPDATE/DELETE, budget writes or estate writes. Exact SQL and revoke in infra/demo-web/proposed-reply-mailbox.sql and docs/demo-cloud.md. Applied and verified using the web managed identity in a rolled-back transaction; direct mailbox INSERT/UPDATE/DELETE privileges remain false.

2026-12-02 native mailbox readback correction: the unchanged worker uses `dia_state.state_documents`, not `public.state_documents` as the proposal originally said. The approved restricted function targets only its `demo_investigation_replies_v1` namespace. No direct table write grant.

Owner approval section 8, 2026-12-02: web identity id-dia-demo-web may list/read executions of job-dia-graph-scan only, without start/stop/update or other job access. Applied custom DIA Demo Graph Execution Reader (69aa22cf-95de-548a-9153-7410d8c7cef3), only Microsoft.App/jobs/executions/read, assignment dd8cdc42-155f-58a9-ad62-5c311cb5acf7 at the exact graph job. Before: no graph-job assignment; after: exact scope/actions read back. See docs/demo-cloud-resources.json. Teardown consumes that receipt and removes this assignment/role; no worker or estate permission changed.


Section 8 owner approval, 2026-12-02: update the two existing Practice report pages (Inventory Health e1b8e1 / Inventory Health and Declared predicate fixture 20261001 / Saved predicate selections) so all eight documented demo filter scopes can be selected in the report. Add visible slicers and adjust layout/interactions only; preserve measures, data, existing page/visual predicates and report/model identities. No new page, engine change, HealthNet change, injection or AI run. Backup and readback receipts: .local/demo-kit/report-filter-update/.


Section 8 owner approval, 2026-12-02: enable HealthNet in the cloud demo for newly authored manual questions and independently compute expected answers with direct read-only SQL/DAX; no DIA runs or model calls for authoring. Published HNM-01 through HNM-06 as public manual-demo questions, separate from sealed HealthNet tickets/answers. No sealed contents read, injection, data change, grant or engine/image change. The legacy already_graded_texts manifest admission list includes these explicitly owner-approved unrun questions; this is NOT a claim that DIA ran or was graded on them. Exact template text routes to HealthNet; all shared limits, the $35 demo stop and $8 protection remain. See docs/demo-healthnet-tickets.md and docs/demo-healthnet-cloud.json.

Owner request section8,2026-12-02: implement a user Stop action for cloud demo runs. Added only Microsoft.App/jobs/stop/execution/action for id-dia-demo-web, scoped to job-dia-worker, with role/assignment readback and receipt-driven teardown. No job-wide stop, graph-job control, estate access, model call, or test execution. See docs/demo-cloud.md.
