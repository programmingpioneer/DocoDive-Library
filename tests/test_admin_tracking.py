"""Verification of real A15 routes against disposable daily counters."""

import csv
import io
import types
import unittest
from datetime import timedelta
from unittest.mock import patch

from bs4 import BeautifulSoup

from database_resilience import DatabaseUnavailable
import test_admin_page_charts as charts


TRACKING = "/admin-studio/tracking"


class TrackingTests(unittest.TestCase):
    login = charts.PageChartTests.login

    def setUp(self):
        charts.PageChartTests.setUp(self)
        self.app.template_folder = str(charts.ROOT / "templates")
        self.app.add_url_rule("/", "home", lambda: "Library")
        self.db.raw.execute("ALTER TABLE activity_daily ADD COLUMN last_seen TEXT")
        self.db.raw.execute("CREATE UNIQUE INDEX activity_day_member ON activity_daily(activity_day,user_id)")

    def record(self, offset, uid, responses, opens=0, links=0):
        day = (self.today + timedelta(days=offset)).isoformat()
        self.db.raw.execute("INSERT INTO activity_daily VALUES(?,?,?,?,?,?)",
                            (day, uid, responses, opens, links, day + " 10:00:00"))
        return day

    def dashboard(self, **query):
        response = self.client.get(TRACKING, query_string=query)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Cache-Control"], "private, no-store")
        return BeautifulSoup(response.data, "html.parser")

    def test_aggregate_uses_one_counter_source_and_distinct_retained_members(self):
        old = self.record(-3, 3, 5, 2, 0)
        self.record(0, 3, 8, 1, 2)
        self.record(0, 2, 3, 0, 1)
        self.record(0, 0, 19, 1, 1)
        self.record(0, 99, 555, 3, 7)
        self.record(-7, 3, 111)
        self.record(1, 3, 222)
        page = self.dashboard(days=7)
        self.assertEqual([el.get_text(strip=True) for el in page.select(".workspace-metric-strip strong")],
                         ["35", "4", "4", "2"])
        self.assertEqual([el.get_text(strip=True) for el in page.select(".studio-tracking-legend dd")], ["1", "1"])
        self.assertIn(old, page.select_one(".studio-tracking-sparkline")["aria-label"])
        response = self.client.get("/admin-studio/api/page-chart?page=tracking&days=7")
        self.assertEqual(response.status_code, 200)
        chart = {metric["key"]: metric for metric in response.get_json()["metrics"]}
        self.assertEqual(chart["page_responses"]["labels"], [old, self.day])
        self.assertEqual(chart["page_responses"]["values"], [5, 30])
        self.assertEqual(chart["active_members"]["values"], [1, 2])
        self.assertEqual(chart["reading_opens"]["values"], [2, 2])
        self.assertNotIn("reader@example.test", page.get_text())

    def test_date_category_and_literal_search_compose(self):
        day = self.record(-40, 3, 8, 3, 0)
        self.record(-40, 2, 9, 0, 4)
        self.record(0, 1, 30, 0, 3)
        filtered = self.dashboard(day=day, kind="reading", q="reader@example.test")
        self.assertEqual([el.get_text(strip=True) for el in filtered.select("tbody strong")], ["reader"])
        self.assertEqual(filtered.select_one("tbody td:nth-child(2)").get_text(strip=True), "8")
        empty = self.dashboard(day=day, kind="downloads", q="reader")
        self.assertIn("No matching member activity", empty.get_text())
        literal = self.dashboard(q="%")
        self.assertIn("No matching member activity", literal.get_text())

    def test_period_and_pagination_bound_result_rows(self):
        self.record(-8, 3, 5)
        self.assertIn("No member activity recorded", self.dashboard(days=7).get_text())
        self.assertIn("reader", self.dashboard(days=30).select_one("tbody strong").get_text())
        for uid in range(10, 23):
            self.db.raw.execute("INSERT INTO users VALUES(?,?,?,?,?)",
                                (uid, f"member{uid}", f"id{uid}@example.test", 1, self.day))
            self.record(0, uid, 1)
        result = self.dashboard(size=10, page=200)
        self.assertEqual(len(result.select("tbody tr")), 4)
        self.assertEqual(result.select_one(".studio-current-page").get_text(strip=True), "2")
        self.assertIn("11–14 of 14", result.select_one(".studio-pagination").get_text())

    def test_export_uses_minimal_columns_filters_and_safe_cells(self):
        self.db.raw.execute("UPDATE users SET username='=formula' WHERE id=3")
        self.record(0, 3, 3, 1, 0)
        self.record(0, 2, 6, 0, 2)
        response = self.client.get(TRACKING + "?kind=reading&export=csv&size=10")
        self.assertEqual(response.headers["Cache-Control"], "private, no-store")
        self.assertIn("docodive-member-activity.csv", response.headers["Content-Disposition"])
        records = list(csv.reader(io.StringIO(response.get_data(as_text=True).lstrip("\ufeff"))))
        self.assertEqual(records[0], ["Username", "Page responses", "Reading opens", "Download links", "Last seen UTC"])
        self.assertEqual(records[1][:4], ["'=formula", "3", "1", "0"])
        self.assertEqual(len(records), 2)
        self.assertTrue(any("LIMIT 5000" in sql for sql, _ in self.db.calls))

    def test_missing_removed_and_quiet_accounts_are_not_exposed(self):
        self.record(0, 3, 2)
        self.record(0, 2, 0)
        self.db.raw.execute("DELETE FROM users WHERE id=3")
        page = self.dashboard()
        self.assertIn("No member activity recorded", page.get_text())
        self.assertNotIn("reader", page.get_text())
        self.assertFalse(page.select(".studio-tracking-sparkline"))
        chart = self.client.get("/admin-studio/api/page-chart?page=tracking&days=30").get_json()
        self.assertEqual(chart["metrics"][0]["values"], [0])

    def test_invalid_filters_and_database_failure_have_safe_responses(self):
        for query in ("days=100", "days=7&days=90", "kind=unknown", "size=2000",
                      "day=20261101", "day=9999-12-31", "day=0001-01-01"):
            response = self.client.get(TRACKING + "?" + query)
            self.assertEqual(response.status_code, 400, query)
            self.assertIn("Back to tracking", response.get_data(as_text=True))
        with patch.object(self.app.extensions["account_store"], "query", side_effect=DatabaseUnavailable):
            unavailable = self.client.get(TRACKING)
        self.assertEqual(unavailable.status_code, 503)
        self.assertIn("Retry tracking", unavailable.get_data(as_text=True))

    def test_anonymous_reader_support_and_revoked_studio_sessions_are_denied(self):
        self.app.extensions["team_workspace"] = types.SimpleNamespace(
            has_role=lambda uid, role: (uid, role) in ((1, "studio"), (3, "support")),
            observe_studio_session=lambda *_: True,
        )
        for actor, token, reader in ((None, None, None), (None, None, 1),
                                     (3, "valid-chart-session", 3), (1, "revoked", None)):
            for path in (TRACKING, TRACKING + "?export=csv", "/admin-studio/api/page-chart?page=tracking"):
                with self.client.session_transaction() as session:
                    session.clear()
                    session.update(studio_user_id=actor, studio_token=token, user_id=reader)
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.location.endswith("/admin-studio/login"))
                self.assertNotIn("reader@example.test", response.get_data(as_text=True))
