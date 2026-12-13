# Shared SQL role finding ? approval required

Not applied. Do not change the shared role or schema owner.

Own-session audits in ordersops and cricket_src show these effective permissions on schema [db_datareader]: ALTER, CONTROL, CREATE SEQUENCE, DELETE, EXECUTE, INSERT, TAKE OWNERSHIP and UPDATE. Native provenance identifies SCHEMA_OWNER, principal db_datareader (DATABASE_ROLE), CONTROL through IMPLICIT_OWNERSHIP. This is not a grant on the application tables. The role is shared, so the owner's stop-before-change instruction applies.

The narrow proposal is to replace only each audited DIA database user's db_datareader membership with a direct database SELECT grant. Keep that user's existing VIEW DEFINITION and all other read grants. Do not alter db_datareader itself, its schema ownership, any group, public, or any other member. Re-audit the exact DIA user before and after, verify its approved SELECT probes, and stop if its native grants differ from the reviewed precondition.

Reviewable statement template, executed only after approval and using the principal name recorded by the native database audit:

```sql
BEGIN TRANSACTION;
GRANT SELECT TO [audited_DIA_database_user];
ALTER ROLE [db_datareader] DROP MEMBER [audited_DIA_database_user];
-- Verify membership removal and retained SELECT in this transaction.
-- Roll back on any failed precondition or read-access check.
COMMIT;
```

The placeholder is not an executable deployment script. The final commands must name each exact native DIA user and database from the audit, with quoted identifiers. Database SELECT may cover selectable functions as well as tables/views; compare that surface with the existing grants before applying it. If it would widen access, use explicit SELECT grants on the previously readable tables/views instead and record how future-table access will be maintained. Do not grant a permission merely to make a check pass.

This proposal does not waive the separate history-table metadata contradiction, unresolved item Execute provenance, missing Dataflow ACL observation, or unfinished legacy-principal audit. No live investigation, data write or DDL test is authorized by it.
