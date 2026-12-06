"""Public staff routes use disposable SQL and a fake email transport."""
import re
import sqlite3
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch
from bs4 import BeautifulSoup
from mysql.connector.errors import ProgrammingError, DatabaseError

from account_lifecycle import AccountLifecycle
import test_team_routes as fixtures
from test_team_workspace import Cursor


class PublicCommunityStaffTests(TestCase):
    def setUp(self):
        fixture = fixtures.TeamRouteTests()
        fixture.setUp()
        self.store, self.app, self.client, self.service = fixture.store, fixture.app, fixture.client, fixture.service
        self.addCleanup(self.store.db.close)
        self.app.add_url_rule('/user/login', 'user_login', lambda: 'Reader login')
        self.app.add_url_rule('/cookies', 'cookies_policy', lambda: 'Cookies')
        self.app.add_url_rule('/privacy', 'privacy_policy', lambda: 'Privacy')
        self.app.add_url_rule('/book/<slug>/<int:book_id>', 'book_detail', lambda **values: 'Book')
        self.app.context_processor(lambda: dict(user_logged_in=False))
        self.app.config['PUBLIC_SITE_URL'] = 'https://example.test'
        self.store.db.executescript("""
            CREATE TABLE account_security(user_id INT PRIMARY KEY,session_version INT);
            CREATE TABLE review_likes(review_id INT);
            CREATE TABLE reply_likes(reply_id INT);
            CREATE TABLE notifications(user_id INT,message TEXT,link TEXT,type TEXT,metadata TEXT);
            CREATE TABLE community_removals(reference TEXT PRIMARY KEY,actor_id INT,author_id INT,target_kind TEXT,
              target_id INT,reason TEXT,mail_key TEXT,created_at TIMESTAMP);
            CREATE TABLE lifecycle_mail(event_key TEXT PRIMARY KEY,user_id INT,recipient TEXT,subject TEXT,body TEXT,
              html TEXT,created_at TIMESTAMP,next_attempt TIMESTAMP,attempts INT DEFAULT 0,sent_at TIMESTAMP,lease_until TIMESTAMP);
            ALTER TABLE documents ADD COLUMN status TEXT;
            ALTER TABLE documents ADD COLUMN slug TEXT;
            UPDATE user_feedback SET user_id=3 WHERE id=10;
            INSERT INTO documents(id,title,approved,status) VALUES(100,'Published title',1,'approved'),(101,'Private title',0,'pending');
            UPDATE reviews SET user_id=3,comment='Reader review',created_at=CURRENT_TIMESTAMP WHERE id=11;
            INSERT INTO reviews(id,book_id,user_id,comment,created_at) VALUES(13,100,3,'Book review',CURRENT_TIMESTAMP),
              (14,101,3,'Private review',CURRENT_TIMESTAMP);
            INSERT INTO book_comments(id,book_id,user_id,parent_id,comment,created_at)
              VALUES(15,100,3,12,'Reply by another reader',CURRENT_TIMESTAMP);
            INSERT INTO feedback_replies(id,feedback_id,user_id,message) VALUES(16,10,3,'Suggestion discussion');
            INSERT INTO reply_likes VALUES(16);
            INSERT INTO review_likes VALUES(11),(13);
        """)
        # Match MySQL INSERT IGNORE on the one existing outbox operation.
        self.transport = Mock(return_value=True)
        life = AccountLifecycle(self.store, self.transport, self.app.logger, lambda uid: False)
        real_enqueue = life.enqueue
        def enqueue(cur, *args):
            original_execute = cur.execute
            cur.execute = lambda sql, params=(): original_execute(sql.replace('INSERT IGNORE', 'INSERT OR IGNORE'), params)
            try:
                real_enqueue(cur, *args)
            finally:
                cur.execute = original_execute
        life.enqueue = enqueue
        self.app.extensions['account_lifecycle'] = life
        self.life = life
        token = self.service.invite(1, 'member@example.test', ['support'])
        self.service.accept(2, token)

    def reader(self, uid, version=0):
        with self.client.session_transaction() as state:
            state.clear()
            state.update(user_id=uid,user_name='reader',account_version=version,_csrf_token='fixture-csrf')

    def post(self, route, payload, csrf=True):
        return self.client.post('/community/dashboard/' + route, json=payload,
                                headers={'X-CSRF-Token': 'fixture-csrf'} if csrf else {})

    def test_support_cannot_remove_and_studio_can(self):
        self.reader(2)
        reason = 'Review contains off-topic content.'
        self.assertEqual(self.post('remove/review/11', {'reason':reason}).status_code,403)
        fixture_token = self.service.start_session(2, 'team')
        with self.client.session_transaction() as state:
            state.update(team_user_id=2, team_token=fixture_token)
        page = self.client.get('/official-support/inbox?kind=reviews&q=Reader')
        self.assertEqual(page.status_code,200)
        self.assertIn(b'Refer to Studio', page.data)
        self.assertNotIn(b'Remove review', page.data)
        self.assertEqual(self.client.post('/official-support/remove/review/11', data={'reason':reason,'_csrf_token':'fixture-csrf'}).status_code,404)
        self.reader(1)
        self.studio_sign_in()
        url = '/admin-studio/support-moderation'
        payload = {'target':11,'kind':'review','reason':reason,'_csrf_token':'fixture-csrf'}
        self.assertEqual(self.client.post(url, data=payload).status_code,303)
        self.assertEqual(self.client.post(url, data=payload).status_code,404)
        self.assertEqual(self.store.query('SELECT actor_id,target_id FROM community_removals'),[(1,11)])
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM lifecycle_mail'),[(1,)])

    def studio_sign_in(self):
        with self.client.session_transaction() as state:
            state.update(studio_user_id=1, studio_token='fixture-studio')

    def test_moderation_history_requires_studio_and_shows_committed_actions(self):
        url = '/admin-studio/support-moderation'
        self.reader(2)
        with self.client.session_transaction() as state:
            state.update(team_user_id=2, team_token=self.service.start_session(2, 'team'))
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.post(url, data={'target': 11, 'kind': 'review',
                                                    '_csrf_token': 'fixture-csrf'}).status_code, 302)
        self.reader(1)
        self.studio_sign_in()
        self.assertIn(b'No removals recorded.', self.client.get(url).data)
        fields = {'target': 11, 'kind': 'review', 'reason': 'A verified audit reason for this review.'}
        self.assertEqual(self.client.post(url, data=fields).status_code, 403)
        self.assertEqual(self.store.query('SELECT reference FROM community_removals'), [])

        response = self.client.post(url, data=dict(fields, _csrf_token='fixture-csrf'))
        self.assertEqual(response.status_code, 303)
        self.assertIn('?reference=', response.location)
        detail = self.client.get(response.location)
        for value in (b'Removal detail', b'Staff #1', b'Awaiting delivery', fields['reason'].encode()):
            self.assertIn(value, detail.data)
        self.assertNotIn(b'member@example.test', detail.data)
        self.assertIn(b'No removals match these filters.', self.client.get(url + '?history_kind=comment').data)
        self.assertIn(b'No removals match these filters.', self.client.get(url + '?delivery=sent').data)
        self.assertIn(b'Review #11', self.client.get(url + '?history_kind=review&delivery=pending').data)
        self.assertEqual(self.client.get(url + '?reference=' + 'f' * 24).status_code, 404)
        self.assertEqual(self.client.get(url + '?delivery=invalid').status_code, 400)

        self.store.db.execute("UPDATE lifecycle_mail SET sent_at='2026-11-23 10:00:00'")
        self.store.db.commit()
        self.assertIn(b'Review #11', self.client.get(url + '?delivery=sent').data)
        self.assertIn(b'2026-11-23 10:00:00 UTC', self.client.get(response.location).data)
        self.transport.assert_not_called()

    def test_moderation_audit_outbox_failure_rolls_back_and_can_be_retried(self):
        self.reader(1)
        self.studio_sign_in()
        url = '/admin-studio/support-moderation'
        fields = {'target': 11, 'kind': 'review', 'reason': 'A verified audit reason for this review.',
                  '_csrf_token': 'fixture-csrf'}
        with patch.object(self.life, 'enqueue', side_effect=DatabaseError('fixture timeout', errno=1205)):
            failed = self.client.post(url, data=fields)
        self.assertEqual(failed.status_code, 503)
        self.assertIn(b'Return to moderation audit', failed.data)
        self.assertNotIn(b'fixture timeout', failed.data)
        self.assertEqual(self.store.query('SELECT id FROM reviews WHERE id=11'), [(11,)])
        for table in ('community_removals', 'notifications', 'lifecycle_mail'):
            self.assertEqual(self.store.query(f'SELECT COUNT(*) FROM {table}', one=True), (0,))
        self.assertEqual(self.client.post(url, data=fields).status_code, 303)
        self.assertEqual(self.client.post(url, data=fields).status_code, 404)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM community_removals', one=True), (1,))
        self.transport.assert_not_called()

    def test_public_role_session_and_csrf_are_required(self):
        reply = {'reply': 'Thanks for sharing this.', 'request_key': 'a'*24}
        self.assertEqual(self.post('reply/review/11', reply).status_code, 401)
        self.reader(3)
        self.assertEqual(self.post('reply/review/11', reply).status_code, 403)
        self.reader(2, version=123)
        self.assertEqual(self.post('reply/review/11', reply).status_code, 403)
        self.reader(2)
        self.assertEqual(self.post('reply/review/11', reply, csrf=False).status_code, 403)
        self.assertEqual(self.post('reply/review/11', dict(reply, reply='x'*42000)).status_code, 413)
        self.service.revoke(1,2,'support')
        self.assertEqual(self.post('reply/review/11', reply).status_code, 403)
        self.assertEqual(self.store.query('SELECT * FROM team_reply_audit'), [])

    def test_direct_replies_use_official_identity_and_track_real_actor(self):
        self.reader(2)
        for index, route in enumerate(('review/11','review/13','comment/12','feedback/10','suggestion-thread/16')):
            with self.subTest(route=route):
                body = {'reply': 'Thank you for your feedback.', 'request_key': str(index)*24}
                self.assertEqual(self.post('reply/'+route, body).json['result'], 'created')
                self.assertEqual(self.post('reply/'+route, body).json['result'], 'duplicate')
        self.assertEqual(self.store.query('SELECT DISTINCT actor_id,public_user_id FROM team_reply_audit'),[(2,1)])
        self.assertEqual(self.store.query('SELECT user_id FROM book_comments WHERE parent_id=-11'),[(1,)])
        self.assertEqual(self.store.query('SELECT user_id FROM feedback_replies WHERE id<>16'),[(1,)])
        self.assertEqual(self.post('reply/review/14', {'reply':'Private', 'request_key':'b'*24}).status_code,404)

    def test_reply_author_can_edit_and_delete_from_dashboard_and_public_page(self):
        self.reader(2)
        self.assertEqual(self.post('reply/review/11', {'reply':'My reply', 'request_key':'r'*24}).status_code, 200)
        reply_id = self.store.query('SELECT id FROM book_comments WHERE parent_id=-11', one=True)[0]
        self.reader(1)
        route = f'reply/review/{reply_id}/change'
        self.assertEqual(self.post(route, {'action':'delete'}).status_code, 403)
        self.reader(2)
        self.assertEqual(self.post(route, {'action':'edit', 'reply':None}).status_code, 400)
        self.assertEqual(self.post(route, {'action':'edit', 'reply':'Public edit'}, csrf=False).status_code, 403)
        self.assertEqual(self.post(route, {'action':'edit', 'reply':'Public edit'}).status_code, 200)
        token = self.service.start_session(2, 'team')
        with self.client.session_transaction() as state:
            state.update(team_user_id=2, team_token=token)
        endpoint = '/official-support/my-replies'
        self.assertIn(b'Public edit', self.client.get(endpoint).data)
        self.assertEqual(self.client.post(endpoint, data={
            'action':'delete', 'reply_id':reply_id, 'kind':'review', '_csrf_token':'fixture-csrf'}).status_code, 303)
        self.assertEqual(self.store.query('SELECT id FROM book_comments WHERE id=%s', (reply_id,), one=True), None)
        self.assertEqual(self.store.query('SELECT id FROM reviews WHERE id=11', one=True), (11,))

        self.reader(1)
        self.studio_sign_in()
        self.assertEqual(self.post('reply/review/11', {'reply':'Studio reply', 'request_key':'s'*24}).status_code, 200)
        reply_id = self.store.query('SELECT id FROM book_comments WHERE parent_id=-11', one=True)[0]
        endpoint = '/admin-studio/support-replies'
        self.assertIn(b'Studio reply', self.client.get(endpoint).data)
        self.assertEqual(self.client.post(endpoint, data={
            'action':'edit', 'reply_id':reply_id, 'kind':'review', 'reply':'Studio edit', '_csrf_token':'fixture-csrf'}).status_code, 303)
        self.assertIn(b'Studio edit', self.client.get(endpoint).data)

    def test_support_request_only_removes_content_after_studio_approval(self):
        migration = Path(__file__).resolve().parents[1] / 'migrations/20261114_support_operations.sql'
        schema = re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', migration.read_text(encoding='utf-8-sig'))
        self.store.db.executescript(schema.replace(' ENGINE=InnoDB', ''))
        self.reader(2)
        reason = 'The reviewer posted personal contact details.'
        submitted = self.post('request-removal/review/11', {'reason':reason, 'request_key':'f'*32})
        self.assertEqual(submitted.status_code, 200)
        ticket = submitted.json['ticket']
        self.assertEqual(self.post('request-removal/review/11', {'reason':reason, 'request_key':'e'*32}).json['ticket'], ticket)
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('escalated',))
        self.assertEqual(self.store.query('SELECT id FROM reviews WHERE id=11', one=True), (11,))
        token = self.service.start_session(2, 'team')
        with self.client.session_transaction() as state:
            state.update(team_user_id=2, team_token=token)
        approval = {'action':'approve_removal', '_csrf_token':'fixture-csrf'}
        self.assertEqual(self.client.post('/official-support/tickets/' + ticket, data=approval).status_code, 403)
        self.reader(1)
        self.studio_sign_in()
        endpoint = '/admin-studio/support-issues/' + ticket
        self.assertIn(b'Reader review', self.client.get(endpoint).data)
        lifecycle = self.app.extensions.pop('account_lifecycle')
        self.assertEqual(self.client.post(endpoint, data=approval).status_code, 503)
        self.assertEqual(self.store.query('SELECT id FROM reviews WHERE id=11', one=True), (11,))
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('escalated',))
        self.app.extensions['account_lifecycle'] = lifecycle
        with patch.object(lifecycle, 'enqueue', side_effect=DatabaseError('internal fixture failure', errno=1205)):
            interrupted = self.client.post(endpoint, data=approval)
        self.assertEqual(interrupted.status_code, 503)
        self.assertIn(b'Return to ticket', interrupted.data)
        self.assertNotIn(b'internal fixture failure', interrupted.data)
        self.assertEqual(self.store.query('SELECT id FROM reviews WHERE id=11', one=True), (11,))
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('escalated',))
        for table in ('community_removals', 'notifications', 'lifecycle_mail'):
            self.assertEqual(self.store.query(f'SELECT COUNT(*) FROM {table}', one=True), (0,))
        self.assertEqual(self.client.post(endpoint, data=approval).status_code, 303)
        resolved = self.client.get(endpoint)
        self.assertEqual(resolved.status_code, 200)
        reference = self.store.query('SELECT reference FROM community_removals', one=True)[0]
        self.assertIn(b'Approved and removed', resolved.data)
        self.assertIn(reference.encode(), resolved.data)
        queue = self.client.get('/admin-studio/support-issues?state=resolved')
        self.assertEqual(queue.status_code, 200)
        self.assertIn(b'Removal approved', queue.data)
        self.assertIn(b'Staff #1', queue.data)
        self.assertIn(b'No issues in progress', self.client.get('/admin-studio/support-issues?state=in_progress').data)
        self.assertNotIn(b'value="approve_removal"', resolved.data)
        self.assertEqual(self.client.post(endpoint, data=approval).status_code, 409)
        self.assertEqual(self.store.query('SELECT id FROM reviews WHERE id=11', one=True), None)
        self.assertEqual(self.store.query('SELECT state,assignee_id FROM support_tickets', one=True), ('resolved', 1))
        self.assertEqual(self.store.query('SELECT actor_id,reason FROM community_removals', one=True), (1, reason))
        self.transport.assert_called_once()

    def test_support_can_refer_owner_review_and_retry_without_signing_in_again(self):
        migration = Path(__file__).resolve().parents[1] / 'migrations/20261114_support_operations.sql'
        schema = re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', migration.read_text(encoding='utf-8-sig'))
        self.store.db.executescript(schema.replace(' ENGINE=InnoDB', ''))
        self.store.db.execute('UPDATE reviews SET user_id=1 WHERE id=13')
        self.store.db.commit()
        self.reader(2)
        token = self.service.start_session(2, 'team')
        with self.client.session_transaction() as state:
            state.update(team_user_id=2, team_token=token)
        endpoint = '/official-support/removal-request/review/13'
        data = {'reason': 'The review needs a policy check.', 'request_key': 'd' * 32, '_csrf_token': 'fixture-csrf'}

        with patch('support_operations.SupportOperations.request_removal',
                   side_effect=ProgrammingError(msg="Table 'fixture.support_tickets' doesn't exist", errno=1146)):
            response = self.client.post(endpoint, data=data)
        self.assertEqual(response.status_code, 503)
        self.assertIn(b'Support tickets setup needed', response.data)
        self.assertNotIn(b'Return to team sign in', response.data)

        with patch('support_operations.SupportOperations.request_removal', side_effect=DatabaseError(errno=1205)):
            response = self.client.post(endpoint, data=data)
        self.assertEqual(response.status_code, 503)
        self.assertIn(b'Retry removal request', response.data)
        self.assertIn(data['reason'].encode(), response.data)
        self.assertNotIn(b'Return to team sign in', response.data)
        with self.client.session_transaction() as state:
            self.assertEqual(state['team_token'], token)

        response = self.client.post(endpoint, data=data)
        self.assertEqual(response.status_code, 303)
        self.assertTrue(response.location.endswith('d' * 32))
        self.assertEqual(self.client.get(response.location).status_code, 200)
        self.assertEqual(self.store.query('SELECT user_id FROM reviews WHERE id=13', one=True), (1,))
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('escalated',))

    def test_studio_can_approve_owner_review_when_legacy_likes_table_is_missing(self):
        self.app.config['TESTING'] = True
        migration = Path(__file__).resolve().parents[1] / 'migrations/20261114_support_operations.sql'
        schema = re.sub(r',\n(?: INDEX [^\n]+\n)+', '\n', migration.read_text(encoding='utf-8-sig'))
        self.store.db.executescript(schema.replace(' ENGINE=InnoDB', ''))
        self.store.db.executescript('''
            DROP TABLE review_likes;
            UPDATE reviews SET user_id=1 WHERE id=13;
            INSERT INTO book_comments(book_id,user_id,parent_id,comment) VALUES(100,1,-13,'Official reply');
        ''')
        self.reader(2)
        submitted = self.post('request-removal/review/13', {
            'reason':'This review should be removed after checking the report.', 'request_key':'f'*32,
        })
        self.assertEqual(submitted.status_code, 200)
        endpoint = '/admin-studio/support-issues/' + submitted.json['ticket']
        self.reader(1)
        self.studio_sign_in()
        approval = {'action':'approve_removal', '_csrf_token':'fixture-csrf'}
        execute = Cursor.execute

        def failed_cleanup(cur, sql, args=()):
            if sql.startswith('DELETE FROM review_likes'):
                raise ProgrammingError(msg="Table 'fixture.unrelated_table' doesn't exist", errno=1146)
            return execute(cur, sql, args)

        with patch.object(Cursor, 'execute', failed_cleanup), self.assertRaises(ProgrammingError):
            self.client.post(endpoint, data=approval)
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('escalated',))
        self.assertIsNotNone(self.store.query('SELECT id FROM reviews WHERE id=13', one=True))
        self.assertEqual(self.store.query('SELECT reference FROM community_removals'), [])
        self.transport.assert_not_called()

        def mysql_missing_likes(cur, sql, args=()):
            try:
                return execute(cur, sql, args)
            except sqlite3.OperationalError as error:
                if str(error) == 'no such table: review_likes':
                    raise ProgrammingError(msg="Table 'fixture.review_likes' doesn't exist", errno=1146) from error
                raise

        with patch.object(Cursor, 'execute', mysql_missing_likes):
            result = self.client.post(endpoint, data=approval)
        self.assertEqual(result.status_code, 303)
        self.assertIn(b'Approved and removed', self.client.get(result.location).data)
        self.assertIsNone(self.store.query('SELECT id FROM reviews WHERE id=13', one=True))
        self.assertIsNone(self.store.query('SELECT id FROM book_comments WHERE parent_id=-13', one=True))
        self.assertEqual(self.store.query('SELECT state FROM support_tickets', one=True), ('resolved',))
        self.assertEqual(self.store.query('SELECT actor_id,author_id FROM community_removals', one=True), (1, 1))
        self.transport.assert_called_once()

    def test_reason_email_notification_and_audit_commit_together(self):
        self.reader(1)
        self.studio_sign_in()
        path = 'remove/review/11'
        self.assertEqual(self.post(path, {'reason':'short'}).status_code, 400)
        self.assertEqual(self.post(path, {'reason':'Please remove a private review.'}, csrf=False).status_code, 403)
        reason = 'This post shared personal contact details <script>.'
        response = self.post(path, {'reason': reason})
        self.assertEqual(response.status_code,200)
        reference = response.json['reference']
        self.assertEqual(response.json['delivery'],'sent')
        self.assertEqual(self.store.query('SELECT * FROM reviews WHERE id=11'),[])
        self.assertEqual(self.store.query('SELECT * FROM review_likes WHERE review_id=11'),[])
        self.assertEqual(self.store.query('SELECT actor_id,author_id,reason FROM community_removals WHERE reference=%s',(reference,),one=True),(1,3,reason))
        self.assertIn(reason,self.store.query('SELECT message FROM notifications WHERE user_id=3',one=True)[0])
        self.assertEqual(self.transport.call_args.args[1],'other@example.test')
        self.assertIn(reference,self.transport.call_args.args[2])
        self.assertIn('&lt;script&gt;',self.transport.call_args.kwargs['html_body'])
        self.assertEqual(self.post(path, {'reason':reason}).status_code,404)
        self.transport.assert_called_once()

    def test_mail_failure_retries_and_unrelated_mail_is_not_sent(self):
        self.reader(1)
        self.studio_sign_in()
        self.transport.return_value=False
        with self.store.transaction() as cur:
            self.life.enqueue(cur,'unrelated',2,'member@example.test','Other notice',['Other message'])
        response=self.post('remove/comment/12',{'reason':'The original comment broke our discussion rules.'})
        self.assertEqual(response.json['delivery'],'queued')
        self.assertEqual(self.store.query('SELECT attempts,sent_at FROM lifecycle_mail WHERE event_key=%s',('unrelated',),one=True),(0,None))
        self.assertEqual(self.store.query('SELECT parent_id FROM book_comments WHERE id=15',one=True),(None,))
        self.transport.assert_called_once()

    def test_outbox_failure_rolls_back_removal_and_notification(self):
        self.reader(1)
        self.studio_sign_in()
        self.life.enqueue=Mock(side_effect=OSError('fixture outbox offline'))
        response=self.post('remove/suggestion-thread/16',{'reason':'Remove this discussion reply for a privacy concern.'})
        self.assertEqual(response.status_code,503)
        self.assertEqual(self.store.query('SELECT id FROM feedback_replies'),[(16,)])
        self.assertEqual(self.store.query('SELECT * FROM community_removals'),[])
        self.assertEqual(self.store.query('SELECT * FROM notifications'),[])
        self.transport.assert_not_called()

    def test_support_dashboard_limits_history_and_admin_totals(self):
        self.reader(1)
        self.studio_sign_in()
        self.assertEqual(self.post('remove/review/13',{'reason':'Only the admin should see this moderation entry.'}).status_code,200)
        self.reader(2)
        self.assertEqual(self.post('remove/suggestion-thread/16',{'reason':'Support handled this discussion reply.'}).status_code,403)
        for uid in (1,2):
            self.reader(uid)
            response=self.client.get('/community/dashboard/')
            self.assertEqual(response.status_code,200)
            self.assertIn('no-store',response.headers['Cache-Control'])
            self.assertIn('noindex',response.headers['X-Robots-Tag'])
            page=BeautifulSoup(response.data,'html.parser').select_one('.community-staff-dashboard')
            self.assertEqual(len(page.select('.community-staff-day')),14)
            text=page.get_text(' ',strip=True)
            self.assertEqual('Pending book approvals' in text,uid==1)
            self.assertEqual('Only the admin should see' in text,uid==1)
            self.assertNotIn('Support handled',text)

    def test_verified_studio_only_member_can_use_public_moderation(self):
        self.store.db.execute("INSERT INTO team_grants VALUES(3,'studio',1,1,CURRENT_TIMESTAMP)")
        self.store.db.commit()
        self.reader(3)
        self.assertFalse(self.service.has_role(3,'support'))
        response = self.post('reply/review/11', {'reply':'Thanks for your review.', 'request_key':'s'*24})
        self.assertEqual(response.status_code,200)
        self.assertEqual(self.store.query('SELECT actor_id,public_user_id FROM team_reply_audit',one=True),(3,1))
