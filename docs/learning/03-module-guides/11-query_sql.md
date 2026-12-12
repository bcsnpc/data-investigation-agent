# SQL compiler

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/query_sql.py](../../../scripts/investigator/query_sql.py).

Parses SQL into a syntax tree and binds it to allowed objects. It rejects unsupported syntax and writes before a reader can execute anything.

Knowing SQL helps here. The extra work is proving which object each name refers to and bounding the read.

## Key calls

### `compile_query`

- Inputs: SQL, object catalog and bounds.
- Output: compiled SELECT and object IDs.
- Source line at the guide commit: 124.
- Python signature: `compile_query(query, objects, *, max_rows=limits.QUERY_ROWS, allow_views=False, allow_computed=False, allow_set_operations=False, allow_temporal_all=False, allow_convert=False, max_joins=MAX_JOINS, max_selects=MAX_SELECTS, literal_limit=200)`.

### `compiled_identity`

- Inputs: compiled read details.
- Output: stable read identity.
- Source line at the guide commit: 79.
- Python signature: `compiled_identity(qualified)`.

### `QueryRejection`

- Inputs: message and feedback.
- Output: typed rejection.
- Source line at the guide commit: 20.
- Python signature: `QueryRejection(class; inspect __init__)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. In a Python terminal import sql_objects from test_round23_intake_queries and compile_query from investigator.query_sql. Compile `SELECT SUM(quantity) AS quantity FROM dbo.Items`.

   **Expected:** The result contains bounded SQL and asset_ids containing table.

2. Compile `SELECT quantity FROM dbo.Unknown` against the same sql_objects().

   **Expected:** Compilation refuses an object not present in the admitted catalog; no transport is called.

3. Compile `DELETE FROM dbo.Items` against that catalog.

   **Expected:** The compiler rejects the write. A read-only query parser is not a general SQL execution client.
