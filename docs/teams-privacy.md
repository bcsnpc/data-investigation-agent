# DIA Teams evaluation: data handling

This internal evaluation forwards your ticket text and optional PNG/JPEG to the
same DIA investigation API used by the portal. A live investigation can send
ticket context, metadata and bounded read-only query results to the configured
AI provider. A labelled replay uses a saved result and makes no model call.

The Teams service checks the tenant and user object ID. It stores conversation
references, message IDs and submission state through the portal API so a restart
does not submit your investigation again. Captures, answers and evidence remain
in the existing DIA stores. Adaptive Cards are also retained by Teams under the
tenant's policies. Uninstalling the app does not delete investigation evidence.

The evaluation estates contain synthetic practice data. Do not submit real
patient information, passwords or API keys. Access or removal questions:
[admin@skynwhy.com](mailto:admin@skynwhy.com).

## Evaluation use

This package is for the allow-listed internal evaluator. Answers need review;
the agent reads data and does not repair estate data. Live submissions use the
existing request and AI budget limits. Replay is explicitly labelled. This note
describes operation and is not a new service agreement.
