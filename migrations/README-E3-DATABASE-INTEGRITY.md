# E3 database integrity staging execution plan

**RELEASE HOLD. Current scope is a read-only recovery-point check on `docodive-staging` only. The full restore gate remains open.**

## Next action: staging-only recovery-point check

1. Use the next eligible successful snapshot from the existing `docodive-staging` instance. Record the provider-verified recovery timestamp in UTC, source instance and available backup-encryption evidence. Verify the staging connection's TLS certificate, hostname and routing before issuing queries.
2. While the exact recovery timestamp is readable, collect counts and content fingerprints for all 40 base tables using read-only historical queries pinned to that single timestamp. Confirm the recovery point with the same anchor query before and after the scan. Keep credentials and raw rows out of the evidence.
3. If the exact timestamp is no longer readable, or the scan cannot verify all 40 tables at that point, mark the comparison **UNVERIFIED** and stop. Never substitute current staging data or a different recovery timestamp. A complete staging-only check establishes the source baseline. The full restore gate stays open.

Do not create any instance, free or paid, or connect to, use or modify any `docodive-staging-restore*` instance. Do not access production, pause staging, overwrite data or run migrations. The prior restore and migration plans below remain for reference and are suspended under the current scope.

## 6 December 2026 staging read-only recheck

The owner reported a successful automatic backup displayed at `2026-12-05 18:01:00 UTC`, with listed expiry `2026-12-06 18:01:00 UTC`. The staging connection independently passed routing and verified TLS checks. At `2026-12-06 15:04:29 UTC`, the read-only historical anchor rejected that exact timestamp with TiDB error `9006`, before the listed backup expiry. The provider's displayed time could not be verified as the logical recovery point. **UNVERIFIED, zero of 40 tables scanned.** The backup listing lifetime and historical SQL readability are separate. The full restore gate remains open. [TiDB historical reads](https://docs.pingcap.com/tidbcloud/read-historical-data/)

Fresh metadata on the same staging target showed CHECK enforcement off and `review_likes`, `assessment_attempts` and `verified_activity` absent. Schema-dependent workflows must block publication. The previous reader and staff work, all gated defaults and the scoped read-only procedure above remain in force.

## Recovery-point follow-up on 5 December 2026 PKT

The signed-in TiDB Cloud console showed one successful snapshot for `docodive-staging` at **2026-12-04 18:00:14 UTC**, expiring **2026-12-05 18:00:14 UTC**. The first authenticated source probe was pinned to that displayed UTC time and returned 38 daily activity rows, including the recorded 3 December staging activity. The corresponding probe for the 2 December recovery point returned 36 daily activity rows and matched the old restore's latest activity. This verifies the narrow activity evidence only. PingCAP documents default managed backup encryption at rest. The console did not show a per-snapshot key or a finer-grained recovery identifier. [Managed backup encryption](https://docs.pingcap.com/tidbcloud/tidb-cloud-faq/?plan=essential)

The restore preview showed all five free MySQL Starter slots in use. The owner declined the proposed sixth, paid AWS Singapore instance. The restore form was left unsubmitted. No replacement was created, no worker was started, no staging writes were paused and no environment or database setting changed. The TLS certificate and hostname were reconfirmed for staging and the existing isolated clone. Fresh TLS, routing and schema checks for a replacement remain pending.

The previous cross-time differences establish drift from later staging. They do not establish a restore integrity failure at the 2 December cutoff. The follow-up investigated each difference without editing rows:

| Table | Recovery-point finding |
| --- | --- |
| `activity_daily` | The initial narrow historical check matched the old restore's 36 rows and latest timestamp. Staging recorded two rows with activity after the old cutoff. The newer candidate's initial anchor was 38. |
| `user_streaks` | One staging row recorded a login date after the old cutoff. Full historical content remains unverified. |
| `documents` | Available create, approval and download-trickle timestamps had no post-cutoff indicators. They do not track every possible update. The historical differences remain unclassified. |
| `users` | Available creation and username-change timestamps had no post-cutoff indicators. They do not track every possible update. The historical differences remain unclassified. |

The first full historical attempt returned an activity count at the old cutoff that contradicted the separate historical anchor. Both its comparison and its locally sealed candidate manifest are unusable. Stricter pinned reads returned TiDB errors 9006 and 8055, and the final transaction retry rejected both dates with error 9006. No new 40-table restore reconciliation passed. Do not use the earlier candidate manifest or substitute live data for an unavailable historical source. [TiDB read history](https://docs.pingcap.com/tidbcloud/read-historical-data/) · [TiDB error codes](https://docs.pingcap.com/tidb/stable/error-codes/)

## Restore verification on 5 December 2026 PKT

The owner reported a successful automatic snapshot at `2026-12-02 18:00:15 UTC` and an active isolated restore. Local configuration and two authenticated TLS 1.3 connections confirmed distinct staging and restore instance routing and the expected schema. No production connection was made. PingCAP documents default encryption at rest for database and backup data. The snapshot status and timestamp are owner-provided console evidence, and no per-snapshot key metadata was inspected. [TiDB Cloud encryption](https://docs.pingcap.com/tidbcloud/tidb-cloud-faq/?plan=essential)

All eight metadata comparisons matched, covering tables, columns, indexes, constraints, foreign-key columns and rules, CHECK definitions and views. A common read-only cut at `2026-12-05 16:13:04.914988 UTC` compared exact counts and deterministic full-row fingerprints for 40 base tables. No table exceeded the scan bound, and no raw rows or row fingerprints were retained in the evidence. Four tables differed.

| Table | Staging rows | Restore rows |
| --- | ---: | ---: |
| `activity_daily` | 38 | 36 |
| `documents` | 330 | 330 |
| `user_streaks` | 7 | 7 |
| `users` | 3 | 3 |

Staging's recorded activity reached `2026-12-03 15:55:21.795354 UTC`, after the reported backup cutoff. The latest recorded activity on the restored copy was `2026-11-21 19:32:41.824343 UTC`. This comparison observed later staging drift and left integrity at the restore's original recovery point unverified. No workers or applications were attached to the restore by this verification, and no settings, schema, records, email or storage objects were changed. No migration or synthetic write test ran.

## Staging execution checkpoint

- The authorized staging schema and distinct TiDB instance prefix were reconfirmed against the local staging and production configuration. The production credential was not used to connect. The first attempt timed out with connector error 3024. A bounded retry passed full certificate and hostname verification over TLS 1.3.
- TiDB still reports `v8.5.3-serverless`, `tidb_enable_check_constraint=OFF`, enabled foreign keys and pessimistic `REPEATABLE-READ`. Both parent `id` fields are signed `INT` and marked as primary-key columns. No non-system CHECK constraints were visible to the staging account. Metadata still shows none of the three proposed tables.
- PingCAP does not offer on-demand manual provider backups for TiDB Cloud Starter or Essential on v8.5.3 or earlier. The provider supports restoring eligible automatic snapshots to a new instance. No encrypted snapshot or separately identified restore destination was verified. The existing old local SQL dump was not opened or used. [TiDB backup and restore by tier](https://docs.pingcap.com/tidbcloud/backup-and-restore-serverless/)
- Before resuming, verify an eligible encrypted automatic staging snapshot and agree that it satisfies the backup safeguard, or agree on another encrypted backup method. Identify the isolated restore destination and verify the restore with jobs, writes, real mail and storage integrations off. Confirm the staging worker and write controls before any subsequent migration. No worker was paused, global setting changed, migration applied or staging write test attempted in this checkpoint. The provider's acceptance of the CHECK change has yet to be tested.

## Scope and evidence

The existing verified TiDB Cloud staging instance is the backup source and the only target for settings and migrations. The restore must go to a separately identified isolated instance. The staging instance's distinct prefix and exact schema were confirmed from the ignored local staging configuration. It reports `v8.5.3-serverless`, signed `INT` for `users.id`, pessimistic repeatable-read transactions and enabled foreign keys. The three proposed tables are absent. The review-like migration derives the exact `reviews.id` and `users.id` types from the selected schema at execution. Repeat the metadata and TLS preflight before any change.

The public like route still writes `review_likes` and account maintenance uses it to remove both a departing reader's votes and votes on that reader's reviews. Repository history contains the feature references and fixture definitions. No tracked creation migration was found. The new additive migration restores this supported dependency without importing historical votes. It preserves compatible existing rows on rerun and stops on incompatible metadata. Votes use a unique voter/review key, a review-led lookup and two ownership cascades. The feature continues to toggle only the authenticated reader's vote on eligible reviews. Votes and counts update together in a transaction. Account erasure adjusts affected counts and deletes only the relevant likes.

## Previous approval and ordered execution (suspended)

1. Confirm the staging endpoint, schema, migration identities, maintenance window and replica/restore policy. Take an encrypted provider backup and verify restoration to a separately approved isolated destination with all workers, jobs, storage mutations and real mail disabled. Capture the current release artifact, schema/index definitions, statement-log state and existing counters. Retain the backup under the approved policy.
2. Keep assessment, rewards and PDF metadata disabled. Pause the staging account-maintenance schedule and vote writes for the change window. Use only the approved staging environment file and an identity with scoped DDL privileges. Require TLS using the provider CA, certificate verification and hostname verification. The app and account maintenance share the hardened connection path. The application identity does not need global configuration or DDL privileges.
3. Recheck that CHECK is off and capture existing CHECK definitions before changing the staging instance. On a tier where the provider permits it, TiDB requires `SUPER` or `SYSTEM_VARIABLES_ADMIN` for a global change. The redacted staging grant inspection found `SUPER`; it does not prove the hosted tier accepts the change. The setting is persistent and instance-wide across its schemas. It can affect existing workloads using CHECK. Once approved, the DBA runs:

   ```sql
   SHOW GLOBAL VARIABLES LIKE 'tidb_enable_check_constraint';
   SET GLOBAL tidb_enable_check_constraint = ON;
   SHOW GLOBAL VARIABLES LIKE 'tidb_enable_check_constraint';
   ```

   Reconnect through the application TLS configuration and read it again. If the provider rejects the setting or enforcement tests fail, stop the assessment portion. Do not try broader grants or disable rules. [TiDB CHECK setting](https://docs.pingcap.com/tidbcloud/system-variables/#tidb_enable_check_constraint) · [TiDB global privileges](https://docs.pingcap.com/tidbcloud/privilege-management/#set-global)
4. Use the named migration runner, with an explicit environment file and the exact already-approved schema. Execute one package at a time. The runner records the whole migration fingerprint only after metadata readback. An existing incompatible review-like table, unexpected schema or partial assessment DDL is a stop condition.

   ```powershell
   python scripts/run_all.py --migration review-likes --env <approved-staging-env> --expected-database <approved-staging-schema>
   python scripts/run_all.py --check review-likes --env <approved-staging-env> --expected-database <approved-staging-schema>
   python scripts/run_all.py --migration assessment --env <approved-staging-env> --expected-database <approved-staging-schema>
   python scripts/run_all.py --check assessment --env <approved-staging-env> --expected-database <approved-staging-schema>
   ```

   Assessment additionally refuses to create tables on TiDB when CHECK is off. Use the original migration file on its first assessment application. If a previous attempt created only one table, preserve both the actual schema and evidence. Review a precise forward repair with separate approval. The historical aggregate runner is outside this execution plan.
5. Rehearse only on approved synthetic accounts and reviews. Verify denied/ineligible and missing-parent votes, uniqueness and concurrent counts, duplicate assessment starts/submits, stale forms, rollback and uncertain-response replay. Submit direct database writes at the three byte maxima and immediately above them. Also verify empty payloads and both mismatched result/timestamp cases are rejected. Exercise permanent account deletion through the approved lifecycle on disposable records, including an injected failure after the parent operation, preservation of other readers' data and safe retry. Verify old and new applications against the additive schema with assessment flags off. Record the actual checks, lock behavior, TLS outcome and restore timing. The local MySQL rehearsal is supporting evidence, and staging results remain pending.

## Rollback

On failure disable assessment writes and then access, keep the maintenance pause if erasure is unsafe, restore the previous compatible app/configuration, and preserve the additive tables and all rows. DDL commits independently. A failed verification receives no successful migration-version entry. Restore the previous CHECK setting only with DBA approval after confirming no active workflow or table relies on it. Do not drop tables, remove cascades, force old credentials to connect, or restore over an active database. Restore into the approved isolated destination and reconcile before any cutover. Keep the release on HOLD.

## Alternative if the provider prohibits CHECK

Prefer a provider-supported isolated TiDB target with the native CHECK capability. If the existing tier cannot enable it, propose a separate schema revision for approval. Store each required payload as a mandatory one-byte binary head plus a bounded binary tail of 8,191 bytes for snapshot/result or 1,023 bytes for answers. Non-null columns and physical byte limits enforce length independently of the feature switch. Strict write sessions prevent silent truncation. Preserve JSON validation in the application. Put the result and non-null submission timestamp in a separate one-to-one row keyed by attempt ID. Its presence defines submission, and its foreign key cascades on attempt deletion. Persist the result row and verified event atomically, retain owner checks, and verify hard-delete cascades through the attempt. This alternative requires reviewed DDL, access/retention and concurrency tests, and a separate change approval. It has neither been implemented nor applied.
