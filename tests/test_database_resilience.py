"""DB outage boundaries use local stubs and AST; never import configured app."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from flask import Blueprint, Flask, g, jsonify, render_template, request, session

from test_security_regressions import load_function

ROOT = Path(__file__).resolve().parents[1]


class DatabaseResilienceTests(unittest.TestCase):
    def account_hook(self, name, scope):
        tree = ast.parse((ROOT / 'account_routes.py').read_text(encoding='utf-8-sig'))
        fn = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name)
        fn.decorator_list = []
        exec(compile(ast.Module(body=[fn], type_ignores=[]), 'isolated-account-hook', 'exec'), scope)
        return scope[name]

    def test_connections_are_lazy_bounded_and_release_even_if_close_fails(self):
        from database_resilience import BoundedConnections, DatabaseUnavailable
        connect = Mock(return_value=SimpleNamespace(close=Mock(side_effect=OSError('offline'))))
        provider = BoundedConnections(connect, {'connection_timeout': 3}, limit=1)
        connect.assert_not_called()
        lease = provider.get_connection()
        with self.assertRaises(DatabaseUnavailable):
            provider.get_connection()
        self.assertEqual(connect.call_count, 1)
        with self.assertRaises(OSError):
            lease.close()
        lease.close()
        provider.get_connection()
        self.assertEqual(connect.call_count, 2)

    def test_request_reuses_connection_without_ping_and_does_not_retry_failure(self):
        from database_resilience import request_connection, DatabaseUnavailable
        app = Flask(__name__)
        raw = SimpleNamespace(ping=Mock())
        provider = SimpleNamespace(get_connection=Mock(return_value=raw))
        with app.app_context():
            self.assertIs(request_connection(provider, g), raw)
            self.assertIs(request_connection(provider, g), raw)
            raw.ping.assert_not_called()
        provider.get_connection.side_effect = OSError('sensitive fixture connection details')
        with app.app_context():
            for _ in range(3):
                with self.assertRaises(DatabaseUnavailable) as error:
                    request_connection(provider, g)
                self.assertNotIn('sensitive', str(error.exception))
        self.assertEqual(provider.get_connection.call_count, 2)

    def test_failed_connection_does_not_poison_the_next_request(self):
        from database_resilience import request_connection, DatabaseUnavailable
        app = Flask(__name__)
        provider = SimpleNamespace(get_connection=Mock(side_effect=[OSError(), object()]))
        with app.app_context(), self.assertRaises(DatabaseUnavailable):
            request_connection(provider, g)
        with app.app_context():
            self.assertIsNotNone(request_connection(provider, g))

    def test_failed_connect_releases_capacity_and_passes_bounded_driver_timeouts(self):
        from database_resilience import BoundedConnections, DatabaseUnavailable
        connect = Mock(side_effect=[OSError(), SimpleNamespace(close=Mock())])
        config = dict(connection_timeout=3, read_timeout=3, write_timeout=3)
        provider = BoundedConnections(connect, config, limit=1)
        with self.assertRaises(DatabaseUnavailable):
            provider.get_connection()
        provider.get_connection().close()
        connect.assert_called_with(**config)

    def test_site_setting_values_and_missing_rows_are_request_local(self):
        cursor = Mock()
        cursor.fetchone.side_effect = [('42',), None, ('99',)]
        scope = dict(mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: cursor)), g=g)
        get = load_function('get_site_setting', scope)
        app = Flask(__name__)
        with app.app_context():
            self.assertEqual(get('official_user_id'), '42')
            self.assertEqual(get('official_user_id'), '42')
            self.assertEqual(get('missing', 'a'), 'a')
            self.assertEqual(get('missing', 'b'), 'b')
        with app.app_context():
            self.assertEqual(get('official_user_id'), '99')
        self.assertEqual(cursor.execute.call_count, 3)
        self.assertEqual(cursor.close.call_count, 3)

    def test_failed_setting_lookup_never_becomes_a_default_authorization_value(self):
        cursor = Mock()
        cursor.execute.side_effect = OSError('offline')
        get = load_function('get_site_setting', dict(mysql=SimpleNamespace(
            connection=SimpleNamespace(cursor=lambda: cursor)), g=g))
        app = Flask(__name__)
        with app.app_context():
            for _ in range(2):
                with self.assertRaises(OSError):
                    get('official_user_id', '1')
        self.assertEqual(cursor.execute.call_count, 1)
        self.assertEqual(cursor.close.call_count, 1)

    def test_public_lesson_does_not_require_a_database_category(self):
        import learning_content
        from jinja2 import TemplateNotFound
        scope = dict(vars(learning_content), mysql=Mock(), TemplateNotFound=TemplateNotFound,
                     abort=lambda code: self.fail(f'Unexpected abort {code}'),
                     category_to_slug=lambda value: 'python',
                     render_template=lambda name, **ctx: (name, ctx))
        scope['mysql'].connection.cursor.side_effect = AssertionError('lesson touched DB')
        view = load_function('category_module', scope)
        name, context = view('python', 'beginner')
        self.assertEqual(name, 'user/python/beginner.html')
        self.assertEqual(context['category'], 'Python')
        self.assertTrue(context['lessons'])

    def test_outage_responses_are_honest_sanitized_503_and_json_for_apis(self):
        from database_resilience import DatabaseUnavailable
        app = Flask(__name__, template_folder=str(ROOT / 'templates'))
        app.secret_key = 'isolated-fixture'
        scope = dict(request=request, render_template=render_template, jsonify=jsonify, g=g)
        handler = load_function('database_unavailable', scope)
        app.register_error_handler(DatabaseUnavailable, handler)
        app.add_url_rule('/books', 'books', lambda: (_ for _ in ()).throw(DatabaseUnavailable()))
        app.add_url_rule('/api/books/1', 'api_book', lambda: (_ for _ in ()).throw(DatabaseUnavailable()))
        app.add_url_rule('/static/<path:filename>', 'static_fixture', lambda filename: '')
        client = app.test_client()
        html = client.get('/books')
        self.assertEqual(html.status_code, 503)
        self.assertIn(b'Learning guides', html.data)
        self.assertIn(b'unavailable', html.data)
        self.assertEqual(html.headers['Retry-After'], '15')
        payload = client.get('/api/books/1')
        self.assertEqual(payload.status_code, 503)
        self.assertEqual(payload.json['code'], 'database_unavailable')
        self.assertNotIn('success', payload.json)

    def test_protected_action_does_not_run_when_reader_validation_times_out(self):
        from database_resilience import DatabaseUnavailable
        app = Flask(__name__)
        app.secret_key = 'isolated-fixture'
        lifecycle = SimpleNamespace(active_session=Mock(side_effect=DatabaseUnavailable()))
        action = Mock(return_value='saved')
        hook = self.account_hook('revoke_old_reader_sessions', dict(request=request,
            session=session, lifecycle=lifecycle))
        app.before_request(hook)
        app.register_error_handler(DatabaseUnavailable, lambda error: ('unavailable', 503))
        app.add_url_rule('/save', 'save', lambda: action(), methods=['POST'])
        client = app.test_client()
        with client.session_transaction() as state:
            state.update(user_id=9, account_version=2)
        response = client.post('/save')
        self.assertEqual(response.status_code, 503)
        action.assert_not_called()
        lifecycle.active_session.assert_called_once_with(9, 2)
        with client.session_transaction() as state:
            self.assertEqual(state['user_id'], 9)

    def test_studio_outage_does_not_rerun_authentication_during_error_rendering(self):
        from admin.studio import add_studio_pages
        from database_resilience import DatabaseUnavailable

        app = Flask(__name__, template_folder=str(ROOT / 'templates'))
        app.config.update(TESTING=True, SECRET_KEY='isolated-fixture')
        reader = SimpleNamespace(active_session=Mock(side_effect=DatabaseUnavailable()))
        app.before_request(self.account_hook('revoke_old_reader_sessions', dict(
            request=request, session=session, lifecycle=reader)))
        handler = load_function('database_unavailable', dict(request=request, render_template=render_template, jsonify=jsonify))
        app.register_error_handler(DatabaseUnavailable, handler)

        admin = Blueprint('admin', __name__, url_prefix='/admin-studio')
        add_studio_pages(admin, dict(mysql=Mock(), limiter=SimpleNamespace(limit=lambda *a, **k: lambda fn: fn)))
        action = Mock(return_value='saved')
        admin.add_url_rule('/support-issues/<key>', 'support_ticket', lambda key: action(), methods=['GET', 'POST'])
        admin.add_url_rule('/support-issues', 'support_tickets', lambda: 'Ticket queue')
        app.register_blueprint(admin)
        client = app.test_client()
        with client.session_transaction() as state:
            state.update(user_id=9, account_version=2, studio_user_id=1, studio_token='fixture-token')

        location = '/admin-studio/support-issues/' + 'a' * 32
        with patch('admin.studio.identity', side_effect=DatabaseUnavailable()) as studio_identity:
            page = client.get(location)
            denied = client.post(location, data={'action': 'approve_removal'})
        self.assertEqual(page.status_code, 503)
        self.assertEqual(denied.status_code, 503)
        self.assertEqual(denied.headers['Retry-After'], '15')
        self.assertIn(b'Check ticket status', denied.data)
        self.assertIn(location.encode(), denied.data)
        self.assertIn(b'Escalated issues', page.data)
        self.assertEqual(studio_identity.call_count, 2)
        reader.active_session.assert_not_called()
        action.assert_not_called()
        with client.session_transaction() as state:
            self.assertEqual(state['studio_token'], 'fixture-token')
            self.assertEqual(state['user_id'], 9)

    def test_revoked_reader_cannot_reach_protected_action_as_signed_in(self):
        app = Flask(__name__)
        app.secret_key = 'isolated-fixture'
        lifecycle = SimpleNamespace(active_session=Mock(return_value=False))
        app.before_request(self.account_hook('revoke_old_reader_sessions',
            dict(request=request, session=session, lifecycle=lifecycle)))
        app.add_url_rule('/save', 'save', lambda: ('saved', 200) if session.get('user_id') else ('sign in', 401), methods=['POST'])
        client = app.test_client()
        with client.session_transaction() as state:
            state.update(user_id=9, account_version=2)
        self.assertEqual(client.post('/save').status_code, 401)

    def test_public_help_and_lessons_with_reader_cookie_do_no_db_hook_work(self):
        from datetime import datetime
        app = Flask(__name__)
        app.secret_key = 'isolated-fixture'
        lifecycle = SimpleNamespace(active_session=Mock(side_effect=AssertionError('DB lookup')))
        store = SimpleNamespace(transaction=Mock(side_effect=AssertionError('DB activity write')))
        app.before_request(self.account_hook('revoke_old_reader_sessions',
            dict(request=request, session=session, lifecycle=lifecycle)))
        app.after_request(self.account_hook('track_activity',
            dict(request=request, session=session, g=g, store=store, app=app, datetime=datetime)))
        app.add_url_rule('/contact', 'contact_page', lambda: 'local help')
        app.add_url_rule('/help', 'help_center', lambda: ('Help articles unavailable', 503))
        app.add_url_rule('/help/<key>', 'help_article_public', lambda key: 'Published help article')
        app.add_url_rule('/learn/<slug>/<module>', 'category_module', lambda **args: 'local guide')
        client = app.test_client()
        with client.session_transaction() as state:
            state['user_id'] = 9
        for path, expected in (('/contact', 200), ('/help', 503), ('/help/article', 200),
                               ('/learn/python/beginner', 200)):
            self.assertEqual(client.get(path).status_code, expected)
        lifecycle.active_session.assert_not_called()
        store.transaction.assert_not_called()

    def test_display_context_does_not_start_db_work_for_local_or_error_pages(self):
        app = Flask(__name__)
        lookup = Mock(side_effect=AssertionError('optional DB lookup'))
        common = load_function('inject_common', dict(session=session, app=app,
            is_official_user=lookup, studio_content_setting=lookup))
        for endpoint in ('contact_page', 'unrelated_page'):
            with app.test_request_context('/contact'):
                request.url_rule = SimpleNamespace(endpoint=endpoint)
                self.assertEqual(common()['site_content'], {})
        lookup.assert_not_called()

    def test_network_and_driver_timeouts_return_503_but_data_errors_remain_500(self):
        import mysql.connector as driver
        from mysql.connector.errors import ReadTimeoutError, WriteTimeoutError
        app = Flask(__name__)
        scope = dict(app=app, database_unavailable=lambda error: ('unavailable', 503),
                     internal_error=lambda error: ('failed', 500))
        handler = load_function('database_connector_error', scope)
        for error in (driver.InterfaceError('sensitive host'), driver.OperationalError(), ReadTimeoutError(), WriteTimeoutError()):
            self.assertEqual(handler(error)[1], 503)
        self.assertEqual(handler(driver.IntegrityError())[1], 500)

    def test_writes_invalidate_only_committed_setting_cache_and_never_claim_success_on_error(self):
        app = Flask(__name__)
        cursor = Mock()
        connection = SimpleNamespace(cursor=lambda: cursor, commit=Mock())
        setter = load_function('set_site_setting', dict(mysql=SimpleNamespace(connection=connection), g=g))
        with app.app_context():
            g.site_setting_rows = {'official_user_id': ('2',)}
            g.official_user_id = '2'
            setter('official_user_id', '3')
            self.assertNotIn('official_user_id', g.site_setting_rows)
            self.assertNotIn('official_user_id', g)
            connection.commit.side_effect = OSError('offline')
            with self.assertRaises(OSError):
                setter('official_user_id', '4')
        self.assertEqual(cursor.close.call_count, 2)

    def test_learning_directory_has_local_subjects_when_connection_is_unavailable(self):
        from database_resilience import DatabaseUnavailable
        view = load_function('learning_directory', dict(mysql=SimpleNamespace(
            connection=SimpleNamespace(cursor=Mock(side_effect=DatabaseUnavailable()))),
            render_template=lambda name, **context: context))
        subjects = view()['subjects']
        self.assertIn(dict(name='Python', slug='python'), subjects)

    def test_official_identity_does_not_contribute_reader_activity_metrics(self):
        from datetime import datetime
        app = Flask(__name__)
        app.secret_key = 'isolated-fixture'
        store = SimpleNamespace(transaction=Mock(side_effect=AssertionError('Official reader metrics')))
        official = Mock(return_value=True)
        hook = self.account_hook('track_activity', dict(request=request, session=session, g=g,
            store=store, app=app, datetime=datetime, svc={'is_official_user': official}))
        app.after_request(hook)
        app.add_url_rule('/books', 'books', lambda: 'books')
        client = app.test_client()
        with client.session_transaction() as state:
            state['user_id'] = 7
        self.assertEqual(client.get('/books').status_code, 200)
        official.assert_called_once_with(7)
        store.transaction.assert_not_called()

    def test_app_startup_has_no_eager_pool_constructor(self):
        tree = ast.parse((ROOT / 'app.py').read_text(encoding='utf-8-sig'))
        top_calls = [n for node in tree.body if not isinstance(node, (ast.ClassDef, ast.FunctionDef))
                     for n in ast.walk(node) if isinstance(n, ast.Call)]
        self.assertFalse(any(isinstance(n.func, ast.Name) and n.func.id == 'MySQLConnectionPool'
                             for n in top_calls))


if __name__ == '__main__':
    unittest.main()
