# Owner stop and portal navigation repair

Owner request 2026-12-01. No new live investigation or AI call was started for this repair.

The exact active execution, `job-dia-worker-mok1yrh`, was stopped and read back as **Stopped**. Its original interrupted outcome and sealed partial capture remain recorded (seal `cfb2514a9350aa6f1778a307efbe8c996cf258875448932b8b4fb49cf3c1df1a`). Actual shared-ledger charge: **$0.155542**; cumulative demo spend after that run: **$23.542811 / $35**. Host admission reservations are empty. The duplicate waiting issue was marked interrupted before admission so its question timeout cannot automatically start a worker. Counters were not reset or refunded.

Two concrete frontend defects were found. Investigations called the New investigation reset handler, discarding the displayed issue. Reply submission read mutable global polling state, and late GET responses could overwrite a newer view or revive an old question. Server records showed the second issue still waiting, with no worker admitted.

The frontend now binds replies to the displayed question and route, highlights the selection, disables duplicate submits, and re-enables controls on an unsuccessful reply. Poll generations are checked after asynchronous responses, so old polls cannot replace a newer issue or question. Timers are cleared on navigation and completion. Status-fetch errors are visible without resubmitting a ticket.

Investigations reopens the last issue. The saved reference survives reloads and opening the portal again; only the case reference is stored locally, never ticket text or credentials. Estates and New investigation preserve that reference, and their own views survive reload. Explicit New investigation opens a blank composer. User replies are reconstructed from the saved conversation when an issue is reopened. Interrupted issues remain labelled Interrupted.

All changes are static display/client state and browser regression tests. The API, engine decisions, prompts, evaluator, worker image and image aliases are unchanged. `dia-demo-2026-12d` remains pinned to the five-run-qualified a38bbe90 digest; no image publication is requested for this patch.

Browser regression tests use only a mock runner: delayed old question poll after a reply, duplicate clicks, failed reply then retry, navigation while running, reload/root reopen without a second POST, and an interrupted issue that never resumes. Focused tests and final 32 saved browser replay results are recorded in the final qualification receipt. Hosted full suite and eight shards are requested without publishing an image.

Apply the served frontend with Ctrl+Shift+R. No API restart or new live run is required.
