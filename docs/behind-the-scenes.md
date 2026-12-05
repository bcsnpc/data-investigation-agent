# Behind the scenes

Branch `behind-the-scenes` starts at current `demo-kit` commit
`5ac437e38ed6a11d575f6b482f1b8d0dcd87ccf3`. No investigation, worker,
prompt, estate, Teams or ServiceNow behaviour changes are part of this work.

The investigation page links to an authenticated inspector. It reads retained
history, run-control references and sealed capture blobs only. It does not call
the usual restore/status path, which can reconcile a worker and release its
admission. The inspector cannot start, retry, cancel or resume an investigation.
API responses are private/no-store; only signed-in, allow-listed browser users
can use the inspector. Service callers cannot use its endpoint.

## Recorded sequence and roles

The worker orchestrates specialised roles. In the inspected image,
`cloud_guided_investigator.ai_configuration` selects the role provider;
`guided_text_resolver.resolve` runs intake with catalog lookup and resolution
tools; `ai_investigation.run` manages the Investigator's tool loop and shared
case evidence. The evaluator receives the ticket, draft and retained evidence
through `delivery_evaluator.payload/evaluate`. Repair is orchestrated through
`ai_investigation.repair_delivery`; it is not a direct conversation between
models. Screenshot assistance is optional, for attached evidence. Its role
must be present in the retained call accounting to get a lane.

Each request/response arrow has its capture pointer. Usage records associate
the actual model and role with each call; Investigator turns are numbered.
Tools and reference IDs are extracted from the recorded request. Full system
prompts, message dumps, model thinking and signatures are excluded. Model tool
requests and public structured replies remain visible. Code excerpts show the
actual functions, not retyped examples.

Query dispatch/results, definition reads, intake checks, evaluator decisions,
retained questions/retries and final delivery have separate events. Each event
also shows the evidence IDs available by that point. Source names come from
the captured layer catalog, never a ticket-specific name map. Query rows can
be retained in later tool evidence; these are joined by query ID, with the
additional capture pointer displayed. At most five rows are displayed. The preview prioritises rows containing the
answer's cited numeric values, records their original row positions, and fills
remaining slots from the beginning. SQL decimal strings are compared exactly,
without extracting numbers from prose. Arithmetic is verified only for literal
equalities already present in the captured calculation explanation.

Missing timings are marked as unrecorded. Capture sequence is preserved;
timestamps are not invented from the time a batch was uploaded. Likewise,
separate validator/gateway/network hops are not fabricated when the capture
only records dispatch. Channel and API lanes do not acquire invented arrows.
The player steps through recorded events; its speed controls presentation
cadence, not a claim about missing event durations.

The final view retains the answer and evaluator findings. Numeric evidence
links identify actual numeric occurrences in the retained evidence. Missing
numeric support is labelled explicitly. Draft-level citations are not
presented as independently verified per-sentence causal attribution.

## Exact code association

`scripts/build_inspector_code.py` generates `apps/demo-kit/inspector-code.json`
from the image/commit association in
`docs/saved-delivery-deployment-verification.json`. It reads the historical
commit with `git show`; event emitters are found using Python syntax trees.
Excerpts have at most 30 lines and link to those exact GitHub lines.
The initial association is the qualified worker digest beginning `d7801ada`,
source `a1ad5fb00dcc7786cfd1a0d433ade6d4259fdd73`.

Mapped event emitters cover the Anthropic request/response adapter, intake,
query dispatch/results, evidence registration and evaluator classification.
An additional exact-image source library covers role selection, available
tools, dispatch, delivery evaluation/repair and SQL/DAX guard implementations.
This library is explicitly not additional execution events.

Unmapped events display **code mapping not available** and emit a metadata-only
log entry. Final outcome recording and progress-only question events do not
yet have event-emitter mappings. Other image digests remain unmapped until a
verified build association is added. Presentation-only recordings show their
saved answer and explain that a model-call audit is unavailable.

## Qualification and deployment

Offline checks: 56 focused and portal tests passed; 208 saved result views rendered
in the browser without new calls (supporting JSON receipts are excluded); the retained final portal audit produced
69 events, six AI calls, nine queries, 288.021710271 seconds and $0.898622
of historical spend. New model spend and estate reads: zero.

The capture credential scanner passed all 208 result views and three complete
audit projections (portal and ServiceNow). Browser checks passed at 1366×768 and 1920×1080 with no page-level sideways
scroll or JavaScript errors. Screenshots are under
`.local/behind-scenes/screens/` (swimlane, AI, query, check and answer map).

Full suite, eight image shards and staged deployment are pending. The portal
remains on `dia-demo-web--delivery-a1ad5fb0d`; no traffic change has occurred.
The deployment must preserve that revision as rollback, check Microsoft
sign-in/allow-list, a saved investigation, an explicit replay, channel service
access and two saved inspectors at zero traffic, then repeat on the main URL.
No promotion is authorized by a partial qualification result.
