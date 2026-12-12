# Model budget

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/reasoning_budget.py](../../../scripts/investigator/reasoning_budget.py).

Reserves model spend and settles it from recorded usage. Unknown provider completion retains exposure instead of assuming a free call.

The test’s reserve callback is a Mock. Real budget settlement is covered by separate tests.

## Key calls

### `RateCard`

- Inputs: model prices and source.
- Output: rate-card instance.
- Source line at the guide commit: 27.
- Python signature: `RateCard(class; inspect __init__)`.

### `TicketBudget`

- Inputs: installed budget inputs.
- Output: per-ticket budget object.
- Source line at the guide commit: 55.
- Python signature: `TicketBudget(class; inspect __init__)`.

### `ai_step`

- Inputs: role name.
- Output: temporary role context.
- Source line at the guide commit: 15.
- Python signature: `ai_step(name)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Read ai_step. Follow PURPOSE.set and PURPOSE.reset through try/finally.

   **Expected:** The role context is restored even if the enclosed operation raises an exception.

2. Run `python -m unittest discover -s scripts -p test_round23_reasoning.py -v` and inspect its BudgetTests.

   **Expected:** Offline fixtures exercise reservation/settlement and per-ticket boundaries without buying tokens.

3. In the walkthrough inspect the reserve callback passed into Factory.

   **Expected:** It is a Mock. This walkthrough demonstrates a reservation handover, not the real shared-dollar ledger.
