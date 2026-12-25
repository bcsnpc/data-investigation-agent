# Finished-worker cancellation and continuation transport

A saved ask-back can outlive its physical worker. Stop now records a terminal conversation state even when the physical execution has already ended. It retains the existing captures and charges. A preparation failure proven to precede dispatch can also be cancelled; uncertain starts still require reconciliation.

The real cloud input writer now accepts and validates the continuation envelope already produced by intake. It carries the original logical run key and consumed request/time counters into the immutable input descriptor. It does not grant a new ticket allowance.

Preparation errors are classified before dispatch. When a new physical attempt has no execution reference, its portal state no longer points at the previous attempt's question. Safe failure summaries survive a web restart, and known admission refusals display an explanation instead of an empty answer.

Regression coverage uses the actual captured intake pause with the real cloud descriptor writer and mocked HTTP. Additional tests cover terminal-worker cancellation, proven pre-dispatch cancellation, invalid envelopes, preservation of counters, restart restoration and uncertain-start protection. No live ticket or model call is needed. Complete recorded investigator coverage remains unconfirmed.

Operational recovery cancelled four requested waiting conversations after checking their saved attempts. Three physical workers were already terminal. The fourth reply failed at the continuation parameter boundary before input upload or job dispatch; no matching execution existed in the job inventory. Captures were retained. The shared blocking claim was cleared.

## Recorded release coverage

All four original cancelled-run results stop at NEEDS_INPUT. Their encrypted fixtures retain the original intake responses, question, catalog, counters and charges, with hashes of the source records. The tests send a reply through the real portal API and cloud input writer after the old worker has finished. They verify the same logical case, remaining request and time limits, unchanged AI-cost ledger, selected page and visual, and arrival at the investigator boundary. Only the investigator output at that boundary is stubbed. No missing model response is invented.

An earlier saved investigation supplies real investigator and evaluator responses and a retained Unresolved result. Its current offline projection also ends Unresolved; evidence identifiers are not byte-exact, so it is not proof of a complete successful investigation. The captured long choice question is also checked in a local Edge browser for all choices, scrolling, search and reload.

Cancellation tests cover each saved pause and preserve its charges while clearing the exact serial claim. Admission and status checks now recover a stale serial claim automatically only when its physical execution is terminal or dispatch was proven not to have started. Active and uncertain executions keep their claims. This does not refund model usage or change ticket limits.

Full-ticket readiness is **UNCONFIRMED**. A real continuation reaching a final answer is still missing from the captures. After the user manually retries, those actual outputs can close the recorded regression gap. This release does not run a live ticket or call a model.
