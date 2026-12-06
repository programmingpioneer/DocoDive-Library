# Disaster recovery

## Proposed assessment and activity recovery checkpoints

Capture consistent database source and commit watermarks, question and grader revisions, object mappings, event identities and retained privacy/deletion restrictions. On a fault, suspend affected writes and delivery, preserve evidence, reconcile ambiguous commits by source and idempotency key, and replay in bounded batches into disposable projections. Verify score reconstruction, no duplicate entitlements or notices, current opt-outs, immutable history and private object permissions. Restore data and private R2 to matching points. Reapply erasure gates before enabling approved reads. Roll back flags/code while retaining additive data until owner-approved cleanup.

This is a proposed verification runbook. The current backup topology, retention and restore timing require operational evidence.

| Incident | Immediate action | Recovery verification |
| --- | --- | --- |
| App regression | Freeze rollout and record the exact revision and affected workflows. | Restore the previous compatible application revision and verify liveness, account access, catalogue and role denial. |
| Database corruption or loss | Stop affected writes under the incident approval. Identify the recovery point and preserve evidence. | Restore into an isolated target. Validate schema, row counts, keys, permissions, audit retention and privacy-sensitive samples before production cutover. |
| R2 object loss or mismatch | Preserve affected DB pointers and storage manifests. Stop automated cleanup where approved. | Restore the intended bucket and object versions, verify database references, and exercise authorized range and download requests. |
| Credential or session exposure | Escalate privately with the affected system and evidence scope. | After approval, rotate credentials and revoke affected sessions. Verify least privilege and retained audit evidence. |

Treat DB and R2 as a coordinated recovery pair. Store encrypted backups under restricted access with separate restore credentials, an integrity manifest and approved retention. Rehearse failure recovery using disposable targets and record the actual recoverable point and elapsed recovery time. Recovery point objective and recovery time objective remain unset until operational owners approve them. Reference `migrations/rollback/` only after assessing data loss and the affected target.

## PDF metadata rollback

For a metadata-only incident, stop new backfill batches, let active claims finish or expire, and turn off `BOOK_PDF_METADATA_ENABLED` across workers. Leave the additive table in place and confirm the base catalogue still reads without it. Before re-enabling, reconcile each retained metadata identity with the current document and approved object inventory. A stale result may be requeued while preserving staff corrections. Any removal of the metadata table or restoration of live data requires separate approval and verified backup evidence. The local worktree archive protects source changes. Database and private R2 recovery remain separate release evidence.

## Proposed engagement and erasure recovery

A future rehearsal pairs the same TiDB recovery point with private R2 inventory, shared-object references, current consent and cleanup/withdrawal markers. Recover in isolation with producers and deliveries disabled, verify source/XP/correction keys and snapshots, and reapply approved erasure/withdrawal and current publication eligibility before exposing any restored profile or object. Reconcile partially committed cleanup tasks by disposition and exact reference. Preserve restricted history only within approved retention. Verify duplicate replay, retry, overflow, R2 cleanup and cache purge before reopening. Record measured RPO/RTO and privacy impact. Full rehearsal and backup operating policy still need separate approval. [Release gates](PHASES.md#advanced-engagement-dependency-plan)
