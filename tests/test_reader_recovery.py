"""Password recovery regressions against disposable SQL and simulated delivery."""

import logging
import re
import secrets
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from threading import Barrier
from urllib.parse import urlsplit
from unittest.mock import patch

from flask import Flask, flash, jsonify, redirect, request, session, url_for
import mysql.connector

from account_store import Store
from database_resilience import DatabaseUnavailable
from studio_auth import StudioAuth, AuthError
from reader_recovery import ReaderRecovery, recovery_origin, recovery_telemetry
from test_account_services import DB
from test_security_regressions import load_function


class ReaderRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.db = DB()
        self.addCleanup(self.db.raw.close)
        self.db.raw.execute('CREATE TABLE password_resets(id INTEGER PRIMARY KEY,email TEXT,code TEXT,token TEXT,expires_at DATETIME)')
        self.db.raw.execute('INSERT INTO users (id,email) VALUES(1,?)', ('Reader@doco.example',))
        self.now = datetime(2026, 11, 24, 12)
        self.mail = []
        self.delivered = True
        self.app = Flask(__name__)
        self.app.config.update(TESTING=True, SECRET_KEY='fixture-only', PUBLIC_SITE_URL='https://doco.example')
        self.app.add_url_rule('/reset-password', 'reset_password', lambda: '')
        self.app.add_url_rule('/reset-password/<token>', 'old_reset', lambda token: '')
        self.store = Store(self.db)
        self.auth = StudioAuth(self.store, self.app.secret_key, self.send, logging.getLogger('fixture'), lambda: self.now)
        self.recovery = ReaderRecovery(self.store, self.auth, self.send, clock=lambda: self.now)
        self.app.extensions['reader_recovery'] = self.recovery
        scope = dict(app=self.app, request=request, session=session, jsonify=jsonify,
                     flash=flash, redirect=redirect, url_for=url_for, secrets=secrets,
                     AuthError=AuthError, recovery_origin=recovery_origin, re=re,
                     DatabaseUnavailable=DatabaseUnavailable, mysql_connector_module=mysql.connector,
                     make_reset_link_email=lambda link: link, IS_PRODUCTION=True,
                     render_template=lambda name, **context: (context.get('error') or name))
        for name in ('_recovery_response', 'is_valid_email'):
            load_function(name, scope)
        self.app.add_url_rule('/forgot-password', 'forgot_password', load_function('forgot_password', scope), methods=['GET', 'POST'])
        self.app.add_url_rule('/verify-code', 'verify_code', load_function('verify_code', scope), methods=['GET', 'POST'])
        self.client = self.app.test_client()

    def send(self, subject, email, message, html_body=None):
        self.mail.append((subject, email, message, html_body))
        return self.delivered

    def post(self, path, data, *, client=None, headers=None):
        return (client or self.client).post(path, data=data, base_url='https://doco.example',
            headers={'X-Requested-With': 'XMLHttpRequest', **(headers or {})})

    def start(self, email='Reader@doco.example', **kwargs):
        return self.post('/forgot-password', {'email': email}, **kwargs)

    def code(self):
        return re.search(r'\b[0-9]{6}\b', self.mail[-1][2]).group()

    def verify(self, code, **kwargs):
        return self.post('/verify-code', {'code': code, 'email': 'different@doco.example'}, **kwargs)

    def test_account_presence_has_same_status_and_body(self):
        exists = self.start()
        missing = self.start('absent@doco.example', client=self.app.test_client())
        self.assertEqual((exists.status_code, exists.get_json()), (missing.status_code, missing.get_json()))
        with patch.object(self.recovery, 'start', side_effect=mysql.connector.errors.OperationalError('fixture failure')):
            interrupted = self.start()
        self.assertEqual((interrupted.status_code, interrupted.get_json()), (missing.status_code, missing.get_json()))
        self.assertEqual(len(self.mail), 1)

    def test_new_code_is_six_digits_and_only_keyed_verifier_is_stored(self):
        self.assertEqual(self.start().status_code, 200)
        self.assertRegex(self.mail[0][2], r'\b[0-9]{6}\b')
        row = self.store.query("SELECT code_hash,attempts FROM security_otp WHERE purpose='reader_recovery'", one=True)
        self.assertRegex(row[0], r'^[0-9a-f]{64}$')
        self.assertEqual(row[1], 0)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM password_resets', one=True)[0], 0)

    def test_link_uses_configured_origin_and_stored_recipient(self):
        self.start()
        headers = {'Host': 'alternate.example', 'X-Forwarded-Host': 'forwarded.example',
                   'Forwarded': 'host=forwarded.example;proto=http'}
        # Same signed browser session, with a deliberately different request authority.
        with self.client.session_transaction(base_url='https://doco.example') as browser:
            start_session = dict(browser)
        with self.client.session_transaction(base_url='https://alternate.example') as browser:
            browser.update(start_session)
        response = self.verify(self.code(), headers=headers)
        self.assertEqual(response.status_code, 200)
        _, recipient, _, url = self.mail[-1]
        link = urlsplit(url)
        self.assertEqual((link.scheme, link.netloc, link.path, link.query),
                         ('https', 'doco.example', '/reset-password', ''))
        self.assertRegex(link.fragment, r'^[A-Za-z0-9_-]{43}$')
        self.assertEqual(recipient, 'Reader@doco.example')
        self.assertNotIn(link.fragment, response.get_data(as_text=True))

    def test_origin_rejects_invalid_or_missing_configuration(self):
        for invalid in (None, '', 'http://doco.example', 'http://localhost:5000',
                        'https://localhost', 'https://user@doco.example', 'https://doco.example/other',
                        'https://doco.example?#'):
            with self.subTest(origin=invalid):
                self.app.config['PUBLIC_SITE_URL'] = invalid
                self.assertEqual(self.start().status_code, 503)
        self.assertEqual(self.mail, [])
        self.assertEqual(recovery_origin('http://127.0.0.1:5000', production=False), 'http://127.0.0.1:5000')

    def test_attempt_exhaustion_is_browser_bound_and_persistent(self):
        self.start()
        correct = self.code()
        wrong = '000000' if correct != '000000' else '000001'
        other_browser = self.app.test_client()
        self.assertEqual(self.verify(correct, client=other_browser).status_code, 400)
        for _ in range(5):
            self.assertEqual(self.verify(wrong).status_code, 400)
        self.assertEqual(self.verify(correct).status_code, 400)
        row = self.store.query("SELECT attempts,consumed_at FROM security_otp WHERE purpose='reader_recovery'", one=True)
        self.assertEqual(row, (5, self.now))
        self.assertEqual(len(self.mail), 1)

    def test_expiry_at_exactly_ten_minutes(self):
        self.start()
        self.now += timedelta(minutes=10)
        self.assertEqual(self.verify(self.code()).status_code, 400)

    def test_success_cannot_be_replayed(self):
        self.start()
        code = self.code()
        self.assertEqual(self.verify(code).status_code, 200)
        self.assertEqual(self.verify(code).status_code, 400)
        self.assertEqual(len(self.mail), 2)

    def test_two_connections_can_only_issue_one_link_for_same_code(self):
        self.start()
        code = self.code()
        with self.client.session_transaction(base_url='https://doco.example') as browser:
            binding = browser['reader_recovery_browser']
        barrier = Barrier(2, timeout=8)

        class FileDB(DB):
            def __init__(self, path):
                self.raw = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES, isolation_level=None, timeout=8)
                self.connection = self

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'recovery.sqlite'
            db = FileDB(path)
            self.db.raw.backup(db.raw)

            def submit(ip):
                connection = FileDB(path)
                try:
                    store = Store(connection)
                    auth = StudioAuth(store, self.app.secret_key, self.send, logging.getLogger('fixture'), lambda: self.now)
                    recovery = ReaderRecovery(store, auth, self.send)
                    barrier.wait()
                    try:
                        recovery.verify('Reader@doco.example', binding, code, ip,
                                        link_for=lambda token: 'https://doco.example/reset-password#' + token,
                                        render_mail=lambda link: link)
                    except AuthError as error:
                        return error.status
                    return 200
                finally:
                    connection.raw.close()

            try:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    results = sorted(pool.map(submit, ['fixture-client-1', 'fixture-client-2']))
                self.assertEqual(results, [200, 400])
                self.assertEqual(len(self.mail), 2)
                self.assertEqual(Store(db).query("SELECT sent FROM security_otp WHERE purpose='reader_reset_link'"), [(1,)])
            finally:
                db.raw.close()

    def test_database_commit_failure_rolls_back_verification_before_delivery(self):
        self.start()
        code = self.code()
        commit = self.db.commit
        transactions = 0

        def commit_with_failure():
            nonlocal transactions
            transactions += 1
            if transactions == 2:
                raise mysql.connector.errors.OperationalError('fixture commit interrupted')
            commit()

        with patch.object(self.db, 'commit', side_effect=commit_with_failure):
            response = self.verify(code)
            self.assertEqual(response.status_code, 503)
            self.assertNotIn('fixture commit interrupted', response.get_data(as_text=True))
        self.assertEqual(len(self.mail), 1)
        self.assertEqual(self.store.query("SELECT purpose,consumed_at FROM security_otp"), [('reader_recovery', None)])
        self.assertEqual(self.verify(code).status_code, 200)

    def test_failed_delivery_activation_leaves_reset_link_inactive(self):
        self.start()
        code = self.code()
        commit = self.db.commit
        transactions = 0

        def commit_with_failure():
            nonlocal transactions
            transactions += 1
            if transactions == 3:
                raise mysql.connector.errors.OperationalError('fixture activation interrupted')
            commit()

        with patch.object(self.db, 'commit', side_effect=commit_with_failure):
            response = self.verify(code)
            self.assertEqual(response.status_code, 503)
            self.assertNotIn('fixture activation interrupted', response.get_data(as_text=True))
        self.assertEqual(len(self.mail), 2)
        self.assertEqual(self.store.query("SELECT sent FROM security_otp WHERE purpose='reader_reset_link'"), [(0,)])
        self.assertEqual(self.verify(code).status_code, 400)

    def test_address_client_rate_limit_does_not_block_recovery_from_another_client(self):
        self.start()
        original = self.code()
        for _ in range(7):
            self.assertEqual(self.start(client=self.app.test_client()).status_code, 200)
        self.assertEqual(len(self.mail), 5)
        self.recovery.start('Reader@doco.example', 'different-browser', 'different-client')
        self.assertEqual(len(self.mail), 6)
        self.assertEqual(self.verify(original).status_code, 200)

    def test_resend_replaces_only_this_browser_after_confirmed_delivery(self):
        self.start()
        original = self.code()
        other = self.app.test_client()
        self.start(client=other)
        other_code = self.code()
        self.start()
        self.assertEqual(len(self.mail), 2)
        self.now += timedelta(minutes=1)
        self.start()
        latest = self.code()
        self.assertNotEqual(original, latest)
        self.assertEqual(self.verify(original).status_code, 400)
        self.assertEqual(self.verify(latest).status_code, 200)
        self.assertEqual(self.verify(other_code, client=other).status_code, 200)

    def test_failed_code_delivery_is_neutral_and_preserves_active_code(self):
        original = self.start()
        code = self.code()
        self.now += timedelta(minutes=1)
        self.delivered = False
        failure = self.start()
        self.assertEqual((failure.status_code, failure.get_json()), (original.status_code, original.get_json()))
        failed = self.code()
        self.assertEqual(self.verify(failed).status_code, 400)
        self.delivered = True
        self.assertEqual(self.verify(code).status_code, 200)

    def test_failed_reset_delivery_leaves_link_inactive_and_code_spent(self):
        self.start()
        code = self.code()
        self.delivered = False
        self.assertEqual(self.verify(code).status_code, 503)
        self.assertEqual(self.verify(code).status_code, 400)
        self.assertEqual(self.store.query("SELECT sent,consumed_at FROM security_otp WHERE purpose='reader_reset_link'", one=True),
                         (0, self.now))

    def test_recovery_telemetry_is_excluded(self):
        for path in ('/forgot-password', '/verify-code', '/reset-password', '/reset-password/retired', '/api/brevo/webhook'):
            self.assertIsNone(recovery_telemetry({'request': {'url': 'https://doco.example' + path}}, {}))
        event = {'request': {'url': 'https://doco.example/books'}}
        self.assertIs(recovery_telemetry(event, {}), event)
