# Optional Python assessment migration

**Release HOLD.** Read-only preflight on the existing DocoDive TiDB staging instance completed on 3 December 2026 PKT. Migration readiness remains blocked. Keep `ASSESSMENT_PILOT_ENABLED` and `ASSESSMENT_PILOT_WRITES_ENABLED` unset or false. The first switch registers the private routes and reader-only Practice link. The second permits POST operations. Rewards remain disabled.

The [database integrity execution plan](README-E3-DATABASE-INTEGRITY.md) is the staged remediation package. Use its versioned runner and approval sequence. The source now guards CHECK and lifecycle dependencies. The read-only observations below remain the staging baseline.

## Observed staging readiness

| Check | Staging result |
| --- | --- |
| Isolation and TLS | The locally documented staging configuration and production configuration share a TiDB Cloud gateway but route to distinct instance prefixes and schemas. Connected to the staging configuration only. Connector/Python 9.7.0 verified the hostname and certificate chain against ISRG Root X1. The client negotiated TLS 1.3 with `TLS_AES_128_GCM_SHA256`. Both application verification flags are unset in the inspected local files. Hosted web and maintenance TLS configuration still need verification. [TiDB instance prefixes](https://docs.pingcap.com/tidbcloud/select-cluster-tier/) |
| Version and schema | TiDB `v8.5.3-serverless`. `users.id` is signed `INT NOT NULL AUTO_INCREMENT`, the complete primary key of an unpartitioned InnoDB base table. Both proposed tables are absent, confirmed through metadata and table-definition lookups. |
| Transactions and foreign keys | Session and global metadata report pessimistic `REPEATABLE-READ` with `foreign_key_checks=ON`. The foreign-key feature is on. Visible foreign keys to `users` include five `CASCADE` and three `SET NULL` actions. The existing unique ownership keys, deletion due/retention indexes and mail queue keys were confirmed. Actual locking, new cascades, query plans and rollback require a disposable write rehearsal. |
| CHECK enforcement | **Blocked.** `tidb_enable_check_constraint=OFF`. The prepared SQL guards foreign-key settings and requires a separate check of this global TiDB setting. Confirm a supported way to enable and verify enforcement on the authorized disposable rehearsal target before applying DDL. No setting was changed. [TiDB CHECK constraints](https://docs.pingcap.com/tidb/stable/constraints/#check) |
| Account deletion | **Blocked.** Of the 74 checked dependency columns across 25 tables, only `review_likes.user_id` and `review_likes.review_id` were missing. `SHOW CREATE TABLE review_likes` confirmed error 1146. The existing lifecycle unconditionally accesses this table before deleting the parent, so the staged path would stop before either pilot cascade. The local test fixture provides the table. Review the intended optional-review schema and decide whether to restore the supported table or handle its verified absence in the lifecycle. Test rollback for real database errors and preserve cleanup wherever the table exists. |
| Recovery | The additive rollback procedure was reviewed. The local staging backup filename alone does not establish a restorable snapshot. Rehearse the approved restore and previous-application compatibility before activation. No data, grants, schema or settings were changed. |

## Read-only target setup

1. Identify the isolated non-production cluster, service tier, SQL hostname, port and exact schema. Confirm separation from production using the endpoint and connection identity. For TiDB Cloud Starter or Essential on a shared regional gateway, verify distinct provider instance prefixes as well as the selected schema. Use schema-only or synthetic data for any later disposable write rehearsal. A generic staging label or local MySQL listener does not establish isolation. [TiDB instance prefixes](https://docs.pingcap.com/tidbcloud/select-cluster-tier/)
2. Provide a short-lived identity restricted to read access on the required metadata and fixture tables, or have the DBA run the checks and return redacted results. No grants, writes or administrative access are needed by the preflight operator. If table visibility is limited, have the DBA confirm absence of the proposed tables. Supply any password through an approved credential channel or interactive prompt. Keep credentials, connection strings, account identifiers and real rows out of the transcript.
3. Connect directly to the verified hostname with a trusted provider or deployment CA and full identity verification. For a MySQL CLI, use `--ssl-mode=VERIFY_IDENTITY --ssl-ca=<trusted-CA-file>` with the explicitly identified hostname, port, schema and read-only user. Record the client verification mode and the session TLS version and cipher. For application verification use the actual connector and pool with the trusted `MYSQL_SSL_CA`, `MYSQL_SSL_VERIFY_CERT=true` and `MYSQL_SSL_VERIFY_IDENTITY=true`. Both verification switches now default true in the prepared code. Check the deployed web and account-maintenance environments separately before activation. [TiDB TLS status](https://docs.pingcap.com/tidb/stable/enable-tls-between-clients-and-servers/) · [TiDB Cloud client TLS](https://docs.pingcap.com/tidbcloud/tidb-cloud-tls-connect-to-dedicated/)

## Read-only target queries

Run only after confirming the connection identity and selected schema. Inspect metadata and settings without querying user records, taking row locks or applying the migration.

```sql
SELECT DATABASE() AS selected_schema, VERSION() AS server_version, TIDB_VERSION() AS tidb_build;
SHOW SESSION STATUS WHERE Variable_name IN ('Ssl_version', 'Ssl_cipher', 'Ssl_server_not_after');
SHOW SESSION VARIABLES WHERE Variable_name IN
    ('tidb_txn_mode', 'transaction_isolation', 'autocommit', 'foreign_key_checks',
     'tidb_constraint_check_in_place_pessimistic', 'innodb_lock_wait_timeout');
SHOW GLOBAL VARIABLES WHERE Variable_name IN
    ('tidb_txn_mode', 'transaction_isolation', 'foreign_key_checks',
     'tidb_enable_foreign_key', 'tidb_enable_check_constraint');

SELECT TABLE_NAME, TABLE_TYPE, ENGINE
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME IN ('users', 'account_security', 'account_deletions', 'lifecycle_mail',
                     'assessment_attempts', 'verified_activity')
ORDER BY TABLE_NAME;
SELECT TABLE_NAME, CONSTRAINT_NAME, UPDATE_RULE, DELETE_RULE
FROM information_schema.REFERENTIAL_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = DATABASE()
  AND UNIQUE_CONSTRAINT_SCHEMA = DATABASE()
  AND REFERENCED_TABLE_NAME = 'users'
ORDER BY TABLE_NAME, CONSTRAINT_NAME;
SHOW CREATE TABLE users;
SHOW CREATE TABLE account_security;
SHOW CREATE TABLE account_deletions;
SHOW CREATE TABLE lifecycle_mail;
SHOW INDEX FROM users;
SHOW INDEX FROM account_security;
SHOW INDEX FROM account_deletions;
SHOW INDEX FROM lifecycle_mail;
```

Compare the observed results with these requirements.

| Area | Readiness check |
| --- | --- |
| Parent and destination schema | `users.id` must be the complete single-column, non-null integer primary key on an eligible base table. Record its exact type and signedness. Check that the parent is unpartitioned and the ID is an ordinary column. Both proposed tables must be absent. If either exists, stop and compare its shape with the expected DDL before planning recovery. [TiDB foreign-key restrictions](https://docs.pingcap.com/tidb/stable/foreign-key/#restrictions) |
| Foreign keys and bounds | Verify the installed release supports `ON DELETE CASCADE` and both relevant connection scopes have `foreign_key_checks` enabled. Check the FK feature switch where exposed. Verify the global `tidb_enable_check_constraint` setting. TiDB introduced `CHECK` in v7.2.0 and documents it as off by default. The prepared SQL checks the FK setting and relies on this preflight for the TiDB-only `CHECK` setting. Treat missing or disabled required enforcement as unresolved. [TiDB CHECK constraints](https://docs.pingcap.com/tidb/stable/constraints/#check) · [TiDB settings](https://docs.pingcap.com/tidb/stable/system-variables/#tidb_enable_check_constraint) |
| Account deletion and indexes | Confirm unique lookups on `account_deletions.request_id`, `account_deletions.user_id` and `account_security.user_id`. Check due and retention indexes, `lifecycle_mail.event_key` uniqueness and the existing account-maintenance schema. Review foreign keys already referencing `users` against the deletion transaction. Assessment and permanent deletion take the deletion-request lock before the user lock. Assessment checks the current security version and uses an owned attempt lock. The existing parent delete is the operation that cascades. Restoration within the grace period keeps the assessment rows. |
| Transactions and later query plans | Record global defaults and observed session settings. The application inherits the server mode for explicit transactions, so a preflight client does not establish web/worker behavior. Confirm the intended pessimistic mode and isolation against the current exact-key locking design. Later, rehearse missing deletion rows, duplicate starts/submissions, rollback and default-off compatibility with the previous application. Confirm indexed owner/replay/event lookups through plans after the tables exist. [TiDB pessimistic transactions](https://docs.pingcap.com/tidb/stable/pessimistic-transaction/) |
| Recovery | Confirm a backup and documented restore destination for the named fixture. Review operator steps and expected shape if one of the two DDL statements succeeds independently. Backup restore, concurrency, cascade behavior, prepared DDL compatibility and constraint enforcement still require a separately authorized disposable rehearsal. |

Keep any absent value, inaccessible definition or incompatible state explicitly open. Record the build, observed types and indexes, TLS evidence, settings, expected DDL and remaining checks. A sanitized DBA transcript is sufficient for static inspection when the exact target and TLS verification evidence are provided.

## Application and readback

This phase requires resolution of the CHECK and deletion blockers and separate authorization for DDL and disposable writes. In a fresh stop-on-error SQL client connected to the approved rehearsal target, select its database and set `@docodive_assessment_target` to its exact name. Execute [20261203_assessment_pilot.sql](20261203_assessment_pilot.sql) in the same connection. Inspect the preflight and both `SHOW CREATE TABLE` results. Confirm the owner, start-replay, open/resume and event indexes and constraints. Both tables must share the parent ID type and have effective cascades from `users(id)`.

DDL commits independently. A partial failure or rerun stops rather than treating existing tables as verified. Keep the feature switches off. Preserve the tables and their readback. Resolve a partial state through a separately reviewed repair with the exact missing DDL. Rehearse concurrent start/save/submit, session revocation and account deletion, failure after the event or cascade, retry readback, identity boundaries, and representative query plans before any activation.

## Rollback and evidence

Disable assessment writes first, then disable the routes and Practice link. Leave the additive tables and FK constraints in place during application rollback. Existing account deletion remains the parent transaction and removes only that reader’s rows; pending or restored deletion does not change the existing grace-period policy. Dropping tables, removing constraints or retaining rows beyond the established policy requires separate approval.

The local rehearsal used a standalone MySQL 8.0.46 instance and disposable `INT` and `BIGINT UNSIGNED` parent schemas. It applied the assessment SQL unchanged. A fixture-only quote correction was needed for the legacy `reads` column in the account bootstrap on MySQL 8. The tracked legacy migration was preserved. The TiDB observations above are read-only. Constraint enforcement, lifecycle behavior, migration and restore still need dedicated TiDB rehearsal.
