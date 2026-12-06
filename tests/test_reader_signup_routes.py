"""Exercise both reader registration entry points using Flask and synthetic mail."""

import hmac
import re
import secrets
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash as legacy_password_hash

from password_security import check_password_hash
from test_reader_signup import SignupFixture
from test_security_regressions import ROOT, load_function


class ReaderSignupRouteTests(SignupFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        app = self.app = Flask(__name__, template_folder=str(ROOT / "templates"))
        app.config.update(TESTING=True, SECRET_KEY="browser-fixture-secret", PUBLIC_SITE_URL="https://library.example")
        app.extensions.update(reader_signup=self.service, account_lifecycle=self.lifecycle, account_store=self.store)
        app.add_url_rule("/", "home", lambda: "Library")
        app.add_url_rule("/books", "all_books", lambda: "Books")
        app.add_url_rule("/learn", "learning_directory", lambda: "Learning Hubs")
        app.add_url_rule("/user/profile/<username>", "user_profile", lambda username: "Profile: " + username)
        self.db.raw.executescript("""
            ALTER TABLE users ADD COLUMN avatar_url TEXT;
            ALTER TABLE user_streaks ADD COLUMN last_login_date DATE;
            ALTER TABLE user_streaks ADD COLUMN streak_count INTEGER;
            ALTER TABLE user_streaks ADD COLUMN longest_streak INTEGER;
        """)
        scope = dict(app=app, abort=abort, flash=flash, jsonify=jsonify, redirect=redirect,
                     render_template=render_template, request=request, session=session, url_for=url_for,
                     hmac=hmac, secrets=secrets, mysql=self.db, datetime=datetime, timedelta=timedelta,
                     check_password_hash=check_password_hash, check_login_backoff=lambda *args: (False, 0),
                     clear_login_backoff=lambda *args: None, record_login_failure=lambda *args: 1,
                     is_official_user=lambda uid: False, award_points=lambda *args, **kwargs: None,
                     make_verification_email=lambda name, link: link,
                     send_email_notification=self.send_mail,
                     is_valid_email=lambda email: bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)))
        self.load_routes(scope)
        self.service.welcome_message = scope["_signup_welcome_message"]
        self.browser = app.test_client()

    def load_routes(self, scope):
        self.app.before_request(load_function("csrf_protect", scope))
        for helper in ("_signup_response", "_signup_recover", "_signup_delivered",
                       "_begin_reader_session", "_signup_welcome_message"):
            load_function(helper, scope)
        for route, endpoint, methods in (
            ("/user/signup", "user_signup", ("GET", "POST")),
            ("/user/signup/verify", "user_signup_verify", ("GET", "POST")),
            ("/user/signup/resend", "user_signup_resend", ("POST",)),
            ("/user/signup/change-email", "user_signup_change_email", ("POST",)),
            ("/user/login", "user_login", ("GET", "POST")),
            ("/verify/<token>", "verify_email", ("GET",)),
        ):
            self.app.add_url_rule(route, endpoint, load_function(endpoint, scope), methods=methods)

    def post(self, path, values=None, *, ajax=True, browser=None, csrf=True):
        if browser is None:
            browser = self.browser
        values = dict(values or {})
        if csrf:
            with browser.session_transaction() as state:
                values["_csrf_token"] = state.setdefault("_csrf_token", "test-csrf")
        headers = {"X-Requested-With": "XMLHttpRequest"} if ajax else {}
        return browser.post(path, data=values, headers=headers)

    def submit_signup(self, *, ajax=True):
        with patch("reader_signup.secrets.randbelow", return_value=5423):
            return self.post("/user/signup", dict(first_name="Sara", last_name="Khan", email=self.email,
                                                 password=self.password), ajax=ajax)

    def assert_signed_in(self):
        with self.browser.session_transaction() as state:
            self.assertEqual(state["user_name"], "sarakhan")
            self.assertEqual(state["email"], self.email)
            self.assertEqual(state["user_id"], self.db.raw.execute("SELECT id FROM users").fetchone()[0])

    def assert_pending(self):
        self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(len(self.mail), 1)
        self.assertIn("005423", self.mail[0][2])
        with self.browser.session_transaction() as state:
            self.assertNotIn("user_id", state)
            self.assertNotIn("005423", repr(dict(state)))
            self.assertNotIn(self.password, repr(dict(state)))

    def test_sign_in_gives_same_feedback_for_incorrect_email_and_password(self):
        self.submit_signup()
        self.post("/user/signup/verify", {"code": "005423"})
        browser = self.app.test_client()
        for ajax in (True, False):
            feedback = []
            for email in (self.email, "another-reader@example.test"):
                result = self.post("/user/login", {"email": email, "password": "incorrect-passphrase"},
                                   ajax=ajax, browser=browser)
                self.assertEqual(result.status_code, 401)
                feedback.append(result.json["error"] if ajax else b"The email or password is incorrect." in result.data)
            self.assertEqual(feedback[0], feedback[1])
            self.assertTrue(feedback[0])

    def test_popup_signup_waits_for_otp_then_signs_in_and_opens_profile(self):
        initial = self.submit_signup()
        self.assertEqual(initial.status_code, 200)
        self.assertEqual(initial.headers["Cache-Control"], "no-store")
        self.assertEqual(initial.json["step"], "verify")
        self.assertEqual(initial.json["resend_after"], 60)
        self.assert_pending()

        verified = self.post("/user/signup/verify", {"code": "005423"})
        self.assertEqual(verified.status_code, 200)
        self.assertEqual(verified.json["redirect"], "/user/profile/sarakhan")
        self.assert_signed_in()
        self.assertEqual(self.counts(), (1, 1))
        key = self.db.raw.execute("SELECT event_key FROM lifecycle_mail").fetchone()[0]
        self.lifecycle.deliver_mail(event_key=key)
        self.assertIn("Welcome", self.mail[-1][0])
        self.assertEqual(self.mail[-1][1], self.email)
        self.assertIn("https://library.example/user/profile/sarakhan", self.mail[-1][2])
        self.assertEqual(len(self.mail), 2)

    def test_native_signup_redirects_to_usable_code_form_without_javascript(self):
        initial = self.submit_signup(ajax=False)
        self.assertIn(initial.status_code, (302, 303))
        self.assertEqual(initial.location, "/user/signup/verify")
        self.assert_pending()
        verification_form = self.browser.get(initial.location)
        self.assertEqual(verification_form.status_code, 200)
        for marker in (b'name="code"', b'autocomplete="one-time-code"', b'/user/signup/resend'):
            self.assertTrue(marker in verification_form.data, f"Verification form is missing {marker!r}")
        verified = self.post("/user/signup/verify", {"code": "005423"}, ajax=False)
        self.assertIn(verified.status_code, (302, 303))
        self.assertEqual(verified.location, "/user/profile/sarakhan")
        self.assert_signed_in()

    def test_other_browser_and_missing_csrf_cannot_complete_signup(self):
        self.submit_signup()
        tokenless = self.post("/user/signup/verify", {"code": "005423"}, csrf=False)
        self.assertEqual(tokenless.status_code, 403)
        other_browser = self.app.test_client()
        foreign = self.post("/user/signup/verify", {"code": "005423"}, browser=other_browser)
        self.assertIn(foreign.status_code, (400, 403, 410))
        with other_browser.session_transaction() as state:
            self.assertNotIn("user_id", state)
        self.assert_pending()

    def test_delivery_error_returns_retryable_verification_view(self):
        self.mail_result = False
        pending = self.submit_signup()
        self.assertEqual(pending.status_code, 503)
        self.assertEqual(pending.json["step"], "verify")
        self.assertEqual(pending.json["resend_after"], 0)
        self.assert_pending()
        self.mail_result = True
        with patch("reader_signup.secrets.randbelow", return_value=95124):
            resend = self.post("/user/signup/resend")
        self.assertEqual(resend.status_code, 200)
        self.assertIn("095124", self.mail[-1][2])
        self.assertEqual(self.post("/user/signup/verify", {"code": "095124"}).status_code, 200)

    def test_popup_can_change_email_without_activating_the_old_address(self):
        self.submit_signup()
        changed = self.post("/user/signup/change-email")
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(changed.json["step"], "signup")
        expired = self.post("/user/signup/verify", {"code": "005423"})
        self.assertEqual(expired.status_code, 410)
        self.assertEqual(self.counts(), (0, 0))

    def test_existing_reader_can_login_with_previous_password_and_avatar(self):
        password = "oldPass8"
        self.db.raw.execute(
            "INSERT INTO users (username,email,password,verified,avatar_url) VALUES (?,?,?,?,?)",
            ("existingreader", self.email, legacy_password_hash(password), 1, "/avatar.png"),
        )
        login = self.post("/user/login", dict(email=self.email, password=password))
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.json["redirect"], "/")
        with self.browser.session_transaction() as state:
            self.assertEqual(state["user_name"], "existingreader")
            self.assertEqual(state["avatar_url"], "/avatar.png")
        self.assertEqual(self.mail, [])

    def test_legacy_link_enables_previous_pending_account_before_delivering_welcome(self):
        self.db.raw.execute(
            "INSERT INTO users (id,username,email,password,verified,verification_token,first_name) VALUES (?,?,?,?,?,?,?)",
            (10, "oldreader", self.email, "existing-hash", 0, "legacy-link", "Sara"),
        )
        with self.store.transaction() as cursor:
            self.lifecycle.enqueue_message(cursor, "welcome:10", 10, self.email,
                                           "Old premature welcome", "Old text", "<p>Old text</p>")
        self.lifecycle.deliver_mail(event_key="welcome:10")
        self.assertEqual(self.mail, [])
        for _ in range(2):
            self.assertEqual(self.browser.get("/verify/legacy-link").status_code, 302)
        self.assertEqual(self.db.raw.execute("SELECT verified,verification_token FROM users").fetchone(), (1, None))
        self.assertEqual(self.counts(), (1, 1))
        self.lifecycle.deliver_mail(event_key="welcome:10")
        self.assertEqual(len(self.mail), 1)
        self.assertIn("@oldreader", self.mail[0][2])
        self.assertIn("https://library.example/books", self.mail[0][2])


if __name__ == "__main__":
    unittest.main()
