# DIA demo portal

Start from C:\temp\dia-r26-build on demo-kit:

```powershell
.local\llm-env\Scripts\python.exe scripts\demo_kit.py --manifest .local\demo-kit\manifest.json --port 8788
```

Open http://127.0.0.1:8788/ in Edge at 1366x768 or larger. The local manifest pins the qualified image by digest; it is not selected by the browser. The authenticated local API principal is shown as the caller; no user is impersonated when DIA reads the estates.

Use Details and Submit; Summary and Screenshot are optional. Use an example cycles through the saved examples and only fills the fields. The qualified examples retain their existing server-side admitted intake and screenshot attachment where applicable. A new free-text Practice question uses the configured default estate; HealthNet still admits only the already-graded examples. A grounded question pauses the same issue; a reply or the recorded 30-minute assumption continues it. Budget and read-only stops remain enforced.

Open a saved issue using http://127.0.0.1:8788/# followed by its API case ID. For a labelled replay, open http://127.0.0.1:8788/#replay, choose an example and start. Replay makes no live estate/model calls. The original raw replay result is unchanged; hash-pinned presentation metadata supplies its scanned lineage and native definitions.

Investigations reopens the retained issue rather than starting a new one. Reloading or reopening the portal preserves the last case reference. The breadcrumb opens the browser-local investigations list. Only New investigation opens a blank composer. After updating the frontend, use Ctrl+Shift+R once. A stopped issue remains Interrupted; it is not silently submitted again.

Report choices highlight immediately and show Sending your answer while the reply is in flight. Duplicate clicks are ignored. If the reply is refused, the reason stays beside the question and the controls re-enable; do not create another ticket to refresh an active one. The existing one-run budget guard still applies. See demo-ui-navigation-fix.md for the owner stop and the navigation/reply race regression tests.

Click the blue SQL, DAX or definition tags to inspect captured text, object, duration, rows or error. For developers contains the observed path, code excerpts, proof, limitations and run details. Copy handoff includes the recorded queries. Missing data is omitted; unknown relationships are labelled not traced. HealthNet's shared physical warehouse is one Silver / Gold node, not two claimed reads. A Report value labelled recreated via model is a measure recreation, not a screenshot read.

The demo cap is unchanged: stop new live admissions at $35, with the existing $8 cash protection and shared dollar/physical ledgers. Every live ticket has a durable intent, execution ID and measured cost; never resubmit just because a browser closed. Reopen the existing case and reconcile its execution first. SQL inactivity auto-pause is normal; a read wakes it. Error 42119 or any paid-continuation prompt stops live admissions. Never enable paid SQL.

Only stop/restart the API after the active run completes and native/admissions.json is empty. Captures stay in Blob and the private demo-kit folder. The shell launcher dia-demo.ps1 uses the same submit/status/result API and existing runner; no separate engine path is introduced.

Use **dia-demo-2026-12d**, pinned in the local manifest to `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:a38bbe90efc6a0f07a462122017613e1897a17429ab4455b8867486bb1a9bebc` (source 973bbf53; full suite and eight shards passed). The five v4 UI rehearsals completed on that digest. The unchanged fallback is `ghcr.io/bcsnpc/data-investigation-agent/offline-worker@sha256:6886edf9de728fdfff8d3019875c4fffe44aa5f4a637f057403466866bdf0e55`. See demo-ui-v4.md for results and Part D limitations. Fallback dia-demo-2026-12 remains tagged and untouched. If a qualified ticket regresses, restore that pinned fallback in the local manifest before restarting the API. Frozen R27/HealthNet images and their controls are not changed by this demo.

The v5 display is qualified: 39 saved replay records, 6,316 full-suite tests, all eight image shards, and two live UI checks (Coastal and unfiltered quantity) matched their earlier Deviation verdicts. See demo-ui-v5.md and demo-ui-v5-results.json. Use Activity, Evidence and For developers tabs; report selection needs explicit Send. Screenshot evidence is in .local/demo-kit/ui-screens-v5/. The frontend changed only; keep the existing 12d worker and pinned fallback.

### Full lineage drawer

Cloud portal: https://dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/ . Sign in as leelamounika14@gmail.com. The four signed-in cloud replays passed. Live is disabled after a startup-only packaging failure; the repaired web image passed dry preparation, but the Coastal live rehearsal has not completed. Do not treat the failed Unresolved page as a DIA finding. The app scales to zero; a cold first load can take time. Refresh rather than submitting twice. Investigations provides shared history, search and filters; Copy link reopens the same case after sign-in without rerunning it. Add another approved user by resolving their object ID in the same tenant and updating allowed_object_ids in the web settings, with readback; no estate grant changes are needed. The existing local start command and http://127.0.0.1:8788/#replay remain the backup. See demo-cloud.md for status and scoped permissions. The web sign-in secret expires2027-01-01T07:43:28Z and needs renewal through Key Vault if retaining the deployment.

Above the Answer number trail, choose **View full lineage**, or click a trail box to jump to its layer. The right-side drawer lists the captured path and expandable SQL/DAX/results. Close it with **Ã—** or **Esc**; the answer remains visible without dimming. The full graph is no longer in For developers. Missing native links are explicitly marked **not traced**. Screenshots: `.local/demo-kit/ui-screens-v5/drawer/coastal.png` and `8765.png`.

Current live gate (2026-12-02): replay is available. Live is disabled after two pre-job environmental failures. The CLI marker repair is under qualification, and the unchanged preflight needs owner-approved graph-scan execution-status read access. Do not describe an Unresolved startup record as an engine answer.

Current cloud status (2026-12-02): live mode enabled after the qualified web launcher and owner-approved graph-execution status read. The Coastal cloud investigation completed; startup-blocked notes above are historical. Reopen saved investigations for display fixes; do not submit a new ticket merely to refresh its presentation. Replay remains $0; live admissions remain subject to the $35 demo stop and protected funds.
