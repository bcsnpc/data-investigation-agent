# Finished-worker cancellation and continuation transport

A saved ask-back can outlive its physical worker. Stop now records a terminal conversation state even when the physical execution has already ended. It retains the existing captures and charges. A preparation failure proven to precede dispatch can also be cancelled; uncertain starts still require reconciliation.

The real cloud input writer now accepts and validates the continuation envelope already produced by intake. It carries the original logical run key and consumed request/time counters into the immutable input descriptor. It does not grant a new ticket allowance.

Preparation errors are classified before dispatch. When a new physical attempt has no execution reference, its portal state no longer points at the previous attempt's question. Safe failure summaries survive a web restart, and known admission refusals display an explanation instead of an empty answer.

Regression coverage uses the actual captured intake pause with the real cloud descriptor writer and mocked HTTP. Additional tests cover terminal-worker cancellation, proven pre-dispatch cancellation, invalid envelopes, preservation of counters, restart restoration and uncertain-start protection. No live ticket or model call is needed. Complete recorded investigator coverage remains unconfirmed.

Operational recovery cancelled four requested waiting conversations after checking their saved attempts. Three physical workers were already terminal. The fourth reply failed at the continuation parameter boundary before input upload or job dispatch; no matching execution existed in the job inventory. Captures were retained. The shared blocking claim was cleared.
