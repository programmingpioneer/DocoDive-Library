"""S03 ownership and lifecycle checks through the real disposable Support routes."""

from pathlib import Path
import re
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from mysql.connector.errors import OperationalError

import test_public_community_staff as fixtures


URL = '/official-support/my-replies'


class SupportRepliesTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.PublicCommunityStaffTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.service, self.client, self.db = self.fixture.service, self.fixture.client, self.fixture.store.db
        migration = (Path(__file__).resolve().parents[1] / 'migrations/20261114_support_operations.sql').read_text()
        self.db.executescript(re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', migration).replace(' ENGINE=InnoDB', ''))
        self.db.execute("UPDATE users SET first_name='DocoDive',last_name='Official' WHERE id=1")
        self.db.commit()

    def sign_in(self, actor=2):
        token = self.service.start_session(actor, 'team')
        with self.client.session_transaction() as state:
            state.update(team_user_id=actor, team_token=token, _csrf_token='fixture-csrf')

    def send(self, kind='review', target=13, body='My recorded reply', key='a'*24, actor=2):
        self.service.reply(actor, kind, target, body, key, reader_access=True)
        return self.fixture.store.query('SELECT id,reply_id FROM team_reply_audit WHERE request_key=%s',
                                        (key,), one=True)

    def payload(self, item, action='edit', body='Updated reply'):
        page = self.client.get(URL, query_string={'item': item, 'view': action})
        self.assertEqual(page.status_code, 200)
        form = BeautifulSoup(page.data, 'html.parser').select_one('.reply-action-form')
        return dict({field['name']: field['value'] for field in form.select('input[type=hidden]')},
                    action=action, reply=body)

    def test_anonymous_reader_and_revoked_session_cannot_open_history(self):
        item, _ = self.send()
        url = f'{URL}?item={item}'
        for _ in range(2):
            self.assertEqual(self.client.get(url).status_code, 302)
            self.fixture.reader(3)
        self.sign_in()
        self.assertEqual(self.client.get(url).status_code, 200)
        self.service.revoke(1, 2, 'support')
        self.assertEqual(self.client.get(url).status_code, 302)

    def test_a_shared_public_badge_does_not_grant_staff_ownership(self):
        owned, _ = self.send(body='My only reply')
        other, other_reply = self.send(body='Another author private workspace record', key='b'*24, actor=1)
        self.sign_in()
        response = self.client.get(URL)
        self.assertIn(b'My only reply', response.data)
        self.assertNotIn(b'Another author private workspace record', response.data)
        self.assertIn('no-store', response.headers['Cache-Control'])
        self.assertEqual(self.client.get(f'{URL}?item={other}').status_code, 404)
        forged = dict(action='delete', kind='review', reply_id=other_reply, _csrf_token='fixture-csrf')
        self.assertEqual(self.client.post(URL, data=forged).status_code, 404)
        self.assertEqual(self.fixture.store.query('SELECT actor_id FROM team_reply_audit WHERE id=%s',
                                                  (owned,), one=True), (2,))

    def test_scoped_type_counts_literal_search_dates_and_pagination(self):
        for index in range(6):
            self.send(body='Coverage 50% of readers' if index == 0 else 'Coverage 500 of readers', key=str(index)*24)
        self.send('feedback', 10, 'Suggestion reply', 's'*24)
        self.db.execute("UPDATE team_reply_audit SET created_at='2026-11-01 23:59:59' WHERE request_key=?", ('0'*24,))
        self.db.commit()
        self.sign_in()
        page = self.client.get(URL, query_string={'kind': 'reviews', 'page': 2})
        self.assertIn('Showing 6–6 of 6 replies'.encode(), page.data)
        query = dict(q='50%', kind='reviews', start='2026-11-01', end='2026-11-01', sort='oldest')
        matched = self.client.get(URL, query_string=query)
        self.assertIn(b'Coverage 50% of readers', matched.data)
        self.assertNotIn(b'Coverage 500 of readers', matched.data)
        self.assertIn(b'No replies match', self.client.get(URL+'?q=not-found').data)
        self.assertEqual(self.client.get(URL+'?start=2026-11-03&end=2026-11-01').status_code, 400)

    def test_unpublished_book_and_removed_source_hide_history_and_deny_updates(self):
        item, key = self.send(body='Book reply scope')
        self.sign_in()
        fields = self.payload(item)
        self.db.execute('UPDATE documents SET approved=0 WHERE id=100')
        self.db.commit()
        self.assertNotIn(b'Book reply scope', self.client.get(URL).data)
        self.assertEqual(self.client.get(f'{URL}?item={item}').status_code, 404)
        self.assertEqual(self.client.post(URL, data=fields).status_code, 404)
        self.fixture.reader(2)
        api = self.fixture.post(f'reply/review/{key}/change', {'action': 'edit', 'reply': 'Invalid destination'})
        self.assertEqual(api.status_code, 404)
        self.db.execute('UPDATE documents SET approved=1 WHERE id=100')
        self.db.execute('DELETE FROM reviews WHERE id=13')
        self.db.commit()
        self.sign_in()
        self.assertEqual(self.client.get(f'{URL}?item={item}').status_code, 404)
        self.assertEqual(self.client.post(URL, data=fields).status_code, 404)

    def test_s01_and_ticket_links_and_historical_public_identity(self):
        item, _ = self.send('feedback', 10, 'Thanks <script>escaped</script>')
        self.db.execute('INSERT INTO support_tickets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                        ('d'*32, 'Related issue', 'Private ticket notes', 'moderation', 'normal',
                         'escalated', 2, None, None, 'suggestions', 10, '2026-11-15', '2026-11-15'))
        self.db.commit()
        self.sign_in()
        url = f'{URL}?item={item}'
        page = self.client.get(url)
        self.assertIn(b'&lt;script&gt;escaped&lt;/script&gt;', page.data)
        self.assertNotIn(b'<script>escaped</script>', page.data)
        self.assertNotIn(b'Private ticket notes', page.data)
        self.assertNotIn(b'other@example.test', page.data)
        html = BeautifulSoup(page.data, 'html.parser')
        self.assertIsNotNone(html.select_one('.reply-published .staff-tick-admin'))
        inbox = html.select_one('.reply-context-links a')['href']
        self.assertIn(b'Thanks &lt;script&gt;escaped&lt;/script&gt;', self.client.get(inbox).data)
        self.assertIn('/official-support/tickets/', html.select_one('.reply-tickets a')['href'])
        with patch.object(self.service, 'owner_id', return_value=3):
            historical = BeautifulSoup(self.client.get(url).data, 'html.parser')
        self.assertIn('DocoDive Official', historical.select_one('.reply-published h3').get_text())
        self.assertIsNone(historical.select_one('.reply-published .staff-tick-admin'))

    def test_edit_validation_rollback_and_retries_keep_audit_consistent(self):
        item, key = self.send()
        self.sign_in()
        fields = self.payload(item)
        self.assertEqual(self.client.post(URL, data=dict(fields, _csrf_token='wrong')).status_code, 403)
        self.assertEqual(self.client.post(URL, data=dict(fields, reply='    ')).status_code, 400)
        real_event = self.service._event

        def fail_edit(cur, event, actor, subject):
            if event == 'official_reply_edited':
                raise OperationalError('test database details', errno=1205)
            return real_event(cur, event, actor, subject)

        with patch.object(self.service, '_event', side_effect=fail_edit):
            failure = self.client.post(URL, data=fields)
        self.assertEqual(failure.status_code, 503)
        self.assertIn(b'Updated reply', failure.data)
        self.assertNotIn(b'test database details', failure.data)
        self.assertEqual(self.fixture.store.query('SELECT comment FROM book_comments WHERE id=%s',
                                                  (key,), one=True), ('My recorded reply',))
        self.assertEqual(self.client.post(URL, data=fields).status_code, 303)
        self.assertEqual(self.client.post(URL, data=fields).status_code, 303)
        old = self.client.post(URL, data=dict(fields, reply='Uncommitted draft'))
        self.assertEqual(old.status_code, 409)
        self.assertIn(b'Uncommitted draft', old.data)
        self.assertEqual(self.fixture.store.query("SELECT actor_id FROM team_events WHERE event='official_reply_edited'"), [(2,)])
        deletion = self.payload(item, action='delete')
        self.assertEqual(self.client.post(URL, data=deletion).status_code, 303)
        self.assertEqual(self.client.post(URL, data=deletion).status_code, 404)
        self.assertEqual(self.fixture.store.query("SELECT actor_id FROM team_events WHERE event='official_reply_removed'"), [(2,)])
        self.assertEqual(self.fixture.store.query('SELECT id FROM reviews WHERE id=13', one=True), (13,))
