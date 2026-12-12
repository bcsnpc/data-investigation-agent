# Engine factory

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/guided_investigator_installation.py](../../../scripts/investigator/guided_investigator_installation.py).

Builds one investigator from the selected target and installed query routes. A factory is simply a callable object that constructs another object.

A layer label and a transport kind are separate fields. The test labels its layer Serving but uses a fixture SOURCE_SQL reader.

## Key calls

### `Factory.target_path`

- Inputs: intake.
- Output: target path.
- Source line at the guide commit: 60.
- Python signature: `Factory.target_path(self, intake)`.

### `Factory.prepare`

- Inputs: route ID and optional nodes.
- Output: prepared route.
- Source line at the guide commit: 45.
- Python signature: `Factory.prepare(self, identity, nodes=None)`.

### `Factory.__call__`

- Inputs: claimed case.
- Output: Investigator or configured cascade.
- Source line at the guide commit: 161.
- Python signature: `Factory.__call__(self, case)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause in Factory.__call__ and inspect the route named gold. Compare kind, label and path_nodes.

   **Expected:** The fixture route uses SOURCE_SQL, label Serving and the admitted table node. These fields have different purposes.

2. Inspect the constructed Queries, ReadTools and Investigator instances.

   **Expected:** They share this case context but have separate jobs: reads, tool menu and model loop.

3. Follow checkpoint_for in the walkthrough test.

   **Expected:** It supplies MemoryCheckpoint. The default SharedStore is not used in this test.
