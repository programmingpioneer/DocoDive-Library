"""Bounded metadata backfill against an injected store and approved immutable PDF inventory."""

from datetime import datetime, timedelta
from uuid import uuid4

from book_pdf_metadata import (EXTRACTOR_VERSION, lock_row, preserved_manual, reference_hash,
                               save_analysis, utcnow, write_row)
from document_intelligence import PDFAnalysisError, analyze_pdf


LEASE = timedelta(minutes=5)
MAX_ATTEMPTS = 3
DOCUMENT = ("SELECT telegram_link, approved, status FROM documents "
            "WHERE id=%s AND COALESCE(resource_type,'pdf')='pdf' FOR UPDATE")


def eligible(approved, status, reference, approved_refs):
    return (bool(reference) and reference in approved_refs
            and ((approved == 1 and status in (None, "approved"))
                 or (approved == 0 and status == "pending")))


def _due(row):
    due = row.get("next_attempt_at")
    return datetime.fromisoformat(due) if isinstance(due, str) else due


def _claim(store, book_id, approved_refs, clock):
    with store.transaction() as cursor:
        cursor.execute(DOCUMENT, (book_id,))
        document = cursor.fetchone()
        if not document or not eligible(document[1], document[2], document[0], approved_refs):
            return "ineligible", None
        reference = document[0]
        revision = reference_hash(reference)
        row = lock_row(cursor, book_id)
        current = row.get("source_ref_hash") == revision and row["extractor_version"] == EXTRACTOR_VERSION
        attempts = row["attempt_count"] if current else 0
        status = row.get("extraction_status") if current else None
        now = clock()
        if status in ("complete", "no_text"):
            return "current", None
        due = _due(row)
        if current and due and due > now:
            return "leased" if status == "running" else "deferred", None
        if current and ((status == "failed" and due is None) or attempts >= MAX_ATTEMPTS):
            if status == "running":
                row.update(extraction_status="failed", failure_code="lease_expired",
                           lease_token=None, next_attempt_at=None, updated_at=now)
                write_row(cursor, book_id, row, exists=True)
            return "exhausted", None
        token = uuid4().bytes
        exists = bool(row)
        if not current:
            # The work lease must invalidate all facts from another file.
            row = preserved_manual(row)
        row.update(source_ref_hash=revision, extractor_version=EXTRACTOR_VERSION, attempt_count=attempts + 1,
                   extraction_status="running", lease_token=token, next_attempt_at=now + LEASE,
                   failure_code=None, last_attempt_at=now, updated_at=now)
        write_row(cursor, book_id, row, exists=exists)
        return "claimed", (reference, revision, token)


def _finish(store, book_id, claim, approved_refs, analysis, failure, clock):
    reference, revision, token = claim
    with store.transaction() as cursor:
        cursor.execute(DOCUMENT, (book_id,))
        document = cursor.fetchone()
        if not document or document[0] != reference or not eligible(document[1], document[2], reference, approved_refs):
            return "stale"
        row = lock_row(cursor, book_id)
        now = clock()
        if row.get("lease_token") != token or row["source_ref_hash"] != revision or _due(row) <= now:
            return "stale"
        if analysis is not None:
            save_analysis(cursor, book_id, reference, analysis, previous=row)
            return "complete" if analysis.sample_text.strip() else "no_text"
        retry = failure in ("source_unavailable", "capacity") and row["attempt_count"] < MAX_ATTEMPTS
        row.update(extraction_status="queued" if retry else "failed", failure_code=failure,
                   lease_token=None, next_attempt_at=now + timedelta(minutes=2 ** row["attempt_count"]) if retry else None,
                   updated_at=now)
        write_row(cursor, book_id, row, exists=True)
        return "retry" if retry else "failed"


def backfill_batch(store, *, upper, approved_refs, open_pdf=None, after=0, batch_size=25,
                   execute=False, analyze=analyze_pdf, clock=utcnow):
    """Dry run by default. The caller supplies a trusted immutable-reference reader for execution."""
    if not (0 <= after <= upper < 2**63 and 1 <= batch_size <= 100):
        raise ValueError("Use a fixed upper ID and a batch size between 1 and 100.")
    if execute and open_pdf is None:
        raise ValueError("Execution requires an approved PDF source.")
    rows = store.query(
        "SELECT id,telegram_link,approved,status,resource_type FROM documents "
        "WHERE id>%s AND id<=%s ORDER BY id LIMIT %s", (after, upper, batch_size + 1))
    results = []
    for book_id, reference, approved, status, kind in rows[:batch_size]:
        claim = None
        if kind not in ("pdf", None) or not eligible(approved, status, reference, approved_refs):
            result = "ineligible"
        elif execute:
            result, claim = _claim(store, book_id, approved_refs, clock)
        else:
            result = "would_queue"
        if claim:
            analysis = failure = None
            try:
                with open_pdf(book_id, claim[0]) as source:
                    analysis = analyze(source, include_cover=False)
            except PDFAnalysisError as error:
                failure = "capacity" if error.status == 503 else "unreadable"
            except OSError:
                failure = "source_unavailable"
            result = _finish(store, book_id, claim, approved_refs, analysis, failure, clock)
        results.append({"id": book_id, "result": result})
    return {"dry_run": not execute, "upper": upper, "next_after": results[-1]["id"] if results else after,
            "done": len(rows) <= batch_size, "records": results}
