"""Reader security and measured counters, using a disposable local database."""
import logging
import unittest
from datetime import datetime, timedelta
from flask import Flask
from pathlib import Path
from unittest.mock import patch
from test_account_services import DB
from account_store import Store
from reader_recovery import LINK_PURPOSE, reset_address_digest, reset_digest
from account_lifecycle import AccountLifecycle
from studio_auth import StudioAuth, AuthError
from password_security import generate_password_hash, check_password_hash

try:
    from reader_settings import ReaderSettings
except ImportError:
    ReaderSettings = None
try:
    from public_metrics import monthly_active_members
except ImportError:
    monthly_active_members = None


class ReaderSettingsTests(unittest.TestCase):
    def setUp(self):
        self.db = DB()
        self.store = Store(self.db)
        self.now = datetime(2026, 10, 31, 12)
        self.auth = StudioAuth(self.store, 'isolated', lambda *a, **k: True,
                               logging.getLogger('test'), lambda: self.now)
        self.life = AccountLifecycle(self.store, lambda *a, **k: True,
                                    logging.getLogger('test'), lambda uid: False,
                                    lambda: self.now)
        self.old_hash = generate_password_hash('current-passphrase')
        self.db.raw.execute('INSERT INTO users(id,username,email,password,verified) VALUES(1,?,?,?,1)',
                            ('reader', 'reader@example.test', self.old_hash))
        self.db.raw.execute('CREATE TABLE password_resets(id INTEGER PRIMARY KEY,email TEXT,token TEXT,expires_at DATETIME)')
        self.db.raw.execute('INSERT INTO password_resets VALUES(1,?,?,?)',
                            ('reader@example.test', 'reset-token', self.now + timedelta(minutes=30)))
        self.reset_key = 'A' * 43
        key = reset_digest(self.auth, self.reset_key)
        self.db.raw.execute('INSERT INTO security_otp (challenge_id,purpose,user_id,binding_hash,code_hash,created_at,expires_at,sent) '
                            'VALUES (?,?,1,?,?,?, ?,1)',
                            (key, LINK_PURPOSE, reset_address_digest(self.auth, 'reader@example.test'), key,
                             self.now, self.now + timedelta(minutes=30)))

    def service(self):
        self.assertIsNotNone(ReaderSettings, 'Reader Settings service is not implemented')
        return ReaderSettings(self.store, self.auth, self.life, clock=lambda: self.now)

    def test_current_password_is_required_and_failed_attempt_does_not_write(self):
        service = self.service()
        with self.assertRaises(AuthError):
            service.change_password(1, 'wrong-password', 'a-new-passphrase', 'a-new-passphrase', 'test-ip')
        self.assertEqual(self.store.query('SELECT password FROM users WHERE id=1', one=True)[0], self.old_hash)
        self.assertEqual(self.life.version(1), 0)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM password_resets', one=True)[0], 1)

    def test_valid_change_revokes_sessions_and_reset_links(self):
        service = self.service()
        session_token = self.auth.new_session(1, self.auth.digest(self.old_hash))
        challenge = self.auth.issue(1, 'account_delete', 'binding', 'reader@example.test', 'ip')
        service.change_password(1, 'current-passphrase', 'a-new-passphrase', 'a-new-passphrase', 'test-ip')
        updated = self.store.query('SELECT password FROM users WHERE id=1', one=True)[0]
        self.assertTrue(check_password_hash(updated, 'a-new-passphrase'))
        self.assertFalse(check_password_hash(updated, 'current-passphrase'))
        self.assertFalse(self.life.active_session(1, 0))
        self.assertFalse(self.auth.valid_session(session_token, 1))
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM password_resets', one=True)[0], 0)
        self.assertIsNotNone(self.store.query('SELECT consumed_at FROM security_otp WHERE challenge_id=%s', (challenge,), one=True)[0])

    def test_confirmation_length_and_reuse_are_rejected(self):
        service = self.service()
        for new, confirm in [('short', 'short'), ('x'*129, 'x'*129),
                             ('a-new-passphrase', 'different-password'),
                             ('current-passphrase', 'current-passphrase')]:
            with self.subTest(new_length=len(new)), self.assertRaises(AuthError):
                service.change_password(1, 'current-passphrase', new, confirm, 'test-ip')
        self.assertEqual(self.life.version(1), 0)

    def test_reset_is_single_use_and_revokes_existing_sessions(self):
        service = self.service()
        service.reset_password(self.reset_key, 'recovered-password', 'recovered-password')
        self.assertFalse(self.life.active_session(1, 0))
        with self.assertRaises(AuthError):
            service.reset_password(self.reset_key, 'another-password', 'another-password')

    def test_expired_reset_cannot_change_password(self):
        service = self.service()
        self.now += timedelta(minutes=30)
        with self.assertRaises(AuthError):
            service.reset_password(self.reset_key, 'recovered-password', 'recovered-password')
        self.assertEqual(self.life.version(1), 0)

    def test_reset_link_is_revoked_when_stored_mailbox_changes(self):
        service = self.service()
        self.db.raw.execute('UPDATE users SET email=? WHERE id=1', ('other@example.test',))
        with self.assertRaises(AuthError):
            service.reset_password(self.reset_key, 'recovered-password', 'recovered-password')
        self.assertEqual(self.life.version(1), 0)

    def test_login_started_before_password_change_cannot_accept_old_password_snapshot(self):
        # Simulate a password check that finished just before another request changed it.
        self.service().change_password(1, 'current-passphrase', 'a-new-passphrase', 'a-new-passphrase', 'ip')
        with self.assertRaises(AuthError):
            self.life.on_login(1, password_hash=self.old_hash)

    def test_recovery_code_get_renders_without_database_lookup(self):
        from flask import request, session, redirect, url_for
        from test_security_regressions import load_function
        app = Flask(__name__)
        app.secret_key = 'fixture-only'
        app.add_url_rule('/forgot-password', 'forgot_password', lambda: 'forgot')
        view = load_function('verify_code', dict(request=request, session=session,
                             render_template=lambda template, **context: template,
                             redirect=redirect, url_for=url_for))
        app.add_url_rule('/verify-code', 'verify_code', view, methods=['GET'])
        client = app.test_client()
        with client.session_transaction() as browser:
            browser.update(reader_recovery_email='reader@example.test', reader_recovery_browser='fixture')
        response = client.get('/verify-code')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'user/verify_code.html', response.data)

    def test_recovery_forms_render_as_native_csrf_protected_posts(self):
        import hmac
        import secrets
        from bs4 import BeautifulSoup
        from flask import abort, render_template, request, session
        from test_security_regressions import load_function

        templates = Path(__file__).resolve().parents[1] / 'templates'
        app = Flask(__name__, template_folder=str(templates))
        app.config.update(TESTING=True, SECRET_KEY='isolated')
        app.before_request(load_function('csrf_protect', dict(
            request=request, session=session, abort=abort, secrets=secrets, hmac=hmac)))
        for endpoint, location, template, context in (
            ('forgot_password', '/forgot-password', 'forgot_password', {}),
            ('verify_code', '/verify-code', 'verify_code', {'email': 'reader@example.test'}),
        ):
            app.add_url_rule(location, endpoint, lambda name=template, values=context: (
                render_template(f'user/{name}.html', **values) if request.method == 'GET'
                else ('', 204)), methods=['GET', 'POST'])

        client = app.test_client()
        for location in ('/forgot-password', '/verify-code'):
            with self.subTest(location=location):
                response = client.get(location)
                self.assertEqual(response.status_code, 200)
                form = BeautifulSoup(response.data, 'html.parser').find('form', action=location)
                self.assertIsNotNone(form)
                self.assertEqual(form['method'].lower(), 'post')
                self.assertIsNotNone(form.find('button', type='submit'))
                self.assertEqual(client.post(location).status_code, 403)
                token_field = form.find('input', attrs={'name': '_csrf_token'})
                self.assertTrue(token_field and token_field.get('value'), 'Missing rendered CSRF token')
                self.assertEqual(client.post(location, data={'_csrf_token': token_field['value']}).status_code, 204)
                if location == '/verify-code':
                    self.assertEqual(form.find('input', attrs={'name': 'code'})['autocomplete'], 'one-time-code')
                else:
                    self.assertIsNotNone(form.find('input', attrs={'name': 'email'}))

    def test_settings_requires_reader_login(self):
        from account_routes import register_accounts
        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY='isolated')
        app.add_url_rule('/user/login', 'user_login', lambda: 'sign in')
        with patch('admin.security.protected_account', lambda uid: False):
            register_accounts(app, dict(mysql=self.db, send_email_notification=lambda *a, **k: True))
        response = app.test_client().get('/user/settings')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/user/login'))

    def test_signed_in_deletion_page_uses_workspace_protection(self):
        from account_routes import register_accounts
        app=Flask(__name__)
        app.secret_key='isolated-fixture'
        with patch('admin.security.protected_account',lambda uid:True):
            register_accounts(app,dict(mysql=self.db,send_email_notification=lambda *a,**kw:True))
        with patch('account_routes.render_template',lambda template,**ctx:'protected' if ctx['protected'] else 'reader'):
            client=app.test_client()
            with client.session_transaction() as state: state.update(user_id=1,account_version=0)
            response=client.get('/user/account-deletion')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data,b'protected')

    def test_settings_csrf_and_successful_change(self):
        from pathlib import Path
        from flask import request, session, abort
        import secrets, hmac
        from test_security_regressions import load_function
        from account_routes import register_accounts
        root = Path(__file__).resolve().parents[1]
        app = Flask(__name__, template_folder=str(root/'templates'), static_folder=str(root/'static'))
        app.config.update(TESTING=True, SECRET_KEY='isolated')
        app.before_request(load_function('csrf_protect', dict(request=request, session=session, abort=abort, secrets=secrets, hmac=hmac)))
        app.add_url_rule('/', 'home', lambda: 'home')
        app.add_url_rule('/user/login', 'user_login', lambda: 'sign in')
        app.add_url_rule('/cookies', 'cookies_policy', lambda: 'cookies')
        app.add_url_rule('/privacy', 'privacy_policy', lambda: 'privacy')
        with patch('admin.security.protected_account', lambda uid: False):
            register_accounts(app, dict(mysql=self.db, send_email_notification=lambda *a, **k: True))
        client = app.test_client()
        with client.session_transaction() as state:
            state.update(user_id=1, account_version=0, user_name='reader')
        page = client.get('/user/settings')
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'Current password', page.data)
        self.assertIn(b'/user/account-deletion', page.data)
        self.assertEqual(client.post('/user/settings', data={}).status_code, 403)
        with client.session_transaction() as state:
            token = state['_csrf_token']
        code = client.post('/user/account-deletion', data={'_csrf_token':token, 'action':'send', 'return_to':'settings'})
        self.assertEqual(code.status_code, 302)
        self.assertTrue(code.location.endswith('/user/settings#delete-account'))
        with client.session_transaction() as state:
            self.assertTrue(state.get('deletion_challenge'))
        result = client.post('/user/settings', data={'_csrf_token':token,
                             'current_password':'current-passphrase','password':'a-new-passphrase',
                             'confirm_password':'a-new-passphrase'})
        self.assertEqual(result.status_code, 302)
        with client.session_transaction() as state:
            self.assertNotIn('user_id', state)

    def test_monthly_count_excludes_guests_duplicates_deleted_and_old_activity(self):
        self.assertIsNotNone(monthly_active_members, 'Measured monthly users is not implemented')
        for uid in (2, 3):
            self.db.raw.execute('INSERT INTO users(id) VALUES(?)', (uid,))
        today = self.now.date()
        for days_ago, uid in [(0, 0), (0, 1), (1, 1), (29, 2), (30, 3), (0, 999), (-1, 3)]:
            self.db.raw.execute('INSERT INTO activity_daily(activity_day,user_id,page_views,reads,downloads,last_seen) VALUES(?,?,1,0,0,?)',
                                (today - timedelta(days=days_ago), uid, self.now))
        self.assertEqual(monthly_active_members(self.store, today), 2)


if __name__ == '__main__':
    unittest.main()
