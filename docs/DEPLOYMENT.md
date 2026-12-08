# Deployment and rollback

## Proposed assessment and event rollout

After G1–G3 and E1/E2, require separate authorization for staging, DDL and deployment. Sequence privacy and role review, verified backup and isolated restore, additive reversible schema on disposable data, old/new compatibility tests, dark reads, synthetic writes, monitored outbox/reducer drain, and separately approved exposure. Keep distinct assessment, verified outcomes, reward, projection and delivery flags off until each source is verified. Stop rollout on assignment/scoring drift, denied-path regressions, cursor/lock failures, duplicate outcomes, stale public opt-out or either restore failure. Metadata defaults and all six blockers remain unchanged. No live backfill by default.

E3 read-only preflight verified the existing, separate TiDB staging instance. Its CHECK setting is off and the existing permanent-deletion flow depends on the absent `review_likes` table. Resolve both blockers before seeking approval for a disposable TiDB migration and rollback rehearsal. Keep assessment routes, writes and rewards off. The probe verified its TLS connection independently. Hosted web and account-maintenance TLS still need direct verification. [Staging readiness record](../migrations/README-ASSESSMENT-PILOT.md#observed-staging-readiness)

## Source-verified setup

The database connector now requires TLS certificate and hostname verification by default. Keep both verification settings true, use the certificate hostname and set `MYSQL_SSL_CA` to the trusted provider bundle when different from the bundled ISRG Root X1. Explicit insecure configuration or unreadable CA stops the connection. `DB_ALLOW_INSECURE_LOOPBACK=true` is reserved for isolated localhost fixtures. Flask requests, the account-maintenance job, the migration runner and the legacy CSV uploader share this policy. Verify the deployed configuration in both web and maintenance processes. [Database integrity execution plan](../migrations/README-E3-DATABASE-INTEGRITY.md)

`procfile` declares `gunicorn app:app`. `requirements.txt` is the pinned dependency manifest. The Flask source exposes `/healthz` and `/healthhz` as process checks. Expect separate checks for app workflows and dependency access before a release. The repository README references Render historically. The current hosted topology and provider settings are unverified.

Map variables by **name only** from source during staging review. Relevant categories include `FLASK_SECRET_KEY` for application sessions, `DB_HOST` and its database credentials, the MySQL TLS verification flags, R2 endpoint/keys/bucket selection, Brevo/mail configuration and `PUBLIC_SITE_URL` for the public canonical origin. Keep the local fixture separate from any hosted environment and prevent provider writes from local verification.

## Password recovery configuration and staging checks

- Set `PUBLIC_SITE_URL` to the approved public HTTPS origin that serves the reset page without a host redirect. It must include the scheme and host, with no credentials, path prefix, query or fragment. A missing or invalid value disables recovery issuance and verification with a generic service-unavailable message. Local development may explicitly set an HTTP loopback origin with its port. Keep the existing production `FLASK_ENV` setting and strong, shared `FLASK_SECRET_KEY`. Key rotation invalidates in-flight recovery credentials and existing signed session cookies.
- Confirm the edge accepts only approved hosts, strips or replaces forwarded headers and keeps the application origin unreachable directly. Source inspection found no Flask `TRUSTED_HOSTS` allowlist or `ProxyFix`. Flask-Talisman and the existing redirects interact with HTTPS and proxy headers. Confirm `request.remote_addr` gives the intended client signal for the rate limits in the authorized topology. If the edge supplies one shared address, review trusted client-IP handling before release. Reset links get their origin from configuration independently of those headers.
- Verify the existing `security_otp`, `security_rate_limits` and legacy `password_resets` tables and indexes on a disposable staging database. The new code uses the first two tables and the existing password-change cleanup still uses `password_resets`. Exercise real locking, concurrent verification, reset rollback and mail failure on the authorized TiDB target. This change adds no schema migration.
- Use a designated staging test inbox and inspect the received link, including its fragment, plus the manual reset-key fallback. Verify Brevo click tracking and any proxy, application or observability capture do not retain credentials. New reset keys travel in the URL fragment and the reset form body. Keep request bodies out of recovery logs and filter historical `/reset-password/<token>` paths from ingress and access logs. Verify the production hostname behavior and registered-versus-unregistered request latency in staging before closing RB-02.
- Complete the approved cutover across all workers together. Outstanding four-digit codes and old path-based links require a new request. New credentials are isolated by purpose and old rows are left for an approved retention decision. If rollback restores the old version, keep password recovery disabled at the edge until the security fix can be redeployed or a separate mitigation is verified.

## PDF metadata staging proposal

The proposed target is the owner-designated isolated DocoDive TiDB staging schema. Its host, database name and isolation evidence remain unverified. For schema inspection, prefer an owner-provided transcript. Alternatively use an expiring staging identity scoped to inspect these table definitions only, over TLS with certificate and hostname verification. The inspection needs no write, DDL, admin, R2 or email access. A DBA should return the transcript if the provider requires broader privileges.

Proposed read-only queries after target and identity approval:

```sql
SELECT DATABASE() AS checked_schema, VERSION() AS server_version;
SHOW VARIABLES LIKE 'foreign_key_checks';
SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT, CHARACTER_SET_NAME, COLLATION_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND ((TABLE_NAME = 'documents' AND COLUMN_NAME IN
    ('id', 'status', 'approved', 'resource_type', 'language', 'telegram_link', 'created_at', 'approved_at'))
    OR TABLE_NAME = 'document_pdf_metadata')
ORDER BY TABLE_NAME, ORDINAL_POSITION;
SHOW CREATE TABLE documents;
SHOW INDEX FROM documents;
```

If inspection finds `document_pdf_metadata`, also run `SHOW CREATE TABLE document_pdf_metadata` and `SHOW INDEX FROM document_pdf_metadata`. Return the schema facts and the table/column definitions only. Verify engine/version compatibility and FK enforcement with disposable writes later, under separate authorization. [TiDB column metadata](https://docs.pingcap.com/tidb/stable/information-schema-columns/) · [TiDB foreign keys](https://docs.pingcap.com/tidb/stable/foreign-key/)

For a separately approved rehearsal, render the DDL with the observed `documents.id` type, verify the fingerprint of the resulting artifact, take coordinated recoverable backups, and apply the additive table while `BOOK_PDF_METADATA_ENABLED` remains off. Exercise key matching, locking, rejected orphan inserts, cascading deletion, application rollback and migration detection on a disposable copy. Do not assume DDL rolls back with an application transaction. Verify all workers use the same flag before enabling metadata.

Prepare a high-water ID and a sanitized, immutable managed-PDF inventory for an approved backfill. Run the offline dry-run planner for that inventory, review the scope, then use one bounded operator process with an approved private opener and a 25-record initial batch. Commit progress after each batch. Re-run from the last saved cursor after interruption and sweep due retries within the same high-water ID. Review failure counts and document/file mismatch before widening the cohort. For rollback, stop backfill intake, drain outstanding work or let leases expire, turn off the feature flag across all workers, and leave the table in place. Legacy details remain available. See [Database and object storage](DATABASE.md).

### Linux PDF processing verification

The parser retains its eight-second CPU limit, 15-second parent deadline and 768 MiB per-process ceiling. Re-run the CPU, memory, wall-time and scratch checks under the actual Linux process manager. Size memory for every live web process, each possible parser child and the approved backfill worker. Budget scratch separately for multipart spooling, request staging and parser copies. Use dedicated quota-backed scratch storage. Verify native-code containment with an unprivileged identity, filesystem restrictions, denied network egress, and aggregate memory, CPU and process controls appropriate to the approved host. Check aggregate peak load and interrupted-worker cleanup before raising concurrency. [Linux cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## Release procedure after approval

The staging consolidation candidate requires verified dependency updates, historical R2 credential revocation, the exact staging branch and Render deploy trigger, and isolated database routing. The gated flags leave the active review and account-erasure dependency on `review_likes` in place. The [staging-only release checklist](#staging-publication-checklist) records the owner-approved exception. The production release still requires full recovery verification.

1. Identify the exact candidate revision and target. Verify G0–G4 and approved environment, migration, monitoring and rollback plans.
2. Confirm restorable DB and storage backups. Rehearse the exact migration set against disposable staging data. Check compatibility of the previous app with the resulting schema.
3. Deploy the approved candidate to the approved target. Smoke test liveness, public discovery, own-account access, permitted staff workflows, role denial and authorized PDF delivery. Verify non-live staging mail and storage evidence before any production operation.
4. Compare errors and latency to agreed budgets. For a regression, revert the app revision only when schema and storage remain compatible. Otherwise follow the tested forward fix or coordinated restore in [Disaster recovery](DISASTER_RECOVERY.md).

Local source checks and fixture captures are evidence for candidate review. Deployment, migration execution and production smoke checks require their own authorization.

## Staging publication checklist

The [controlled release pipeline](RELEASE_PIPELINE.md) prepares the five-file batch and the owner-triggered release. It remains disabled until the following publication and recovery checks pass.

**Release HOLD.** Preserve existing staging records. Staging R2's existing 24-hour expiration applies. These steps require the separate approvals documented in the release runbook.

1. **Recovery policy and migrations.** Use the owner-approved staging-only exception and the hosted five-migration scratch rehearsal. Keep the original restored tables and staging records intact. Follow the separate production recovery policy. [Recovery exception](../migrations/README-E3-DATABASE-INTEGRITY.md#staging-only-recovery-decision)
2. **Essential Render bindings.** Read-only provider checks confirmed `develop`, auto-deploy after checks and the presence of direct DB and R2 key names. Verify the effective staging values, including linked settings, with masked evidence. Verify the staging bucket, public origin, TLS and release flags. Free Render does not expose a running shell. Use deployment-specific smoke to validate scoped behavior. Keep authentic mail and storage writes outside smoke.
3. **Publication.** Obtain approval to switch staging Auto-Deploy Off. Recheck the exact live revision, scope the candidate commit and confirm the remote `develop` head immediately before the separately approved fast-forward. Wait for push CI. Confirm the approved workflow dispatch setup and run the read-only schema preflight.
4. **Migration and deploy.** In the approved window, activate the staging maintenance responder and pause any external writers. Run only the five pinned migrations through the controlled workflow. Verify readback before the exact-SHA deploy. Keep assessment, metadata and engagement disabled. If interrupted, retain the additive schema, keep maintenance live and verify ledger and schema before a separately approved forward repair. [Writer controls and dispatch](RELEASE_PIPELINE.md#writer-controls-before-staging-sql)
5. **Smoke and local sync.** Check the exact revision and `HEAD /healthz` first, with no redirect following. Public HTML GET may record activity, and downloads can write counters. Limit the read-only checks accordingly. Use approved synthetic assets for any separately authorized staging write checks, keeping private PDF routes protected and real mail out of the tests. After verified deployment, checkpoint the dirty original VS Code checkout before moving it to track `origin/develop`. [Publication and sync](RELEASE_PIPELINE.md#staging-publication-approval-sequence)

## Proposed engagement rollout checks

After feature and separate staging authorization, record the verified schema/locks/indexes, data retention and privacy cutoff, worker lease and retry behavior, shared-cache invalidation, separate audit grants and inbox/provider consent. Use additive compatibility and independent read/write/public/notice capabilities defaulting off. Pin deployment ordering so earlier readers keep working. Dry-run synthetic ledger reconciliation and rehearse rollback with notices quiet. Track queue lag/age, duplicate award invariant, DB errors, privacy withdrawal and interrupted cleanup without logging learner data. Captured LCP/CLS/TTFB/queries, screen reader and scoped TiDB/R2 proof belong in G1–G3 evidence. RB-01 through RB-06 and G4 remain. This proposal is not a migration or deployment authorization. [Schema and rollback](DATABASE.md#advanced-engagement-logical-schema-proposal)
