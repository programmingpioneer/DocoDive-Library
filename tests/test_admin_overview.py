"""The overview exposes real counts or a retryable error, never fabricated zeroes."""
from datetime import datetime, timezone
from unittest.mock import patch
import types
import unittest
import test_admin_studio
from test_admin_page_charts import Database
from flask import g
from mysql.connector import OperationalError


class AdminOverviewTests(unittest.TestCase):
    def setUp(self):
        self.fixture=test_admin_studio.StudioTests();self.fixture.setUp()
        self.fixture.app.before_request_funcs[None].insert(0,lambda:setattr(g,'studio_identity',{'id':1,'username':'owner','owner':True}))

    def test_database_failure_is_retryable_and_closes_the_cursor(self):
        calls=[]
        def fail(*args):raise RuntimeError('synthetic unavailable DB')
        cursor=types.SimpleNamespace(execute=fail,close=lambda:calls.append('closed'))
        self.fixture.db.cursor=lambda:cursor
        with patch('admin.security.identity',return_value={'id':1}):
            response=self.fixture.client.get('/admin-studio/api/admin/stats')
        self.assertEqual(response.status_code,503);self.assertEqual(calls,['closed'])
        self.assertNotIn('synthetic',response.get_data(as_text=True))

    def test_real_empty_totals_are_valid_zeroes(self):
        with patch('admin.security.identity',return_value={'id':1}):
            response=self.fixture.client.get('/admin-studio/api/admin/stats')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json['total_books'],0);self.assertEqual(response.json['recent_uploads'],[])

    def test_disposable_records_share_publication_states_and_do_not_expose_private_fields(self):
        db = Database()
        self.addCleanup(db.raw.close)
        stamp = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(sep=" ", timespec="seconds")
        db.raw.executescript("""
            ALTER TABLE documents ADD COLUMN title TEXT;
            ALTER TABLE documents ADD COLUMN image_url TEXT;
            CREATE TABLE support_articles (id TEXT, current_revision INTEGER);
            CREATE TABLE support_article_revisions (article_id TEXT, revision INTEGER, state TEXT);
            CREATE TABLE support_tickets (state TEXT);
            CREATE TABLE team_grants (user_id INTEGER, role TEXT, active INTEGER);
            CREATE TABLE admin_login_sessions (user_id INTEGER, created_at TEXT, token_hash TEXT);
            CREATE TABLE support_workflow_events (id TEXT, subject_kind TEXT, subject_id TEXT,
                action TEXT, actor_id INTEGER, created_at TEXT, note TEXT);
            INSERT INTO categories VALUES (7,'Python');
            INSERT INTO support_articles VALUES ('a',2);
            INSERT INTO support_article_revisions VALUES ('a',1,'pending'),('a',2,'pending'),('b',1,'pending');
            INSERT INTO support_tickets VALUES ('escalated'),('resolved');
            INSERT INTO team_grants VALUES (1,'support',1),(2,'support',1),(3,'support',1),(4,'support',1);
            INSERT INTO account_deletions VALUES ('d',3,'requested',NULL,NULL,NULL),('e',2,'restored',NULL,NULL,NULL);
            INSERT INTO admin_login_sessions VALUES (1,'2026-10-01 09:00:00','private-hash'),
                (2,'2026-11-01 09:00:00','other-person-hash');
        """)
        db.raw.executemany("INSERT INTO documents VALUES (?,1,?,NULL,?,?,?,?,?)", [
            (7, stamp, "pending", 1, 7, "Published wins", "/book-cover/7/main.webp"),
            (9, "2026-01-01", "pending", 0, None, "Pending", "/book-cover/9/main.png"),
            (10, "2026-01-01", "rejected", 0, 7, "Rejected", "/book-cover/10/main.jpg"),
            (11, "2026-01-01", "pending", None, 7, "Other", "https://example.test/private.jpg"),
        ])
        db.raw.executemany("INSERT INTO support_workflow_events VALUES(?,?,?,?,?,?,?)", [
            ("2", "book", "7", "book_approved", 1, stamp, "private-note"),
            ("1", "book", "99", "book_removed", 5, stamp, "private-removal"),
            ("3", "ticket", "secret-ticket", "assigned", 1, stamp, "private-reply"),
            ("4", "book", "7", "book_edited", 1, "2000-01-01", "expired-note"),
        ])
        self.fixture.svc["mysql"].cursor = db.cursor
        response = self.fixture.client.get("/admin-studio/api/admin/stats")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual((data["total_books"], data["published_books"], data["total_users"], data["total_categories"]),
                         (4, 1, 3, 1))
        self.assertEqual(data["queues"], dict(books=1, deletions=1, help=1, issues=1, support=1))
        self.assertEqual(data["latest_sign_in"], "2026-10-01 09:00:00")
        self.assertEqual([(book["id"], book["status"], book["level"], book["cover"]) for book in data["recent_uploads"]], [
            (7, "approved", "Python", "/book-cover/7/main.webp"),
            (11, "other", "Python", None),
            (10, "rejected", "Python", None),
            (9, "pending", None, "/book-cover/9/main.png"),
        ])
        self.assertEqual([event["action"] for event in data["recent_audit"]], ["Book approved", "Book removed"])
        self.assertEqual(data["recent_audit"][0]["actor"], "owner")
        self.assertEqual(data["recent_audit"][0]["url"], "/admin-studio/edit/7")
        self.assertIsNone(data["recent_audit"][1]["url"])
        self.assertIsNone(data["recent_audit"][1]["actor"])
        self.assertEqual(response.headers["Cache-Control"], "private, no-store")
        for value in ("private", "secret-ticket", "example.test", "2026-11-01 09:00"):
            self.assertNotIn(value, response.get_data(as_text=True))

        self.fixture.app.before_request_funcs[None].pop(0)
        self.fixture.settings["studio_admin_ids"] = "[2]"
        with self.fixture.client.session_transaction() as signed:
            signed.update(studio_user_id=2, studio_token="test-session")
        delegated = self.fixture.client.get("/admin-studio/api/admin/stats")
        self.assertEqual(delegated.status_code, 200)
        self.assertNotIn("support", delegated.json["queues"])
        self.assertEqual(delegated.json["latest_sign_in"], "2026-11-01 09:00:00")
        page = self.fixture.client.get("/admin-studio/dashboard")
        self.assertNotIn(b"Manage Support team", page.data)
        self.assertNotIn(b"Edit official profile", page.data)

    def test_optional_queue_failure_does_not_zero_or_block_overview(self):
        original = self.fixture.db.cursor

        def cursor():
            wrapper = original()
            execute = wrapper.execute

            def query(sql, args):
                if "FROM support_tickets" in sql:
                    raise OperationalError("internal database message", errno=2013)
                return execute(sql, args)

            wrapper.execute = query
            return wrapper

        self.fixture.db.cursor = cursor
        response = self.fixture.client.get("/admin-studio/api/admin/stats")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json["queues"]["issues"])
        self.assertEqual(response.json["queues"]["books"], 0)
        self.assertNotIn("internal database message", response.get_data(as_text=True))

    def test_overview_and_stats_recheck_role_and_session(self):
        self.fixture.app.before_request_funcs[None].pop(0)
        for state in ({}, {"user_id": 1}, {"studio_user_id": 3, "studio_token": "test-session"},
                      {"studio_user_id": 1, "studio_token": "revoked-test-session"}):
            for path in ("/admin-studio/dashboard", "/admin-studio/api/admin/stats"):
                with self.fixture.client.session_transaction() as signed:
                    signed.clear()
                    signed.update(state)
                response = self.fixture.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.location.endswith("/admin-studio/login"))

    def test_studio_offers_manual_cover_when_detection_needs_a_replacement(self):
        response=self.fixture.client.get('/admin-studio/upload')
        self.assertEqual(response.status_code,200)
        from bs4 import BeautifulSoup
        doc=BeautifulSoup(response.data,'html.parser')
        field=doc.select_one('#studio-upload input[name=cover_image]')
        self.assertIsNotNone(field);self.assertFalse(field.has_attr('required'))


if __name__=='__main__':unittest.main()
