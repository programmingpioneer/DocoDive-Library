"""S02 integration with the existing A08 workflow, without configured services."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from mysql.connector.errors import OperationalError

from support_operations import SupportOperations, event
from team_workspace import TeamError, TeamWorkspace
import test_support_operations
from test_team_workspace import Store


class SupportHelpTests(unittest.TestCase):
    def setUp(self):
        self.ops_fixture = test_support_operations.SupportOperationsTests()
        self.ops_fixture.setUp()
        self.addCleanup(self.ops_fixture.doCleanups)
        self.fixture = self.ops_fixture.fixture
        self.store, self.db, self.client = self.ops_fixture.store, self.ops_fixture.db, self.ops_fixture.client
        self.help = '/official-support/help-content'
        self.key = 'a' * 32
        self.url = self.help + '/' + self.key
        self.review = '/admin-studio/support-content/' + self.key
        self.public = '/help/' + self.key
        self.fields = dict(kind='faq', title='Find a library book', body='Search the library to find an available book.')
        service = self.fixture.service
        for user, email in ((2,'member@example.test'), (3,'other@example.test')):
            service.accept(user, service.invite(1,email,['support']))

    def sign_in(self, uid):
        self.ops_fixture.sign_out()
        self.fixture.sign_in(uid)

    def post(self, action, *, url=None, **fields):
        return self.ops_fixture.post(url or self.url, action=action, **fields)

    def approve_and_publish(self):
        self.ops_fixture.owner()
        self.assertEqual(self.post('approve', url=self.review, revision='1').status_code,303)
        self.assertEqual(self.post('publish', url=self.review, revision='1').status_code,303)

    def test_create_and_submit_is_atomic_and_replay_does_not_notify_twice(self):
        self.sign_in(2)
        self.assertEqual(self.client.get(self.help + '?view=new').status_code, 200)
        original_notice_count = len(self.fixture.notices)

        def fail_submit(cursor, service, subject, key, revision, action, *args, **kwargs):
            if action == 'submit':
                raise OperationalError('synthetic sensitive database message', errno=1205)
            return event(cursor, service, subject, key, revision, action, *args, **kwargs)

        with patch('support_operations.event', side_effect=fail_submit):
            failed = self.post('create_submit', **self.fields)
        self.assertEqual(failed.status_code,503)
        state = BeautifulSoup(failed.data,'html.parser')
        self.assertEqual(state.select_one('textarea[name=body]').text,self.fields['body'])
        self.assertEqual(state.select_one('form[data-help-form]')['action'],self.url)
        self.assertNotIn(b'sensitive database message',failed.data)
        self.assertEqual(self.store.query('SELECT id FROM support_articles'),[])
        self.assertEqual(self.store.query('SELECT article_id FROM support_article_revisions'),[])
        self.assertEqual(self.store.query("SELECT id FROM support_workflow_events WHERE subject_kind='article'"),[])
        for _ in range(2):
            self.assertEqual(self.post('create_submit', **self.fields).status_code,303)
        self.assertEqual(self.store.query('SELECT state,author_id FROM support_article_revisions'), [('pending',2)])
        self.assertCountEqual(self.store.query("SELECT action,actor_id FROM support_workflow_events WHERE subject_kind='article'"),
                              [('draft_saved',2),('submit',2)])
        self.assertEqual(len(self.fixture.notices),original_notice_count+1)
        self.assertEqual(self.client.get(self.public).status_code,404)
        self.assertEqual(self.post('publish',revision='1').status_code,403)

    def test_validation_and_stale_save_preserve_draft_without_overwrite(self):
        self.sign_in(2)
        invalid = self.post('create',kind='faq',title='',body='Keep this text')
        self.assertEqual(invalid.status_code,400)
        self.assertIn(b'Keep this text',invalid.data)
        self.assertEqual(self.post('create',**self.fields).status_code,303)
        updated = dict(self.fields,body='Saved update')
        for _ in range(2):
            self.assertEqual(self.post('save',revision='1',**updated).status_code,303)
        other = self.post('save',revision='1',**dict(self.fields,body='Unsaved update'))
        self.assertEqual(other.status_code,409)
        self.assertIn(b'Unsaved update',other.data)
        self.assertIn(b'readonly',other.data)
        self.assertEqual(self.store.query('SELECT revision,body FROM support_article_revisions ORDER BY revision'),
                         [(1,self.fields['body']),(2,'Saved update')])
        self.assertEqual(self.post('save_submit',revision='2',**updated).status_code,303)
        self.assertEqual(self.post('save_submit',revision='2',**updated).status_code,303)
        self.assertEqual(self.store.query('SELECT revision,state FROM support_article_revisions WHERE revision=2'),[(2,'pending')])
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM support_workflow_events WHERE action='submit'",one=True),(1,))

    def test_teammate_gets_only_exact_live_revision_during_draft_and_rejection(self):
        self.sign_in(2)
        first = dict(self.fields,body='Published guidance <script>escaped</script>')
        self.assertEqual(self.post('create_submit',**first).status_code,303)
        self.approve_and_publish()
        self.sign_in(2)
        changed = dict(self.fields,title='Hidden revision title',body='Hidden replacement body')
        self.assertEqual(self.post('save_submit',revision='1',**changed).status_code,303)
        self.sign_in(3)
        published = self.client.get(self.help + '?state=published')
        self.assertIn(b'Find a library book', published.data)
        self.assertNotIn(b'Hidden revision title',published.data)
        self.assertNotIn(b'Hidden replacement body',self.client.get(self.help+'?q=Hidden').data)
        self.assertEqual(self.client.get(self.url+'?revision=2').status_code,404)
        detail = self.client.get(self.url)
        self.assertIn(b'Published guidance &lt;script&gt;escaped&lt;/script&gt;',detail.data)
        self.assertIsNone(BeautifulSoup(detail.data,'html.parser').select_one('form[data-help-form]'))
        self.assertEqual(self.post('save',revision='1',**self.fields).status_code,404)
        self.ops_fixture.owner()
        self.assertEqual(self.post('reject',url=self.review,revision='2',note='Use the supported reading controls.').status_code,303)
        self.sign_in(2)
        self.assertIn(b'Use the supported reading controls.',self.client.get(self.url).data)
        self.assertIn(b'Hidden revision title',self.client.get(self.help+'?state=rejected').data)
        public = self.client.get(self.public)
        self.assertIn(b'Published guidance',public.data)
        self.assertNotIn(b'Hidden replacement body', public.data)

    def test_filtered_pagination_uses_own_drafts_and_stable_page_size(self):
        self.sign_in(2)
        for number in range(12):
            suffix = f'{number:032x}'
            response = self.post('create',url=f'{self.help}/{suffix}',kind='faq',
                                 title=f'Title {number:02}',body='Search keyword 50%')
            self.assertEqual(response.status_code,303)
        params = dict(state='draft',kind='faq',q='50%',sort='title')
        first = self.client.get(self.help,query_string=params)
        second = self.client.get(self.help,query_string={**params,'page':2})
        for response,count,start in [(first,10,'Showing 1–10 of 12'),(second,2,'Showing 11–12 of 12')]:
            page=BeautifulSoup(response.data,'html.parser')
            self.assertEqual(len(page.select('.help-records tbody tr')),count)
            self.assertIn(start,page.select_one('.help-pagination').text)
        self.assertEqual(self.client.get(self.help+'?state=archived').status_code,400)
        self.sign_in(3)
        self.assertNotIn(b'Title 00',self.client.get(self.help).data)
        self.assertEqual(self.client.get(self.help+'/'+f'{0:032x}').status_code,404)

    def test_anonymous_reader_and_revoked_session_cannot_manage_articles(self):
        self.assertEqual(self.client.get(self.help).status_code,302)
        with self.client.session_transaction() as state:
            state.update(user_id=3,_csrf_token='fixture-csrf')
        self.assertEqual(self.client.get(self.help+'?view=new').status_code,302)
        self.sign_in(2)
        self.assertEqual(self.client.post(self.url,data=dict(action='create',**self.fields)).status_code,403)
        self.fixture.service.revoke(1,2,'support')
        self.assertEqual(self.client.get(self.help).status_code,302)
        self.assertEqual(self.post('create',**self.fields).status_code,302)

    def test_competing_edits_have_one_winner_and_one_new_revision(self):
        self.sign_in(2)
        self.assertEqual(self.post('create',**self.fields).status_code,303)

        class LockedStore(Store):
            @contextmanager
            def transaction(self):
                self.db.execute('BEGIN IMMEDIATE')
                with super().transaction() as cursor:
                    yield cursor

        with TemporaryDirectory() as temp:
            database = Path(temp) / 'help.sqlite'
            copy = sqlite3.connect(database)
            self.db.backup(copy)
            copy.close()
            start = Barrier(2, timeout=5)

            def edit(body):
                store = object.__new__(LockedStore)
                store.db = sqlite3.connect(database,timeout=5)
                service = TeamWorkspace(store,'local-help-concurrency',self.fixture.service.get_setting)
                try:
                    start.wait()
                    revision, _ = SupportOperations(service).save_article(
                        2,self.key,dict(self.fields,body=body,revision='1')
                    )
                    return revision
                except TeamError as error:
                    return error.status
                finally:
                    store.db.close()

            with ThreadPoolExecutor(max_workers=2) as workers:
                self.assertCountEqual(workers.map(edit,['First change','Second change']),[2,409])
            saved = sqlite3.connect(database)
            try:
                self.assertEqual(saved.execute('SELECT revision FROM support_article_revisions ORDER BY revision').fetchall(),[(1,),(2,)])
                self.assertEqual(saved.execute("SELECT COUNT(*) FROM support_workflow_events WHERE action='draft_saved'").fetchone(),(2,))
            finally:
                saved.close()
