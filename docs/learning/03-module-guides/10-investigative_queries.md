# Query lifecycle

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/investigative_queries.py](../../../scripts/investigator/investigative_queries.py).

Validates a model-written query, reserves its read, calls the installed reader and saves the result. It caches successful identical reads within their layer binding.

Inspect text versus executed_text. The validator may add a row bound and qualify identifiers.

## Key calls

### `validate`

- Inputs: query text and layer catalog.
- Output: compiled query.
- Source line at the guide commit: 13.
- Python signature: `validate(text, layer, *, rows=250)`.

### `Queries.run`

- Inputs: layer, text, kind and purpose.
- Output: query record or cached record.
- Source line at the guide commit: 102.
- Python signature: `Queries.run(self, layer_id, text, *, kind, purpose)`.

### `Queries.activate`

- Inputs: known route identities.
- Output: active layers.
- Source line at the guide commit: 96.
- Python signature: `Queries.activate(self, identities)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause after validate in Queries.run. Compare text and bound["query"].

   **Expected:** The executed query is compiled and bounded. It may qualify names and add a limit.

2. Pause at QUERY_RESULT in the walkthrough. Inspect record status, row_count and result.

   **Expected:** The record is SUCCEEDED, has one returned row and contains quantity 7.

3. Run IntakeTests.test_higher_layer_query_cannot_satisfy_lower_layer_read_cache from test_round23_intake_queries.

   **Expected:** Two layers execute separately. Repeating the identical lower-layer read reuses its own evidence.
