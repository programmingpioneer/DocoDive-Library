import logging
import sqlite3
import unittest
from datetime import date, datetime, timezone
from unittest.mock import Mock

from mysql.connector.errors import DatabaseError, ProgrammingError

from account_lifecycle import AccountLifecycle
from admin_digest import due_periods, queue_due_reports, report_sections
from team_workspace import TeamWorkspace
from test_team_workspace import Store


class DigestStore(Store):
    def query(self, sql, args=(), one=False):
        try:
            return super().query(sql, args, one)
        except sqlite3.OperationalError as error:
            if 'no such table' in str(error):
                raise ProgrammingError(msg=str(error), errno=1146) from error
            raise


class AdminDigestTests(unittest.TestCase):
    now = datetime(2026, 11, 16, 3, tzinfo=timezone.utc)

    def setUp(self):
        self.store = DigestStore()
        self.addCleanup(self.store.db.close)
        self.workspace = TeamWorkspace(self.store, 'fixture', lambda key, default: '1' if key == 'official_user_id' else default)
        self.send = Mock(return_value=True)
        self.can_send = Mock(return_value=True)
        self.life = AccountLifecycle(self.store, self.send, logging.getLogger(__name__), lambda uid: False,
                                     clock=lambda: self.now.replace(tzinfo=None), digest_recipient=self.can_send)
        self.store.db.executescript('''
            ALTER TABLE account_deletions ADD COLUMN requested_at TIMESTAMP;
            ALTER TABLE account_deletions ADD COLUMN approved_at TIMESTAMP;
            ALTER TABLE users ADD COLUMN created_at TIMESTAMP;
            ALTER TABLE reviews ADD COLUMN created_at TIMESTAMP;
            CREATE TABLE lifecycle_mail(event_key TEXT PRIMARY KEY,user_id INT,recipient TEXT,subject TEXT,body TEXT,
              html TEXT,created_at TIMESTAMP,next_attempt TIMESTAMP,attempts INT DEFAULT 0,sent_at TIMESTAMP,lease_until TIMESTAMP);
            CREATE TABLE community_removals(created_at TIMESTAMP);
            CREATE TABLE activity_daily(activity_day TEXT,user_id INT,page_views INT,reads INT,downloads INT);
            CREATE TABLE documents(created_at TIMESTAMP,approved_at TIMESTAMP,status TEXT);
            CREATE TABLE support_workflow_events(subject_kind TEXT,action TEXT,created_at TIMESTAMP);
            INSERT INTO activity_daily VALUES('2026-11-08',0,99,0,0),('2026-11-09',2,13,2,4),
              ('2026-11-15',0,100,2,2),('2026-11-15',2,30,1,4),('2026-11-16',3,99,0,0);
            INSERT INTO documents VALUES('2026-11-14 19:00:00','2026-11-15 00:00:00','approved'),
              ('2026-11-15 11:01:00',NULL,'pending'),('2026-11-16 00:00:00',NULL,'pending');
            INSERT INTO support_workflow_events VALUES('ticket','removal_requested','2026-11-15 00:00:00'),
              ('ticket','removal_approved','2026-11-16 00:00:00'),('article','opened','2026-11-15 00:00:00');
        ''')

    def test_report_periods_follow_routine_send_time(self):
        early = self.now.replace(hour=2, minute=59)
        self.assertEqual(due_periods(early), (('Daily', date(2026,11,14), date(2026,11,15)),
                                            ('Weekly', date(2026,11,2), date(2026,11,9))))
        self.assertEqual(due_periods(self.now), (('Daily', date(2026,11,15), date(2026,11,16)),
                                               ('Weekly', date(2026,11,9), date(2026,11,16))))

    def test_counts_are_bounded_and_optional_schema_is_not_zero(self):
        start, end = date(2026,11,15), date(2026,11,16)
        site, studio, support = (dict(section[4]) for section in report_sections(self.store, start, end))
        self.assertEqual(site['Page responses'], 130)
        self.assertEqual(site['Active signed-in readers'], 1)
        self.assertEqual(studio['Books added and retained'], 1)
        self.assertEqual(studio['Recorded book approvals'], 1)
        self.assertEqual(studio['Books pending now'], 2)
        self.assertEqual(support['Removal requests sent to Studio'], 1)
        self.assertEqual(support['Removal requests approved'], 0)
        self.store.db.execute('DROP TABLE support_workflow_events')
        self.assertIsNone(dict(report_sections(self.store, start, end)[2][4])['Tickets opened'])
        broken = Mock()
        broken.query.side_effect = DatabaseError(errno=1205)
        with self.assertRaises(DatabaseError):
            report_sections(broken, start, end)

    def test_queue_once_to_verified_owner_with_multipart_content(self):
        self.store.db.execute('UPDATE users SET verified=0 WHERE id=1')
        self.store.db.commit()
        queue_due_reports(self.life, self.workspace, 'https://example.test', self.now)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM lifecycle_mail', one=True), (0,))
        self.store.db.execute('UPDATE users SET verified=1 WHERE id=1')
        self.store.db.commit()
        for _ in range(2):
            queue_due_reports(self.life, self.workspace, 'https://example.test', self.now)
        rows = self.store.query('SELECT event_key,recipient,body,html FROM lifecycle_mail ORDER BY event_key')
        self.assertEqual([row[0] for row in rows], ['admin-digest:daily:2026-11-16', 'admin-digest:weekly:2026-11-16'])
        for _, email, body, html in rows:
            self.assertEqual(email, 'owner@example.test')
            for label in ('Admin Studio', 'Official Support', 'Website', 'UTC reporting period'):
                self.assertIn(label, body)
            self.assertIn('https://example.test/admin-studio/', html)
            self.assertIn('https://example.test/official-support/', html)
            self.assertIn('name="viewport"', html)
        self.life.deliver_mail()
        self.life.deliver_mail()
        self.assertEqual(self.send.call_count, 2)

    def test_delivery_with_stale_owner_is_suppressed(self):
        queue_due_reports(self.life, self.workspace, 'https://example.test', self.now)
        self.can_send.return_value = False
        self.life.deliver_mail()
        self.send.assert_not_called()
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM lifecycle_mail WHERE sent_at IS NOT NULL', one=True), (0,))
