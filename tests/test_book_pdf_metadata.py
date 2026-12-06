import sqlite3
import unittest
from contextlib import contextmanager
from datetime import timedelta
from io import BytesIO

from book_pdf_metadata import analysis_values, read_metadata, save_analysis, save_corrections
from document_intelligence import PDFAnalysis
from scripts.render_book_metadata_migration import render


class Cursor:
    def __init__(self, connection):
        self.cursor = connection.cursor()

    def execute(self, sql, args=()):
        return self.cursor.execute(sql.replace("%s", "?").replace(" FOR UPDATE", ""), args)

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()


class LocalStore:
    def __init__(self, db):
        self.db = db

    @contextmanager
    def transaction(self):
        with self.db:
            yield Cursor(self.db)

    def query(self, sql, args):
        cur = Cursor(self.db)
        cur.execute(sql, args)
        return cur.fetchall()


def local_schema(connection):
    """Exercise the migration's table, primary key, index and cascading FK with SQLite."""
    import re
    sql = render("bigint unsigned")
    sql = re.sub(r" CHARACTER SET ascii COLLATE ascii_bin", "", sql)
    sql = re.sub(r"ENUM\([^)]*\)", "TEXT", sql)
    sql = re.sub(r"    KEY idx_pdf_metadata_work \((.+)\),\n", "", sql)
    sql = re.sub(r"\) ENGINE=.*?;", ");", sql)
    connection.executescript(sql + """
        CREATE INDEX idx_pdf_metadata_work ON document_pdf_metadata
        (extraction_status, next_attempt_at, document_id);
    """)


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE documents(id INTEGER PRIMARY KEY, telegram_link TEXT, approved INTEGER,
                                   status TEXT, resource_type TEXT);
            INSERT INTO documents VALUES (7, 'first.pdf', 0, 'pending', 'pdf');
        """)
        local_schema(self.db)
        self.cur = Cursor(self.db)
        self.analysis = PDFAnalysis("Fixtures", "Test Author", "Python", "", 3, "Readable text",
                                    "PDF document metadata", file_size=4096,
                                    facts=(("isbn", "9780140328721", "Embedded XMP"),
                                           ("publication_date", "2002-02", "Embedded XMP"),
                                           ("original_publication_date", "1900", "PDF document metadata"),
                                           ("publisher", "Local Press", "Embedded XMP")))

    def test_migration_and_publication_preserve_book(self):
        save_analysis(self.cur, 7, "first.pdf", self.analysis)
        self.assertEqual(self.db.execute("SELECT id FROM documents").fetchone(), (7,))
        self.assertEqual(read_metadata(self.cur, 7, "first.pdf", public=True), {})
        self.db.execute("UPDATE documents SET approved=1, status='approved'")
        meta = read_metadata(self.cur, 7, "first.pdf", public=True)
        self.assertEqual((meta["page_count"], meta["display_file_size"], meta["edition_date_precision"]), (3, "4 KiB", "month"))
        self.assertEqual(meta["original_published_date"], "1900")
        self.assertNotIn("provenance", meta)
        self.db.execute("UPDATE documents SET status='rejected'")
        self.assertEqual(read_metadata(self.cur, 7, "first.pdf", public=True), {})
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO document_pdf_metadata (document_id,source_ref_hash,extractor_version,updated_at) "
                            "VALUES (999,zeroblob(32),1,'2026-11-24')")
        self.db.execute("DELETE FROM documents WHERE id=7")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM document_pdf_metadata").fetchone(), (0,))

    def test_reanalysis_preserves_correction_and_replacement_hides_old_edition(self):
        save_analysis(self.cur, 7, "first.pdf", self.analysis)
        save_corrections(self.cur, 7, "first.pdf", {"publisher": "Reviewed Press"}, actor=3)
        save_analysis(self.cur, 7, "first.pdf", self.analysis)
        self.assertEqual(read_metadata(self.cur, 7, "first.pdf")["publisher"], "Reviewed Press")
        self.db.execute("UPDATE documents SET telegram_link='next.pdf',approved=1,status='approved'")
        self.assertEqual(read_metadata(self.cur, 7, "first.pdf", public=True), {})
        save_analysis(self.cur, 7, "next.pdf", self.analysis)
        self.assertNotIn("publisher", read_metadata(self.cur, 7, "next.pdf", public=True))
        self.assertEqual(read_metadata(self.cur, 7, "next.pdf")["publisher"], "Reviewed Press")

    def test_nullable_facts_and_migration_type_validation(self):
        values = analysis_values(PDFAnalysis("Unknown", "", "Others", "", 1, "", "Filename", file_size=100))
        self.assertEqual(values["extraction_status"], "no_text")
        self.assertIsNone(values["publisher"])
        self.assertIn("document_id INT UNSIGNED", render("int unsigned"))
        with self.assertRaises(ValueError):
            render("integer; unapproved")

    def test_write_failure_can_roll_back_the_catalogue_transaction(self):
        self.db.execute("UPDATE documents SET telegram_link='before.pdf'")
        save_analysis(self.cur, 7, "before.pdf", self.analysis)
        self.db.commit()
        self.db.execute("UPDATE documents SET telegram_link='after.pdf'")
        save_analysis(self.cur, 7, "after.pdf", self.analysis)
        self.db.rollback()
        self.assertEqual(read_metadata(self.cur, 7, "before.pdf")["publisher"], "Local Press")
        self.assertEqual(read_metadata(self.cur, 7, "after.pdf"), {})

    def test_backfill_dry_run_retry_and_resume_abandoned_lease(self):
        from book_metadata_backfill import backfill_batch
        from book_pdf_metadata import utcnow

        store = LocalStore(self.db)
        now = utcnow()
        allowed = {"first.pdf"}
        requests = []

        def stop(book_id, reference):
            requests.append((book_id, reference))
            raise KeyboardInterrupt

        def run(fetch, **options):
            return backfill_batch(store, upper=7, approved_refs=allowed, open_pdf=fetch,
                                  analyze=lambda _stream, **_options: self.analysis, **options)

        dry = run(stop, clock=lambda: now)
        self.assertEqual(dry["records"], [{"id": 7, "result": "would_queue"}])
        self.assertFalse(requests)
        with self.assertRaises(KeyboardInterrupt):
            run(stop, execute=True, clock=lambda: now)
        self.assertEqual(run(stop, execute=True, clock=lambda: now)["records"][0]["result"], "leased")
        self.assertEqual(run(lambda *_: BytesIO(), execute=True,
                             clock=lambda: now + timedelta(minutes=6))["records"][0]["result"], "complete")
        self.assertEqual(run(stop, execute=True, clock=lambda: now)["records"][0]["result"], "current")

    def test_backfill_prevents_stale_results_and_caps_transient_failures(self):
        from book_metadata_backfill import backfill_batch
        from book_pdf_metadata import utcnow

        store = LocalStore(self.db)
        now = utcnow()
        approved = {"first.pdf", "second.pdf"}

        def run(fetch, step=0, analyze=None):
            return backfill_batch(store, upper=7, approved_refs=approved, open_pdf=fetch, execute=True,
                                  analyze=analyze or (lambda _source, **_options: self.analysis),
                                  clock=lambda: now + timedelta(minutes=15 * step))["records"][0]["result"]

        def replace(_source, **_options):
            with self.db:
                self.db.execute("UPDATE documents SET telegram_link='second.pdf'")
            return self.analysis

        self.assertEqual(run(lambda *_: BytesIO(), analyze=replace), "stale")
        self.assertEqual(read_metadata(self.cur, 7, "second.pdf"), {})

        def offline(*_):
            raise OSError("fixture storage")

        self.assertEqual(run(offline, 1), "retry")
        self.assertEqual(run(offline, 2), "retry")
        self.assertEqual(run(offline, 3), "failed")
        self.assertEqual(run(offline, 4), "exhausted")
