"""S05 reports use retained counters and the existing Support permission boundaries."""

import csv
from datetime import datetime, timedelta
from io import StringIO
from pathlib import Path
import re
from unittest import TestCase
from unittest.mock import patch

from bs4 import BeautifulSoup
from mysql.connector.errors import OperationalError

import test_public_community_staff as fixtures
from support_reports import load_report, report_filters


URL = '/official-support/reports'


class SupportReportsTests(TestCase):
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

    def ticket(self, key, *, title='Reading help', state='open', kind='general', days_ago=0, assignee=None):
        identifier, stamp = f'{key:032x}', self.now - timedelta(days=days_ago)
        self.db.execute('INSERT INTO support_tickets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                        (identifier, title, 'Sensitive ticket body', kind, 'normal', state, 2,
                         assignee, None, None, None, stamp, stamp))
        self.db.commit()
        return identifier

    def record(self, event_id, ticket, action, days_ago=0):
        self.db.execute('INSERT INTO support_workflow_events VALUES(?,?,?,?,?,?,?,?)',
                        (f'{event_id:032x}', 'ticket', ticket, None, action, 1, 'Internal note',
                         self.now - timedelta(days=days_ago)))
        self.db.commit()

    def test_reports_and_export_require_active_support_without_studio_privileges(self):
        for path in (URL, URL + '.csv'):
            self.assertEqual(self.client.get(path).status_code, 302)
        self.fixture.reader(3)
        self.assertEqual(self.client.get(URL + '.csv').status_code, 302)
        self.sign_in()
        self.assertEqual(self.client.get(URL).status_code, 200)
        self.assertEqual(self.client.get('/admin-studio/support-moderation').status_code, 302)
        self.assertEqual(self.client.post(URL, data={'_csrf_token': 'fixture-csrf'}).status_code, 405)
        self.service.revoke(1, 2, 'support')
        self.assertEqual(self.client.get(URL + '?view=details').status_code, 302)
        self.assertEqual(self.client.get(URL + '.csv').status_code, 302)

    def test_utc_cohort_assignment_state_and_latest_resolution(self):
        key = self.ticket(1, state='resolved', kind='removal', days_ago=6, assignee=2)
        self.record(1, key, 'resolve', 5)
        self.record(2, key, 'removal_approved', 1)
        self.record(3, key, 'note')
        reopened = self.ticket(2, state='reopened', kind='broken_link', days_ago=2, assignee=2)
        self.record(4, reopened, 'resolve', 1)
        self.ticket(3, assignee=1)
        self.ticket(4, days_ago=7, assignee=2)
        self.ticket(5, days_ago=-1, assignee=2)
        filters = report_filters({'days': '7', 'assignment': 'mine', 'trend': 'resolved'})
        report = load_report(self.service, 2, filters)
        t = report['tickets']
        self.assertEqual((report['start'], report['end']), ('2026-11-21', '2026-11-27'))
        self.assertEqual((t['total'], t['counts']['resolved'], t['rate']), (2, 1, 50))
        self.assertEqual(t['opened'], {'2026-11-21': 1, '2026-11-25': 1})
        self.assertEqual(t['resolved'], {'2026-11-26': 1})
        self.assertEqual(sum(row['count'] for row in t['categories']), 2)
        self.assertEqual(sum(point['first'] for point in report['trend_plot']['points']), 1)

    def test_literal_search_pagination_and_ticket_detail_link(self):
        expected = self.ticket(1, title='50% of titles', days_ago=1, state='in_progress')
        for key in range(2, 8):
            self.ticket(key, title='500 titles', days_ago=key)
        self.sign_in()
        page = self.client.get(URL, query_string={'view': 'activity', 'page': '2', 'sort': 'oldest'})
        self.assertEqual(page.status_code, 200)
        self.assertIn('Showing 6–7 of 7 tickets'.encode(), page.data)
        response = self.client.get(URL, query_string={'view': 'activity', 'q': '50%', 'state': 'in_progress'})
        soup = BeautifulSoup(response.data, 'html.parser')
        rows = soup.select('.s05-ticket-row')
        self.assertEqual(len(rows), 1)
        self.assertIn('50% of titles', rows[0].get_text())
        link = rows[0].select_one('a')['href']
        self.assertTrue(link.endswith(expected))
        self.assertIn(b'Sensitive ticket body', self.client.get(link).data)
        self.assertNotIn(b'Sensitive ticket body', response.data)
        self.assertIn(b'No tickets match', self.client.get(URL + '?q=unmatched').data)
        self.assertEqual(self.client.get(URL + '?assignment=3').status_code, 400)
        self.assertEqual(self.client.get(URL + '.csv?days=3650').status_code, 400)

    def test_reader_aggregates_exclude_official_and_missing_identities(self):
        day = self.now.date()
        self.db.executemany('INSERT INTO activity_daily VALUES(?,?,?,?,?)',
                            [(day, 0, 8, 3, 2), (day, 1, 50, 51, 52), (day, 3, 4, 1, 1),
                             (day, 2, 0, 0, 0), (day, 999, 600, 600, 600)])
        self.db.commit()
        response = load_report(self.service, 2, report_filters({}))
        self.assertEqual([row[1:] for row in response['readers']], [(12, 4, 3, 1, 1)])

    def test_live_help_pointer_and_safe_aggregate_export(self):
        key = self.ticket(1, title='<script>secret title</script>', kind='=not a category')
        article = 'a' * 32
        self.db.execute('INSERT INTO support_articles VALUES(?,?,?,?,?,?)', (article, 2, 2, 1, self.now, self.now))
        self.db.executemany('INSERT INTO support_article_revisions VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', [
            (article, 1, 'Live FAQ', 'Public body', 'faq', 'published', 2, 1, self.now, 1, self.now, self.now),
            (article, 2, 'Private replacement', 'Draft body', 'faq', 'draft', 2, None, None, None, None, self.now),
        ])
        self.db.commit()
        self.sign_in()
        html = self.client.get(URL)
        self.assertIn(b'&lt;script&gt;secret title&lt;/script&gt;', html.data)
        self.assertNotIn(b'<script>secret title</script>', html.data)
        self.assertNotIn(b'Private replacement', html.data)
        response = self.client.get(URL + '.csv')
        self.assertEqual(response.status_code, 200)
        self.assertIn('no-store', response.headers['Cache-Control'])
        self.assertIn('attachment', response.headers['Content-Disposition'])
        records = list(csv.reader(StringIO(response.data.decode('utf-8-sig'))))
        self.assertIn(['Issue type', 'Other', '1'], records)
        self.assertIn(['Help', 'Live versions published', '1'], records)
        for excluded in (b'secret title', b'Sensitive ticket body', b'@example.test', key.encode(), article.encode()):
            self.assertNotIn(excluded, response.data)

    def test_existing_ticket_mutations_are_audited_once_and_report_reads_only(self):
        key = self.ticket(1, state='in_progress', assignee=2)
        self.sign_in()
        request_key = 'd' * 32
        for _ in range(2):
            response = self.client.post('/official-support/tickets/' + key, data={
                '_csrf_token': 'fixture-csrf', 'action': 'resolve', 'request_key': request_key,
            })
            self.assertEqual(response.status_code, 303)
        for address in (URL, URL + '?view=details', URL + '.csv'):
            self.assertEqual(self.client.get(address).status_code, 200)
        self.assertEqual(self.fixture.store.query('SELECT action,actor_id FROM support_workflow_events'), [('resolve', 2)])
        self.assertEqual(load_report(self.service, 2, report_filters({}))['tickets']['resolved'], {'2026-11-27': 1})

    def test_missing_sources_and_database_error_do_not_render_false_zero_or_csv(self):
        self.sign_in()
        self.db.execute('DROP TABLE support_tickets')
        html = self.client.get(URL)
        self.assertEqual(html.status_code, 200)
        self.assertIn(b'Some Support workflow records are unavailable', html.data)
        self.assertEqual(self.client.get(URL + '.csv').status_code, 503)
        with patch('support_reports.load_report', side_effect=OperationalError('private details', errno=1205)):
            failure = self.client.get(URL)
        self.assertEqual(failure.status_code, 503)
        self.assertNotIn(b'private details', failure.data)
        self.assertIn(b'Reports are temporarily unavailable', failure.data)
