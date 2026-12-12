# Native query adapter

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/adapters/investigative_native.py](../../../scripts/investigator/adapters/investigative_native.py).

Maps an admitted layer to its installed SQL, Fabric or DAX reader. It refuses object IDs outside that route.

The walkthrough injects all three reader ports and sets offline=True. It makes no network query.

## Key calls

### `NativeQueries.__call__`

- Inputs: layer, compiled query and timeout.
- Output: normalized native result.
- Source line at the guide commit: 32.
- Python signature: `NativeQueries.__call__(self, layer, bound, *, timeout_seconds)`.

### `values`

- Inputs: nested native values.
- Output: JSON-safe values preserving decimal text.
- Source line at the guide commit: 14.
- Python signature: `values(value)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause at NativeQueries.__call__ in the walkthrough. Inspect layer, bound["asset_ids"] and route["asset_ids"].

   **Expected:** The requested table ID is within the configured route.

2. Step to self.source(config, request). Inspect request["require_read_only"] and read_only_objects.

   **Expected:** Read-only is true and the request carries the qualified Items object. The injected Mock supplies the result.

3. Read the not-self.offline branch and the default transport imports.

   **Expected:** A real run adds live-window checks and uses installed native readers. offline=True is not a credential bypass.
