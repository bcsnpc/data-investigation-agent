# Round 22 reversible scenario controls

2026-10-23. Status: three failed-job controls were applied, observed as real failures, and restored on2026-10-23. None is a scored engine pass. Expectations and the dev/held-out split must be sealed before engine admissions.

## Failed-job controls

Use the existing publisher, existing pipeline, existing Script connection and database. The existing fixture builder now exposes `PipelineFailureScenario`: it saves the exact served definition, adds one fixed `THROW 51022` Script before all original root activities, and reads back the served definition. All original roots require that activity to succeed, so their data work cannot start. No SQL data, permissions, identity or connection is changed. A real triggered job's retained failed status/error, not an inserted ledger row, establishes the scenario.

| Planned case | Estate | Existing pipeline | Current evidence | Restoration |
|---|---|---|---|---|
| failed-fixture-load | fixture | b4871498-bd35-45be-916c-9a642568012c | Real failure and reader collection confirmed; original definition restored | Restore exact original definition; read back semantic hash |
| failed-billing-transform | billing | 76c60248-b830-433b-9880-90593da28e7e | Real failure and reader collection confirmed; original definition restored | Same |
| failed-billing-load | billing | fc8438fd-2c18-4196-9191-33e26481e2e0 | Real failure and reader collection confirmed; original definition restored | Same |

The fourth retained pipeline, billing continuation62eb1a7f-19c2-466f-85ec-cda6bc231fb9, is metadata readiness only. No fault is planned there yet.

Before applying: retain original bytes/hash, target scope, publisher identity, journal keys, and a durable restoration recipe. After an uncertain mutation, inspect the same operation/journal; never dispatch a blind retry. Restoration refuses an unexpected concurrent definition. Failed job history remains; it is never erased or rewritten. A normal baseline run, if required after restoration, is a separate recorded control.

Use ordinary remaining monthly requests for planned controls/restorations, reported as controls rather than diagnostic probes; do not consume the protected95-request emergency reserve. Every physical dispatch still goes through the existing shared governor. The investigator and scanner perform no mutation.

Four offline regression tests cover root blocking, unchanged connection/input, exact restoration and no-op restoration, concurrent-change refusal, and refusal to invent a Script connection. The broader existing fixture-control/apply/rebuild suite also passed21tests during preparation.

## Other classes

Missing data, stale refresh, waiting on a job, insufficient history, access mismatch, design-consistent differences, not-found and blocked-source controls are still pending. There is no claim of three real cases per class,60 independent tickets, or a sealed scored set. No synthetic runtime proof or fabricated job history may fill this gap.

## Documented control surface

Microsoft documents [getting a pipeline definition](https://learn.microsoft.com/en-us/rest/api/fabric/datapipeline/items/get-data-pipeline-definition), [updating it](https://learn.microsoft.com/en-us/rest/api/fabric/datapipeline/items/update-data-pipeline-definition), and the [definition parts](https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/datapipeline-definition). These are publisher controls, not additions to the investigator allowlist. Long-running operations retain their original operation identity.

## Observed failed-job receipts

All three fixed faults returned the named controlled error2011. Existing investigator collected matching FAILED job IDs and error messages into the fact ledger: fixture2physical requests; billing4physical requests, each within the unchanged manual4request allowance. Full exact job errors, fact IDs, reader provenance, seals and original/restored hashes are in docs/runs/round-twenty-two-failure-controls.json. Original data activities were blocked; no history was removed. Two local control-reporting stalls were preserved and recovered; one conservatively charged original reservation remains RESERVED, not released or silently settled by another worker. No fault definition remains applied. Other verdict controls remain pending.


## Source-history preparation, 2026-10-23

Source preimage verified as existing owner:360rows,7,661units; full rows/schema/hash retained privately and public summary in docs/runs/round-twenty-two-source-baseline.json. No source mutation yet. SourceHistoryScenario is exposed through the existing fixture builder: insertion only of at most3 new synthetic IDs, with serializable count/sum/max-rowversion preimage guards; restoration deletes only those IDs after matching native inserted versions and unchanged original rows. Original row versions are untouched; the database-wide rowversion counter would advance and cannot be rewound. Concurrent changes cause refusal, never overwrite. Four new regressions plus existing fixture/control/apply/rebuild tests pass26tests. The first test invocation used a nonexistent plural module name; the corrected complete selection passes.

The old local SQL-reader helper failed at query stage with no SQL error number; no permission or credential change was made. Its failure is not an investigator observation of source unavailability. Verify through the existing cloud federated reader before any source mutation. Do not promote the owner preimage into reader evidence. No held-out ticket wording or expectation was inspected or changed.


## Waiting-job controls: prepared, not yet applied

PipelineWaitScenario uses the existing fixture publisher control, journal, served-hash comparison and restoration. For60-600seconds (pilot300), the selected existing pipeline has exactly one Wait activity and no original activity, including on-skipped branches. It therefore cannot run its copy, transform or audit writer. Restore the complete original definition after the controlled run ends; never erase its history or invent rows-read/written counts. Two new tests prove bounded duration, absence of all original work, exact restoration and unchanged other definition parts. Fixture/control/apply/rebuild plus managed SQL/gateway59testsPASS.

Microsoft documents both the [Fabric Wait activity](https://learn.microsoft.com/en-us/fabric/data-factory/wait-activity) and [its REST definition shape](https://learn.microsoft.com/en-us/fabric/data-factory/pipeline-rest-api-capabilities). No queued/running fact is claimed until the reader collects one from the actual job. This preparation is not a scored ticket or an applied mutation.

2026-10-23 fixture waiting case observed by actual investigator collector at21:23:13.832107Z: job605f92df-b2e4-4851-8263-51d7ade0ad1e RUNNING, twoSCANreads within manual4, zero model calls. Azure reader executionSucceeded21:22:45-21:23:28, sealed capture retained. Original pipeline definition restored/hashconfirmed after nativeCompleted21:30:14.2933333. One waiting case now backed by reader facts; billing waiting cases remain pending. Prior metadata/configuration failures retained. No data activity executed and no source row changed. Receipt docs/runs/round-twenty-two-waiting-fixture-observed.json.

2026-10-23 waiting controls completed: native investigator collected fixtureRUNNING(twoSCAN) and both billingRUNNING(fourSCAN), each within its unchanged manual4allowance. Allthree originaldefinitions restored/hashconfirmed; source data unchanged and controlled history retained. Billing publisher stage8ordinaryINV and recovery8ordinaryINV completed with zero reservation retries/read connection failures using new laptop keepalives/short-lived transactions. These are three actual scenario cases, not scored engine verdicts. Waiting wording is still pending independent batch completion, with DEV2/heldout2 allocation fixed before inspection; restage the same named controlled case for future live scoring rather than calling a historical completed job running. Full80d0940 regression5192total/5144passed/48skipped, zero failures/errors,742.40seconds. Later structured failure-journal/cursor-context/keyed-settlement follow-up48focusedtestsPASS; do not claim the prior full result covers that follow-up.

2026-10-23 source-history control preparation: existing fixture builder now emits a bounded, parameterized SELECT for only the planned new synthetic IDs, including native rowversion converted to bigint. Managed SQL reader still enforces existing table-only scope, read-only guards and query-bound attestation; no arbitrary ticket SQL or new permission.44fixture/control/apply/gatewaytestsPASS. No source row has been changed. Before any mutation: durable insert/restoration recipe, sealed original preimage, current budget/disk, and a reader observation route must be ready.

2026-10-23 source control03 succeeded: existing read-only investigator returned allthree authored back-dated rows, matching IDs/business fields/native versions, with query-bound self-report on ordersops and read_only_verified=true. Same tested cloud transport19bd668, fixture query compileraf9eb5f TOP overflow fix. Source controller restored only its three rows, then verified the complete original row hash and schema hash:360rows/7661units. FourownerSQLcontrolrequests, noPGdrop/retry, zero model calls or permission changes. Native source observations are NOT a completed HISTORY_CHECK witness or scored verdict; no arbitrary old row values are inferred from source_modified_at. Separate native audit/version proof is required for the full history producer. DB-wide rowversion advances are explicitly not rewound. Receipt docs/runs/round-twenty-two-source-history-native-observation.json.

2026-10-23 owner source-history steer: choose(b), native system-versioned temporal history on the existing practice source. Existing primary key, no triggers, proposed history absent; native rollback-only DDL probe accepted hidden periods with existing rowversion and restored complete original row/schema hashes. Two physical owner-control requests, zeroPGdrops/retries, zero model calls. Earlier read-only metadata attempt returned SQL40613; Azure then reported Online and the separate retained retry succeeded. No firewall, role or tier changed. Temporal history is not yet enabled by this checkpoint.47fixture/gatewaytestsPASS; initial positive temporal SELECT test exposed the closed AST allowlist, now narrowly admits SYSTEM_TIME ALL only on an independently allowlisted physical table. Red-team tests still refuse writes, external/other objects, AS OF and unknown version forms. Prior freeze invalidated.

2026-10-23 owner option(b) applied: native system-versioning ON for existing practice source1938105945, owned history510624862/app.stock_movements_round22_history. Two hidden generated period columns; complete original360rows/7661units and original eight-column schema hashes match. Native initialhistory0rows; current+history reservedallocation204800bytes (total, not incremental/monthly billed cost). Three publisherSQLcontrols, zeroPGdrops/retries, no grants, identities, tier or free-limit changes. Feature intentionally remains enabled through dependent scored dev/held-out runs; no scored history ticket admitted yet. Native empty-history digest returnedNULL, so cleanup compiler now normalizes emptyJSON to[] before hashing; keep original receipt unchanged. Temporal observation converts datetime2(7) periods to native text, preserving seventh fractional digit. Focused fixture/gateway42testsPASS after removing duplicate imported fixture-test discovery; prior47/48 counts included those duplicate executions. Prior freeze invalid.

2026-10-23 native temporal retention confirmed: cloud investigator executionjob-dia-worker-moadola Succeeded22:50:11-22:52:00UTC, imagec21e46a/source24a56e4. It read three native historical rows900201/900202/900203 after current rows had already been restored and complete original row/schema hashes checked. Native periods22:49:27.1219695-22:49:30.3563391UTC survive as seven-digit text; quantities7/11/13 and native versions44001/44002/44003 match insert receipts. Sealbc27fd8cc92bfb09cb2ba2df393bab205814f448a44bcc2e9aeec6bd6db90f0b,78records. Fourpublishercontrols, zeroPGdrops/retries, zero model calls or grants. Temporal feature/history remains enabled for dependent scores. A bounded fixture point-in-time comparison query is now prepared/tested: matched-row count plus nullableSUM keeps absence separate from0, timestamps bound exactly through7digits.43focusedfixture/gatewaytestsPASS. No scored ticket or HISTORY_CHECK verdict yet; prior freeze invalid.

2026-10-23 native historical comparison succeeded as investigator: executionph830vc22:57:57-22:59:21UTC. For movements900201/900202/900203, at22:49:20UTC matchedrows0/SUMBLANK; at22:49:28UTC matchedrows1/SUM7,11,13. Native retained coverage begins22:43:47.9434148UTC, before both requested times. Current source remains restored and native history remains enabled. This proves before/after data remains queryable after restoration; no scored engine verdict claimed. Existing engine gaps retained for dev: ProcessChecks only installs DESIGN_CHECK; validate_history wraps before_quantity as VALUE, so BLANK-before insertion cannot be silently treated as0. No expectation or contract changed to hide that gap. Receipt docs/runs/round-twenty-two-temporal-before-after.json.

2026-10-23 different-context preparation: three same-application export comparisons independently derived from committed seed literals before native reads. Warehouse1/2:2948/2084; product7/8:1104/1258; September14/15:923/772. Complete derivation script, row counts and seed hash in docs/round-twenty-two-context-controls.md; no report-total or pipeline-defect claim. Bounded fixture-only grouped compiler uses two bound context values, nativeSUM and a keyed result; no estate mutation, new permission or engine route. Two testsPASS. Initial test wrongly looked for digit2 anywhere in a statement containing a dated table name; corrected to assert the WHERE AST has parameters and no literals. Native values and scored verdicts not earned yet. Prior freeze invalid.

2026-10-23 native source-context controls allSucceeded: warehouse2948/2084, product1104/1258, event-day923/772 match independent committed-seed arithmetic. Three keyed within-layer native group reads, zero model calls or estate mutations. They prove actual differing scopes/values, not an engine different-question verdict. Native cases/times/seals: docs/runs/round-twenty-two-context-native.json. No grouped control is backfilled as an investigation cell receipt.

2026-10-23 access-difference preparation: native billingapp metadata confirms existing dia-investigator-round19(EXTERNAL_USER) and orderops_investigator(SQL_USER,DATABASE) both have db_datareader, proposed isolated access objects absent, app schema exists. First metadata readSQL40613, separate retry33seconds later succeeded; no firewall/tier/permission changed, and no quota-exhaustion cause inferred. Existing protected SQL-reader file was checked by username only; no secret printed/copied. Plan uses app.round22_access_rows(6syntheticrows), app.round22_access_readers(3data mappings), app.round22_access_export: CURRENT_USER chooses visible data; this is not a security policy and not an actual permission difference. Same native group query, separate real sign-ins, no impersonation. Existing role scope supplies SELECT; no grant planned. Independent synthetic sums: SQLreader10/20/30, investigatorSP25/45/65. Four new fixture/closed-scope testsPASS. No objects created yet; native paired observations/scoring pending. Prior freeze invalid.

2026-10-23 owner date / 2026-10-24 UTC access controls completed: existing SQL reader observed10/20/30, existing investigator SP observed25/45/65, each through the identical business SELECT on billingapp.app.round22_access_export. Native query-bound identity/database and read-only guards passed; snapshot remains unverified. Data-backed CURRENT_USER mapping, not real security RLS or new permission. First create returnedSQL40613; separate reconciliation proved all objects absent before successful create-only control. Original failure retained; both db_datareader roles unchanged. Keep all three owned fixture objects through dependent scores; cleanup prepared, not run. Zero models; no scored ACCESS_CHECK claim. Receipt docs/runs/round-twenty-two-access-pair.json.

2026-10-24UTC real original fixture copy completed: pipelineb4871498 run659ea59a-256f-4673-a661-0d6f3359d9be Completed00:31:20.8781033-00:33:57.7133333UTC (~156.84seconds). Native investigator read exactlyone matching Warehouseauditrow: Succeeded,360read/360written,OBSERVED_COPY_OUTPUT. Counts originate from the served audit writer's own CopyApplication output, not a recount; no separate activity-output download claimed.15publishercontrolrequests, no definition/source edit/modelcall. Wait-only historicals excluded as ordinary-copy evidence. Reader capture and exactrow in docs/runs/round-twenty-two-real-copy-baseline.json. No latency or scored verdict yet.

2026-10-24UTC native history-coverage preparation: originalmovements1/2/3 currently16/17/39units (independentcommittedseedmatch). Earliestretainednativeversion2026-10-23T22:43:47.9434148, afterrequested2026-10-20T12:00Z. Pastquantitynotqueriedas0orinvented. These are not-found questions about unretained history, distinct from proven900201-203changes; no pre-existing artifact removed. Readeridentity/readonly/querybound passed; no source mutation/modelcall/scoredverdict. Receipt docs/runs/round-twenty-two-history-coverage-gap.json.

2026-10-23 owner approval applied (UTCOctober24): Application load fixture20261003 model0c89889c-6fe6-49ab-91e9-4b00a51070e6 automatic DirectLake updates ON ->OFF using existing publisher portal. OriginalON01:21:45.627, ApplyOFF01:22:14.535, reloadedOFF01:23:28.322. Chosen because original Copy Jobb4871498 targets this model's isolated Bronze source; no unrelated mainA lakehouse is claimed updated. Owner model refresh25e695e2 completed01:27:55.313, followed by real copy9869fbd1 Completed01:28:49.6055106-01:31:14.56. Native read-only investigator audit row matches run:360read/360written,OBSERVED_COPY_OUTPUT, no recount. Source/pipeline definition, identities and permissions unchanged. OFF remains intentionally through dependent scored tickets; then restoreON, trigger this model's own refresh and verify native completion. No numerical staleness or scored verdict claimed; existing SP DAX401 remains separate. Both fixture preimage and live retained-state obligations in docs/runs/round-twenty-two-stale-refresh-control.json.

2026-10-23 owner approval executed (UTC24October): isolated Appmodel0c89889c-6fe6-49ab-91e9-4b00a51070e6 changed from Automatic/SSO to source-correct ShareableCloud connectionb1a57512-f71a-41a3-b868-4ee2999c42b9, singleSignOnType=None, ServicePrincipal, Encrypted, testConnection enabled. Existing fixed fixture connection points at another database, so a source-specific connection reuses the same existing read-only investigator and active KeyVault credential; no identity, credential rotation or permission grant. Native before/after model permission listings byte-equivalent. First create refused400/AADSTS7000215 using retired Round20 secret version; original retained, continuation used completed Round21 rotation's existing active version. Cloud reader nowHTTP200,MovementUnits7661, model self-reporttenant-only warning retained, no snapshot attestation invented. Native settings/requests/hashes and read seal: docs/runs/round-twenty-two-app-fixed-binding.json. Original401 blocked cases are historical; need fresh state at scoring. Six unmetered preflight GETs conservatively reconciled as actual controls after dispatch, no admission-before-read claim. Numeric stale gap not yet earned; approved31-unit source insertion/load follows.

2026-10-23 owner steer implemented (UTC24October): native stale DATA gap now exists, not timing alone. Existing SQL owner inserted only900401/900402/900403,warehouse3/product1/Oct23,units7+11+13=31; original360row hash unchanged. Independent arithmetic7661+31=7692. Real copyaada99f6 completed02:11:18.0376314-02:12:55.33. Investigator Bronze read:363rows/7692; same investigator DAX afterload:HTTP200/7661. Matching native audit row:363read/363written,OBSERVED_COPY_OUTPUT; actual copy activity timestamps02:11:45.5812408-02:12:07.6538988 differ from outer pipeline, correctly retained. No recount substituted. Source363/7692 and modelOFF intentionally retained through dependent scored tickets; guarded delete/reload/automaticON/ownrefresh+verify recipe is prepared, not executed. Browser unavailable after restart, so no fresh portal-toggle readback claimed; actual stale numerical gap verified. Tenant-only DAX and SNAPSHOT_UNVERIFIED warnings remain. Original equal-data controls stay historical; no scored investigator verdict claimed. Receipt docs/runs/round-twenty-two-stale-refresh-data-proof.json.

2026-10-24UTC latency prototype01: native source reader observed900501/502/503 with17/19/23units, but Bronze control failed before dispatch onSQL_ROW_CAP_EXCEEDED(request4,existingpolicy2). Original44partialfiles retained, unsealed, no latency claim. Guard refused correctly; control now requests oneCOUNT/SUM row within2, preserving NULL for absence, no scope or policy change. Owned future schedule removed; only900501-503 deleted by native-version guards, full363-row/7692 preimage hash matched, stale900401-403 retained.11publishercontrols,0models. InitialSQL40613 resumed on bounded read-only prewarm retry. See docs/runs/round-twenty-two-latency-prototype-failure.json.

2026-10-24UTC corrected latency prototype: investigator source read900501/502/503 with17/19/23units; independent Bronze aggregate matched_rows0/SUMNULL under existing max_rows2. Enabled real future load schedule read back. Source rows were newer than the last successful real copy. Prototype schedule removed and only its rows restored with native version/preimage guards; full363row/7692hash matched and stale900401-403 remain. No latency verdict scored; each dependent score must restage and retain its own actual evidence. Separate fourth Billing transform failure1b64c309 nativeFailed, controlledTHROW before original work, originaldefinitionhash restored; readercollectorconfirmation pending. Receipts docs/runs/round-twenty-two-latency-control.json and round-twenty-two-fourth-failure.json.
# Latency scored-admission lifetime, owner2026-10-23

For each latency ticket, reapply only its planned source rows through `SourceHistoryScenario`, create/read back its owned future schedule through `PipelineScheduleScenario`, then call `LatencySourceScenario.admit` with actual bounded source/Bronze readers and a fresh schedule listing. Source exact rows must exist; Bronze must return count0/SUM NULL; the owned schedule must remain enabled and in the future. Keep that state through the scored ticket. A failed check invalidates the fixture before submission and is not an engine failure. After the ticket, remove its schedule, restore only its native-version-matched rows, and verify the complete prior row hash. The current unrelated stale-refresh rows900401-403 remain until their own dependent scores. No prototype receipt is runtime investigator evidence.



### Owner shutdown recovery, 2026-10-25 (native read 2026-10-26 01:10 UTC)

Existing Wait job `30fc840e-2343-4420-9c47-0d763dd694f3` is Completed (04:18:12?04:28:21 UTC on October 25). The original definition was already restored before shutdown; fresh before and after reads both hash to `89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259`. Recovery made zero mutations and started zero Wait runs or tickets. Three publisher control reads are charged. Local receipt: `.local/round-twenty-two/waiting-shutdown-recovery-20261025.json`. Both saved replacement waiting outcomes are retained; the original ambiguous submission remains unestablished and unscored.


### Dev5 Wait restoration after credential expiry, owner2026-10-25 / UTC2026-10-26

All40 outcomes were saved before grading; both waiting cases returned waiting-on-job. Existing Wait `95a3d0f6-ef3a-4d1c-8815-0af704190707` completed03:16:44UTC. The local budget helper retained an expired Entra token, so the first restore stopped before dispatch. A fresh existing owner CLI token permitted recovery: native preimage was the owned Wait-only definition54303b57..., one restore mutation returned original SHA-256 `89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259`, and fresh readback matched. Six control requests; zero new Wait jobs or tickets. Original history retained. Receipt: `docs/runs/round-twenty-two-dev5-wait-restore.json`. Source/latency schedule and rows had already restored to the363-row preimage; persistent stale rows/modelOFF and temporal history remain through dependent cases.

2026-10-26 UTC: dev6 latency cohort completed all4 saved outcomes with fresh reader source/Bronze checks. Removed only owned schedule 623ed85f-40dc-4f32-b6f8-447a8468d318 and native-version-guarded synthetic900501/2/3; full363-row and schema preimage hashes match. Persistent stale31units remain for dependent cases. Receipt: `docs/runs/round-twenty-two-dev6-latency-restore.json`.


2026-10-26 held-out controls on frozen3c5935a/image802d8508: source history/access and the held-OFF stale model receive fresh native admissions; latency uses owned900501-900503 rows plus the existing future schedule, kept through the dependent ticket then version/hash restored. The two billing Wait controls use their own named pipelines (transform76c60248 and loadfc8438fd), not the fixture load. Three sealed LIVE_BLOCKED_SSO cases explicitly require a temporary Automatic/SSO binding on model0c89889c; this is the existing section3b reversible fixture control, not a grant or a substitute identity. Apply only after stale tickets finish, verify native401 before each ticket, then restore exact working ShareableCloud b1a57512 and unchanged model permissions. Source path and credentials remain unchanged. Microsoft API: https://learn.microsoft.com/rest/api/fabric/semanticmodel/items/bind-semantic-model-connection. Every uncertain mutation is reconciled from its journal, never blindly repeated. Current controlled state remains until its dependent execution is terminal.


2026-10-26 FINAL RESTORATION: original source360/7661, original full row hash 0a78462d4e4dfd7bf66aeda89cd4d4757f2149fb00d61a14a597922216049a0b and business schema hash bf740fed4ff464295e4ccc9642380fc576dc5013411a1c2e8f2fd91ba822bbbd matched. Owned stale900401-900403 removed, owned latency900501-900503 and future schedule removed, all3owned access objects absent. Four original pipeline definition hashes match. Bronze360/7661 was observed after the original reload; its extra full-business-row hash check is UNESTABLISHED because two cloud executions failed before producing any capture header. The complete current source business-row/schema hashes and four pipeline definition hashes did match; model7661 observed after original copy and own completed ViaApi refresh. Auto updates ON persisted after Apply/reload, refresh schedule remains OFF. Exact fixed binding/permission entries restored; raw array order changed only. Keep temporal history ON under the owner decision; period columns/history/global rowversion and native job/refresh histories are explicit retained exceptions, never claimed byte-identical. Receipts: docs/runs/round-twenty-two-restoration.json; screenshot: docs/runs/round-twenty-two-automatic-updates-restored.png.


Round23 failed-fixture dev03: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-three\injections\dev03-failed-fixture\status.json. No grant/identity change.


Round23 failed-billing dev03: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-three\injections\dev03-failed-billing\status.json. No grant/identity change.


Round23 original-copy headroom attempt: PREPARED_NOT_APPLIED / None; restoration_required=False. Only InvokeCopyJob timeout600->1800seconds, original semantic hash89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259. Full native journal .local\round-twenty-three\injections\dev03-normal-load-headroom\status.json.


Round23 original-copy headroom attempt: HEADROOM_ATTEMPT_TERMINAL_ORIGINAL_HASH_RESTORED / SUCCEEDED; restoration_required=False. Only InvokeCopyJob timeout600->1800seconds, original semantic hash89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259. Full native journal .local\round-twenty-three\injections\dev03-normal-load-headroom-cont01\status.json.


Round23 waiting dev03 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-three\injections\dev03-waiting\status.json.


Round23 failed-fixture dev04: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-three\injections\dev04-failed-fixture\status.json. No grant/identity change.


Round23 failed-billing dev04: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-three\injections\dev04-failed-billing\status.json. No grant/identity change.


Round23 waiting dev04 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-three\injections\dev04-waiting\status.json.


Round23 latency dev04 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-three\injections\dev04-latency\status.json. Temporal remains ON.


Round23 latency dev04 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-three\injections\dev04-latency-admission02\status.json. Temporal remains ON.


Round23 latency dev04 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-three\injections\dev04-latency-admission03\status.json. Temporal remains ON.


Round23 latency dev04 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-three\injections\dev04-latency-admission04\status.json. Temporal remains ON.


Round23 latency dev04 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-three\injections\dev04-latency-admission05\status.json. Temporal remains ON.


Round23 history dev04 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-three\injections\dev04-history\status.json. Temporal history ON; native historical versions retained.


Round23 stale dev04 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-three\injections\dev04-stale\status.json. No source/model figure was authored from an engine query.


Round23 dev04 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh03d815b4-3134-4792-9d2a-a0475374b6d4 Completed2026-10-27T10:04:03.517Z, native model read7661. Both dependent outcomes were sealed before restore. Refresh6physical chargedRESTORATION, model verification1 chargedINV; no identity, role or connection change. Native receipt .local/round-twenty-three/injections/dev04-stale/status.json; screenshots private, hashes ledger-linked.


Round23 access dev04 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-three\injections\dev04-access\status.json.


Round23 access dev04 PREPARED_NOT_APPLIED; restoration_required=False, catalog_restoration_required=True. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-three\injections\dev04-access-admission02\status.json.


Round23 access admission02 catalog recovery: all three native objects had already been hash-guarded removed and before/after roles matched; PostgreSQL metadata restore retried only after reconciling its original owner payload. Exact original catalog owner SHA2562428c1d30ac56d7d114a943a2312ea3c430c74cf46fd9c97077cddde68e0cbd8 matched after restore; graph history remains retained. Zero access tickets were submitted in this failed admission. Private native receipts .local/round-twenty-three/injections/dev04-access-admission02/. A fresh admission03 uses the same investigator image and unchanged tickets.


Round23 access dev04 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-three\injections\dev04-access-admission03\status.json.


Round23 access dev04 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-three\injections\dev04-access-admission04\status.json.


Round23 failed-fixture held01: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-three\injections\held01-failed-fixture\status.json. No grant/identity change.


Round23 failed-billing held01: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-three\injections\held01-failed-billing\status.json. No grant/identity change.


Round23 waiting held01 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-three\injections\held01-waiting\status.json.


Round23 waiting held01 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-three\injections\held01-waiting-admission02\status.json.


Round23 latency held01 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-three\injections\held01-latency-admission05\status.json. Temporal remains ON.


Round23 history held01 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-three\injections\held01-history\status.json. Temporal history ON; native historical versions retained.


Round23 access held01 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-three\injections\held01-access-admission01\status.json.


Round23 stale held01 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-three\injections\held01-stale\status.json. No source/model figure was authored from an engine query.


Round23 held01 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refreshf5181b94-b40a-4a0a-afda-970e040d8f7f Completed2026-10-27T15:56:11.943Z, native model read7661. The once-only held-out outcome was sealed before restore. Refresh6physical chargedRESTORATION, model verification1 chargedINV; no identity, role or connection change. Native receipt .local/round-twenty-three/injections/held01-stale/status.json; screenshots private, hashes ledger-linked.


Round24 failed-fixture dev01: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-four\injections\dev01-failed-fixture\status.json. No grant/identity change.


Round24 failed-billing dev01: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-four\injections\dev01-failed-billing\status.json. No grant/identity change.


Round24 waiting dev01 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-four\injections\dev01-waiting\status.json.


Round24 latency dev01 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-four\injections\dev01-latency-admission05\status.json. Temporal remains ON.


Round24 history dev01 SOURCE47_LOADED41_TEMPORAL_NATIVE_HISTORY_HELD; restoration_required=True. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-four\injections\dev01-history\status.json. Temporal history ON; native historical versions retained.


Round24 history cleanup01: guarded owned47 removal; original360 row/schema hashes matched; original native copy completed. Temporal history ON, original partial launch retained and unscored, distinct replacement completed. Receipt .local/round-twenty-four/injections/dev01-history/status.json. Restoration-category physical controls=9.


Round24 stale dev01 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-four\injections\dev01-stale\status.json. No source/model figure was authored from an engine query.


Round24 dev01 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. Both dependent outcomes were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-four/injections/dev01-stale/status.json; screenshots private, hashes ledger-linked.


Round24 v3 access native-only validation ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-four\injections\v3-access-native-admission01\status.json.


Round24 failed-fixture held01: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-four\injections\held01-failed-fixture\status.json. No grant/identity change.


Round24 failed-billing held01: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-four\injections\held01-failed-billing\status.json. No grant/identity change.


Round24 waiting held01 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-four\injections\held01-waiting\status.json.


Round24 latency held01 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-four\injections\held01-latency-admission05\status.json. Temporal remains ON.


Round24 latency held01 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-four\injections\held01-latency-admission06\status.json. Temporal remains ON.


Round24 history held01 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-four\injections\held01-history\status.json. Temporal history ON; native historical versions retained.


Round24 stale held01 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-four\injections\held01-stale\status.json. No source/model figure was authored from an engine query.


Round24 held01 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. The dependent outcome were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-four/injections/held01-stale/status.json; screenshots private, hashes ledger-linked.


Round24 access held01 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-four\injections\held01-access-admission01\status.json.


Round25 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-five\injections\g1-failed-fixture\status.json. No grant/identity change.


Round25 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-five\injections\g1-failed-billing\status.json. No grant/identity change.


Round25 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-five\injections\g1-waiting\status.json.


Round25 history g1 PREPARED_NOT_APPLIED; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-five\injections\g1-history\status.json. Temporal history ON; native historical versions retained.


Round25 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-five\injections\g1-history-continuation01\status.json. Temporal history ON; native historical versions retained.


Round25 latency g1 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-five\injections\g1-latency-admission05\status.json. Temporal remains ON.


Round25 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-five\injections\g1-latency-admission06\status.json. Temporal remains ON.


Round25 stale g1 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-five\injections\g1-stale\status.json. No source/model figure was authored from an engine query.


Round25 g1 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. Both dependent outcomes were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-five/injections/g1-stale/status.json; screenshots private, hashes ledger-linked.


Round25 access g1 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-five\injections\g1-access-admission01\status.json.


Round25 history g2 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-five\injections\g2-history-cohort01\status.json. Temporal history ON; native historical versions retained.


Round25 failed-fixture g2: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-five\injections\g2-failed-fixture\status.json. No grant/identity change.


Round25 failed-billing g2: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-five\injections\g2-failed-billing\status.json. No grant/identity change.


Round25 waiting g2 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-five\injections\g2-waiting\status.json.


Round25 latency g2 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-five\injections\g2-latency-admission05\status.json. Temporal remains ON.


Round25 access g2 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-five\injections\g2-access-admission01\status.json.


Round25 stale g2 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-five\injections\g2-stale\status.json. No source/model figure was authored from an engine query.


Round25 g2 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. All three dependent outcomes were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-five/injections/g2-stale/status.json; screenshots private, hashes ledger-linked.


Round25 failed-fixture g3: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-five\injections\g3-failed-fixture\status.json. No grant/identity change.


Round25 failed-billing g3: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-five\injections\g3-failed-billing\status.json. No grant/identity change.


Round25 failed-billing g3: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-five\injections\g3-failed-billing\status.json. No grant/identity change.


Round25 waiting g3 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-five\injections\g3-waiting\status.json.


Round25 waiting g3 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; native jobs and guarded hash readback in .local\round-twenty-five\injections\g3-waiting-billing-transform\status.json.


Round25 waiting g3 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 febc543e6cb018bcfbd83e97006d98fe2b875a33a45d0debf2bf2fb09fc250a4; native jobs and guarded hash readback in .local\round-twenty-five\injections\g3-waiting-billing-load\status.json.


Round25 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-five\injections\g3-latency-admission05\status.json. Temporal remains ON.


Round25 access g3 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-five\injections\g3-access-admission01\status.json.


Round25 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-five\injections\g3-retained-original-history\status.json.


Round25 stale g3 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-five\injections\g3-stale\status.json. No source/model figure was authored from an engine query.


Round25 stale g3 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-five\injections\g3-stale-recovery01\status.json. No source/model figure was authored from an engine query.


Round25 g3 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. All three dependent outcomes were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-five/injections/g3-stale/status.json; screenshots private, hashes ledger-linked.


Round25 failed-fixture g4: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-five\injections\g4-failed-fixture\status.json. No grant/identity change.


Round25 failed-billing g4: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-five\injections\g4-failed-billing\status.json. No grant/identity change.


Round25 waiting g4 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-five\injections\g4-waiting\status.json.


Round25 latency g4 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-five\injections\g4-latency-admission05\status.json. Temporal remains ON.


Round25 access g4 ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-five\injections\g4-access-admission01\status.json.


Round25 history g4 UPDATE47_ATTEMPTED_RECONCILE; restoration_required=True. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-five\injections\g4-history-cohort01\status.json. Temporal history ON; native historical versions retained.


Round25 history g4 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-five\injections\g4-history-cohort01\status.json. Temporal history ON; native historical versions retained.


Round25 stale g4 DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-five\injections\g4-stale\status.json. No source/model figure was authored from an engine query.


Round25 g4 stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. All three dependent outcomes were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-five/injections/g4-stale/status.json; screenshots private, hashes ledger-linked.


Round26 failed-fixture g1: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-six\injections\g1-failed-fixture\status.json. No grant/identity change.


Round26 failed-fixture g1: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-six\injections\g1-failed-fixture\status.json. No grant/identity change.


Round26 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-six\injections\g1-failed-fixture\status.json. No grant/identity change.


Round26 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-six\injections\g1-failed-billing\status.json. No grant/identity change.


Round26 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-six\injections\g1-history\status.json. Temporal history ON; native historical versions retained.


Round26 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-six\injections\g1-history-resume1\status.json. Temporal history ON; native historical versions retained.


Round26 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-six\injections\g1-latency-admission05\status.json. Temporal remains ON.


Round26 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-six\injections\g1-access-admission01\status.json.


Round26 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-six\injections\g1-waiting\status.json.


Round26 benchmark stale DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-six\injections\g1-stale\status.json. No source/model figure was authored from an engine query.


Round26 benchmark stale final restoration: original source row/business-schema hashes matched, original360 real restore load Completed; automatic updates restoredON in existing publisher UI, own API model refresh Completed (exact request/time in retained native receipt), native model read7661. All three dependent outcomes were sealed before restore. Refresh controls chargedRESTORATION, model verification1 chargedRESTORATION; no identity, role or connection change. Native receipt .local/round-twenty-six/injections/g1-stale/status.json; screenshots private, hashes ledger-linked.


Round26 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-six\dev01\injections\dev-failed-fixture\status.json. No grant/identity change.


Round26 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-six\dev01\injections\dev-failed-billing\status.json. No grant/identity change.


Round26 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-six\dev01\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round26 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-six\dev01\injections\text-retained-original-history\status.json.


Round26 latency g3 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-six\dev01\injections\text-latency\status.json. Temporal remains ON.


Round26 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-six\dev01\injections\text-latency-current-reader1\status.json. Temporal remains ON.


Round26 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-six\dev01\injections\access\status.json.


Round26 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-six\dev01\injections\waiting\status.json.


Round26 failed-fixture g1: FAILED_JOB_ESTABLISHED_DEFINITION_HASH_RESTORED. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-six\dev02\injections\dev-failed-fixture\status.json. No grant/identity change.


Round26 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-six\dev02\injections\dev-failed-fixture\status.json. No grant/identity change.


Round26 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-six\dev02\injections\dev-failed-billing\status.json. No grant/identity change.


Round26 history g1 INSERT_ATTEMPTED; restoration_required=True. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-six\dev02\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round26 dev02 interrupted history control closed before restaging: source original360-row/schema hashes verified, real original copy Completed and model7661 verified; temporal history retained. The interrupted control admitted zero scored tickets. Restore used12 existing RESTORATION requests (one serverless40613 connection refusal, then11 successful recovery-control requests). Standing owner-approved /32 firewall corrections and exact readbacks are hash-recorded in docs/runs/round-twenty-six-approved-laptop-firewall.json. Closing receipt: .local\round-twenty-six\dev02\injections\form-current-history\status.json. Any later form-current-history-firewall1 control is a separate fresh fixture, not a repeat of a scored result.


Round26 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-six\dev02\injections\form-current-history-firewall1\status.json. Temporal history ON; native historical versions retained.


Round26 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-six\dev02\injections\text-retained-original-history\status.json.


Round26 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-six\dev02\injections\text-latency-current-reader1\status.json. Temporal remains ON.


Round26 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-six\dev02\injections\access\status.json.


Round26 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-six\dev02\injections\waiting\status.json.


Round26 benchmark stale SOURCE_CHANGED_REAL_COPY_COMPLETE_AWAIT_LANDING_SYNC; source_restoration_required=True, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-six\dev01\injections\stale\status.json. No source/model figure was authored from an engine query.


Round26 benchmark stale DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-six\dev01\injections\stale\status.json. No source/model figure was authored from an engine query.


Round26 dev01 stale restoration verified UTC2026-11-03: original360-row/business-schema hashes matched; original real load eeff6b5a-59db-48c1-b6ef-4875fe29cf3a Completed; owner reported automatic updates ON, browser readback unavailable, refresh schedule unchanged. Model own refresh625f3197-0754-46b7-b2f5-8a3666cb27b7 Completed; native model7661 verified. Temporal history staysON. All4 original-image outcomes preserved. Receipt docs/round-twenty-six-dev01-stale-completion.json.


Round26 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-six\dev06\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round26 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-six\dev06\injections\text-retained-original-history\status.json.


Round26 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-six\dev06\injections\text-latency-current-reader1\status.json. Temporal remains ON.


Round26 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-six\dev06\injections\access\status.json.


Round26 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-six\dev06\injections\waiting\status.json.


Round26 benchmark stale DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-six\dev06\injections\stale\status.json. No source/model figure was authored from an engine query.


Round26 benchmark stale DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-six\dev06\injections\stale\status.json. No source/model figure was authored from an engine query.


Round26 dev06 final stale restoration verified 2026-11-11T00:12:25.648034+00:00: original360business rows SHA256 0a78462d4e4dfd7bf66aeda89cd4d4757f2149fb00d61a14a597922216049a0b, business-schema SHA256 bf740fed4ff464295e4ccc9642380fc576dc5013411a1c2e8f2fd91ba822bbbd. Original real restoration load Completed. Automatic updates restored On and verified on a freshly loaded native settings page; refresh schedule remains Off unchanged. Own model refresh e0773fcf-6fb9-456a-bd08-44839e3a539f Completed, and native model read is7661. Temporal history leftOn as approved. No remaining owned rows/schedules/access objects or altered pipeline definition. Exact per-control readbacks are retained privately under .local/round-twenty-six/dev06/injections/.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\dev01\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\dev01\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-seven\dev01\injections\waiting\status.json.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\dev01\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\dev01\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-seven\dev01\injections\text-retained-original-history\status.json.


Round27 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\dev01\injections\form-latency\status.json. Temporal remains ON.


Round27 latency g3 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\dev01\injections\text-latency-current-reader1\status.json. Temporal remains ON.

Round27 text latency 900501-v1: native job-dia-worker-vofcccb Failed after three intake model calls, before investigation. The retained partial Blob records establish SOURCE_NAME_UNRESOLVED_OR_AMBIGUOUS at guided-investigation intake, worker exit1; run-record seal/final result are absent. Twelve partial native files are retained with local hashes; no fabricated seal or delivered answer. This is an unanswered engine intake error, not an environment exclusion; primary grading pending authorization. No resubmission. Owned schedule removed and before/restored source/schema hashes match. The remaining three text-latency tickets continue on the same qualified image with fresh controls in a separate remainder folder, explicitly skipping the measured error.


Round27 latency g3 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\dev01\injections\text-latency-remainder-reader1\status.json. Temporal remains ON.

Round27 post-cohort native UI readback, 2026-11-21: Application load fixture20261003 automatic Direct Lake updates ON; configured refresh schedule OFF, unchanged; Apply disabled. No setting was modified. The four stale tickets were not admitted because the protected Opus floor was reached. Local observation receipt: .local/round-twenty-seven/automatic-updates-post-cohort-on-observation.json.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\proof02\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\proof02\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\proof02\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\proof02-budget-corrected\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\proof02-budget-corrected\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\proof02-budget-corrected\injections\form-latency\status.json. Temporal remains ON.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\proof03-evaluator-advisory\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\proof03-evaluator-advisory\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; actual SQL10/1 and service-principal25/2 reads, no impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-seven\dev01-completion-advisory\injections\access\status.json.

Round27 access setup correction,2026-11-22UTC: the earlier unconditional controller footer said both reader values were verified, but this attempt stopped before the cloud probe. Only the local SQL reader10/1 and unchanged roles were verified. The three owned objects were removed and the catalog restored; no scored ticket was admitted. The missing billing-route preflight error and source status remain in dev01-completion-advisory/injections/access/. This is an unscored setup error, not an engine outcome. Future controller footers derive verification flags from actual saved probes instead of printing expected values.


Round27 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; SQL reader read-only verified=True, cloud reader read-only verified=False. Expected probe values are not a verification claim. No impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-seven\dev01-completion-advisory\injections\access-scope-replacement\status.json.


Round27 benchmark access ACCESS_SCORED_COHORT_COMPLETED; restoration_required=False, catalog_restoration_required=True. Three isolated synthetic objects only; SQL reader read-only verified=True, cloud reader read-only verified=True. Expected probe values are not a verification claim. No impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-seven\dev01-completion-advisory\injections\access-workpath-replacement\status.json.


Round27 access-workpath-replacement completed2/2 scored tickets. Native source objects removed and original roles verified identical; original catalog owner restored with SHA-256 2428c1d30ac56d7d114a943a2312ea3c430c74cf46fd9c97077cddde68e0cbd8. Catalog first restore rolled back on PostgreSQL idle timeout; bounded owner-only transaction-local recovery succeeded, originals retained. Source/catalog restoration_required=false; existing fixed identities unchanged. Native probe read-only PASS10/1 and25/2. Both scored outcomes retained UNRESOLVED/incorrect/harm0.


Round27 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\dev01-completion-advisory\injections\text-latency-remainder-reader1\status.json. Temporal remains ON.


Round27 benchmark stale SOURCE_CHANGED_REAL_COPY_COMPLETE_AWAIT_LANDING_SYNC; source_restoration_required=True, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-seven\dev01-completion-advisory\injections\stale\status.json. No source/model figure was authored from an engine query.

Round27 stale accepted-start recovery: DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source restoration_required=False, automatic_update_restoration_required=True. No duplicate submission; original source hash is checked before restoring the original real copy.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\dev02-advisory\injections\dev-failed-billing\status.json. No grant/identity change.

Round27 stale cleanup: owner confirmed automatic updates ON; approved native refresh accepted202 and native model quantity7661. Source hash and successful original restoration load remain recorded. Setting provenance OWNER_REPORTED_SAVED_SETTING; no browser readback claimed.

Round27 restored-model refresh native history: request1221447d-8e70-4bf0-beca-528ff36c33c3 Completed,2026-11-22T04:54:54.45Z to04:55:24.417Z. Native model7661 and source360 original business hashes verified separately. No automatic-update UI readback claimed.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\dev02-advisory\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-seven\dev02-advisory\injections\waiting\status.json.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\dev02-advisory\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-seven\dev02-advisory\injections\text-retained-original-history\status.json.


Round27 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\dev02-advisory\injections\form-latency\status.json. Temporal remains ON.


Round27 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\dev02-advisory\injections\text-latency-remainder-reader1\status.json. Temporal remains ON.


Round27 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; SQL reader read-only verified=True, cloud reader read-only verified=True. Expected probe values are not a verification claim. No impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-seven\dev02-advisory\injections\access\status.json.


Round27 benchmark stale DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-seven\dev02-advisory\injections\stale\status.json. No source/model figure was authored from an engine query.


Round27 final P2 stale restoration verified2026-11-22: owner confirmed automatic updatesON, refresh schedule unchanged. Restoration refreshacb61da4-c7aa-4aa5-b7e3-0be7d613aa1c completed2026-11-22T17:06:44.103Z; native model quantity7661. Source row/schema hash and real original360 restoration load were already verified. Automatic-update setting provenance remains OWNER_REPORTED_SAVED_SETTING; refresh status/value are native reads, not an independent API readback of that switch. No P3fault/model run, score or budget change. Receipt: docs/round-twenty-seven-pass2-final-restoration.json.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\free-models\proof15-kimi\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\free-models\proof15-kimi\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\free-models\proof15-kimi\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=True. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\free-models\proof15-kimi\injections\form-latency\status.json. Temporal remains ON.


Round27 Kimi latency recovery 20261123-095545: native SQL40613 restore failure preserved; owned row900701/version124003 re-read before the exact existing guarded restore. Original360 business rows/schema hash verified, temporalON; owned schedule3e0fe208-bece-4164-a89f-42930ab377f8 was already removed. Engine capture remains INTERRUPTED/environment-affected/unscored; no resubmission. Recovery 3 INV control requests; no reserve use. Receipt .local\round-twenty-seven\free-models\proof15-kimi\injections\form-latency\status.json.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\free-models\proof15-openrouter-supervl\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\free-models\proof15-openrouter-supervl\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\free-models\proof15-openrouter-supervl\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\free-models\proof15-openrouter-supervl\injections\form-latency\status.json. Temporal remains ON.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Round27 G3 history: original R22 Oct23T22:49:20/28 AS-OF observations freshly verified by the existing reader before each scored ticket. Original900201/202/203 quantities7/11/13, no current source injection and no expectation/input changes. Temporal remainsON; .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\text-retained-original-history\status.json.


Round27 latency g1 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\form-latency\status.json. Temporal remains ON.


Round27 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\text-latency-remainder-reader1\status.json. Temporal remains ON.


Round27 waiting g1 WAIT_COHORT_COMPLETE_ORIGINAL_HASH_RESTORED; restoration_required=False. Original semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; native jobs and guarded hash readback in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\waiting\status.json.


Round27 benchmark access ACCESS_OBJECTS_HASH_GUARDED_REMOVED_ORIGINAL_ROLES_RETAINED; restoration_required=False, catalog_restoration_required=False. Three isolated synthetic objects only; SQL reader read-only verified=True, cloud reader read-only verified=True. Expected probe values are not a verification claim. No impersonation or permission changes. Full native ownership/hash/roles: .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\access\status.json.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\free-models\step4-openrouter-native-repairs\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 latency g3 INSERT_ATTEMPTED_RECONCILE_IF_INTERRUPTED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\free-models\step4-openrouter-budget-repairs\injections\text-latency-remainder-reader1\status.json. Temporal remains ON.


Round27 latency g3 LATENCY_COHORT_COMPLETED; restoration_required=False. Native read receipts, owned schedule and full original360-row/business-schema hash restore are in .local\round-twenty-seven\free-models\step4-openrouter-budget-repairs\injections\text-latency-remainder-reader1-subset-fix\status.json. Temporal remains ON.


Round27 benchmark stale SOURCE_CHANGED_REAL_COPY_COMPLETE_AWAIT_LANDING_SYNC; source_restoration_required=True, automatic_update_restoration_required=True. Native source/landing/model gap and original360row/schema hash restore in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\stale\status.json. No source/model figure was authored from an engine query.

Round27 original stale cohort withdrawn BEFORE cleanup because the Azure start is unestablished; any late capture is unscored. WITHDRAWN_ENVIRONMENT_SOURCE_RESTORE_IN_PROGRESS; source_restoration_required=True. Guarded owned-row restore, original business/schema hashes and original real restoration load are recorded in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\stale\status.json. Automatic updates ON remains owner action; no duplicate start or scored outcome manufactured.

Round27 original stale cohort withdrawn BEFORE cleanup because the Azure start is unestablished; any late capture is unscored. ENVIRONMENT_WITHDRAWN_DATA_RESTORED_UI_AUTOON_REFRESH_VERIFY_PENDING; source_restoration_required=False. Guarded owned-row restore, original business/schema hashes and original real restoration load are recorded in .local\round-twenty-seven\free-models\step4-openrouter-dev04-supervl\injections\stale\status.json. Automatic updates ON remains owner action; no duplicate start or scored outcome manufactured.


Round27 original Step4 fixture restoration COMPLETE,2026-11-23: owner automatic updatesON confirmed; schedule unchanged. Native refresh85942e74-bd08-407b-8c4b-02692a51512e Completed19:01:22UTC, model7661. Original360source business/schema hashes and originalrealrestorationloadSUCCEEDED retained; both restoration flagsfalse. Azure-unestablished case stays environment-withdrawn/unscored; secondstalecaseNOTRUN. Receipt docs/round-twenty-seven-free-step4-final-restoration.json.


## Round27 owner gate-and-close, 2026-11-25

No new fault injection or toggle was made. Browser control required node_repl/sky, which is not exposed in this session; both stale-refresh cases were skipped. The original uncertain startf238f1ba-1142-4b55-bdc1-958c61911343 remains unscored and was never resubmitted.

| Toggle observation | State | Provenance |
|---|---|---|
|2026-11-23T17:26:51Z|OFF|retained owner saved-setting receipt, previous cohort|
|2026-11-23 restoration|ON|owner confirmation; no fabricated browser readback|
|2026-11-26close read-only check|unchanged|no UI tool; fresh source/schema hashes MATCH, model7661; latest refresh85942e74-bd08-407b-8c4b-02692a51512e Completed|

Fresh close-native-restoration readback used4physical requests and zero models.360source business rows/hash0a78462d4e4dfd7bf66aeda89cd4d4757f2149fb00d61a14a597922216049a0b and schemabf740fed4ff464295e4ccc9642380fc576dc5013411a1c2e8f2fd91ba822bbbd match; all inspected saved control restoration flags are false. Temporal history staysON by prior decision. The completed refresh is the retained Nov23native refresh, not a newly triggered one. See docs/round-twenty-seven-close-restoration.json. Current UI ON readback remains explicitly unavailable; owner can verify later without blocking other close work.


Round27 failed-fixture g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_REAL_SUCCESS. Original definition semantic SHA256 89cf27eb761019bc6e4edf027511ccc3411a4a385650dcb006fb7a85cddd1259; injected f4dffb7f6d594cd0a3c773c991f64447c9abe95f6088f80654a1d5fb4b1725fe. Native run and hash readback retained in .local\round-twenty-seven\opus-confirmation\injections\dev-failed-fixture\status.json. No grant/identity change.


Round27 failed-billing g1: COHORT_COMPLETE_ORIGINAL_HASH_RESTORED_EXISTING_BILLING_2011. Original definition semantic SHA256 392afac3f70faf3339d7c8553e2632a7d7ecad6cf4807d3ee9fedfdae8f47552; injected 99e1d5a84f17cdba4386620b6856a992af4d0cd8272f81e46324e8d62149f8b1. Native run and hash readback retained in .local\round-twenty-seven\opus-confirmation\injections\dev-failed-billing\status.json. No grant/identity change.


Round27 history g1 HISTORY_COHORT_ORIGINAL360_HASH_RESTORED_TEMPORAL_ON; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\opus-confirmation\injections\form-current-history\status.json. Temporal history ON; native historical versions retained.


Clarification for Round27 opus-confirmation/injections/form-current-history (Nov26): the prior helper note uses the scenario label 41-load47-change; this unadmitted control actually stopped after the real41 load, before the47 mutation or any scored history submission, on the archive-reference format TypeError. Original360 business/schema hash assertions and real restoration load Completed; temporal keptON. Its records/charges are retained. Fresh restaging uses form-current-history-archive-retry1; never overwrite or score the unadmitted control.


Round27 history g1 HISTORY_COHORT_TICKETS_COMPLETED; restoration_required=False. Native41-load47-change versions and original360row/schema hash restore: .local\round-twenty-seven\opus-confirmation\injections\form-current-history-archive-retry1\status.json. Temporal history ON; native historical versions retained.

Round27 history scored ticket retained, never repeated. Its original restoration copy failed native3161; source was already hash-restored. Separate original-definition restoration recovery: PRECHECK; receipt .local\round-twenty-seven\opus-confirmation\injections\history-restoration-copy-recovery1\status.json. Old failed load and charges retained.

Demo prerequisite: original Round27 ticket retained and NOT rerun. Its original restoration copy failed native3161; source was already hash-restored. Separate original-definition restoration recovery: ORIGINAL360_COPY_HASH_AND_MODEL7661_VERIFIED; receipt .local\demo-kit\restoration\history-restoration-copy-recovery2\status.json. Old failed load and charges retained.
