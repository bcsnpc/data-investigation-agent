# Text intake

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/guided_text_resolver.py](../../../scripts/investigator/guided_text_resolver.py).

Turns a user’s words into a proposed structured request. Code checks that the proposed report, filters and figures came from the user or known catalog.

The walkthrough starts with a structured form, so it skips this text-to-fields phase.

## Key calls

### `Resolver.resolve`

- Inputs: ticket text.
- Output: checked proposal or question.
- Source line at the guide commit: 135.
- Python signature: `Resolver.resolve(self, text)`.

### `Resolver.check`

- Inputs: text, proposed fields and provenance.
- Output: validated intake mapping.
- Source line at the guide commit: 95.
- Python signature: `Resolver.check(self, text, args)`.

### `Resolver.lookup`

- Inputs: catalog lookup arguments.
- Output: bounded candidates.
- Source line at the guide commit: 73.
- Python signature: `Resolver.lookup(self, args)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. In a Python terminal with PYTHONPATH set, construct `Resolver(catalog=Catalog(graph()), model=None, record=lambda event: None)` using Catalog from guided_intake and graph from test_round23_intake_queries. Call `resolve("")`.

   **Expected:** The result is NEEDS_INPUT with code TICKET_TEXT_REQUIRED. No model object is needed for this empty-input branch.

2. Open `resolve` and inspect `extraction_tools`, `stable_instructions` and `messages`. List what comes from the catalog and what comes from the ticket.

   **Expected:** The stable section holds retained metadata; the changing message holds ticket tokens and candidate matches.

3. Run `python -m unittest discover -s scripts -p test_round23_text_resolver.py -v` and read one rejection test.

   **Expected:** The offline tests check structured extraction and provenance. They do not require a real provider.
