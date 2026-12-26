# Ticket filters and checked lineage

Ticket scope is compiled from the selected report, page, visual and retained
model definition. It does not discover a new schema during an investigation.

| Intake shape | Compilation |
| --- | --- |
| Single scalar | Typed `TREATAS` predicate |
| List | Typed `TREATAS` set; empty sets stay empty |
| Between (`value: {between: [lower, upper]}` or `{from, to}`) | Both bounds included |
| `details.date_range` | Bound page date field; both calendar dates included |
| Relative (`value: {relative_date: {anchor, unit, count, direction}}`) | Saved-anchor rolling window, including the anchor; day/week/month/year and past/future |
| Filters on several columns | Conjunction; none are dropped |
| Several predicates on one column | Intersection, including ranges and lists |

Date ranges include the whole final calendar day. Native timestamps use an
exclusive upper bound at the following midnight. Text date bindings use
`DATEVALUE` before the same comparison. Invalid dates, reversed ranges and
unknown shapes fail closed. A relative phrase without a saved anchor, an
approximate date without exact bounds, or multiple possible date bindings
requires clarification. DIA does not choose a date column by table order.

The compact lineage strip keeps checked layers even when their evidence has
several rows. It labels these as evidence rows instead of inventing a total.
Missing lineage edges remain unknown. Scope proofs compare nested choices by
content. A different filter or target still cannot be labelled confirmed.

The encrypted recorded fixture includes the original dated intake and the
original multi-layer result. The practice regression exercises real worker
setup and stops at the investigator constructor. No model or native query port
may execute. The rendering regression uses the original saved projection.

Run `python -m pytest -q scripts/test_ticket_scope_shapes.py
scripts/test_captured_scope_lineage.py scripts/test_ticket_setup_cache.py` with
the existing private fixture key supplied to the process environment. The CI
image gate requires that key and executes these tests without network access.

For code-only requalification, `onboard_estate.py --setup-schema-cache PATH`
can reuse a fresh schema from an earlier setup receipt. It checks the original
age, graph, reader and route bindings and preserves the original observation
time. It does not reuse access results or bypass new-engine qualification.
Permission audits and current native SELECT guards still run. This differs
from `--setup-readiness-cache`, which requires the identical engine as well.
