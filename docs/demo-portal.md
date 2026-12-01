# Demo investigation portal

The local UI at http://127.0.0.1:8788 now supports a conversation rather than only a one-shot submission. Refresh the page to load it. Submit the original question again to start a new conversational case; old saved outcomes are not rewritten or automatically rerun.

The portal shows the submitted ticket, DIA's question, report/page/visual choices or a text reply, investigation progress, and the final answer with evidence. A waiting question survives a browser reload. Replying keeps the same public case ID; worker attempts and conversation history remain recorded separately. Duplicate or stale replies cannot launch another worker.

## Why the filtered ticket needed this

The two earlier submissions both stopped at the unchanged 40-physical-request setup cap before any business-data query. Intake had asked which of four native Inventory Health report copies was intended. The old host continued candidate setup and the old UI had no reply control. Those original captures and costs remain recorded.

The host now checks report/page/visual names against its existing hash-verified catalog before worker admission. It never picks an ambiguous copy silently. The exact submitted 1,659 versus 1,420 ticket produces four report choices: Inventory Health 0fd86f, Inventory Health e1b8e1, Inventory Health f28cf2 and Inventory Health 23619e. Selecting the e1b8e1 report resolves the page and Movement Units visual in this offline catalog check. Full native names are retained in the choice list to distinguish the copies.

This check uses existing local catalog evidence, with no model call or estate read. Explicit selections are passed into the unchanged worker's text intake as user-confirmed choices. A worker-returned NEEDS_INPUT question is also presented for reply. A reply resumes the host case through the existing runner with the user's added information; it does not restore a model conversation inside the worker. Each worker attempt has its own execution ID and capture.

The pinned worker image remains unchanged. Read-only enforcement, same-origin/server-held authentication, the shared dollar guard, protection and physical limits remain in force. The $3 case model-cost allowance is reduced by prior completed clarification attempts. The HealthNet wording allowlist is unchanged. Interrupted results are labelled stopped before completion and no longer mark every step finished.

## Validation

- Forty focused API/display/admission/image-preflight tests passed. API tests cover waiting without admission, valid selection and free-text replies, same-case continuation, persistence across restart, duplicate/stale/forged replies, same-origin rejection, cumulative cost allowance, explicit targets and interrupted status.
- Mocked end-to-end Edge browser check: desktop and mobile, waiting-question reload, choice reply, one worker invocation, four conversation turns, no horizontal overflow or JavaScript errors.
- Seven installed replays: the four original cases and three New questions; raw returned results remain identical.
- No new paid ticket, model call or estate read was used to validate this change. Real Azure continuation with a user reply has not been exercised in this change.

Browser captures and machine-readable checks are local under `.local/demo-kit/portal-qa/`. Reproduce the browser conversation test with `scripts/check_demo_portal.py` in an environment containing the existing test dependencies and Playwright/Edge. The installed API was restarted only after confirming its admissions file was empty.
