# Model adapter

[Map](../00-map.md) · [Walkthrough](../01-ticket-walkthrough.md)

Source: [scripts/investigator/adapters/reasoning_anthropic.py](../../../scripts/investigator/adapters/reasoning_anthropic.py).

Builds provider requests and interprets provider responses. Its client sits behind the installed budget and gateway controls.

In the walkthrough a Mock supplies complete(). No provider key or AI credit is needed.

## Key calls

### `Client.complete`

- Inputs: system, messages, tools and limits; model chosen when constructing the client.
- Output: provider response.
- Source line at the guide commit: 136.
- Python signature: `Client.complete(self, *, system, messages, tools, max_tokens=4000, private_summary=False)`.

### `wire_tools`

- Inputs: tool definitions.
- Output: provider wire schemas.
- Source line at the guide commit: 20.
- Python signature: `wire_tools(tools)`.

## Read it with a SQL background

A Python dictionary here is one named record. A list holds several records. A callback is a function supplied by the caller, similar to selecting a procedure implementation at setup time. Read the constructor to see which callbacks this module uses. Follow `return` for output and `raise` for rejection; neither is a database result set by itself.

## Exercises

Use the setup and PYTHONPATH from the walkthrough. Keep scratch experiments outside application source.

1. Read Client.__init__ and Client.complete. Find where the model name enters the client and where body is constructed.

   **Expected:** The model is installed on the client; system, messages, tools and limits form the request.

2. Compare complete with the test nested complete callback.

   **Expected:** They share the required interface, but the test callback returns recorded-shape tool blocks locally.

3. Read the retry/error branches without invoking them.

   **Expected:** Failures are classified and bounded. No retry should be described as proof that an earlier request had no cost.
