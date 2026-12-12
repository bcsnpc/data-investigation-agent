# Structured intake

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/guided_intake.py](../../../scripts/investigator/guided_intake.py).

Checks the report, page, visual and issue fields against a catalog. It keeps uncertainty visible rather than selecting an unrelated object.

The walkthrough uses a tiny catalog and a complete structured request.

## Key calls

### `Catalog.from_graph`

- Inputs: graph API.
- Output: catalog object.
- Source line at the guide commit: 66.
- Python signature: `Catalog.from_graph(cls, graph)`.

### `admit`

- Inputs: intake and catalog.
- Output: checked request.
- Source line at the guide commit: 254.
- Python signature: `admit(request, catalog)`.

### `admit_or_question`

- Inputs: intake and catalog.
- Output: admitted request or a question.
- Source line at the guide commit: 475.
- Python signature: `admit_or_question(request, catalog)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Evaluate `Catalog(graph()).reports()` using imports from test_round23_intake_queries and investigator.guided_intake.

   **Expected:** You see the two synthetic reports from the fixture, not the live workspace.

2. Open the existing unknown-report test in test_round23_guided_cases.py. Run that single test from unittest.

   **Expected:** It saves NEEDS_INPUT with UNKNOWN_REPORT and does not construct an investigator.

3. In the walkthrough debugger inspect `item` before Cases.submit.

   **Expected:** Its reported_figure.value is the string "7". The test explicitly replaces the fixture default "950".
