"""HTTP workflow coverage with the checked-in schema adapted to disposable SQLite."""
import re
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

import test_team_routes


class SupportOperationsTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_team_routes.TeamRouteTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.addCleanup(self.fixture.store.db.close)
        self.db = self.fixture.store.db
        self.client = self.fixture.client
        self.store = self.fixture.store
        self.schema = (Path(__file__).resolve().parents[1] / 'migrations/20261114_support_operations.sql').read_text(encoding='utf-8-sig')
        portable = re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', self.schema).replace(' ENGINE=InnoDB', '')
        self.db.executescript(portable)
        self.key = 'a' * 32
        self.ticket_key = 'b' * 32
        self.draft = '/official-support/help-content/' + self.key
        self.review = '/admin-studio/support-content/' + self.key
        self.public = '/help/' + self.key

    def post(self, path, **fields):
        return self.client.post(path, data={'_csrf_token':'fixture-csrf', **fields})

    def sign_out(self):
        with self.client.session_transaction() as state:
            state.clear()

    def owner(self):
        self.sign_out()
        self.fixture.studio_sign_in()

    def invite(self):
        self.owner()
        self.assertEqual(self.post('/admin-studio/support-team',email='member@example.test',roles=['studio']).status_code,403)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM team_invitations',one=True),(0,))
        self.fixture.delivery_success=True
        self.assertEqual(self.post('/admin-studio/support-team',email='member@example.test').status_code,302)
        link = re.search(r'https://example\.test/official-support/invitation/[A-Za-z0-9_-]+', self.fixture.sent_emails[-1][0][2])[0]
        self.sign_out()
        self.fixture.sign_in(2)
        accepted = self.post(urlsplit(link).path)
        self.assertEqual(accepted.status_code, 303)
        self.assertEqual(accepted.location, test_team_routes.SUPPORT_LOGIN)
        self.assertFalse(self.fixture.service.has_role(2,'studio'))
        self.assertTrue(self.fixture.service.has_role(2,'support'))
        self.assertEqual(self.client.get('/admin-studio/support-team').status_code,403)
        self.assertEqual(self.post('/admin-studio/support-team/member/1/revoke').status_code,403)

    def supporter(self):
        self.sign_out()
        self.fixture.sign_in(2)

    def test_draft_feedback_exact_revision_publish_and_replacement(self):
        self.invite()
        self.assertEqual(self.client.get('/official-support/help-content').status_code,200)
        self.assertEqual(self.client.post(self.draft,data={'action':'create'}).status_code,403)
        values = dict(kind='faq',title='Reader help',body='Private draft text')
        self.assertEqual(self.post(self.draft,action='create',**values).status_code,303)
        self.assertEqual(self.post(self.draft,action='create',**values).status_code,303)
        self.assertEqual(self.client.get(self.public).status_code,404)
        self.assertEqual(self.post(self.draft,action='publish',revision='1').status_code,403)
        self.assertEqual(self.post(self.review,action='publish',revision='1').status_code,302)
        self.assertEqual(self.post(self.draft,action='submit',revision='1').status_code,303)
        self.assertEqual(self.post(self.draft,action='submit',revision='1').status_code,303)
        self.assertEqual(len(self.fixture.notices),1)
        self.assertEqual(self.post(self.draft,action='save',revision='1',**dict(values,body='Race')).status_code,409)
        self.owner()
        self.assertIn(b'Private draft text', self.client.get(self.review).data)
        self.assertEqual(self.post(self.review,action='request_changes',revision='1').status_code,400)
        self.assertEqual(self.post(self.review,action='request_changes',revision='1',note='Add an example.').status_code,303)
        self.supporter()
        self.assertIn(b'Add an example.', self.client.get(self.draft).data)
        self.assertEqual(self.post(self.draft,action='save',revision='1',**dict(values,body='Approved text <script>bad</script>')).status_code,303)
        self.assertEqual(self.post(self.draft,action='submit',revision='2').status_code,303)
        self.owner()
        self.assertEqual(self.post(self.review,action='approve',revision='1').status_code,409)
        self.assertEqual(self.post(self.review,action='publish',revision='2').status_code,409)
        self.assertEqual(self.post(self.review,action='approve',revision='2').status_code,303)
        self.assertEqual(self.client.get(self.public).status_code,404)
        self.assertEqual(self.post(self.review,action='publish',revision='2').status_code,303)
        self.assertEqual(self.post(self.review,action='publish',revision='2').status_code,303)
        self.assertIn(b'Approved text &lt;script&gt;bad&lt;/script&gt;', self.client.get(self.public).data)
        self.supporter()
        replacement = dict(values, title='Unpublished title', body='Unapproved replacement')
        self.assertEqual(self.post(self.draft,action='save',revision='2',**replacement).status_code,303)
        self.assertNotIn(b'Unapproved replacement', self.client.get(self.public).data)
        self.assertIn(b'Approved text', self.client.get(self.public).data)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM support_workflow_events WHERE action='publish'",one=True),(1,))
        self.assertEqual(self.store.query("SELECT reviewed_by,published_by FROM support_article_revisions WHERE revision=2",one=True),(1,1))
        self.owner()
        queue = '/admin-studio/support-content'
        live = self.client.get(queue + '?state=published')
        self.assertEqual(live.status_code, 200)
        self.assertIn(b'Reader help', live.data)
        self.assertNotIn(b'Unpublished title', live.data)
        self.assertIn(b'revision=2&amp;queue=published', live.data)
        historical = self.client.get(self.review + '?revision=2&queue=published')
        self.assertIn(b'Approved text', historical.data)
        self.assertIn(b'/admin-studio/support-content?state=published', historical.data)
        self.assertNotIn(b'Publish revision 2', historical.data)
        self.assertIn(b'No revisions match this status.', self.client.get(queue + '?state=pending').data)
        self.assertEqual(self.client.get(queue + '?state=draft').status_code, 400)
        from support_operations import SupportOperations
        self.assertEqual(SupportOperations(self.fixture.service).article_queue_counts(),
                         {'': 1, 'draft': 1, 'published': 1})

    def pending_article(self):
        self.invite()
        fields = dict(kind='faq', title='Fixture help article', body='Guidance for a disposable article.')
        self.assertEqual(self.post(self.draft, action='create', **fields).status_code, 303)
        self.assertEqual(self.post(self.draft, action='submit', revision='1').status_code, 303)
        self.owner()
        return fields

    def test_review_validation_retains_feedback_and_duplicate_decisions_are_exact(self):
        self.pending_article()
        path = self.review + '?queue=pending'
        invalid = self.post(path, action='reject', revision='1', note='x' * 2001)
        self.assertEqual(invalid.status_code, 400)
        self.assertIn(b'id="article-feedback"', invalid.data)
        self.assertIn(b'aria-invalid="true"', invalid.data)
        self.assertIn(b'x' * 2000, invalid.data)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM support_workflow_events WHERE action='reject'", one=True),
                         (0,))
        note = 'The example needs accessible instructions.'
        notices = len(self.fixture.notices)
        for _ in range(2):
            self.assertEqual(self.post(path, action='reject', revision='1', note=note).status_code, 303)
        conflict = self.post(path, action='reject', revision='1', note='A different reason')
        self.assertEqual(conflict.status_code, 409)
        self.assertIn(b'Review revision', conflict.data)
        self.assertEqual(len(self.fixture.notices), notices + 1)
        self.assertEqual(self.store.query("SELECT note,actor_id,revision FROM support_workflow_events WHERE action='reject'"),
                         [(note, 1, 1)])

    def test_publish_audit_failure_rolls_back_and_retry_keeps_live_revision_accurate(self):
        from mysql.connector.errors import DatabaseError
        from support_operations import event

        fields = self.pending_article()
        self.assertEqual(self.post(self.review, action='approve', revision='1').status_code, 303)
        self.assertEqual(self.post(self.review, action='publish', revision='1').status_code, 303)
        self.supporter()
        self.assertEqual(self.post(self.draft, action='save', revision='1',
                                   **dict(fields, body='New approved body.')).status_code, 303)
        self.assertEqual(self.post(self.draft, action='submit', revision='2').status_code, 303)
        self.owner()
        expected = {'action': 'publish', 'revision': '2'}
        self.assertEqual(self.post(self.review, action='approve', revision='2').status_code, 303)

        def fail_publication(cur, service, kind, key, revision, action, *args, **kwargs):
            if action == 'publish':
                raise DatabaseError('private fixture detail', errno=1205)
            return event(cur, service, kind, key, revision, action, *args, **kwargs)

        notices = len(self.fixture.notices)
        with patch('support_operations.event', fail_publication):
            failed = self.post(self.review + '?queue=approved', **expected)
        self.assertEqual(failed.status_code, 503)
        self.assertIn(b'Review revision', failed.data)
        self.assertNotIn(b'private fixture detail', failed.data)
        self.assertIn(b'Guidance for a disposable article.', self.client.get(self.public).data)
        self.assertEqual(self.store.query('SELECT state FROM support_article_revisions WHERE revision=2', one=True),
                         ('approved',))
        self.assertEqual(len(self.fixture.notices), notices)
        for _ in range(2):
            self.assertEqual(self.post(self.review, **expected).status_code, 303)
        self.assertIn(b'New approved body.', self.client.get(self.public).data)
        self.assertEqual(self.store.query("SELECT revision,actor_id FROM support_workflow_events WHERE action='publish' ORDER BY revision"),
                         [(1, 1), (2, 1)])
        self.assertEqual(len(self.fixture.notices), notices + 1)

    def test_exact_live_revision_remains_available_beyond_history_page(self):
        self.pending_article()
        self.assertEqual(self.post(self.review, action='approve', revision='1').status_code, 303)
        self.assertEqual(self.post(self.review, action='publish', revision='1').status_code, 303)
        with self.db:
            self.db.executemany(
                'INSERT INTO support_article_revisions(article_id,revision,title,body,kind,state,author_id,created_at) '
                "VALUES (?,?,'New draft','New draft content','faq','draft',2,CURRENT_TIMESTAMP)",
                [(self.key, revision) for revision in range(2, 54)],
            )
            self.db.execute('UPDATE support_articles SET current_revision=53 WHERE id=?', (self.key,))
        response = self.client.get(self.review + '?revision=1&queue=published')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Guidance for a disposable article.', response.data)
        self.assertNotIn(b'New draft content', response.data)
        self.assertNotIn(b'Publish revision 1', response.data)
        self.assertEqual(self.client.get(self.review + '?revision=0').status_code, 404)
        self.assertEqual(self.client.get(self.review + '?revision=invalid').status_code, 404)

    def test_competing_help_reviews_record_one_winner(self):
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import closing
        from copy import copy
        from sqlite3 import connect
        from tempfile import TemporaryDirectory
        from threading import Barrier

        from support_operations import SupportOperations
        from team_workspace import TeamError

        self.pending_article()
        start = Barrier(2, timeout=10)

        def decide(action):
            with closing(connect(path, timeout=10)) as db:
                isolation = copy(self.store)
                isolation.db = db
                service = copy(self.fixture.service)
                service.store = isolation
                start.wait()
                db.execute('BEGIN IMMEDIATE')
                try:
                    SupportOperations(service).transition_article(
                        1, self.key, action, {'revision': '1', 'note': 'Competing review.'}, True,
                    )
                except TeamError as error:
                    return error.status
                return 200

        with TemporaryDirectory() as folder:
            path = str(Path(folder) / 'help.sqlite')
            with closing(connect(path)) as final:
                self.db.backup(final)
                with ThreadPoolExecutor(max_workers=2) as pool:
                    results = list(pool.map(decide, ('approve', 'reject')))
                self.assertCountEqual(results, [200, 409])
                action = 'approve' if results[0] == 200 else 'reject'
                self.assertEqual(final.execute("SELECT action,actor_id FROM support_workflow_events WHERE action IN ('approve','reject')").fetchall(),
                                 [(action, 1)])
                self.assertIsNone(final.execute('SELECT published_revision FROM support_articles').fetchone()[0])

    def test_ticket_notes_escalation_and_revocation(self):
        self.invite()
        ticket = '/official-support/tickets/' + self.ticket_key
        self.assertEqual(self.post(ticket,action='create',kind='broken_link',priority='high',title='Broken link',body='Reader saw a missing file.').status_code,303)
        self.assertEqual(self.post(ticket,action='take').status_code,303)
        self.assertEqual(self.post(ticket,action='start').status_code,303)
        self.assertEqual(self.post(ticket,action='note',note='Internal note only').status_code,303)
        self.assertEqual(self.post(ticket,action='escalate',note='Needs a catalogue fix.').status_code,303)
        self.assertEqual(self.post(ticket,action='resolve').status_code,403)
        with self.client.session_transaction() as state:
            saved_support_session=dict(state)
        self.owner()
        self.assertIn(b'Broken link', self.client.get('/admin-studio/support-issues').data)
        self.assertEqual(self.post('/admin-studio/support-issues/'+self.ticket_key,action='resolve').status_code,303)
        self.assertEqual(self.post('/admin-studio/support-team/member/2/revoke').status_code,302)
        self.assertEqual(self.store.query('SELECT active FROM team_grants WHERE user_id=2',one=True),(0,))
        with self.client.session_transaction() as state:
            state.clear()
            state.update(saved_support_session)
        self.assertIn(self.post(ticket,action='note',note='Revoked').status_code,(302,403))
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM support_workflow_events WHERE note='Revoked'",one=True),(0,))
        self.assertEqual(self.client.get('/help').status_code,200)
        self.assertNotIn(b'Internal note only', self.client.get('/help').data)

    def test_ticket_creation_keeps_the_draft_and_id_through_retry(self):
        from unittest.mock import patch
        from bs4 import BeautifulSoup
        from mysql.connector.errors import DatabaseError

        self.invite()
        path = '/official-support/tickets/' + self.ticket_key
        fields = dict(action='create', kind='general', priority='high',
                      title='Disposable ticket', body='Keep my draft on retry.')
        invalid = self.post(path, **fields, book_id='999')
        self.assertEqual(invalid.status_code, 404)
        self.assertEqual(BeautifulSoup(invalid.data, 'html.parser').select_one('textarea[name=body]').text, fields['body'])
        with patch('support_operations.SupportOperations.create_ticket',
                   side_effect=DatabaseError('internal fixture detail', errno=1205)):
            outage = self.post(path, **fields)
        self.assertEqual(outage.status_code, 503)
        page = BeautifulSoup(outage.data, 'html.parser')
        self.assertEqual(page.select_one('form[action="' + path + '"] textarea[name=body]').text, fields['body'])
        self.assertIn('temporarily unavailable', outage.text)
        self.assertNotIn('internal fixture detail', outage.text)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM support_tickets', one=True), (0,))
        for _ in range(2):
            self.assertEqual(self.post(path, **fields).status_code, 303)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM support_tickets', one=True), (1,))
        self.assertEqual(self.store.query("SELECT action,actor_id FROM support_workflow_events WHERE subject_id=%s",
                                          (self.ticket_key,)), [('opened', 2)])

    def test_ticket_notes_and_escalation_replay_without_duplicate_audit(self):
        self.invite()
        path = '/official-support/tickets/' + self.ticket_key
        self.assertEqual(self.post(path, action='create', kind='general', priority='normal',
                                   title='An inbox issue', body='Reader needs assistance.').status_code, 303)
        for action, key in [('note', '4' * 32), ('escalate', '5' * 32)]:
            for _ in range(2):
                self.assertEqual(self.post(path, action=action, note='Private workflow note.',
                                           request_key=key).status_code, 303)
        conflict = self.post(path, action='note', note='Different note', request_key='4' * 32)
        self.assertEqual(conflict.status_code, 409)
        self.assertIn(b'Different note', conflict.data)
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('escalated',))
        self.assertEqual(self.store.query("SELECT action,actor_id FROM support_workflow_events WHERE subject_id=%s ORDER BY action",
                                          (self.ticket_key,)), [('escalate', 2), ('note', 2), ('opened', 2)])

    def test_help_index_keeps_support_links_when_articles_are_unavailable(self):
        from unittest.mock import patch
        from database_resilience import DatabaseUnavailable
        from mysql.connector.errors import ProgrammingError

        for error in (DatabaseUnavailable(),
                      ProgrammingError("Table 'fixture.support_articles' doesn't exist", errno=1146)):
            with self.subTest(error=type(error).__name__), patch.object(self.store, 'query', side_effect=error):
                index = self.client.get('/help')
                self.assertEqual(index.status_code, 503)
                self.assertIn(b'Help articles are temporarily unavailable.', index.data)
                self.assertIn(b'href="/contact"', index.data)
                self.assertIn(b'href="/forgot-password"', index.data)
                self.assertEqual(self.client.get(self.public).status_code, 503)

    def test_help_index_distinguishes_an_empty_published_list(self):
        index = self.client.get('/help')
        self.assertEqual(index.status_code, 200)
        self.assertIn(b'No help articles have been published yet.', index.data)
        self.assertIn(b'href="/accessibility#feedback"', index.data)
        self.assertEqual(self.client.get(self.public).status_code, 404)

    def test_rollback_script_removes_only_new_schema_in_disposable_database(self):
        rollback = (Path(__file__).resolve().parents[1] / 'migrations/rollback/20261114_support_operations.sql').read_text(encoding='utf-8-sig')
        self.db.executescript(rollback)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM sqlite_master WHERE name LIKE 'support_%'",one=True),(0,))
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM users',one=True),(3,))

    def test_missing_ticket_schema_reports_setup_and_migration_restores_create(self):
        from unittest.mock import patch
        from mysql.connector.errors import ProgrammingError

        self.invite()
        path = '/official-support/tickets/' + self.ticket_key
        fields = dict(action='create', kind='general', priority='normal', title='Reader ticket', body='A reader needs help.')
        rollback = (Path(__file__).resolve().parents[1] / 'migrations/rollback/20261114_support_operations.sql').read_text(encoding='utf-8-sig')
        self.db.executescript(rollback)
        for table in ('support_tickets', 'support_workflow_events'):
            with self.subTest(table=table), patch('support_operations.SupportOperations.create_ticket', side_effect=ProgrammingError(f"Table 'fixture.{table}' doesn't exist", errno=1146)):
                response = self.post(path, **fields)
                self.assertEqual(response.status_code, 503)
                self.assertIn(b'Support tickets setup needed', response.data)
                self.assertIn(b'Your changes were not saved', response.data)
                self.assertNotIn(b'fixture.', response.data)
        self.db.executescript(re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', self.schema).replace(' ENGINE=InnoDB', ''))
        self.assertEqual(self.post(path, **fields).status_code, 303)
        self.assertIn(b'Reader ticket', self.client.get(path).data)

    def test_ticket_links_to_reader_visible_inbox_record_and_shows_reply(self):
        self.invite()
        self.db.execute("INSERT INTO user_feedback (id,subject,message,official_reply) VALUES (41,'Feedback','Report','Official response')")
        self.db.commit()
        path = '/official-support/tickets/' + self.ticket_key
        fields = dict(action='create',kind='moderation',priority='normal',title='Reader report',body='Follow up.',source='suggestions')
        self.assertEqual(self.post(path, **fields, source_id='999').status_code, 404)
        self.assertEqual(self.post(path, **fields, source_id='41').status_code, 303)
        response = self.client.get(path)
        self.assertIn(b'Official response', response.data)
        self.assertIn(b'Open linked inbox record #41', response.data)
