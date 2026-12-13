# Blocking gaps and accepted audit exceptions

The owner approved these readiness rules on 13 December 2026: a required layer cannot be read, a data visual cannot be followed to its source, or a real DIA write right is blocking. Audit hygiene is non-blocking. The ticket validators and declared-filter compiler remain strict.

## Active system-versioned history exceptions

| Database | History table | Active current table | History/current CONTROL | Classification |
| --- | --- | --- | --- | --- |
| ordersops | [app].[stock_movements_round22_history] | [app].[stock_movements_round_two_20261003] | 0 / 0 | Accepted non-blocking exception |
| hn_billing | [app].[charge_history] | [app].[charge] | 0 / 0 | Accepted non-blocking exception |
| hn_billing | [app].[claim_history] | [app].[claim] | 0 / 0 | Accepted non-blocking exception |
| hn_clinical | [app].[encounter_history] | [app].[encounter] | 0 / 0 | Accepted non-blocking exception |
| hn_clinical | [app].[order_line_history] | [app].[order_line] | 0 / 0 | Accepted non-blocking exception |
| hn_clinical | [app].[patient_history] | [app].[patient] | 0 / 0 | Accepted non-blocking exception |

These six INSERT permission-function entries were verified against native sys.tables: history temporal_type=1, linked current temporal_type=2 (SYSTEM_VERSIONING ON). Direct history writes are prohibited while versioning is ON. No GRANT, DENY or versioning setting was changed. Ordinary INSERT on another object, or separate CONTROL/ALTER authority, remains blocking.

## Fabric read-role schema ownership

Each configured Fabric SQL endpoint retains its own READ_ROLE_OWNS_SCHEMA exception, exact schema and native owner in its readiness receipt. A read-role-owned schema alone is governance hygiene, not a DIA write grant; actual effective DIA rights are separately evaluated and remain blocking. A failed bounded read remains blocking.

## Probes and visual coverage

A static native visual with no data binding has no source requirement and is recorded as a non-blocking exception. Data bindings (measures and columns, including slicers) must resolve through the same admitted graph and native route compiler as tickets. Each reached layer must accept a bounded read.

Connectivity probes are explicitly labelled CONNECTIVITY_ONLY. They do not reproduce saved filters, drill-through invocations or a user's current selection and never become ticket evidence. Those reproduction limits are exceptions in the onboarding report; the investigation compiler still refuses an unsupported quantitative scope. No unfiltered value is claimed as a filtered ticket answer.

Sources: [Microsoft temporal security](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal-table-security). Native receipts remain in the private operator directory.
