# Shared state

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/shared_state.py](../../../scripts/investigator/shared_state.py).

Stores versioned documents and budget state with transactions. Production uses PostgreSQL; offline tests can use disposable SQLite.

A revision is an optimistic concurrency check, similar to UPDATE ... WHERE version = expected_version.

## Key calls

### `SharedState.offline`

- Inputs: SQLite path.
- Output: offline state instance.
- Source line at the guide commit: 137.
- Python signature: `SharedState.offline(cls, path)`.

### `SharedState.transaction`

- Inputs: optional read-only mode.
- Output: transaction context.
- Source line at the guide commit: 162.
- Python signature: `SharedState.transaction(self, *, _lease_release=False, _read_only=False)`.

### `SharedState.get`

- Inputs: namespace and identity.
- Output: versioned document.
- Source line at the guide commit: 263.
- Python signature: `SharedState.get(self, namespace, identity)`.

### `SharedState.put`

- Inputs: namespace, identity, body and revision.
- Output: saved version or StateConflict.
- Source line at the guide commit: 307.
- Python signature: `SharedState.put(self, namespace, identity, body, *, revision=None)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause in SharedState.put during submit and inspect namespace, identity and revision.

   **Expected:** The case is a versioned document under the guided case namespace, not an unstructured global variable.

2. Run Tests.test_repeated_submission_is_idempotent_but_changed_input_is_not from test_round23_guided_cases.

   **Expected:** The same request key and input return the same case. Changed input under the same key raises StateConflict.

3. Run `python -m unittest discover -s scripts -p test_shared_state.py -v`.

   **Expected:** The suite exercises the existing offline state contracts. It does not authorize changes to production PostgreSQL.
