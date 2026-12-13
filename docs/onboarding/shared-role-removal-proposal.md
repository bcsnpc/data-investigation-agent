# Superseded membership proposal ? do not apply

Withdrawn by the owner on 13 December 2026. Not applied. Preserve every membership. The approved replacement is a dependency-checked ownership change of read-role-owned schemas to dbo, with recorded rollback statements. The remainder of this page is historical proposal detail, not an executable instruction.

Own-session audits in ordersops and cricket_src show these effective permissions on schema [db_datareader]: ALTER, CONTROL, CREATE SEQUENCE, DELETE, EXECUTE, INSERT, TAKE OWNERSHIP and UPDATE. Native provenance identifies SCHEMA_OWNER, principal db_datareader (DATABASE_ROLE), CONTROL through IMPLICIT_OWNERSHIP. This is not a grant on the application tables. The role is shared, so the owner's stop-before-change instruction applies.

The narrow proposal is to replace only these four audited memberships with SELECT on the currently readable user tables and views:

| Database | Native DIA user | Readable tables/views |
| --- | --- | --- |
| ordersops | dia-investigator-round19 | 38 |
| cricket_src | dia-source-reader | 3 |
| hn_billing | dia-investigator-round19 | 14 |
| hn_clinical | dia-investigator-round19 | 23 |

The object list was read under EXECUTE AS USER for each exact native user, then REVERT was performed. No data rows were read and no grant was applied. Exact SQL proposals are retained privately. Both default to ROLLBACK, so they cannot accidentally commit while being reviewed.

Keep each user's existing VIEW DEFINITION and every other read grant. Do not alter db_datareader itself, its schema ownership, any group, public, or any other member. Re-audit the exact DIA user before and after; stop if its native principal binding or grants differ from the reviewed preconditions.

Statement pattern (one GRANT for each previously readable table/view):

```sql
BEGIN TRANSACTION;
GRANT SELECT ON OBJECT::[observed_schema].[observed_table]
    TO [audited_DIA_database_user];
ALTER ROLE [db_datareader] DROP MEMBER [audited_DIA_database_user];
-- Verify all prior SELECT permissions and absence of write rights.
-- Approval and successful checks are required before COMMIT.
ROLLBACK;
```

No database-wide SELECT grant is proposed: it could add access to functions beyond the previous role. Current table/view reads are preserved explicitly. Future tables require a separately authorized SELECT grant during onboarding. The hospital native retry confirmed the same source. All four exact SQL proposals are prepared and unexecuted; the expanded four-membership approval request supersedes the earlier two-membership request.

This proposal does not waive the separate history-table metadata contradiction, unresolved item Execute provenance, missing Dataflow ACL observation, or unfinished legacy-principal audit. No live investigation, data write or DDL test is authorized by it.
