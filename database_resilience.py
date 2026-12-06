"""Configuration-free connection limits and public outage boundaries.

No sockets open at import or construction. Each request owns one short-lived
connection; leases cap simultaneous connections without eagerly warming a pool.
SQL and commit operations are never retried, since their outcome may be unknown.
"""
from threading import BoundedSemaphore

from werkzeug.exceptions import ServiceUnavailable


class DatabaseUnavailable(ServiceUnavailable):
    description = 'Live library and account services are temporarily unavailable. Please try again shortly.'


class _ConnectionLease:
    def __init__(self, connection, release):
        self._connection = connection
        self._release = release
        self.closed = False

    def __getattr__(self, name):
        return getattr(self._connection, name)

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            self._connection.close()
        finally:
            self._release()


class BoundedConnections:
    def __init__(self, connect, config, limit=20, logger=None):
        self._connect = connect
        self._config = dict(config)
        self._slots = BoundedSemaphore(limit)
        self._logger = logger

    def get_connection(self):
        if not self._slots.acquire(blocking=False):
            if self._logger is not None:
                self._logger.warning('Database connection capacity exhausted')
            raise DatabaseUnavailable()
        try:
            connection = self._connect(**self._config)
        except Exception as error:
            self._slots.release()
            if self._logger is not None:
                self._logger.warning('Database connection failed: %s errno=%s',
                                     type(error).__name__, getattr(error, 'errno', None))
            raise DatabaseUnavailable() from None
        return _ConnectionLease(connection, self._slots.release)


def request_connection(provider, state):
    if state.get('db_unavailable'):
        raise DatabaseUnavailable()
    if state.get('db_conn') is None or getattr(state.db_conn, 'closed', False):
        try:
            state.db_conn = provider.get_connection()
        except Exception:
            state.db_unavailable = True
            raise DatabaseUnavailable() from None
    return state.db_conn


# Static curriculum routes are backed by local content, not database categories.
SUBJECTS = {
    'python': 'Python', 'javascript': 'JavaScript', 'java': 'Java',
    'c-c': 'C / C++', 'web-development': 'Web Development',
    'data-science': 'Data Science', 'machine-learning': 'Machine Learning',
    'algorithms': 'Algorithms', 'databases': 'Databases',
    'cyber-security': 'Cyber Security', 'mobile-apps': 'Mobile Apps',
    'devops': 'DevOps', 'others': 'Others', 'ielts': 'IELTS',
    'mathematics': 'Mathematics', 'theoretical-cs': 'Theoretical CS',
    'operating-systems': 'Operating Systems', 'software-architecture': 'Software Architecture',
    'functional-programming': 'Functional Programming', 'embedded-systems': 'Embedded Systems',
}


def is_public_static_request(request):
    """Allow only explicitly public GET/HEAD views to bypass reader lookups."""
    if request.method not in ('GET', 'HEAD'):
        return False
    if request.path.startswith('/static/'):
        return True
    if request.endpoint in {
        'serve_healthcheck', 'cookies_policy', 'contact_page',
        'community_guidelines', 'accessibility_page', 'privacy_policy',
        'terms_of_service', 'data_deletion', 'help_center', 'help_article_public', 'python_practice',
        'learning_directory',
        'practice_challenges_api', 'practice_next_challenge',
        'ielts_page', 'ielts_module',
    }:
        return True
    if request.endpoint == 'category_module':
        return (request.view_args or {}).get('slug') in SUBJECTS
    return False
