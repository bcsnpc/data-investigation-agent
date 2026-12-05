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

No total-write counter is retained in these captures, so the inspector does not invent a measured zero-write count. This inspector itself makes no writes or investigation calls.

The final view retains the answer and evaluator findings. Numeric evidence
links identify actual numeric occurrences in the retained evidence. Missing
numeric support is labelled explicitly. Draft-level citations are not
presented as independently verified per-sentence causal attribution.

## Exact code association

`scripts/build_inspector_code.py` generates `apps/demo-kit/inspector-code.json`
from the image/commit association in
`docs/saved-delivery-deployment-verification.json`. It reads the historical
commit with `git show`; event emitters are found using Python syntax trees.
Excerpts have at most 30 lines and link to those exact GitHub lines. Test files are excluded from emitter discovery. AI adapter mappings are selected by the recorded provider, never by filename order; an unknown provider stays unmapped.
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

Offline checks: 57 focused and portal tests passed; 208 saved result views rendered
in the browser without new calls (supporting JSON receipts are excluded); the retained final portal audit produced
69 events, six AI calls, nine queries, 288.021710271 seconds and $0.898622
of historical spend. New model spend and estate reads: zero.

The capture credential scanner passed all 208 result views and three complete
audit projections (portal and ServiceNow). Browser checks passed at 1366×768 and 1920×1080 with no page-level sideways
scroll or JavaScript errors. Screenshots are under
`.local/behind-scenes/screens/` (swimlane, AI, query, check and answer map).

Final code `b5cb9e411187900f2d41108a184bc1994d85871a` passed the complete
repository suite: **6,538 passed, 65 skipped**, plus **8/8 offline image shards**
(workflow `47459600620`). The 57 focused tests, all 208 saved browser views and
the credential scan also passed on the final code. In the final portal audit,
67 of 69 displayed events have runtime source mappings; final-result and
progress-only records remain explicitly unmapped.

Web image:
`ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:12d8754d497417a3f5a0ad4981a48e83b6adc2078bc2f2710917ad677b31e7e6`
(publish workflow `47459854755`).

Deployed on 4 December 2026 CT as `dia-demo-web--inspector-b5cb9e41`, first at
0% traffic under the existing `servicenow-staging` label, then promoted to
100% after all checks passed. Readback shows Healthy / Provisioned. The
revision template is identical to the rollback template except for the web
image and revision suffix; worker configuration and all identity permissions
are unchanged. Neither Teams nor ServiceNow was redeployed.

Checks passed both on the staging label and main URL:
- Existing Microsoft session for the allow-listed owner opens the portal.
- Saved portal investigation `8f936d22d5d54bffb42d4d41ebf6d428` retains its
  Deviation result and 8,765 / 7,661 / 1,104 values.
- Existing replay `f081ab9c205645d9a720d8fc5fc87f22` opens with the Replay label;
  no new investigation is submitted.
- Portal and ServiceNow inspectors load 69 and 72 retained events respectively.
- Anonymous session/inspector API requests return 401; the HTML entry redirects
  to sign-in. Non-allow-listed access is additionally covered by unit tests.
- Both deployed channel identities get 200 on session and history, and 403 on
  the browser-only inspector endpoint. No incident, message or ticket is sent.

Rollback revision: `dia-demo-web--delivery-a1ad5fb0d`. It was preserved.
Immediate traffic rollback command (Azure CLI):

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--delivery-a1ad5fb0d=100 dia-demo-web--inspector-b5cb9e41=0 dia-demo-web--teams-budget70=0
```

The existing staging label and its previously approved callback remain for
future staged verification. No new redirect URI, grant or credential was added.
See `docs/behind-the-scenes-verification.json` for the compact check receipt.
New AI spend, new investigations and estate reads for this task: **zero**.

## Stage-view redesign (2026-12-04)

The v2 display follows the owner's `behind-scenes-v2.html` reference. Five stages replace the lane table. AI request/response records pair by recorded role and turn; queries pair by query ID. Investigator sections retain the recorded turn numbers, including gaps. Definitions and tool rejections remain visible steps. Evidence bookkeeping attaches by query ID when available, otherwise by capture sequence; the detail panel discloses that sequence association does not establish a causal handoff. Unknown roles/ownerless records are retained in an explicit detail view, never assigned an invented turn.

The main view uses templates, captured values and short sequential evidence labels. Only newly available evidence labels appear on a step; all available evidence remains in details. Actual request context counts provide dashed handoff lines. Missing fields remain unrecorded. Advisory evaluator findings are distinguished from blocking findings. The original answer is collapsed behind View raw result. Right-hand What happened / Why / Code tabs retain exact captured data and the existing image-commit source mapping.

This change touches display assets and offline tests only. No engine, runner, API, prompts or evaluator changes. No model calls or estate queries. Qualification is complete; the deployment outcome is recorded below.


### V2 qualification and deployment outcome

Final display code `2d00f3eccb2014210e21b976c722d2a21d743471`: **6,545 passed / 65 skipped**, **8/8 image shards**, workflow `47463757596`. Seven stage-specific tests and 16 existing inspector tests pass locally. All 208 saved result views render without page errors or horizontal overflow. Three full captures preserve every event exactly once: 69 events / 22 steps, 75 / 25, and 72 / 23. Credential scanning passes all 208 views plus these three captures. Screenshots (desktop 1366?768 and 1920?1080, mobile 390?844, AI/query/check/answer/code panels) are in `.local/behind-scenes/screens-v2/`.

Image `ghcr.io/bcsnpc/data-investigation-agent/dia-servicenow-web@sha256:fe9ef09f1f1e0feb0a71ed9416f8264746eaa39aac66dd8cb8c4c564d084936e`, publish workflow `47463761175`, revision `dia-demo-web--stages-2d00f3ec`.

Staging at 0% passed: signed-in allow-listed owner, saved answer, existing labelled replay, two full inspectors, exact-code tab, anonymous rejection, Teams and ServiceNow session/history access with inspector refusal. The older capture required one refresh after loading. Template readback confirmed only the image and revision suffix changed.

After promotion, both inspectors, step/code interactions, saved answer, anonymous checks and both channel checks passed on the main URL. The saved answer required one refresh. **The final main-URL replay check remains unverified:** Computer Use stopped because it could not determine the current browser URL confidently enough to enforce policy. This was a browser-control stop, not an observed failed DIA response. Because the final promotion gate was incomplete, traffic was rolled back to `dia-demo-web--inspector-b5cb9e41`. V2 remains available at 0% for the remaining verification; do not claim the main-URL gate complete.

V2 rollback command:

```powershell
az containerapp ingress traffic set --resource-group rg-dia-platform --name dia-demo-web --revision-weight dia-demo-web--inspector-b5cb9e41=100 dia-demo-web--stages-2d00f3ec=0 dia-demo-web--teams-budget70=0
```

No worker, Teams, ServiceNow, identity, permission or engine changes. No new model calls, investigations or estate reads. PR #447 remains draft and unmerged. Next step: complete authenticated main replay verification under working browser control before leaving v2 promoted.
