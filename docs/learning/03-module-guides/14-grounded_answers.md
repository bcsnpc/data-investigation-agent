# Answer checks

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/grounded_answers.py](../../../scripts/investigator/grounded_answers.py).

Checks that an answer cites retained support and that its explicit numbers occur in support or reported input. These checks are not a proof that arbitrary causal prose is correct.

At this main commit these are the default consumer checks. Do not invent a separate live AI evaluator for the walkthrough.

## Key calls

### `cited`

- Inputs: finding arguments and case.
- Output: retained native support.
- Source line at the guide commit: 30.
- Python signature: `cited(args, case)`.

### `finding`

- Inputs: draft arguments and case.
- Output: business and technical answer.
- Source line at the guide commit: 75.
- Python signature: `finding(args, case)`.

### `question`

- Inputs: question arguments and case.
- Output: grounded question and options.
- Source line at the guide commit: 237.
- Python signature: `question(args, case)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Pause in cited during the walkthrough and inspect support.

   **Expected:** The query ID resolves to a successful retained native-query record.

2. Pause at the numbers loop in finding. Compare args["numbers"] with the native result and reported input.

   **Expected:** The proposed 7 occurs in retained support. The user-reported input is separately preserved as reported_input.

3. Read the MODEL_OUTPUT_IS_NOT_NATIVE_SUPPORT refusal and the validation_scope in the return value.

   **Expected:** An AI response cannot support itself. The code checks references/literal values; causal interpretation remains independently graded.
