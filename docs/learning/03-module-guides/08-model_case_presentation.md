# Model-facing case

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/model_case_presentation.py](../../../scripts/investigator/model_case_presentation.py).

Makes long identifiers shorter for the model and restores original identifiers on return. It preserves literal queries, definitions and data fields.

An alias changes an address, not the number or calculation behind it.

## Key calls

### `Presentation.project`

- Inputs: native value.
- Output: model-facing value with aliases.
- Source line at the guide commit: 20.
- Python signature: `Presentation.project(self, value, field=None)`.

### `Presentation.restore`

- Inputs: model-facing value.
- Output: restored identifiers.
- Source line at the guide commit: 36.
- Python signature: `Presentation.restore(self, value, field=None)`.

### `Presentation.complete`

- Inputs: model and request fields.
- Output: restored model response.
- Source line at the guide commit: 77.
- Python signature: `Presentation.complete(self, model, *, system, messages, tools)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Create `Presentation({}, {}, "instructions")` in a scratch Python terminal. Project a dictionary with id equal to 64 repeated "a" characters.

   **Expected:** The opaque ID receives a reversible addr-style alias.

2. Project a value under the key query, then restore the returned tool layer/id fields.

   **Expected:** Literal query text stays literal. Alias restoration applies to the supported identifier fields.

3. Run `python -m unittest discover -s scripts -p test_round23_case_presentation.py -v`.

   **Expected:** The offline tests check reversible representations and preservation of case values.
