"""Bounded staging and durable retry receipts for Studio PDF submissions."""

from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from pdf_worker import MAX_PDF_BYTES


PDF_LIMIT = MAX_PDF_BYTES
COVER_LIMIT = 10 * 1024 * 1024


class UploadError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


@contextmanager
def stage_pdf(stream, is_valid_pdf, limit):
    with TemporaryDirectory(prefix="docodive-pdf-") as folder:
        path = Path(folder) / "upload.pdf"
        digest = hashlib.sha256()
        total = 0
        with path.open("wb") as staged:
            while chunk := stream.read(1024 * 1024):
                if not total and not is_valid_pdf(chunk):
                    raise UploadError("Choose a readable PDF document.")
                total += len(chunk)
                if total > limit:
                    raise UploadError("Keep the complete upload within the 500 MiB limit.", 413)
                digest.update(chunk)
                staged.write(chunk)
        if not total:
            raise UploadError("Choose a nonempty PDF document.")
        yield path, digest.hexdigest()


RECEIPT_QUERY = (
    "SELECT e.actor_id,e.note,d.id,d.title,c.level,d.approved,d.status FROM support_workflow_events e "
    "LEFT JOIN documents d ON d.id=e.subject_id LEFT JOIN categories c ON c.id=d.category_id "
    "WHERE e.id=%s AND e.subject_kind='upload' AND e.action='submitted'"
)


def upload_fingerprint(pdf_digest, filename, cover, fields):
    return hashlib.sha256(json.dumps([
        pdf_digest, filename, hashlib.sha256(cover).hexdigest() if cover is not None else None,
        fields,
    ], ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


def read_receipt(row, actor, fingerprint):
    if row is None:
        return None
    owner, uploaded, book_id, title, category, approved, status = row
    if owner != actor or uploaded != fingerprint:
        raise UploadError("This submission has already been used. Start a new upload to submit different files or details.", 409)
    if book_id is None:
        raise UploadError("This submission was already processed and its book is no longer available.", 409)
    return book_id, title, category, "approved" if approved else status
