# Read tool menu

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/investigation_read_tools.py](../../../scripts/investigator/investigation_read_tools.py).

Exposes definitions, lineage, candidates, operational facts and bounded comparisons. Available tools depend on the admitted path.

This module supplies choices to the model. It does not grant new database permissions.

## Key calls

### `ReadTools.registry`

- Inputs: current visible path.
- Output: tool registry.
- Source line at the guide commit: 144.
- Python signature: `ReadTools.registry(self)`.

### `ReadTools.definitions`

- Inputs: node argument.
- Output: retained code or expression.
- Source line at the guide commit: 53.
- Python signature: `ReadTools.definitions(self, args)`.

### `ReadTools.lineage`

- Inputs: node and operation.
- Output: bounded graph result.
- Source line at the guide commit: 57.
- Python signature: `ReadTools.lineage(self, args)`.

### `ReadTools.record_trace`

- Inputs: key and lookup queries.
- Output: record observations across layers.
- Source line at the guide commit: 116.
- Python signature: `ReadTools.record_trace(self, args)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause after ReadTools is constructed in the walkthrough. Evaluate its registry().keys().

   **Expected:** You see only tools supported by the current path. Empty target enums remove unavailable tools.

2. Read definitions and lineage. Compare the called graph operations.

   **Expected:** One fetches retained code; the other traverses or explores graph relationships. Neither proves current totals.

3. Read record_trace and its query arguments. Compare it with run_sql.

   **Expected:** record_trace coordinates key lookups supplied by the model. It does not synthesize a ticket-specific SQL answer.
