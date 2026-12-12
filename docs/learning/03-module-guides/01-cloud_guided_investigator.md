# Cloud composition

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/cloud_guided_investigator.py](../../../scripts/cloud_guided_investigator.py).

Builds the production investigation from approved configuration and installed readers. It wires services together; it is not the model’s reasoning loop.

This entry point needs live installation state. Do not run it as the first exercise.

## Key calls

### `specification`

- Inputs: runner options.
- Output: validated runner specification.
- Source line at the guide commit: 27.
- Python signature: `specification(options)`.

### `execute`

- Inputs: plan and runtime context.
- Output: timed outcome.
- Source line at the guide commit: 52.
- Python signature: `execute(plan, context)`.

### `run`

- Inputs: plan and runtime context.
- Output: composed investigation outcome.
- Source line at the guide commit: 61.
- Python signature: `run(plan, context)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Open `run` and follow `specification`, `load`, `configured_state` and the `Factory` import. Draw a line around configuration assembly before any investigation starts.

   **Expected:** You find separate installation, graph, state and model dependencies. A ticket cannot select an arbitrary Python module.

2. Find `GUIDED_SHARED_STATE_REQUIRED` and the `PRIVACY_PROJECTED` rejection. Explain each condition in one sentence.

   **Expected:** The live entry point requires shared PostgreSQL state and refuses an uninstalled recording mode.

3. Set a breakpoint in this module and run the offline walkthrough.

   **Expected:** It does not stop here. The test constructs Cases and Factory directly; it does not start a cloud job.
