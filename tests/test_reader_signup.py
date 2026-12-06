"""Exercise signup transactions without configured email or a live database."""

import logging
import re
import sqlite3
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from mysql.connector import IntegrityError

from account_lifecycle import AccountLifecycle
from account_store import Store
from password_security import check_password_hash
from reader_signup import ReaderSignup, SignupError
from studio_auth import AuthError, StudioAuth
from test_account_services import Cursor, DB, ROOT


class SignupCursor(Cursor):
    def execute(self, sql, args=()):
        try:
            return super().execute(sql, args)
        except sqlite3.IntegrityError as error:
            if error.sqlite_errorcode not in (sqlite3.SQLITE_CONSTRAINT_UNIQUE, sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY):
                raise
            raise IntegrityError(str(error), errno=1062) from error

    @property
    def lastrowid(self):
        return self.raw.lastrowid


class SignupDB(DB):
    def __init__(self):
        super().__init__()
        self.raw.executescript(
            """DROP TABLE users;
            CREATE TABLE users (
                id INTEGER PRIMARY KEY, username TEXT COLLATE NOCASE NOT NULL UNIQUE,
                email TEXT COLLATE NOCASE NOT NULL UNIQUE, first_name TEXT, last_name TEXT,
                created_at DATETIME, password TEXT, verified INTEGER, verification_token TEXT
            );"""
        )
        schema = (ROOT / "migrations/20261116_reader_signup.sql").read_text(encoding="utf-8")
        schema = re.sub(r",?\s*INDEX\s+\w+\s*\([^)]*\)", "", schema)
        self.raw.executescript(schema.replace(" ENGINE=InnoDB", ""))

    def cursor(self):
        return SignupCursor(self.raw)


class SignupFixture:
    password = "Spruce dunes drift under moonlight"
    binding = "browser-a"
    email = "reader@example.test"
    ip = "127.0.0.1"

    def setUp(self):
        self.db = SignupDB()
        self.addCleanup(self.db.raw.close)
        self.store = Store(self.db)
        self.now = datetime(2026, 11, 16, 12)
        self.mail = []
        self.mail_result = True
        logger = logging.getLogger(__name__)
        self.lifecycle = AccountLifecycle(self.store, self.send_mail, logger, lambda uid: False, lambda: self.now)
        auth = StudioAuth(self.store, "fixture-secret", self.send_mail, logger, lambda: self.now)
        self.service = ReaderSignup(
            self.store, "fixture-secret", self.send_mail, self.lifecycle, auth.throttle,
            lambda handle: "admin" not in handle and "support" not in handle,
            lambda first_name, username: {
                "subject": "Welcome to DocoDive", "text": f"Welcome {first_name}, @{username}",
                "html": "<p>Welcome to DocoDive</p>",
            },
            clock=lambda: self.now,
        )

    def send_mail(self, subject, recipient, text, html_body=None):
        self.mail.append((subject, recipient, text, html_body))
        if isinstance(self.mail_result, Exception):
            raise self.mail_result
        return self.mail_result

    def start(self, *, binding=None, email=None, first_name="Sara", last_name="Khan", code=5423):
        with patch("reader_signup.secrets.randbelow", return_value=code):
            return self.service.start(binding or self.binding, email or self.email,
                                      first_name, last_name, self.password, self.ip)

    def verify(self, code="005423", binding=None):
        return self.service.verify(binding or self.binding, code, self.ip)

    def counts(self):
        return tuple(self.db.raw.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                     for table in ("users", "lifecycle_mail"))


class ReaderSignupTests(SignupFixture, unittest.TestCase):
    def test_verified_signup_creates_one_account_and_one_welcome(self):
        pending = self.start()
        self.assertTrue(pending["sent"])
        self.assertNotIn(self.email, pending["email_hint"])
        self.assertEqual(pending["resend_after"], 60)
        self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(len(self.mail), 1)
        self.assertEqual(self.mail[0][1], self.email)
        self.assertIn("005423", self.mail[0][2])
        self.assertIn("10 minutes", self.mail[0][2])
        self.assertNotIn("Welcome", self.mail[0][0])
        stored = repr(self.db.raw.execute("SELECT * FROM pending_signup").fetchall())
        self.assertNotIn(self.password, stored)
        self.assertNotIn("005423", stored)

        user = self.verify()
        self.assertEqual(user["username"], "sarakhan")
        self.assertEqual(user["email"], self.email)
        self.assertTrue(check_password_hash(user["password_hash"], self.password))
        self.assertEqual(self.counts(), (1, 1))
        self.assertEqual(self.db.raw.execute("SELECT verified FROM users").fetchone(), (1,))
        self.assertEqual(self.db.raw.execute("SELECT event_key,recipient FROM lifecycle_mail").fetchone(),
                         (f"welcome:{user['id']}", self.email))
        self.assertIsNone(self.service.status(self.binding))
        with self.assertRaises(SignupError):
            self.verify()
        self.assertEqual(self.counts(), (1, 1))

    def test_browser_binding_and_change_email_cancel_old_code(self):
        self.start()
        self.assertIsNone(self.service.status("other-browser"))
        with self.assertRaises(SignupError):
            self.verify(binding="other-browser")
        self.service.cancel(self.binding)
        self.assertIsNone(self.service.status(self.binding))
        with self.assertRaises(SignupError):
            self.verify()
        self.assertEqual(self.counts(), (0, 0))

    def test_resend_rotates_code_after_cooldown(self):
        self.start()
        with self.assertRaises(SignupError) as early:
            self.service.resend(self.binding, self.ip)
        self.assertEqual(early.exception.status, 429)
        self.now += timedelta(seconds=60)
        with patch("reader_signup.secrets.randbelow", return_value=90210):
            resend = self.service.resend(self.binding, self.ip)
        self.assertTrue(resend["sent"])
        self.assertIn("090210", self.mail[-1][2])
        with self.assertRaises(SignupError):
            self.verify()
        self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(self.verify("090210")["email"], self.email)

    def test_code_expires_at_exactly_ten_minutes(self):
        self.start()
        self.now += timedelta(minutes=10)
        with self.assertRaises(SignupError):
            self.verify()
        self.assertEqual(self.counts(), (0, 0))

    def test_abandoned_signup_can_no_longer_resend_after_thirty_minutes(self):
        self.start()
        self.now += timedelta(minutes=21)
        with self.assertRaises(SignupError):
            self.service.resend(self.binding, self.ip)
        self.now += timedelta(minutes=9)
        self.assertIsNone(self.service.status(self.binding))
        with self.assertRaises(SignupError):
            self.service.resend(self.binding, self.ip)
        self.assertEqual(len(self.mail), 1)

    def test_five_incorrect_guesses_disable_current_code(self):
        self.start()
        for _ in range(5):
            with self.assertRaises(SignupError):
                self.verify("123456")
        with self.assertRaises(SignupError):
            self.verify()
        self.assertEqual(self.counts(), (0, 0))

    def test_provider_error_preserves_pending_details_without_usable_code(self):
        self.mail_result = OSError("mail provider offline")
        pending = self.start()
        self.assertFalse(pending["sent"])
        self.assertEqual(self.counts(), (0, 0))
        with self.assertRaises(SignupError):
            self.verify()
        self.mail_result = True
        self.now += timedelta(seconds=max(1, pending["resend_after"]))
        with patch("reader_signup.secrets.randbelow", return_value=90210):
            self.assertTrue(self.service.resend(self.binding, self.ip)["sent"])
        self.assertEqual(self.verify("090210")["email"], self.email)

    def test_existing_email_is_untouched_if_created_while_signup_pending(self):
        self.start()
        self.db.raw.execute("INSERT INTO users (username,email,password,verified) VALUES (?,?,?,1)",
                            ("existing", self.email.upper(), "existing-hash"))
        with self.assertRaises(SignupError) as conflict:
            self.verify()
        self.assertEqual(conflict.exception.status, 409)
        self.assertEqual(self.counts(), (1, 0))
        self.assertEqual(self.db.raw.execute("SELECT username,password FROM users").fetchall(),
                         [("existing", "existing-hash")])

    def test_welcome_queue_failure_rolls_back_account_and_keeps_code_retryable(self):
        self.start()
        with patch.object(self.lifecycle, "enqueue_message", side_effect=RuntimeError("fixture error")):
            with self.assertRaises(RuntimeError):
                self.verify()
        self.assertEqual(self.counts(), (0, 0))
        self.assertIsNotNone(self.service.status(self.binding))
        self.verify()
        self.assertEqual(self.counts(), (1, 1))

    def test_weak_password_does_not_create_a_signup_or_send_email(self):
        for password in ("short", "passwordpassword", "z" * 129):
            with self.subTest(password_length=len(password)), self.assertRaises((SignupError, ValueError)):
                self.service.start(self.binding, self.email, "Sara", "Khan", password, self.ip)
        self.assertIsNone(self.service.status(self.binding))
        self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(self.mail, [])

    def test_email_sends_are_capped_even_when_pending_signups_use_different_browsers(self):
        for number in range(5):
            self.assertTrue(self.start(binding=f"browser-{number}")["sent"])
        with self.assertRaises(AuthError) as blocked:
            self.start(binding="browser-limit")
        self.assertEqual(blocked.exception.status, 429)
        self.assertEqual(len(self.mail), 5)
        self.assertEqual(self.counts(), (0, 0))

    def test_same_names_receive_unique_handles_and_reserved_names_use_fallback(self):
        self.start()
        first = self.verify()["username"]
        self.start(binding="browser-b", email="second@example.test")
        second = self.verify(binding="browser-b")["username"]
        self.start(binding="browser-c", email="third@example.test", first_name="Admin", last_name="管理")
        third = self.verify(binding="browser-c")["username"]
        self.assertEqual(first, "sarakhan")
        self.assertEqual(len({first, second, third}), 3)
        for handle in (second, third):
            self.assertRegex(handle, r"^[a-z][a-z0-9]{2,19}$")
        self.assertNotIn("admin", third)


if __name__ == "__main__":
    unittest.main()
