# Read-role schema ownership correction

Observed and changed on 13 December 2026. This corrects permissions, not estate data. No ticket or AI call was run.

## Complete affected-schema and membership inventory

Native system metadata in each of the four approved databases showed nine role-owned compatibility schemas. Exactly one was owned by a read role: [db_datareader], owned by the fixed database role db_datareader. All four were empty: no objects, user-defined types or XML schema collections. No custom SELECT-capable role owned a schema. The table lists every direct or transitive member of these read roles; all were direct memberships.

| Database | Schema | Owner change | Role member | Readable tables/views before / after |
| --- | --- | --- | --- | --- |
| ordersops | db_datareader | db_datareader -> dbo | dia-investigator-round19 | 38 -> 38 |
| cricket_src | db_datareader | db_datareader -> dbo | cricket-ingestion | 3 -> 3 |
| cricket_src | db_datareader | db_datareader -> dbo | dia-source-reader | 3 -> 3 |
| hn_billing | db_datareader | db_datareader -> dbo | dia-investigator-round19 | 14 -> 14 |
| hn_clinical | db_datareader | db_datareader -> dbo | dia-investigator-round19 | 23 -> 23 |

The DIA members are dia-investigator-round19 and dia-source-reader. The only non-DIA member is cricket-ingestion. Its native SQL SID matches the configured ingestion application, and the saved Fabric SQL connection uses that service principal. The deployed pl_cricket_daily definition has three AzureSqlSource SELECT operations over src.match_document, src.person_register and src.load_batch. Their sinks are Fabric lakehouse tables. There is no source-side write or pre/post-copy script. The source loader uses the existing setup owner and writes src, not the empty compatibility schema. Therefore no loader needed an additional SQL write grant.

Other roles, members and schema owners were inventoried and left unchanged. The legacy orderops_investigator user is not a db_datareader member and has no ownership-derived authority on this schema. No unrelated user, shared role or public permission changed.

## Transactional change and rollback

One SERIALIZABLE transaction per database; no cross-database transaction was claimed. Each transaction asserted the reviewed owner, empty schema, no explicit grants on the schema and unchanged member list. It snapshotted all explicit grants, memberships, objects and schema owners, plus each affected member's readable user-table/view set under EXECUTE AS USER with REVERT. It changed only the target schema owner, compared those snapshots, checked all reads unchanged and checked the affected members had no non-read permission on that schema. Only then did it commit. All four committed successfully.

Executed once in each named database:

```sql
BEGIN TRANSACTION;
ALTER AUTHORIZATION ON SCHEMA::[db_datareader] TO dbo;
-- Before/after assertions succeeded before COMMIT.
COMMIT;
```

Rollback was recorded privately **before** the changes, with a separate database context for each of ordersops, cricket_src, hn_billing and hn_clinical. The statement below restores its previous owner; it was not executed:

```sql
BEGIN TRANSACTION;
ALTER AUTHORIZATION ON SCHEMA::[db_datareader] TO [db_datareader];
COMMIT;
```

Ownership transfer can drop permissions on the transferred schema or contained objects. These schemas had neither contained objects nor explicit schema grants; the transaction additionally proved all explicit permissions unchanged. See Microsoft's ALTER AUTHORIZATION documentation: https://learn.microsoft.com/en-us/sql/t-sql/statements/alter-authorization-transact-sql .

Private receipts: schema-owner-rollback.sql, schema-owner-change-receipt.json, read-role-schema-inventory.json and cricket-ingestion-dependency-proof.json in the existing onboarding operator directory. Receipts contain security metadata, not credentials or estate data rows.

## Fresh onboarding access results

Code-only worker executions used the current branch through the existing permission hook, without model routes. No worker job definition or portal revision changed.

- Practice: job-dia-worker-d9f7rjy; corrected ordersops schema finding gone. The existing temporal-history INSERT metadata finding remains. Fourteen Fabric SQL endpoints have global READ_ROLE_OWNS_SCHEMA findings.
- Hospital: job-dia-worker-f0z7hil; corrected source schema findings gone. Five temporal-history INSERT metadata findings remain with unverified grant provenance, including existing clinical DENYs. hn_raw and hn_dw also have global READ_ROLE_OWNS_SCHEMA findings.
- Cricket: job-dia-worker-5iam0rm; cricket_src reports NO_WRITE_RIGHTS_FOUND. The three Fabric SQL layers have global READ_ROLE_OWNS_SCHEMA findings.

All nineteen flagged Fabric SQL endpoints report zero effective non-read permissions for the current DIA session, and db_datareader is absent from its token. The global rule deliberately examines schema owners even when DIA is not a member. Its native source is ROLE_SCHEMA_OWNER / DATABASE_ROLE / CONTROL / IMPLICIT_OWNERSHIP. A warning about a role's schema ownership must not be described as proof the current identity has that role. Existing actual effective-right findings remain separately recorded. Truncated or missing metadata fails closed.

The audit has not established a clean all-estate access result. No guard was weakened, no DENY removed, no system versioning disabled and no DML capability probe was run. Ownership changes outside the four approved databases have not been made.

## Loader and pipeline verification

All four existing ingestion pipelines completed successfully after the ownership change. Every recorded activity succeeded. Times below are UTC on 13 December 2026. No pipeline definition, connection, schedule or source data was edited by the permission correction. The existing pipelines performed their normal ingestion/accounting operations.

| Existing pipeline | Start UTC | End UTC | Minutes | Activities succeeded | Native result |
| --- | --- | --- | --- | --- | --- |
| round_two_application_load_audited_20261003 | 15:40:36 | 15:42:14 | 1.64 | 2 / 2 | Completed |
| pl_clinical | 15:40:38 | 16:02:43 | 22.09 | 80 / 80 | Completed |
| pl_billing | 15:40:40 | 15:53:44 | 13.07 | 48 / 48 | Completed |
| pl_cricket_daily | 15:38:00 | 15:51:20 | 13.33 | 7 / 7 | Completed |

Native job and activity receipts are retained in post-owner-runtime-verification.json and post-owner-activity-status.json. These checks used existing connections and identities, not a replacement owner connection. The application-load pipeline includes its normal CopyJob invocation and accounting activity. No setup/reset loader or app simulator was rerun; none was a non-DIA member of an affected read role. Their existing grants and application/source schema ownership are unchanged.

Runtime success confirms the existing ingestion paths still work. It does not waive the independent access/scan/traversal findings or establish a ready estate.

## Future estates

The access stage now flags any schema owned by the built-in db_datareader role or a role with native SELECT grants, including inherited membership. It follows native role hierarchy, not role-name keywords or a built-in estate list. Tests cover global detection without DIA membership, inherited reads, clearing the finding after re-ownership and avoiding suggestive-name false positives.

Standing scanner Contributor assignments on dia-billing and dia-sample-estate remain unchanged as requested. The full standing-role list and the unimplemented read-only definition-collection proposal remain in permission-audit.md.
