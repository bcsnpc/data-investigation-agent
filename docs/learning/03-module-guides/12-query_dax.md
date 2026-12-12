# DAX compiler

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/query_dax.py](../../../scripts/investigator/query_dax.py).

Parses the supported read-only DAX subset. It binds model references and applies result limits before native execution.

The SQL walkthrough does not take this branch. Its own unit tests exercise it.

## Key calls

### `compile_query`

- Inputs: DAX, model catalog and bounds.
- Output: compiled DAX and object IDs.
- Source line at the guide commit: 205.
- Python signature: `compile_query(query, assets, *, max_rows=limits.QUERY_ROWS, allow_define=False)`.

### `Parser.parse`

- Inputs: tokens held by the parser.
- Output: parsed expression.
- Source line at the guide commit: 164.
- Python signature: `Parser.parse(self)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Import dax_objects from test_round23_intake_queries and compile_query from investigator.query_dax. Compile `EVALUATE ROW("units", SUM(Activity[units]))`.

   **Expected:** The returned query wraps the table-valued expression in TOPN and records admitted model references.

2. Replace Activity[units] with Activity[missing] and compile again.

   **Expected:** The missing catalog reference is refused before native execution.

3. Put a breakpoint in this compiler and run the SQL walkthrough.

   **Expected:** It does not fire. run_sql and run_dax choose different compiler branches.
