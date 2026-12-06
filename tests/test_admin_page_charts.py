"""Chart queries use disposable recorded data, never configured application startup."""

import ast
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3
import types
import unittest

from flask import Flask

from account_store import Store
from admin.admin_routes import register_admin


ROOT = Path(__file__).resolve().parents[1]
PAGES = ("dashboard", "users", "deletions", "tracking", "books", "upload",
         "approvals", "official", "activity")


class Cursor:
    def __init__(self, database):
        self.database = database
        self.raw = database.raw.cursor()

    def execute(self, sql, args=()):
        self.database.calls.append((sql, args))
        if self.database.fail_on and self.database.fail_on in sql:
            raise sqlite3.OperationalError("private database host / password must not escape")
        return self.raw.execute(sql.replace("%s", "?"), args)

    def fetchone(self):
        return self.raw.fetchone()

    def fetchall(self):
        return self.raw.fetchall()

    def close(self):
        self.raw.close()


class Database:
    def __init__(self):
        self.raw = sqlite3.connect(":memory:", isolation_level=None)
        self.connection = self
        self.calls = []
        self.fail_on = None
        self.raw.executescript("""
            CREATE TABLE users(id INTEGER PRIMARY KEY,username TEXT,email TEXT,
                verified INTEGER,created_at TEXT);
            CREATE TABLE documents(id INTEGER PRIMARY KEY,uploaded_by INTEGER,
                created_at TEXT,approved_at TEXT,status TEXT,approved INTEGER,category_id INTEGER);
            CREATE TABLE categories(id INTEGER PRIMARY KEY,level TEXT);
            CREATE TABLE account_deletions(request_id TEXT,user_id INTEGER,status TEXT,
                requested_at TEXT,approved_at TEXT,deleted_at TEXT);
            CREATE TABLE activity_daily(activity_day TEXT,user_id INTEGER,
                page_views INTEGER,reads INTEGER,downloads INTEGER);
            CREATE TABLE leaderboard_snapshots(snapshot_day TEXT,user_id INTEGER,points INTEGER);
            CREATE TABLE reviews(id INTEGER PRIMARY KEY,user_id INTEGER,created_at TEXT);
            CREATE TABLE book_comments(id INTEGER PRIMARY KEY,user_id INTEGER,created_at TEXT);
            CREATE TABLE user_feedback(id INTEGER PRIMARY KEY,user_id INTEGER,
                created_at TEXT,official_replied_at TEXT);
        """)
        self.raw.executemany("INSERT INTO users VALUES(?,?,?,?,?)", [
            (1, "owner", "owner@example.test", 1, "2000-01-01"),
            (2, "admin", "admin@example.test", 1, "2000-01-01"),
            (3, "reader", "reader@example.test", 1, "2000-01-01"),
        ])

    def cursor(self):
        return Cursor(self)


class Limiter:
    def limit(self, *_args, **_kwargs):
        return lambda fn: fn


class PageChartTests(unittest.TestCase):
    def setUp(self):
        self.db = Database()
        self.addCleanup(self.db.raw.close)
        self.app = Flask(__name__)
        self.app.config.update(TESTING=True, SECRET_KEY="isolated-chart-tests-only")
        self.settings = {"official_user_id": "1", "studio_admin_ids": "[2]",
                         "studio_content": '{"home_title":"Saved public title"}'}
        tree = ast.parse((ROOT / "admin/admin_routes.py").read_text(encoding="utf-8"))
        keys = {node.slice.value for node in ast.walk(tree)
                if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name)
                and node.value.id == "services" and isinstance(node.slice, ast.Constant)}
        services = {key: lambda *_a, **_k: None for key in keys}
        services.update(mysql=self.db, limiter=Limiter(),
                        get_site_setting=lambda key, default=None: self.settings.get(key, default),
                        set_site_setting=lambda key, value: self.settings.update({key: value}))
        self.app.extensions["account_store"] = Store(self.db)
        self.app.extensions["studio_auth"] = types.SimpleNamespace(
            valid_session=lambda token, _uid: token == "valid-chart-session")
        register_admin(self.app, services)
        self.client = self.app.test_client()
        self.login()
        self.today = datetime.now(timezone.utc).date()
        self.day = self.today.isoformat()

    def login(self, uid=1, token="valid-chart-session"):
        with self.client.session_transaction() as state:
            state.update(studio_user_id=uid, studio_token=token)

    def chart(self, page="dashboard", days=7, **args):
        return self.client.get("/admin-studio/api/page-chart",
                               query_string=dict(page=page, days=days, **args))

    def metrics(self, response):
        self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
        payload = response.get_json()
        self.assertEqual(set(payload), {"title", "description", "metrics", "note"})
        for key in ("title", "description", "note"):
            self.assertIsInstance(payload[key], str)
        self.assertTrue(payload["metrics"])
        result = {}
        for metric in payload["metrics"]:
            self.assertEqual(set(metric), {"key", "label", "labels", "values"})
            self.assertIsInstance(metric["key"], str)
            self.assertIsInstance(metric["label"], str)
            self.assertEqual(len(metric["labels"]), len(metric["values"]))
            self.assertTrue(all(isinstance(value, (int, float)) for value in metric["values"]))
            self.assertLessEqual(len(metric["labels"]), 90)
            result[metric["key"]] = metric
        self.assertEqual(len(result), len(payload["metrics"]))
        return result

    def test_all_page_ranges_expose_contract_and_keep_absent_history_empty(self):
        for page in PAGES:
            for days in (7, 30, 90):
                with self.subTest(page=page, days=days):
                    response = self.chart(page, days, **({"user_id": 3} if page == "activity" else {}))
                    for metric in self.metrics(response).values():
                        self.assertEqual(metric["labels"], [])
                        self.assertEqual(metric["values"], [])
                    self.assertIn("no-store", response.headers["Cache-Control"])

    def test_invalid_page_range_and_ids_are_json_errors(self):
        invalid = [{}, {"page": "settings"}, {"page": "users; DROP TABLE users"},
                   *({"page": "users", "days": value} for value in ("", 0, 8, -7, "7.0", "abc", "9" * 100)),
                   *({"page": "activity", "user_id": value} for value in ("", 0, -1, "3.0", "3 OR 1=1", "9" * 100)),
                   {"page": "activity"}, {"page": "users", "user_id": "3"}]
        for args in invalid:
            with self.subTest(args=args):
                response = self.client.get("/admin-studio/api/page-chart", query_string=args)
                self.assertEqual(response.status_code, 400)
                self.assertIsInstance(response.get_json().get("error"), str)
        for query in ("page=users&page=activity", "page=users&days=7&days=90",
                      "page=activity&user_id=1&user_id=3"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get("/admin-studio/api/page-chart?" + query).status_code, 400)
        self.assertEqual(self.db.raw.execute("SELECT COUNT(*) FROM users").fetchone()[0], 3)

    def test_reader_revoked_and_expired_sessions_cannot_read_chart(self):
        for uid, token in ((None, "valid-chart-session"), (3, "valid-chart-session"),
                           (1, "expired"), (999, "valid-chart-session")):
            with self.subTest(uid=uid, token=token):
                self.login(uid, token)
                with self.client.session_transaction() as state:
                    state["user_id"] = 1
                response = self.chart()
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.location.endswith("/admin-studio/login"))

    def test_activity_requires_existing_user_and_scopes_every_value(self):
        self.assertEqual(self.chart("activity", user_id=999).status_code, 404)
        self.db.raw.executemany("INSERT INTO activity_daily VALUES(?,?,?,?,?)", [
            (self.day, 3, 5, 2, 1), (self.day, 1, 100, 20, 10),
            ((self.today - timedelta(days=2)).isoformat(), 3, 2, 1, 0),
        ])
        metrics = self.metrics(self.chart("activity", user_id=3))
        self.assertEqual(metrics["page_responses"]["values"], [2, 5])
        self.assertEqual(metrics["reading_opens"]["values"], [1, 2])
        self.assertEqual(metrics["download_links"]["values"], [0, 1])
        self.assertEqual(len(metrics["page_responses"]["labels"]), 2)

    def test_range_is_calendar_days_and_excludes_old_and_future_records(self):
        for offset, count in ((-7, 100), (-6, 2), (0, 3), (1, 100)):
            self.db.raw.execute("INSERT INTO activity_daily VALUES(?,?,?,?,?)",
                                ((self.today + timedelta(days=offset)).isoformat(), 0, count, 0, 0))
        metrics = self.metrics(self.chart("tracking"))
        self.assertEqual(metrics["page_responses"]["values"], [2, 3])
        self.assertEqual(metrics["page_responses"]["labels"],
                         [(self.today - timedelta(days=6)).isoformat(), self.day])
        self.assertEqual(metrics["active_members"]["values"], [])

    def test_member_activity_excludes_guests_orphans_and_empty_tracking_rows(self):
        self.db.raw.executemany("INSERT INTO activity_daily VALUES(?,?,?,?,?)", [
            (self.day, 0, 10, 0, 0), (self.day, 3, 0, 1, 0),
            (self.day, 2, 0, 0, 0), (self.day, 999, 8, 0, 0),
        ])
        self.db.raw.execute("INSERT INTO users VALUES(4,'new','new@example.test',0,?)", (self.day,))
        metrics = self.metrics(self.chart("users"))
        self.assertEqual(metrics["signups"]["values"], [1])
        self.assertEqual(metrics["active_members"]["values"], [1])

    def test_dashboard_matches_tracking_activity_without_orphan_or_future_counts(self):
        previous = (self.today - timedelta(days=6)).isoformat()
        tomorrow = (self.today + timedelta(days=1)).isoformat()
        self.db.raw.executemany("INSERT INTO activity_daily VALUES(?,?,?,?,?)", [
            (self.day, 1, 10, 1, 2), (self.day, 1, 4, 1, 3), (self.day, 0, 4, 0, 1),
            (self.day, 999, 4, 0, 99), (previous, 3, 1, 0, 0), (tomorrow, 3, 1, 0, 99),
        ])
        dashboard = self.metrics(self.chart("dashboard"))
        tracking = self.metrics(self.chart("tracking"))
        for key in ("active_members", "download_links"):
            self.assertEqual(dashboard[key], tracking[key])
            self.assertEqual(dashboard[key]["labels"], [previous, self.day])
        self.assertEqual(dashboard["active_members"]["values"], [1, 1])
        self.assertEqual(dashboard["download_links"]["values"], [0, 6])

    def test_upload_and_approval_dates_are_events_not_current_status_history(self):
        prior = (self.today - timedelta(days=2)).isoformat()
        self.db.raw.executemany("INSERT INTO documents(id,uploaded_by,created_at,approved_at,status,approved) VALUES(?,?,?,?,?,?)", [
            (1, 3, prior, self.day, "approved", 1),
            (2, 3, self.day, None, "rejected", 0),
            (3, 1, "2000-01-01", self.day, "approved", 1),
        ])
        for page in ("books", "upload", "approvals"):
            with self.subTest(page=page):
                metrics = self.metrics(self.chart(page))
                self.assertEqual(metrics["uploads"]["labels"], [prior, self.day])
                self.assertEqual(metrics["uploads"]["values"], [1, 1])
                self.assertEqual(metrics["approvals"]["labels"], [self.day])
                self.assertEqual(metrics["approvals"]["values"], [2])

    def test_deletion_events_remain_at_their_recorded_dates_after_status_changes(self):
        prior = (self.today - timedelta(days=2)).isoformat()
        self.db.raw.executemany("INSERT INTO account_deletions VALUES(?,?,?,?,?,?)", [
            ("one", 3, "deleted", prior, self.day, self.day),
            ("two", 2, "cancelled", self.day, self.day, None),
        ])
        metrics = self.metrics(self.chart("deletions"))
        self.assertEqual(metrics["requests"]["values"], [1, 1])
        self.assertEqual(metrics["decisions"]["label"], "Recorded administrator decisions")
        self.assertEqual(metrics["decisions"]["values"], [2])
        self.assertEqual(metrics["completed"]["values"], [1])

    def test_official_graph_uses_owner_account_and_preserves_owner_only_access(self):
        self.db.raw.executemany("INSERT INTO documents(id,uploaded_by,created_at,approved_at,status,approved) VALUES(?,?,?,?,?,?)", [
            (1, 1, self.day, None, "pending", 0), (2, 3, self.day, None, "pending", 0)])
        self.db.raw.executemany("INSERT INTO book_comments VALUES(?,?,?)", [
            (1, 1, self.day), (2, 3, self.day)])
        metrics = self.metrics(self.chart("official"))
        self.assertEqual(metrics["uploads"]["values"], [1])
        self.assertEqual(metrics["comments"]["values"], [1])
        self.login(2)
        self.assertEqual(self.chart("official").status_code, 403)
        self.assertEqual(self.chart("tracking").status_code, 200)

    def test_database_failure_returns_safe_retryable_json_instead_of_empty_success(self):
        self.db.fail_on = "FROM activity_daily"
        response = self.chart("tracking")
        self.assertEqual(response.status_code, 503)
        self.assertIsInstance(response.get_json().get("error"), str)
        self.assertNotIn("private database", response.get_data(as_text=True))
        self.assertNotIn("password", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
