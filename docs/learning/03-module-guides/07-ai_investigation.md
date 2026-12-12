# Investigator loop

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/ai_investigation.py](../../../scripts/investigator/ai_investigation.py).

Runs repeated model turns over a checkpointed case. The model requests tools; Python validates, dispatches, records results and decides when execution must stop.

This is the main loop to understand first. At this main commit the default is 15 tool actions and a 900-second deadline; this is source behavior, not a claim about today’s cloud configuration.

## Key calls

### `toolbox`

- Inputs: layers and read tools.
- Output: tool descriptions and JSON schemas.
- Source line at the guide commit: 103.
- Python signature: `toolbox(layers, read_tools, intake=None)`.

### `Investigator.run`

- Inputs: installed instance and optional checkpoint.
- Output: outcome with case and timing.
- Source line at the guide commit: 315.
- Python signature: `Investigator.run(self)`.

### `Investigator.dispatch`

- Inputs: tool name and arguments.
- Output: tool result or validation error.
- Source line at the guide commit: 185.
- Python signature: `Investigator.dispatch(self, name, args)`.

### `Investigator.finish`

- Inputs: current state.
- Output: final outcome and possible handoff.
- Source line at the guide commit: 442.
- Python signature: `Investigator.finish(self)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause at the first model response in Investigator.run. Inspect calls.

   **Expected:** One run_sql tool request contains the SUM query, layer gold and purpose recreate.

2. Pause at the second model response. Inspect evidence_ids in submit_finding.

   **Expected:** It cites the saved query ID selected from QUERY_RESULT; it does not invent a new ID.

3. Inspect self.state just before finish. Compare tools_used and model_calls.

   **Expected:** This fixture uses two model turns and two tool actions. A different ticket may use a different count.
