"""Team security fixtures use SQLite only; never import configured app.py."""
import contextlib
import pathlib
import sqlite3
import unittest
from datetime import datetime, timedelta

from team_workspace import TeamWorkspace, TeamError


class Cursor:
    def __init__(self, cur):
        self.cur = cur

    def execute(self, sql, args=()):
        self.cur.execute(sql.replace('%s', '?').replace(' FOR UPDATE', '').replace('INSERT IGNORE', 'INSERT OR IGNORE'), args)
        return self

    def __getattr__(self, name):
        return getattr(self.cur, name)


class Store:
    def __init__(self):
        self.db = sqlite3.connect(':memory:', detect_types=sqlite3.PARSE_DECLTYPES)
        self.db.executescript('''
          CREATE TABLE users(id INTEGER PRIMARY KEY,username TEXT,email TEXT,verified INT,password TEXT);
          CREATE TABLE account_deletions(user_id INT PRIMARY KEY,status TEXT);
          INSERT INTO users VALUES(1,'owner','owner@example.test',1,'hash');
          INSERT INTO users VALUES(2,'member','member@example.test',1,'hash');
          INSERT INTO users VALUES(3,'other','other@example.test',1,'hash');
          CREATE TABLE team_grants(user_id INT,role TEXT,active INT,granted_by INT,updated_at TIMESTAMP,PRIMARY KEY(user_id,role));
          CREATE TABLE team_invitations(token_hash TEXT PRIMARY KEY,email TEXT,roles TEXT,invited_by INT,created_at TIMESTAMP,expires_at TIMESTAMP,accepted_at TIMESTAMP,accepted_by INT,revoked_at TIMESTAMP);
          CREATE TABLE team_sessions(token_hash TEXT PRIMARY KEY,user_id INT,workspace TEXT,pw_fingerprint TEXT,created_at TIMESTAMP,expires_at TIMESTAMP,last_seen TIMESTAMP,last_activity TIMESTAMP,active_seconds INT,last_seq INT,was_active INT,ended_at TIMESTAMP,end_reason TEXT);
          CREATE TABLE team_events(id INTEGER PRIMARY KEY,event TEXT,actor_id INT,subject_id INT,created_at TIMESTAMP);
          CREATE TABLE team_reply_audit(id INTEGER PRIMARY KEY,actor_id INT,public_user_id INT,target_kind TEXT,target_id INT,reply_id INT,request_key TEXT UNIQUE,created_at TIMESTAMP);
          CREATE TABLE user_feedback(id INT PRIMARY KEY,subject TEXT,message TEXT,like_count INT,created_at TIMESTAMP,official_reply TEXT,official_replied_at TIMESTAMP);
          INSERT INTO user_feedback VALUES(10,'Subject','Message',4,CURRENT_TIMESTAMP,NULL,NULL);
          CREATE TABLE reviews(id INT PRIMARY KEY,book_id INT);
          INSERT INTO reviews VALUES(11,NULL);
          CREATE TABLE book_comments(id INTEGER PRIMARY KEY,book_id INT,user_id INT,parent_id INT,comment TEXT);
          INSERT INTO book_comments VALUES(12,100,3,NULL,'Question');
        ''')
        self.db.commit()

    @contextlib.contextmanager
    def transaction(self):
        cur = Cursor(self.db.cursor())
        try:
            yield cur
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        finally:
            cur.close()

    def query(self, sql, args=(), one=False):
        cur = Cursor(self.db.cursor())
        try:
            cur.execute(sql, args)
            return cur.fetchone() if one else cur.fetchall()
        finally:
            cur.close()


class TeamTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.now = datetime(2026,11,12,12)
        self.settings = {'official_user_id':'1','studio_admin_ids':'[2]'}
        self.sent = []
        self.service = TeamWorkspace(self.store, 'fixture-secret', lambda k,d='':self.settings.get(k,d), clock=lambda:self.now)

    def grant(self, uid=2, role='support'):
        with self.store.transaction() as cur:
            cur.execute('INSERT INTO team_grants VALUES(%s,%s,1,1,%s)',(uid,role,self.now))

    def test_grants_are_independent_and_legacy_studio_stays_compatible(self):
        self.assertTrue(self.service.has_role(1,'support'))
        self.assertTrue(self.service.has_role(2,'studio'))
        self.assertFalse(self.service.has_role(2,'support'))
        self.grant()
        self.assertTrue(self.service.has_role(2,'support'))
        self.service.revoke(1,2,'studio')
        self.assertFalse(self.service.has_role(2,'studio'))
        self.assertTrue(self.service.has_role(2,'support'))

    def test_invite_requires_owner_and_matching_verified_personal_email(self):
        with self.assertRaises(TeamError):
            self.service.invite(2,'member@example.test',['support'])
        token = self.service.invite(1,'member@example.test',['support'])
        with self.assertRaises(TeamError):
            self.service.accept(3,token)
        self.service.accept(2,token)
        self.assertTrue(self.service.has_role(2,'support'))
        with self.assertRaises(TeamError):
            self.service.accept(2,token)

    def test_expired_and_revoked_invitations_deny(self):
        token = self.service.invite(1,'member@example.test',['support'])
        self.now += timedelta(days=3)
        with self.assertRaises(TeamError):
            self.service.accept(2,token)
        token = self.service.invite(1,'member@example.test',['support'])
        self.service.revoke_invite(1,self.service.digest(token))
        with self.assertRaises(TeamError):
            self.service.accept(2,token)

    def test_unverified_owner_and_bad_role_deny(self):
        with self.store.transaction() as cur:
            cur.execute('UPDATE users SET verified=0 WHERE id=1')
        self.assertFalse(self.service.has_role(1,'studio'))
        with self.assertRaises(TeamError):
            self.service.invite(1,'member@example.test',['support'])
        self.assertFalse(self.service.has_role(2,'owner'))

    def test_revocation_invalidates_existing_session_on_next_check(self):
        self.grant()
        token = self.service.start_session(2,'support')
        self.assertTrue(self.service.validate_session(2,token,'support'))
        self.service.revoke(1,2,'support')
        self.assertFalse(self.service.validate_session(2,token,'support'))

    def test_regrant_does_not_restore_a_revoked_support_sign_in(self):
        self.grant()
        support_session = self.service.start_session(2, 'team')
        studio_session = self.service.start_session(2, 'studio')
        self.service.revoke(1, 2, 'support')
        self.service.accept(2, self.service.invite(1, 'member@example.test', ['support']))
        self.assertFalse(self.service.validate_session(2, support_session))
        self.assertTrue(self.service.validate_session(2, studio_session, 'studio'))
        self.assertEqual(self.store.query(
            "SELECT actor_id, subject_id FROM team_events WHERE event='support_revoked'",
            one=True), (1, 2))

    def test_invitation_cancellation_audits_only_a_pending_link(self):
        token = self.service.invite(1, 'member@example.test', ['support'])
        digest = self.service.digest(token)
        cancelled = self.service.revoke_invite(1, digest)
        repeated = self.service.revoke_invite(1, digest)
        expired = self.service.invite(1, 'member@example.test', ['support'])
        self.now += timedelta(days=2)
        expired_result = self.service.revoke_invite(1, self.service.digest(expired))
        used = self.service.invite(1, 'member@example.test', ['support'])
        self.service.accept(2, used)
        used_result = self.service.revoke_invite(1, self.service.digest(used))
        self.assertEqual(self.store.query(
            "SELECT actor_id, subject_id FROM team_events WHERE event='invitation_revoked'"),
            [(1, None)])
        self.assertEqual((cancelled, repeated, expired_result, used_result), (True, False, False, False))

    def test_official_reply_keeps_actual_actor_and_prevents_double_submit(self):
        self.grant()
        self.service.reply(2,'feedback',10,'Thanks','a'*32)
        row=self.store.query('SELECT official_reply FROM user_feedback WHERE id=10',one=True)
        self.assertEqual(row[0],'Thanks')
        audit=self.store.query('SELECT actor_id,public_user_id FROM team_reply_audit',one=True)
        self.assertEqual(audit,(2,1))
        self.assertEqual(self.service.reply(2,'feedback',10,'Thanks','a'*32),'duplicate')
        with self.assertRaises(TeamError):
            self.service.reply(2,'feedback',10,'overwrite','b'*32)

    def test_reply_revoked_role_and_missing_target_do_not_mutate(self):
        with self.assertRaises(TeamError):
            self.service.reply(2,'feedback',10,'Thanks','a'*32)
        self.grant()
        with self.assertRaises(TeamError):
            self.service.reply(2,'feedback',999,'Thanks','a'*32)
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM team_reply_audit',one=True)[0],0)

    def test_review_reply_supports_general_feedback_without_book(self):
        self.grant()
        self.service.reply(2,'review',11,'Thanks','c'*32)
        row=self.store.query('SELECT book_id,user_id,parent_id,comment FROM book_comments WHERE parent_id=-11',one=True)
        self.assertEqual(row,(None,1,-11,'Thanks'))

    def test_visible_active_time_is_capped_sequenced_and_idle_excluded(self):
        self.grant()
        token=self.service.start_session(2,'support')
        self.service.heartbeat(2,token,1,True)
        self.now += timedelta(seconds=15)
        self.service.heartbeat(2,token,2,True)
        self.service.heartbeat(2,token,2,True)
        self.now += timedelta(seconds=15)
        self.service.heartbeat(2,token,3,False)
        self.now += timedelta(minutes=5)
        self.service.heartbeat(2,token,4,True)
        row=self.store.query('SELECT active_seconds FROM team_sessions',one=True)
        self.assertEqual(row[0],15)
        self.now += timedelta(minutes=31)
        self.assertFalse(self.service.validate_session(2,token,'support'))
        self.assertEqual(self.store.query('SELECT end_reason FROM team_sessions',one=True)[0],'timeout')

    def test_password_change_ends_session(self):
        self.grant()
        token=self.service.start_session(2,'support')
        with self.store.transaction() as cur:
            cur.execute('UPDATE users SET password=%s WHERE id=2',('changed',))
        self.assertFalse(self.service.validate_session(2,token,'support'))

    def test_database_failure_never_grants_access(self):
        self.store.db.close()
        with self.assertRaises(Exception):
            self.service.has_role(2,'support')

    def test_reply_changes_preserve_actor_audit_and_require_support(self):
        self.service.reply(1,'feedback',10,'Original','z'*32)
        with self.assertRaises(TeamError):
            self.service.change_feedback_reply(2,10,'Forged')
        self.grant()
        with self.assertRaises(TeamError):
            self.service.change_feedback_reply(2,10,'Updated')
        self.service.change_feedback_reply(1,10,'Updated')
        self.assertEqual(self.store.query('SELECT official_reply FROM user_feedback',one=True)[0],'Updated')
        self.service.change_feedback_reply(1,10)
        self.assertIsNone(self.store.query('SELECT official_reply FROM user_feedback',one=True)[0])
        self.assertEqual(self.store.query("SELECT actor_id FROM team_events WHERE event='official_reply_removed'",one=True)[0],1)

    def test_team_session_loses_access_after_all_grants_revoked(self):
        self.grant()
        token=self.service.start_session(2,'team')
        self.service.revoke(1,2,'studio')
        self.assertTrue(self.service.validate_session(2,token))
        self.service.revoke(1,2,'support')
        self.assertFalse(self.service.validate_session(2,token))
        self.assertEqual(self.store.query('SELECT end_reason FROM team_sessions',one=True)[0],'revoked')

    def test_member_directory_includes_legacy_studio_and_explicit_revocations(self):
        self.assertIn((2,'member','member@example.test','studio',1),self.service.members())
        self.service.revoke(1,2,'studio')
        self.assertIn((2,'member','member@example.test','studio',0),self.service.members())

    def test_reply_and_audit_roll_back_when_notification_queue_fails(self):
        def fail(*args): raise RuntimeError('fixture outbox failure')
        self.service.queue_reply=fail
        with self.assertRaises(RuntimeError):
            self.service.reply(1,'feedback',10,'Thanks','q'*32)
        self.assertIsNone(self.store.query('SELECT official_reply FROM user_feedback',one=True)[0])
        self.assertEqual(self.store.query('SELECT COUNT(*) FROM team_reply_audit',one=True)[0],0)

    def test_pending_deletion_cannot_gain_workspace_access(self):
        token=self.service.invite(1,'member@example.test',['support'])
        with self.store.transaction() as cur:
            cur.execute("INSERT INTO account_deletions VALUES(2,'requested')")
        self.assertFalse(self.service.has_role(2,'studio'))
        self.assertFalse(self.service.eligible(2))
        with self.assertRaises(TeamError): self.service.accept(2,token)
        with self.assertRaises(TeamError): self.service.start_session(2,'team')

    def test_managed_identity_stays_protected_when_verification_or_access_changes(self):
        self.grant(uid=3)
        with self.store.transaction() as cur:cur.execute('UPDATE users SET verified=0 WHERE id=3')
        self.assertFalse(self.service.has_role(3,'support'))
        self.assertTrue(self.service.managed_identity(3))
        self.service.revoke(1,3,'support')
        self.assertTrue(self.service.managed_identity(3))


if __name__ == '__main__':
    unittest.main()
