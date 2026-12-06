"""Revision-bound facts for the optional catalogue metadata table."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import re

from document_intelligence import _isbn, _publication_date, content_excerpt


CONFIG = "BOOK_PDF_METADATA_ENABLED"
EXTRACTOR_VERSION = 1
EDITOR_FIELDS = {
    "publisher": ("Publisher", 255),
    "isbn": ("ISBN", 24),
    "original_published_date": ("Original publication date", 10),
    "edition_published_date": ("Edition publication date", 10),
    "subject": ("Subject", 255),
    "keywords": ("Keywords", 640),
    "about_text": ("About the Book", 8000),
}
DATE_PRECISIONS = {"original_published_date": "original_date_precision",
                   "edition_published_date": "edition_date_precision"}
DATA_FIELDS = ("source_ref_hash", "pdf_sha256", "page_count", "file_size_bytes",
               *EDITOR_FIELDS, *DATE_PRECISIONS.values(), "generated_cover_page", "provenance",
               "extraction_status", "extractor_version", "attempt_count", "failure_code",
               "lease_token", "next_attempt_at", "last_attempt_at", "extracted_at", "updated_at")
READ_FIELDS = (*EDITOR_FIELDS, *DATE_PRECISIONS.values(), "page_count", "file_size_bytes", "generated_cover_page")
ROW_SELECT = "SELECT " + ",".join(DATA_FIELDS) + " FROM document_pdf_metadata WHERE document_id=%s"
PUBLIC_QUERY = (
    "SELECT " + ",".join("m." + name for name in DATA_FIELDS) + ",d.telegram_link "
    "FROM document_pdf_metadata m JOIN documents d ON d.id=m.document_id "
    "WHERE d.id=%s AND d.approved=1 AND COALESCE(d.status,'approved')='approved' "
    "AND COALESCE(d.resource_type,'pdf')='pdf'"
)


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def reference_hash(reference):
    return sha256((reference or "").encode("utf-8")).digest()


def unpack(row):
    if not row:
        return {}
    values = dict(zip(DATA_FIELDS, row))
    for field, empty in (("keywords", []), ("provenance", {})):
        raw = values[field]
        values[field] = json.loads(raw) if raw else empty
    return values


def lock_row(cursor, book_id):
    cursor.execute(ROW_SELECT + " FOR UPDATE", (book_id,))
    return unpack(cursor.fetchone())


def preserved_manual(row):
    provenance = {key: fact for key, fact in row.get("provenance", {}).items() if fact.get("origin") == "manual"}
    fields = provenance.keys() | {DATE_PRECISIONS[key] for key in provenance if key in DATE_PRECISIONS}
    return {"provenance": provenance, **{key: row[key] for key in fields if key in row}}


def write_row(cursor, book_id, values, *, exists):
    params = tuple(json.dumps(values[name], ensure_ascii=False) if name in ("provenance", "keywords")
                   and values.get(name) is not None else values.get(name) for name in DATA_FIELDS)
    if exists:
        cursor.execute("UPDATE document_pdf_metadata SET " + ",".join(name + "=%s" for name in DATA_FIELDS)
                       + " WHERE document_id=%s", (*params, book_id))
    else:
        cursor.execute("INSERT INTO document_pdf_metadata (document_id," + ",".join(DATA_FIELDS)
                       + ") VALUES (" + ",".join(["%s"] * (len(DATA_FIELDS) + 1)) + ")", (book_id, *params))


def _keywords(value):
    return list(dict.fromkeys(item.strip()[:80] for item in re.split(r"[,;\n]", value) if item.strip()))[:32]


def _precision(value):
    return {4: "year", 7: "month", 10: "day"}.get(len(value or ""))


def analysis_values(analysis, *, cover_source=None, canonical=None):
    source = dict((key, (value, origin)) for key, value, origin in analysis.facts)
    provenance = {
        "page_count": {"origin": "measured"}, "file_size_bytes": {"origin": "measured"},
        "title": {"origin": analysis.title_source or "unavailable"},
        "author": {"origin": "PDF document metadata" if analysis.author else "unavailable"},
        "category": {"origin": "suggested"},
        "description": {"origin": "generated"},
    }
    if "language" in source:
        provenance["language"] = {"origin": source["language"][1]}
    if cover_source:
        provenance["cover"] = {"origin": cover_source}
    provenance.update({name: {"origin": origin} for name, origin in (canonical or {}).items()})
    values = {
        "page_count": analysis.page_count if analysis.page_count > 0 else None,
        "file_size_bytes": analysis.file_size if analysis.file_size > 0 else None,
        "generated_cover_page": analysis.cover_page_index + 1
        if cover_source == "generated" and analysis.cover_page_index is not None
        and 0 <= analysis.cover_page_index < analysis.page_count else None,
        "extraction_status": "complete" if analysis.sample_text.strip() else "no_text",
        "extractor_version": EXTRACTOR_VERSION,
        "attempt_count": 0,
        "provenance": provenance,
    }
    for name, key in (("publisher", "publisher"), ("isbn", "isbn"), ("subject", "subject"),
                      ("keywords", "keywords"), ("original_published_date", "original_publication_date"),
                      ("edition_published_date", "publication_date")):
        raw, origin = source.get(key, ("", ""))
        if name == "isbn":
            value = _isbn(raw)
        elif name in DATE_PRECISIONS:
            value = _publication_date(raw)
            values[DATE_PRECISIONS[name]] = _precision(value)
        else:
            value = _keywords(raw) if name == "keywords" else raw[:255]
        values[name] = value or None
        if value:
            provenance[name] = {"origin": origin}
    about = content_excerpt(analysis.title, analysis.category, analysis.sample_text)
    if about:
        values["about_text"] = about
        provenance["about_text"] = {"origin": "generated from PDF sample"}
    return values


def save_analysis(cursor, book_id, reference, analysis, *, digest=None, cover_source=None,
                  canonical=None, previous=None):
    """The caller owns the document lock and has verified its current PDF reference."""
    revision = reference_hash(reference)
    old = lock_row(cursor, book_id) if previous is None else previous
    values = analysis_values(analysis, cover_source=cover_source, canonical=canonical)
    values.update(source_ref_hash=revision, pdf_sha256=digest, extracted_at=utcnow(),
                  updated_at=utcnow(), last_attempt_at=utcnow())
    if old.get("lease_token") and old["source_ref_hash"] == revision:
        values["attempt_count"] = old["attempt_count"]
    if not canonical:
        for key in ("title", "author", "category", "description", "language"):
            values["provenance"][key] = old.get("provenance", {}).get(key, {"origin": "legacy-preserved"})
    if cover_source is None and old.get("source_ref_hash") == revision:
        values["generated_cover_page"] = old["generated_cover_page"]
        if "cover" in old["provenance"]:
            values["provenance"]["cover"] = old["provenance"]["cover"]
    for field, origin in old.get("provenance", {}).items():
        if origin.get("origin") != "manual":
            continue
        if field in EDITOR_FIELDS:
            values[field] = old[field]
            if field in DATE_PRECISIONS:
                values[DATE_PRECISIONS[field]] = old[DATE_PRECISIONS[field]]
        if field != "cover" or cover_source is None:
            values["provenance"][field] = origin
    write_row(cursor, book_id, values, exists=bool(old))


def parse_correction(name, raw):
    value = raw.strip()
    if len(value) > EDITOR_FIELDS[name][1] or "\x00" in value:
        raise ValueError("Check the lengths of the publication details.")
    if name == "isbn" and value:
        value = _isbn(value)
        if not value:
            raise ValueError("Enter an ISBN-10 or ISBN-13 with a valid check digit.")
    if name in DATE_PRECISIONS and value:
        value = _publication_date(value)
        if not value:
            raise ValueError("Enter a valid publication date as YYYY, YYYY-MM or YYYY-MM-DD.")
    return (_keywords(value) or None) if name == "keywords" else value or None


def save_corrections(cursor, book_id, reference, changes, *, actor):
    old = lock_row(cursor, book_id)
    revision = reference_hash(reference)
    if old and old["source_ref_hash"] != revision:
        # Invalidate extracted data after a replacement made while metadata was disabled.
        values = preserved_manual(old)
    else:
        values = dict(old)
    values.setdefault("extraction_status", "queued")
    values.setdefault("extractor_version", EXTRACTOR_VERSION)
    values.setdefault("attempt_count", 0)
    now = utcnow()
    values.update(source_ref_hash=revision, updated_at=now)
    provenance = values.setdefault("provenance", {})
    for name, value in changes.items():
        if name in EDITOR_FIELDS:
            values[name] = value
            if name in DATE_PRECISIONS:
                values[DATE_PRECISIONS[name]] = _precision(value)
        if name == "cover":
            values["generated_cover_page"] = None
        provenance[name] = {"origin": "manual", "revision": revision.hex(), "verified_by": actor,
                            "verified_at": now.isoformat(timespec="seconds") + "Z"}
    write_row(cursor, book_id, values, exists=bool(old))


def editorial_snapshot(row, reference):
    values = unpack(row)
    if not values:
        return {}
    provenance = values["provenance"]
    return {name: (", ".join(values[name] or ()) if name == "keywords" else values[name])
            for name in EDITOR_FIELDS
            if values["source_ref_hash"] == reference_hash(reference)
            or provenance.get(name, {}).get("origin") == "manual"}


def read_metadata(cursor, book_id, reference, *, public=False):
    cursor.execute(PUBLIC_QUERY if public else ROW_SELECT, (book_id,))
    row = cursor.fetchone()
    revision = reference_hash(reference)
    if not row or (public and row[-1] != reference):
        return {}
    values = unpack(row)
    if values["source_ref_hash"] != revision:
        return {}
    result = {name: values[name] for name in READ_FIELDS if values[name] is not None}
    if public:
        for name, origin in values["provenance"].items():
            if name in EDITOR_FIELDS and origin.get("origin") == "manual" and origin.get("revision") != revision.hex():
                result.pop(name, None)
                result.pop(DATE_PRECISIONS.get(name), None)
        result.pop("generated_cover_page", None)
    if values["file_size_bytes"]:
        size = values["file_size_bytes"]
        result["display_file_size"] = (f"{size / 1048576:.3g} MiB" if size >= 1048576
                                       else f"{size / 1024:.3g} KiB" if size >= 1024 else f"{size} B")
    return result
