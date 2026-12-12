# Case lifecycle

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/guided_cases.py](../../../scripts/investigator/guided_cases.py).

Saves a submitted case and claims it before execution. Repeated submissions and competing workers are controlled by revisions in shared storage.

Follow QUEUED, RUNNING and ANSWERED in the walkthrough.

## Key calls

### `Cases.submit`

- Inputs: request_key and intake.
- Output: saved QUEUED case or question.
- Source line at the guide commit: 23.
- Python signature: `Cases.submit(self, body)`.

### `Cases.run`

- Inputs: case ID.
- Output: finished case with outcome.
- Source line at the guide commit: 75.
- Python signature: `Cases.run(self, identity)`.

### `Cases.poll`

- Inputs: case ID.
- Output: copy of the saved case.
- Source line at the guide commit: 69.
- Python signature: `Cases.poll(self, identity)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause after `saved=cases.submit(...)` in the walkthrough. Inspect saved["status"].

   **Expected:** The case is QUEUED. Its engine has not yet run.

2. Pause in Cases.run before and after the revision-checked put.

   **Expected:** The stored case moves to RUNNING only after a successful claim.

3. Run Tests.test_submit_poll_then_installed_worker_runs_once from test_round23_guided_cases.

   **Expected:** Calling run again does not execute the installed engine twice.
