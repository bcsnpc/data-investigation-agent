# Record and replay

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/process_tape.py](../../../scripts/investigator/process_tape.py).

Records external effects and controlled values for exact replay. Replay validates the expected sequence rather than calling the real services again.

The walkthrough is a synthetic offline test, not a replay of a sealed capture.

## Key calls

### `Tape`

- Inputs: recording path and optional bootstrap.
- Output: record or replay object.
- Source line at the guide commit: 98.
- Python signature: `Tape(class; inspect __init__)`.

### `active`

- Inputs: tape.
- Output: temporary active tape context.
- Source line at the guide commit: 444.
- Python signature: `active(tape)`.

### `bounded_call`

- Inputs: operation fields and callable.
- Output: recorded or replayed result.
- Source line at the guide commit: 482.
- Python signature: `bounded_call(name, request, producer)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Read Tape.__init__ and compare creating a recording with opening an existing path.

   **Expected:** Record and replay use the same event contract but take different paths for external effects.

2. Run `python -m unittest discover -s scripts -p test_process_tape.py -v`.

   **Expected:** The existing tests compare deterministic tape behavior and reject invalid sequences.

3. Compare that test with the walkthrough.

   **Expected:** The walkthrough injects two prepared model responses; it is not an exact replay and does not cover the tape boundary.
