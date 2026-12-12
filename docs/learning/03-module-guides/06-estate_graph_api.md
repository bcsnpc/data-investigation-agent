# Lineage access

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/estate_graph_api.py](../../../scripts/investigator/estate_graph_api.py).

Reads the stored graph under an admitted estate and identity. It bounds traversal and distinguishes a known link from a missing link.

The walkthrough replaces this API with a Mock. Follow its configured return values in the test.

## Key calls

### `GraphAPI.intake_catalog`

- Inputs: no extra arguments.
- Output: bounded catalog.
- Source line at the guide commit: 51.
- Python signature: `GraphAPI.intake_catalog(self)`.

### `GraphAPI.path_to_source`

- Inputs: target node ID.
- Output: upstream path.
- Source line at the guide commit: 192.
- Python signature: `GraphAPI.path_to_source(self, visual)`.

### `GraphAPI.definition_of`

- Inputs: node ID.
- Output: retained definition.
- Source line at the guide commit: 241.
- Python signature: `GraphAPI.definition_of(self, node)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Read GraphAPI.path_to_source and calculation_path. Compare the roots and traversal calls.

   **Expected:** Both operate on admitted graph nodes; neither executes a value query.

2. Run the walkthrough with a breakpoint in GraphAPI.path_to_source.

   **Expected:** It does not fire: the test injects a Mock graph with path_to_source.return_value.

3. Inspect graph() from test_round23_intake_queries, then the extra table-node in the walkthrough. List nodes versus edges.

   **Expected:** Nodes represent objects. Edges represent relationships. A node label alone does not establish a value or join result.
