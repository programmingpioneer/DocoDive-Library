"""Directory queries run against disposable SQL data; no app.py import or network."""

import csv
import io
import sqlite3
import unittest
from bs4 import BeautifulSoup
from flask import session, render_template
from werkzeug.exceptions import NotFound
from admin.directories import users_page, books_page, csv_response
from test_account_services import Cursor
import test_admin_studio


class DirectoryDB:
    def __init__(self):
        self.raw = sqlite3.connect(":memory:", isolation_level=None)
        self.raw.create_function(
            "CONCAT", -1, lambda *values: "".join(str(v or "") for v in values)
        )
        self.connection = self
        self.raw.executescript(
            """CREATE TABLE users(id INTEGER PRIMARY KEY,username TEXT,email TEXT,verified INTEGER,created_at TEXT,first_name TEXT,last_name TEXT,avatar_url TEXT);
        CREATE TABLE categories(id INTEGER PRIMARY KEY,level TEXT);
        CREATE TABLE documents(id INTEGER PRIMARY KEY,title TEXT,category_id INTEGER,author TEXT,created_at TEXT,image_url TEXT,slug TEXT,status TEXT,approved INTEGER,view_count INTEGER,download_count INTEGER,uploaded_by INTEGER);
        CREATE TABLE download_history(user_id INTEGER,book_id INTEGER);
        CREATE TABLE reviews(user_id INTEGER);
        CREATE TABLE activity_daily(user_id INTEGER,last_seen TEXT,activity_day TEXT,page_views INT,reads INT,downloads INT);
        CREATE TABLE team_grants(user_id INTEGER,role TEXT,active INTEGER);
        CREATE TABLE team_events(event TEXT,actor_id INTEGER,subject_id INTEGER,created_at TEXT);
        CREATE TABLE account_deletions(user_id INTEGER,status TEXT,request_id TEXT,requested_at TEXT,deadline TEXT,approved_at TEXT);"""
        )
        for uid in range(1, 36):
            self.raw.execute(
                "INSERT INTO users VALUES(?,?,?,?,?,?,?,NULL)",
                (
                    uid,
                    "member" + str(uid),
                    "member" + str(uid) + "@example.test",
                    uid % 2,
                    "2026-10-20",
                    "Test",
                    str(uid),
                ),
            )
        self.raw.execute("INSERT INTO categories VALUES(1,'Python'),(2,'Design')")
        for bid in range(1, 13):
            self.raw.execute(
                "INSERT INTO documents VALUES(?,?,?,?,?,NULL,?,?,?,?,?,?)",
                (
                    bid,
                    "Book " + str(bid),
                    1 if bid % 2 else 2,
                    "An Author",
                    "2026-10-20",
                    "book-" + str(bid),
                    "approved" if bid <= 9 else "pending",
                    int(bid <= 9),
                    bid * 2,
                    bid,
                    1,
                ),
            )
        self.raw.execute("INSERT INTO download_history VALUES(2,1)")
        self.raw.execute(
            "INSERT INTO account_deletions VALUES(2,'requested',?,'2026-11-13','2026-11-28',NULL)", ("a" * 32,)
        )

    def cursor(self):
        return Cursor(self.raw)

    def start_transaction(self):
        self.raw.execute("BEGIN")

    def commit(self):
        self.raw.commit()

    def rollback(self):
        self.raw.rollback()


class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.case = test_admin_studio.StudioTests()
        self.case.setUp()
        self.app = self.case.app
        self.db = DirectoryDB()

    def context(self, url):
        return self.app.test_request_context(url)

    def test_user_filters_and_selection_use_real_records(self):
        with self.context("/admin-studio/users?status=pending&member=2"):
            html = users_page(self.db)
            self.assertIn("member2@example.test", html)
            self.assertNotIn("member3@example.test", html)
            self.assertIn("Deletion pending", html)
            self.assertIn("View member activity", html)
            self.assertNotIn("Edit profile", html)

    def test_user_pagination_and_export_preserve_filters(self):
        with self.context("/admin-studio/users?page=2"):
            html = users_page(self.db)
            self.assertIn("31–35 of 35", html)
            self.assertIn("page=2&amp;member=5", html)
        with self.context("/admin-studio/users?page=2&member=2"):
            html = users_page(self.db)
            self.assertIn("31–35 of 35", html)
            self.assertIn("@member2", html)
        with self.context("/admin-studio/users?activity=downloads&export=csv"):
            response = users_page(self.db)
            rows = list(
                csv.reader(
                    io.StringIO(response.get_data(as_text=True).lstrip("\ufeff"))
                )
            )
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1][1], "member2")
            self.assertEqual(response.headers["Cache-Control"], "private, no-store")

    def test_directory_search_is_literal_and_sort_uses_join_dates(self):
        self.db.raw.execute("UPDATE users SET username='a_percent%',created_at='2026-11-01' WHERE id=1")
        with self.context("/admin-studio/users?q=%25"):
            html = users_page(self.db)
        self.assertIn("a_percent%", html)
        self.assertNotIn("member2@example.test", html)
        with self.context("/admin-studio/users"):
            view = BeautifulSoup(users_page(self.db), "html.parser")
            self.assertEqual(view.select_one("tbody tr .studio-member-identity strong").get_text(strip=True), "Test 1")
        with self.context("/admin-studio/users?member=9223372036854775808"):
            with self.assertRaises(NotFound):
                users_page(self.db)

    def test_member_export_uses_only_intended_fields_and_guards_formulas(self):
        self.db.raw.execute("UPDATE users SET first_name=' =1+1',avatar_url='private-avatar-marker' WHERE id=2")
        with self.context("/admin-studio/users?status=pending&export=csv&page=9"):
            response = users_page(self.db)
        rows = list(csv.reader(io.StringIO(response.get_data(as_text=True).lstrip("\ufeff"))))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][5], "' =1+1 2")
        self.assertNotIn("private-avatar-marker", response.get_data(as_text=True))

    def test_member_activity_reads_scoped_records_and_pending_deletion(self):
        from account_store import Store

        with self.case.client.session_transaction() as state:
            state["studio_user_id"] = 1
        self.app.extensions["account_store"] = Store(self.db)
        self.db.raw.execute("INSERT INTO activity_daily VALUES(2,'2026-11-15 09:30','2026-11-15',4,2,1)")
        self.db.raw.execute("INSERT INTO activity_daily VALUES(1,'2026-11-16 10:00','2026-11-16',999,999,999)")
        self.db.raw.execute("UPDATE documents SET uploaded_by=2 WHERE id=11")
        response = self.case.client.get("/admin-studio/users/2/activity")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Cache-Control"], "private, no-store")
        html = BeautifulSoup(response.data, "html.parser")
        account = html.select_one("#member-account")
        self.assertIn("Awaiting approval", account.get_text())
        self.assertIn("member2@example.test", account.get_text())
        self.assertIn("2026-11-28", account.get_text())
        self.assertNotIn("/users/2/edit", response.get_data(as_text=True))
        self.assertNotIn("999", html.select_one("#daily-member-activity").get_text())
        self.assertIn("Book 11", html.select_one("#member-contributions").get_text())
        self.assertNotIn("Book 10", html.select_one("#member-contributions").get_text())
        self.assertEqual(self.case.client.get("/admin-studio/users/99/activity").status_code, 404)

    def test_member_pii_is_denied_for_reader_support_and_revoked_studio_sessions(self):
        from types import SimpleNamespace

        self.app.extensions["team_workspace"] = SimpleNamespace(
            has_role=lambda uid, role: (uid, role) in [(1, "studio"), (2, "support")],
            observe_studio_session=lambda *args: True,
        )
        paths = [
            "/admin-studio/users", "/admin-studio/users?export=csv",
            "/admin-studio/users/1/activity", "/admin-studio/api/page-chart?page=activity&user_id=1",
        ]
        for actor, token in [(None, "test-session"), (2, "test-session"), (1, "revoked")]:
            with self.case.client.session_transaction() as state:
                state.update(user_id=2, studio_user_id=actor, studio_token=token)
            for path in paths:
                response = self.case.client.get(path)
                self.assertEqual(response.status_code, 302, path)
                self.assertEqual(response.location, "/admin-studio/login")
                self.assertEqual(response.headers["Cache-Control"], "private, no-store")
                self.assertNotIn(b"example.test", response.data)

    def test_profile_update_csrf_pending_guard_commit_and_audit_rollback(self):
        from account_store import Store
        from mysql.connector.errors import OperationalError
        from team_workspace import TeamWorkspace
        from unittest.mock import patch

        self.case.db.connection = self.db
        workspace = TeamWorkspace(Store(self.db), "fixture-secret", self.case.svc["get_site_setting"])
        workspace.observe_studio_session = lambda *args: True
        self.app.extensions["team_workspace"] = workspace
        with self.case.client.session_transaction() as state:
            state.update(studio_user_id=1, _csrf_token="fixture-csrf")
        data = dict(username="member3", email="member3@example.test", first_name="Changed", last_name="3", verified="on")
        edit = "/admin-studio/users/3/edit"
        self.assertEqual(self.case.client.post(edit, data=data).status_code, 403)
        denied = self.case.client.get("/admin-studio/users/2/edit")
        self.assertEqual(denied.status_code, 409)
        self.assertIn(b"Return to member activity", denied.data)
        data["_csrf_token"] = "fixture-csrf"
        with patch.object(workspace, "_event", side_effect=OperationalError(errno=1205)):
            self.assertEqual(self.case.client.post(edit, data=data).status_code, 503)
        self.assertEqual(self.db.raw.execute("SELECT first_name FROM users WHERE id=3").fetchone(), ("Test",))
        self.assertEqual(self.db.raw.execute("SELECT COUNT(*) FROM team_events").fetchone(), (0,))
        for _ in range(2):
            self.assertEqual(self.case.client.post(edit, data=data).status_code, 302)
        self.assertEqual(self.db.raw.execute("SELECT first_name FROM users WHERE id=3").fetchone(), ("Changed",))
        self.assertEqual(self.db.raw.execute("SELECT event,actor_id,subject_id FROM team_events").fetchall(),
                         [("member_profile_updated", 1, 3)])

    def test_books_have_nine_rows_and_numeric_pagination(self):
        with self.context("/admin-studio/books"):
            html = books_page(self.db)
            self.assertEqual(html.count('class="studio-book-title"'), 9)
            self.assertIn("1–9 of 12", html)
        with self.context("/admin-studio/books?status=pending&category=1"):
            html = books_page(self.db)
            view = BeautifulSoup(html, "html.parser")
            self.assertEqual([link.get_text(strip=True) for link in view.select("table .studio-book-title")],
                             ["Book 11"])
            self.assertIn("Book 10", view.select_one(".catalogue-secondary").get_text())

    def test_search_is_bound_and_sort_is_whitelisted(self):
        from werkzeug.exceptions import BadRequest

        with self.context("/admin-studio/users?q=%27%20OR%201=1--"):
            self.assertIn("No matching members", users_page(self.db))
        with self.context("/admin-studio/books?sort=id;DROP%20TABLE%20users"):
            with self.assertRaises(BadRequest):
                books_page(self.db)
        self.assertEqual(
            self.db.raw.execute("SELECT COUNT(*) FROM users").fetchone()[0], 35
        )

    def test_csv_values_cannot_execute_spreadsheet_formulas(self):
        with self.context("/"):
            response = csv_response(
                "test", ["value"], [["=SUM(1,2)"], [" +123"], ["@cmd"], ["safe"]]
            )
            rows = list(
                csv.reader(
                    io.StringIO(response.get_data(as_text=True).lstrip("\ufeff"))
                )
            )
            self.assertTrue(all(row[0].startswith("'") for row in rows[1:4]))
            self.assertEqual(rows[4][0], "safe")

    def test_populated_official_profile_builds_stats_url(self):
        with self.context("/admin-studio/official-profile"):
            session["_csrf_token"] = "test"
            html = render_template(
                "admin/admin_official_profile.html", official_user=dict(id=1, username="owner",
                    avatar=None, display_name="Owner", bio="", verified=True), summary=None, history=None
            )
            self.assertIn("/admin-studio/api/user-stats?user_id=1", html)
            self.assertIn("Activity totals are unavailable.", html)
            self.assertIn("/admin-studio/official-profile/edit", html)


if __name__ == "__main__":
    unittest.main()
