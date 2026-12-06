"""S07 checks against the real Support guard and disposable workflow records."""

from datetime import datetime, timedelta
from pathlib import Path
import re
from unittest import TestCase
from unittest.mock import patch

from bs4 import BeautifulSoup
from mysql.connector.errors import OperationalError

import test_public_community_staff as fixtures
from support_overview import load_overview, overview_filters


URL = '/official-support/'


class SupportOverviewTests(TestCase):
    def setUp(self):
        self.fixture = fixtures.PublicCommunityStaffTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.db = self.fixture.store.db
        self.service, self.client = self.fixture.service, self.fixture.client
        self.now = datetime(2026, 11, 27, 12)
        self.service.clock = lambda: self.now
        migration = (Path(__file__).resolve().parents[1] / 'migrations/20261114_support_operations.sql').read_text()
        self.db.executescript(re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', migration).replace(' ENGINE=InnoDB', ''))

    def sign_in(self):
        with self.client.session_transaction() as state:
            state.update(team_user_id=2, team_token=self.service.start_session(2, 'team'), _csrf_token='fixture-csrf')

    def test_overview_and_preview_require_an_active_support_session(self):
        for path in (URL, URL + '?view=inbox'):
            self.assertEqual(self.client.get(path).status_code, 302)
        self.fixture.reader(3)
        self.assertEqual(self.client.get(URL + '?view=inbox&kind=reviews').status_code, 302)
        self.sign_in()
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        self.assertIn('no-store', response.headers['Cache-Control'])
        self.assertNotIn(b'Admin Studio', response.data)
        self.assertNotIn(b'member@example.test', response.data)
        self.assertEqual(self.client.post(URL, data={'_csrf_token': 'fixture-csrf'}).status_code, 405)
        self.service.revoke(1, 2, 'support')
        self.assertEqual(self.client.get(URL + '?view=inbox').status_code, 302)

    def test_queue_totals_and_my_assignments_keep_individual_scope(self):
        entries = [
            ('Assigned reader support', 'general', 'open', 2),
            ('Another member private case', 'removal', 'resolved', 1),
            ('Waiting for an assignee', 'corrupt_pdf', 'reopened', None),
        ]
        for index, (title, kind, state, assignee) in enumerate(entries, start=1):
            self.db.execute('INSERT INTO support_tickets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                            (f'{index:032x}', title, 'Private note', kind, 'normal', state, 2,
                             assignee, None, None, None, self.now, self.now))
        self.db.commit()
        self.sign_in()
        response = self.client.get(URL)
        page = BeautifulSoup(response.data, 'html.parser')
        self.assertEqual([item.get_text() for item in page.select('.s07-metrics strong')], ['2','0','0','1'])
        self.assertIn('Assigned reader support', page.select_one('.s07-assigned').get_text())
        self.assertNotIn(b'Another member private case', response.data)
        self.assertNotIn(b'Private note', response.data)
        self.assertEqual(page.select_one('.s05-donut-value').get_text(), '3')

    def test_exact_utc_activity_counts_retry_identity_and_reader_aggregation(self):
        day = self.now.date()
        self.db.execute('UPDATE user_feedback SET created_at=? WHERE id=10', (self.now - timedelta(days=6),))
        self.db.executemany('INSERT INTO activity_daily VALUES(?,?,?,?,?)',
                            [(day, 0, 8, 1, 1), (day, 1, 50, 50, 50),
                             (day, 3, 5, 1, 1), (day, 998, 90, 90, 90)])
        self.db.commit()
        self.assertEqual(self.service.reply(2, 'review', 13, 'Thank you', 's07-same-request-key-001'), 'created')
        self.assertEqual(self.service.reply(2, 'review', 13, 'Thank you', 's07-same-request-key-001'), 'duplicate')
        self.assertEqual(self.service.reply(1, 'review', 13, 'Second official reply', 's07-owner-request-key-001'), 'created')
        filters = overview_filters({'days':'7'})
        result = load_overview(self.service, 2, filters)
        activity = result['community']
        self.assertEqual(activity['days'][0], ('2026-11-21', 1, 0))
        self.assertEqual(activity['days'][-1], ('2026-11-27', 0, 2))
        self.assertEqual((activity['suggestions'], activity['replies'], activity['own']), (1, 2, 1))
        self.assertNotEqual(activity['plot']['line'], activity['plot']['line_alt'])
        self.assertEqual([row[1:] for row in result['readers']], [(13, 2, 2, 1, 1)])

    def test_inbox_preview_reuses_published_visibility_and_escapes_text(self):
        self.db.execute("UPDATE user_feedback SET subject='One <script>literal</script>' WHERE id=10")
        self.db.execute("INSERT INTO book_comments(id,book_id,user_id,parent_id,comment,created_at) VALUES(33,101,3,NULL,'Hidden book question',?)", (self.now,))
        self.db.commit()
        self.sign_in()
        response = self.client.get(URL + '?view=inbox')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'&lt;script&gt;literal&lt;/script&gt;', response.data)
        for private in (b'Private review', b'Private title', b'Hidden book question', b'other@example.test'):
            self.assertNotIn(private, response.data)
        page = BeautifulSoup(response.data, 'html.parser')
        self.assertEqual([node['data-kind'] for node in page.select('.s07-inbox-row')], ['suggestions','reviews','comments'])
        self.assertEqual(page.select_one('#studio-sidebar a[aria-current]')['aria-label'], 'Community inbox')
        reviews = BeautifulSoup(self.client.get(URL+'?view=inbox&kind=reviews').data, 'html.parser')
        self.assertTrue(all(row['data-kind']=='reviews' for row in reviews.select('.s07-inbox-row')))
        for invalid in ('?days=900', '?view=hidden', '?view=inbox&kind=tickets'):
            self.assertEqual(self.client.get(URL + invalid).status_code, 400)

    def test_public_help_count_preserves_private_draft_and_partial_failure(self):
        key = 'a' * 32
        self.db.execute('INSERT INTO support_articles VALUES(?,?,?,?,?,?)', (key, 1, 2, 1, self.now, self.now))
        self.db.executemany('INSERT INTO support_article_revisions VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', [
            (key,1,'Published','public text','faq','published',1,1,self.now,1,self.now,self.now),
            (key,2,'Private draft title','Draft body','faq','draft',1,None,None,None,None,self.now),
        ])
        self.db.commit()
        self.sign_in()
        with patch('support_overview.tracking_rollup', side_effect=OperationalError('sensitive database detail', errno=1205)):
            response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'1 live versions published', response.data)
        self.assertIn(b'Reader activity is temporarily unavailable', response.data)
        self.assertNotIn(b'Private draft title', response.data)
        self.assertNotIn(b'sensitive database detail', response.data)
        self.assertIn(b'New ticket', response.data)

    def test_shell_active_ticket_detail_and_existing_authorized_destinations(self):
        key = 'b' * 32
        self.db.execute('INSERT INTO support_tickets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                        (key,'Fixture support ticket','Body','general','normal','open',2,2,None,None,None,self.now,self.now))
        self.db.commit()
        self.sign_in()
        for path, group in (('/inbox','Community inbox'),('/help-content','Help content'),
                            ('/my-replies','My Official replies'),('/reports?view=details','Reports'),
                            ('/tickets/'+key,'Support tickets')):
            response = self.client.get(URL.rstrip('/') + path)
            self.assertEqual(response.status_code, 200)
            html = BeautifulSoup(response.data, 'html.parser')
            active = html.select('#studio-sidebar a[aria-current]')
            self.assertEqual([link['aria-label'] for link in active], [group])
            self.assertFalse(html.select('#studio-sidebar a[href^="/admin-studio/"]'))
