"""S01 read and write contracts against the actual Support blueprint and disposable records."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from mysql.connector.errors import OperationalError

import test_team_routes
from team_workspace import TeamWorkspace
from test_team_workspace import Store


class SupportInboxTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_team_routes.TeamRouteTests()
        self.fixture.setUp()
        self.db = self.fixture.store.db
        self.addCleanup(self.db.close)
        self.client, self.service = self.fixture.client, self.fixture.service
        script = (Path(__file__).resolve().parents[1] / "migrations/20261114_support_operations.sql").read_text()
        self.db.executescript(re.sub(r",\n(?: INDEX [^\n]+\n)+", "\n", script).replace(" ENGINE=InnoDB", ""))
        self.db.executescript("""
            UPDATE users SET first_name='Official',last_name='Library',avatar_url='/static/images/workspace-favicon.png' WHERE id=1;
            UPDATE users SET first_name='Nadia',last_name='Noor',avatar_url='/static/images/avatar-fallback.svg' WHERE id=3;
            UPDATE user_feedback SET user_id=3,subject='Layout 50% improvement',created_at='2026-11-14 10:00:00' WHERE id=10;
            INSERT INTO user_feedback VALUES(20,'Layout 500 improvement','Different',
                0,'2026-11-13 10:00:00','Already answered','2026-11-14 13:00:00',3);
            INSERT INTO feedback_replies(feedback_id,user_id,message,created_at)
                VALUES(10,3,'Public discussion','2026-11-14 12:00:00');
            INSERT INTO documents(id,title,approved) VALUES(100,'Published book',1),(101,'Private book',0);
            UPDATE reviews SET book_id=100,user_id=3,comment='Published review',rating=4,created_at='2026-11-15 10:00:00' WHERE id=11;
            INSERT INTO reviews(id,book_id,user_id,comment,created_at) VALUES(21,101,3,'Private review','2026-11-15 09:00:00');
            INSERT INTO book_comments(id,book_id,user_id,parent_id,comment,created_at)
                VALUES(22,101,3,NULL,'Private question','2026-11-14 10:00:00'),
                      (23,100,3,12,'Reader answer','2026-11-15 10:00:00');
        """)
        self.service.accept(2, self.service.invite(1, "member@example.test", ["support"]))

    def post(self, kind="feedback", item=10, reply="Official response", key="x"*32, csrf=True):
        payload = {"from_inbox": "1", "reply": reply, "request_key": key}
        if csrf:
            payload["_csrf_token"] = "fixture-csrf"
        return self.client.post(f"/official-support/reply/{kind}/{item}", data=payload)

    def test_filter_selection_linked_tickets_and_missing_conversation(self):
        self.fixture.sign_in(2)
        self.db.execute("INSERT INTO support_tickets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        ("a"*32, "Theme referral", "Internal note must stay in ticket", "moderation", "normal",
                         "escalated", 2, None, None, "suggestions", 10, "2026-11-15", "2026-11-15"))
        self.db.commit()
        response = self.client.get("/official-support/inbox", query_string={
            "q": "50%", "day": "2026-11-14", "status": "pending", "item": 10,
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers["Cache-Control"])
        page = BeautifulSoup(response.data, "html.parser")
        self.assertEqual(page.select_one("#selected-conversation").get_text(), "Layout 50% improvement")
        self.assertEqual(len(page.select(".inbox-conversations li")), 1)
        self.assertEqual(page.select_one(".inbox-linked a").get("href"), "/official-support/tickets/" + "a"*32)
        self.assertIn("Public discussion", page.select_one(".inbox-history").text)
        self.assertIn("Nadia Noor", page.select_one(".inbox-detail-head").text)
        self.assertNotIn(b"Internal note must stay", response.data)
        self.assertNotIn(b"other@example.test", response.data)
        self.assertEqual(self.client.get("/official-support/inbox?item=999").status_code, 404)
        self.assertEqual(self.client.get("/official-support/inbox?sort=unsupported").status_code, 400)
        self.assertEqual(self.client.get("/official-support/inbox?day=9999-12-31").status_code, 400)

    def test_reply_form_redirects_to_committed_identity_and_escapes_body(self):
        self.fixture.sign_in(2)
        self.assertEqual(self.post(csrf=False).status_code, 403)
        invalid = self.post(reply="  ")
        self.assertEqual(invalid.status_code, 400)
        self.assertIn(b"Enter a reply", invalid.data)
        self.assertEqual(self.post(reply="x"*5001).status_code, 400)
        response = self.post(reply="<b>Official response</b>")
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.location, "/official-support/inbox?kind=suggestions&item=10#reply-history")
        reopened = self.client.get(response.location)
        page = BeautifulSoup(reopened.data, "html.parser")
        self.assertIn("Official Library", page.select_one(".inbox-official-message").text)
        self.assertTrue(page.select_one(".inbox-official-message .staff-tick-admin"))
        self.assertEqual(page.select_one(".inbox-official-message img")["src"], "/static/images/workspace-favicon.png")
        self.assertIsNone(page.select_one(".inbox-official-message p b"))
        self.assertIn("&lt;b&gt;Official response&lt;/b&gt;", reopened.get_data(as_text=True))
        self.assertEqual(self.post(reply="<b>Official response</b>").status_code, 303)
        self.assertEqual(self.db.execute("SELECT actor_id,public_user_id FROM team_reply_audit").fetchall(), [(2,1)])
        self.assertEqual(self.fixture.sent_emails, [])

    def test_transaction_failure_rolls_back_and_keeps_same_retry_key(self):
        self.fixture.sign_in(2)
        with patch.object(self.service, "queue_reply", side_effect=OperationalError("synthetic internal details", errno=1205)):
            response = self.post(reply="Draft text")
        self.assertEqual(response.status_code, 503)
        page = BeautifulSoup(response.data, "html.parser")
        self.assertEqual(page.select_one("textarea[name=reply]").text, "Draft text")
        self.assertEqual(page.select_one("input[name=request_key]")["value"], "x"*32)
        self.assertNotIn(b"internal details", response.data)
        self.assertEqual(self.db.execute("SELECT official_reply FROM user_feedback WHERE id=10").fetchone(), (None,))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_reply_audit").fetchone(), (0,))
        self.assertFalse(self.db.execute("SELECT 1 FROM team_events WHERE event='official_reply'").fetchall())
        self.assertEqual(self.post(reply="Draft text").status_code, 303)

    def test_private_sources_reader_role_and_revoked_sessions_are_denied(self):
        self.assertEqual(self.client.get("/official-support/inbox").status_code, 302)
        with self.client.session_transaction() as session:
            session.update(user_id=3, _csrf_token="fixture-csrf")
        self.assertEqual(self.client.get("/official-support/inbox?item=10").status_code, 302)
        self.fixture.sign_in(2)
        self.assertEqual(self.client.get("/official-support/inbox?kind=reviews&item=21").status_code, 404)
        self.assertEqual(self.post("review",21).status_code, 404)
        self.assertEqual(self.post("comment",22).status_code, 404)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_reply_audit").fetchone(), (0,))
        self.service.revoke(1, 2, "support")
        self.assertEqual(self.client.get("/official-support/inbox").status_code, 302)
        self.assertEqual(self.post().status_code, 302)

    def test_retry_checks_book_visibility_again_after_a_committed_reply(self):
        self.fixture.sign_in(2)
        self.assertEqual(self.post("review", 11).status_code, 303)
        self.db.execute("UPDATE documents SET approved=0 WHERE id=100")
        self.db.commit()
        self.assertEqual(self.post("review", 11).status_code, 404)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_reply_audit").fetchone(), (1,))

    def test_competing_retries_share_one_reply_one_outbox_entry_and_one_audit(self):
        class LockedStore(Store):
            @contextmanager
            def transaction(self):
                self.db.execute("BEGIN IMMEDIATE")
                with super().transaction() as cursor:
                    yield cursor

        with TemporaryDirectory() as folder:
            database = Path(folder) / "inbox.sqlite"
            with sqlite3.connect(database) as destination:
                self.db.backup(destination)
                destination.execute("CREATE TABLE local_outbox(request_key TEXT PRIMARY KEY)")
            destination.close()
            start = Barrier(2, timeout=5)

            def submit():
                store = object.__new__(LockedStore)
                store.db = sqlite3.connect(database, timeout=5)
                service = TeamWorkspace(store, "isolated-inbox-lock", self.service.get_setting)
                service.queue_reply = lambda cursor, _target, _text, key: cursor.execute(
                    "INSERT INTO local_outbox(request_key) VALUES (%s)", (key,)
                )
                try:
                    start.wait()
                    return service.reply(2, "feedback", 10, "Concurrent disposable reply", "c"*32)
                finally:
                    store.db.close()

            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertCountEqual(pool.map(lambda _: submit(), range(2)), ["created", "duplicate"])
            with sqlite3.connect(database) as observed:
                self.assertEqual(observed.execute("SELECT COUNT(*) FROM local_outbox").fetchone(), (1,))
                self.assertEqual(observed.execute("SELECT COUNT(*) FROM team_reply_audit").fetchone(), (1,))
                self.assertEqual(observed.execute("SELECT official_reply FROM user_feedback WHERE id=10").fetchone(),
                                 ("Concurrent disposable reply",))
            observed.close()

    def test_historical_public_author_keeps_attribution_without_current_badge(self):
        self.fixture.sign_in(2)
        self.db.executescript("""
            INSERT INTO book_comments(id,book_id,user_id,parent_id,comment,created_at)
                VALUES(44,100,3,-11,'Historical Official reply','2026-11-15 11:00:00'),
                      (45,101,3,-11,'Unrelated private reply','2026-11-15 12:00:00'),
                      (46,100,1,-11,'Current Official reply','2026-11-15 13:00:00');
            INSERT INTO team_reply_audit VALUES(1,99,3,'review',11,44,'historical-staff-key','2026-11-15 11:00:00');
        """)
        response = self.client.get("/official-support/inbox?kind=reviews&status=replied&item=11")
        self.assertEqual(response.status_code, 200)
        page = BeautifulSoup(response.data, "html.parser")
        history = page.select(".inbox-history li")
        self.assertEqual(len(history), 2)
        self.assertIn("Nadia Noor", history[0].text)
        self.assertIsNone(history[0].select_one(".staff-tick-admin"))
        self.assertIn("Official Library", history[1].text)
        self.assertNotIn(b"Unrelated private reply", response.data)
        self.assertNotIn(b"historical-staff-key", response.data)
