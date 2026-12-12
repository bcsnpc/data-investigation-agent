# Final report

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/terminal_findings.py](../../../scripts/investigator/terminal_findings.py).

Adds a readable investigation report and remaining unknowns to a terminal outcome. It keeps partial findings useful when execution stops.

ANSWERED means this code delivered an answer. It does not mean independent grading proved the answer correct.

## Key calls

### `report`

- Inputs: outcome, queries and context.
- Output: structured investigation report.
- Source line at the guide commit: 11.
- Python signature: `report(*, outcome, queries=(), context=None, candidates=())`.

### `attach`

- Inputs: outcome and supporting fields.
- Output: outcome with report.
- Source line at the guide commit: 122.
- Python signature: `attach(outcome, *, queries=(), context=None, candidates=())`.

### `text`

- Inputs: report value.
- Output: plain text.
- Source line at the guide commit: 102.
- Python signature: `text(value)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause in attach from Investigator.finish. Inspect outcome before and after the call.

   **Expected:** A report is attached to the existing answer and query history rather than a new query being run.

2. Read report and find how unavailable/error reads are represented.

   **Expected:** Failed reads remain part of the investigation history; they are not converted into a numeric zero.

3. Read the handoff branch in Investigator.finish beside this module.

   **Expected:** A non-ANSWERED outcome retains a stopping point and suggested next checks. Those suggestions are not executed queries.
