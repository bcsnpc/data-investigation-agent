# Live access guard

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/live_gateway.py](../../../scripts/investigator/live_gateway.py).

Checks allowed identities, endpoints and resources at the network boundary. A valid SELECT still needs an admitted connection and identity.

The offline walkthrough does not prove live grants, firewalls or tenant permissions.

## Key calls

### `Gateway.check_live`

- Inputs: current configured policy.
- Output: pass or GatewayDenied.
- Source line at the guide commit: 169.
- Python signature: `Gateway.check_live(self)`.

### `authorize_sql_payload`

- Inputs: SQL request payload.
- Output: admitted payload or rejection.
- Source line at the guide commit: 459.
- Python signature: `authorize_sql_payload(payload)`.

### `model_request`

- Inputs: model request arguments.
- Output: governed model request.
- Source line at the guide commit: 455.
- Python signature: `model_request(request)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Read GatewayDenied and a SQL authorization branch. Identify identity, endpoint and object checks.

   **Expected:** A syntactically valid query can still be denied at the connection/policy boundary.

2. Run `python -m unittest discover -s scripts -p test_live_gateway.py -v`.

   **Expected:** The tests exercise allowed and denied policy cases with controlled fixtures.

3. Run the walkthrough with a breakpoint in the real transport authorization path.

   **Expected:** No live connection is attempted; native readers are injected fixtures. Passing this test does not verify cloud grants.
