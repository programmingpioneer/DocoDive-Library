"""Independent Studio / Official Support authorization and private actor audit.

Importing this module opens no connections and loads no application configuration.
All SQL goes through an injected Store; times are UTC. Explicit revoked grants
override legacy Studio settings. Database failures are never treated as permission.
"""
import hashlib
import hmac
import json
import re
import secrets
from uuid import uuid4
from datetime import datetime, timedelta
from functools import wraps

from flask import Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template, request, session, url_for
from community_presentation import official_review_reply_body
from email_design import build_support_welcome_email
from newsletter_presentation import newsletter_site_base
from password_security import check_password_hash
from studio_auth import AuthError, StudioAuth

ROLES = frozenset(('studio', 'support'))
IDLE_TIMEOUT = timedelta(minutes=30)
SESSION_TTL = timedelta(hours=8)
SUPPORT_ROOT = '/official-support'
SUPPORT_SIGN_IN = '/admin-studio/support-team'

# Fixed identifiers for Official replies. Review and discussion replies share a table.
REPLY_RECORDS = {
    'feedback': ('user_feedback', 'official_reply'),
    'review': ('book_comments', 'comment'),
    'comment': ('book_comments', 'comment'),
    'suggestion-thread': ('feedback_replies', 'message'),
}


class TeamError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class TeamWorkspace:
    def __init__(self, store, secret, get_setting, clock=None, queue_reply=None):
        self.store = store
        self.secret = str(secret).encode()
        self.get_setting = get_setting
        self.clock = clock or datetime.utcnow
        self.queue_reply = queue_reply

    def digest(self, value):
        return hmac.new(self.secret, str(value).encode(), hashlib.sha256).hexdigest()

    def owner_id(self):
        value = str(self.get_setting('official_user_id', '') or '')
        return int(value) if value.isascii() and value.isdigit() and int(value)>0 else None

    def legacy_studio_ids(self):
        try:
            values = json.loads(self.get_setting('studio_admin_ids', '[]') or '[]')
            return {int(value) for value in values} if isinstance(values, list) else set()
        except (ValueError, TypeError, OverflowError):
            return set()

    @staticmethod
    def eligible_for_workspace(verified, deletion_status):
        return bool(verified) and deletion_status not in ('requested', 'approved', 'deleted')

    def public_staff_role(self, cur, uid, *, lock=False):
        for role in ('studio', 'support'):
            if self._role(cur, uid, role, lock=lock):
                return role
        return None

    def _role(self, cur, uid, role, *, lock=False):
        if not uid or role not in ROLES:
            return False
        suffix = ' FOR UPDATE' if lock else ''
        cur.execute('SELECT verified FROM users WHERE id=%s' + suffix, (uid,))
        user = cur.fetchone()
        if not user or not user[0]:
            return False
        cur.execute('SELECT status FROM account_deletions WHERE user_id=%s' + suffix,(uid,))
        deletion=cur.fetchone()
        if not self.eligible_for_workspace(user[0], deletion[0] if deletion else None):
            return False
        if str(uid) == str(self.owner_id()):
            return True
        cur.execute('SELECT active FROM team_grants WHERE user_id=%s AND role=%s' + suffix, (uid, role))
        row = cur.fetchone()
        if row is not None:
            return bool(row[0])
        return role == 'studio' and str(uid) in {str(value) for value in self.legacy_studio_ids()}

    def has_role(self, uid, role):
        # Role probes are also called inside AccountLifecycle transactions.
        # Never start a nested transaction, commit, or roll back their work.
        store=self.store
        class Reader:
            def execute(self,sql,args=()):
                self.row=store.query(sql,args,one=True)
            def fetchone(self):
                return self.row
        return self._role(Reader(),uid,role)

    def is_owner(self, uid):
        return bool(uid and str(uid)==str(self.owner_id()) and self.has_role(uid,'studio'))

    def managed_identity(self, uid):
        """Protect team identity fields even while email verification is disabled."""
        if str(uid)==str(self.owner_id()):
            return True
        try:
            legacy=json.loads(self.get_setting('studio_admin_ids','[]') or '[]')
            if isinstance(legacy,list) and str(uid) in {str(int(item)) for item in legacy}:
                return True
        except (ValueError,TypeError,OverflowError):
            pass
        return bool(self.store.query('SELECT user_id FROM team_grants WHERE user_id=%s LIMIT 1',(uid,),one=True))

    def _owner(self, cur, uid):
        if str(uid)!=str(self.owner_id()) or not self._role(cur,uid,'studio'):
            raise TeamError('Only the verified site owner can manage access.',403)

    def _event(self, cur, event, actor, subject=None):
        cur.execute('INSERT INTO team_events (event,actor_id,subject_id,created_at) VALUES (%s,%s,%s,%s)',(event,actor,subject,self.clock()))

    def invite(self, actor, email, roles):
        email = str(email).strip().lower()
        if len(email)>254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):
            raise TeamError('Enter a valid personal email address.')
        if not isinstance(roles,(list,tuple)) or not roles or any(role not in ROLES for role in roles):
            raise TeamError('Choose Studio, Official Support, or both.')
        token, now = secrets.token_urlsafe(32), self.clock()
        with self.store.transaction() as cur:
            self._owner(cur,actor)
            # Reissuing an invitation invalidates all prior links to that address.
            cur.execute('UPDATE team_invitations SET revoked_at=%s WHERE email=%s AND accepted_at IS NULL AND revoked_at IS NULL',(now,email))
            cur.execute('INSERT INTO team_invitations (token_hash,email,roles,invited_by,created_at,expires_at) VALUES (%s,%s,%s,%s,%s,%s)',(self.digest(token),email,json.dumps(sorted(set(roles))),actor,now,now+timedelta(days=2)))
            self._event(cur,'invitation_created',actor)
        return token

    def revoke_invite(self, actor, token_hash):
        with self.store.transaction() as cur:
            self._owner(cur,actor)
            now = self.clock()
            cur.execute(
                'UPDATE team_invitations SET revoked_at=%s WHERE token_hash=%s '
                'AND accepted_at IS NULL AND revoked_at IS NULL AND expires_at>%s',
                (now, token_hash, now),
            )
            if not cur.rowcount:
                return False
            self._event(cur,'invitation_revoked',actor)
            return True

    def _checked_invitation(self, query, uid, token_hash):
        user = query('SELECT email,verified FROM users WHERE id=%s', (uid,))
        deletion = query('SELECT status FROM account_deletions WHERE user_id=%s', (uid,))
        if deletion and deletion[0] in ('requested','approved','deleted'):
            raise TeamError('Restore your account before accepting workspace access.', 403)
        invite = query(
            'SELECT email,roles,invited_by,expires_at,accepted_at,revoked_at '
            'FROM team_invitations WHERE token_hash=%s', (token_hash,)
        )
        if not user or not user[1] or not user[0] or not invite or user[0].strip().lower() != invite[0]:
            raise TeamError('This link is unavailable for the signed-in account. Open the latest invitation sent to your verified email.', 403)
        _, stored_roles, issuer, expires, accepted, revoked = invite
        if accepted is not None:
            raise TeamError('This invitation has already been accepted.', 403)
        if revoked is not None:
            raise TeamError('This invitation was cancelled or replaced. Open your latest invitation email or ask the owner for a fresh link.', 403)
        if expires <= self.clock():
            raise TeamError('This invitation has expired. Ask the owner to send a fresh link.', 403)
        try:
            roles = json.loads(stored_roles)
        except (ValueError, TypeError):
            roles = None
        if not isinstance(roles, list) or not roles or any(not isinstance(role, str) or role not in ROLES for role in roles):
            raise TeamError('This invitation is invalid. Ask the owner to send a fresh link.', 403)
        return roles, issuer

    def check_invitation(self, uid, token):
        def read(sql, args):
            return self.store.query(sql, args, one=True)

        _, issuer = self._checked_invitation(read, uid, self.digest(token))
        if not self.is_owner(issuer):
            raise TeamError('This invitation is no longer authorised. Ask the current owner for a fresh link.', 403)

    def accept(self, uid, token, *, queue_welcome=None):
        token_hash = self.digest(token)
        with self.store.transaction() as cur:
            def read_locked(sql, args):
                cur.execute(sql + ' FOR UPDATE', args)
                return cur.fetchone()

            roles, issuer = self._checked_invitation(read_locked, uid, token_hash)
            # Invitations cannot outlive the authority of their issuer.
            self._owner(cur, issuer)
            for role in roles:
                cur.execute('SELECT active FROM team_grants WHERE user_id=%s AND role=%s FOR UPDATE',(uid,role))
                if cur.fetchone() is None:
                    cur.execute('INSERT INTO team_grants (user_id,role,active,granted_by,updated_at) VALUES (%s,%s,1,%s,%s)',(uid,role,issuer,self.clock()))
                else:
                    cur.execute('UPDATE team_grants SET active=1,granted_by=%s,updated_at=%s WHERE user_id=%s AND role=%s',(issuer,self.clock(),uid,role))
            cur.execute('UPDATE team_invitations SET accepted_at=%s,accepted_by=%s WHERE token_hash=%s',(self.clock(),uid,token_hash))
            self._event(cur,'invitation_accepted',uid)
            if queue_welcome and 'support' in roles:
                cur.execute('SELECT email FROM users WHERE id=%s', (uid,))
                return queue_welcome(cur, token_hash, cur.fetchone()[0])

    def revoke(self, actor, uid, role):
        if role not in ROLES:
            raise TeamError('Unknown workspace.')
        with self.store.transaction() as cur:
            self._owner(cur,actor)
            if str(uid)==str(self.owner_id()):
                raise TeamError('The owner keeps access to both workspaces.',409)
            cur.execute('SELECT active FROM team_grants WHERE user_id=%s AND role=%s FOR UPDATE',(uid,role))
            if cur.fetchone() is None:
                cur.execute('INSERT INTO team_grants (user_id,role,active,granted_by,updated_at) VALUES (%s,%s,0,%s,%s)',(uid,role,actor,self.clock()))
            else:
                cur.execute('UPDATE team_grants SET active=0,granted_by=%s,updated_at=%s WHERE user_id=%s AND role=%s',(actor,self.clock(),uid,role))
            # Revoke unopened invitations too, so an old link cannot restore access.
            cur.execute('SELECT email FROM users WHERE id=%s',(uid,))
            user=cur.fetchone()
            if user:
                cur.execute('UPDATE team_invitations SET revoked_at=%s WHERE email=%s AND accepted_at IS NULL AND revoked_at IS NULL',(self.clock(),user[0].strip().lower()))
            # The Support sign-in uses "team" sessions, including for dual-role staff.
            cur.execute(
                'UPDATE team_sessions SET ended_at=%s,end_reason=%s WHERE user_id=%s '
                "AND (workspace=%s OR (%s='support' AND workspace='team')) AND ended_at IS NULL",
                (self.clock(), 'revoked', uid, role, role),
            )
            self._event(cur,role+'_revoked',actor,uid)

    def eligible(self, uid):
        if self.has_role(uid,'support') or self.has_role(uid,'studio'):
            return True
        row=self.store.query("SELECT i.token_hash FROM team_invitations i JOIN users u ON LOWER(u.email)=i.email LEFT JOIN account_deletions d ON d.user_id=u.id WHERE u.id=%s AND u.verified=1 AND (d.status IS NULL OR d.status NOT IN ('requested','approved','deleted')) AND i.expires_at>%s AND i.accepted_at IS NULL AND i.revoked_at IS NULL LIMIT 1",(uid,self.clock()),one=True)
        return bool(row)

    def start_session(self, uid, workspace, token=None):
        if workspace not in ROLES and workspace!='team':
            raise TeamError('Invalid workspace.')
        if workspace=='team' and not self.eligible(uid):
            raise TeamError('Workspace access is unavailable.',403)
        token, now = token or secrets.token_urlsafe(32), self.clock()
        with self.store.transaction() as cur:
            cur.execute('SELECT password,verified FROM users WHERE id=%s',(uid,))
            user=cur.fetchone()
            if not user or not user[1] or (workspace in ROLES and not self._role(cur,uid,workspace)):
                raise TeamError('Workspace access is unavailable.',403)
            cur.execute('INSERT INTO team_sessions (token_hash,user_id,workspace,pw_fingerprint,created_at,expires_at,last_seen,last_activity,active_seconds,last_seq,was_active) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,0,0,0)',(self.digest(token),uid,workspace,self.digest(user[0]),now,now+SESSION_TTL,now,now))
            self._event(cur,'login',uid)
        return token

    def _valid_session(self, cur, uid, token, role=None):
        cur.execute('SELECT s.expires_at,s.last_activity,s.ended_at,s.pw_fingerprint,u.password,u.verified,s.workspace FROM team_sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=%s AND s.user_id=%s FOR UPDATE',(self.digest(token or ''),uid))
        row=cur.fetchone()
        if not row or row[2]:
            return False
        now=self.clock()
        reason = 'timeout' if row[0]<=now or now-row[1]>=IDLE_TIMEOUT else 'credentials_changed' if not row[5] or not hmac.compare_digest(row[3],self.digest(row[4])) else None
        if not reason and role and not self._role(cur,uid,role):
            reason='revoked'
        if not reason and row[6] == 'team' and not self.eligible(uid):
            reason='revoked'
        if reason:
            cur.execute('UPDATE team_sessions SET ended_at=%s,end_reason=%s WHERE token_hash=%s',(now,reason,self.digest(token)))
            self._event(cur,reason,uid)
            return False
        return True

    def validate_session(self, uid, token, role=None):
        with self.store.transaction() as cur:
            return self._valid_session(cur,uid,token,role)

    def end_session(self, uid, token):
        with self.store.transaction() as cur:
            cur.execute('UPDATE team_sessions SET ended_at=%s,end_reason=%s WHERE token_hash=%s AND user_id=%s AND ended_at IS NULL',(self.clock(),'logout',self.digest(token or ''),uid))
            if cur.rowcount:
                self._event(cur,'logout',uid)

    def heartbeat(self, uid, token, sequence, active):
        if type(sequence) is not int or sequence<1 or sequence>2147483647 or type(active) is not bool:
            raise TeamError('Invalid activity signal.')
        with self.store.transaction() as cur:
            if not self._valid_session(cur,uid,token):
                return False
            cur.execute('SELECT last_seen,last_seq,was_active,last_activity FROM team_sessions WHERE token_hash=%s',(self.digest(token),))
            previous, last_seq, was_active, last_activity=cur.fetchone()
            if sequence<=last_seq:
                return True
            now=self.clock()
            gap=(now-previous).total_seconds()
            seconds=min(30,max(0,int(gap))) if active and was_active and gap<=45 else 0
            cur.execute('UPDATE team_sessions SET last_seen=%s,last_activity=%s,last_seq=%s,was_active=%s,active_seconds=active_seconds+%s WHERE token_hash=%s',(now,now if active else last_activity,sequence,int(active),seconds,self.digest(token)))
        return True

    def reply(self, actor, kind, target, text, request_key, *, reader_access=False):
        allowed = ('feedback','review','comment','suggestion-thread') if reader_access else ('feedback','review','comment')
        if kind not in allowed or not 0 < target < 2**63 or not isinstance(text,str) or not text.strip() or len(text)>5000 or not re.fullmatch(r'[A-Za-z0-9_-]{20,100}',str(request_key)):
            raise TeamError('Enter a reply of 1–5,000 characters.')
        official=self.owner_id()
        with self.store.transaction() as cur:
            can_reply = (self.public_staff_role(cur, actor, lock=True) if reader_access
                         else self._role(cur, actor, 'support', lock=True))
            if not can_reply or not official:
                raise TeamError('Official Support access required.',403)
            cur.execute('SELECT verified FROM users WHERE id=%s',(official,))
            row=cur.fetchone()
            if not row or not row[0]:
                raise TeamError('Official public identity is unavailable.',503)
            # Lock the target first, serializing retries and concurrent submissions.
            table={'feedback':'user_feedback','review':'reviews','comment':'book_comments',
                   'suggestion-thread':'feedback_replies'}[kind]
            columns={'feedback':'official_reply','review':'book_id','comment':'book_id, parent_id',
                     'suggestion-thread':'feedback_id'}[kind]
            cur.execute('SELECT '+columns+' FROM '+table+' WHERE id=%s FOR UPDATE',(target,))
            row=cur.fetchone()
            if not row:
                raise TeamError('The original message is unavailable.',404)
            if kind in ('review','comment'):
                if kind == 'comment' and (row[0] is None or (row[1] is not None and (row[1] < 0 or (not reader_access and row[1] != 0)))):
                    raise TeamError('Open the review to reply to this conversation.',400)
                if row[0] is not None:
                    cur.execute('SELECT id FROM documents WHERE id=%s AND approved=1 FOR UPDATE',(row[0],))
                    if not cur.fetchone():
                        raise TeamError('The original message is unavailable.',404)
            cur.execute('SELECT actor_id,target_kind,target_id FROM team_reply_audit WHERE request_key=%s',(request_key,))
            duplicate=cur.fetchone()
            if duplicate:
                if duplicate==(actor,kind,target):
                    return 'duplicate'
                raise TeamError('This submission key was already used.',409)
            if kind=='feedback':
                if row[0] is not None:
                    raise TeamError('This suggestion already has an Official reply.',409)
                cur.execute('UPDATE user_feedback SET official_reply=%s,official_replied_at=%s WHERE id=%s AND official_reply IS NULL',(text.strip(),self.clock(),target))
                reply_id=target
            elif kind=='suggestion-thread':
                cur.execute('SELECT id FROM user_feedback WHERE id=%s FOR UPDATE',(row[0],))
                if not cur.fetchone():
                    raise TeamError('The original message is unavailable.',404)
                cur.execute('INSERT INTO feedback_replies (feedback_id,user_id,message) VALUES (%s,%s,%s)',
                            (row[0],official,text.strip()))
                reply_id=cur.lastrowid
            else:
                parent=-target if kind=='review' else target
                cur.execute('INSERT INTO book_comments (book_id,user_id,parent_id,comment) VALUES (%s,%s,%s,%s)',(row[0],official,parent,text.strip()))
                reply_id=cur.lastrowid
            cur.execute('INSERT INTO team_reply_audit (actor_id,public_user_id,target_kind,target_id,reply_id,request_key,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s)',(actor,official,kind,target,reply_id,request_key,self.clock()))
            self._event(cur,'official_reply',actor,target)
            if kind=='feedback' and self.queue_reply is not None:
                self.queue_reply(cur,target,text.strip(),request_key)
        return 'created'

    def report_rankings(self, query=None):
        query = query or self.store.query
        return dict(
            top_suggestions=query('SELECT id,subject,COALESCE(like_count,0) FROM user_feedback ORDER BY like_count DESC,id DESC LIMIT 10'),
            books=query('SELECT id,title,COALESCE(download_count,0),COALESCE(view_count,0) FROM documents WHERE approved=1 ORDER BY download_count DESC,id DESC LIMIT 10'),
            viewed_books=query('SELECT id,title,COALESCE(view_count,0) FROM documents WHERE approved=1 ORDER BY view_count DESC,id DESC LIMIT 10'),
            ranking=query('SELECT u.username,COALESCE(SUM(p.points),0) FROM users u JOIN user_points p ON p.user_id=u.id WHERE u.id<>%s GROUP BY u.id,u.username ORDER BY SUM(p.points) DESC,u.id LIMIT 10',(self.owner_id() or 0,)),
        )

    def inbox_threads(self, kind, rows, *, include_identity=False):
        if not rows or kind == 'suggestions':
            return {}
        parents = [(-row[0] if kind == 'reviews' else row[0]) for row in rows]
        replies = self.store.query(
            'SELECT ranked.parent_id,ranked.comment,ranked.created_at,ranked.user_id,u.username '
            'FROM (SELECT parent_id,comment,created_at,user_id, '
            'ROW_NUMBER() OVER (PARTITION BY parent_id ORDER BY created_at DESC,id DESC) AS rank_in_thread '
            'FROM book_comments WHERE parent_id IN (' + ','.join(['%s'] * len(parents)) + ')) ranked '
            'LEFT JOIN users u ON u.id=ranked.user_id WHERE rank_in_thread<=3 ORDER BY ranked.created_at', tuple(parents))
        threads = {}
        official = self.owner_id()
        badges = public_badge_kinds(row[3] for row in replies) if include_identity else {}
        for parent, reply, stamp, author, username in replies:
            verified = author == official
            if verified and kind == 'reviews':
                reply = official_review_reply_body(reply)
            entry = (reply, stamp, 'DocoDive Official' if verified else username,
                     badges.get(str(author))) if include_identity else (reply, stamp)
            threads.setdefault(abs(parent), []).append(entry)
        return threads

    def owned_reply_ids(self, actor, kind, ids):
        if not actor or not ids:
            return set()
        values = ','.join(['%s'] * len(ids))
        rows = self.store.query(
            'SELECT a.reply_id FROM team_reply_audit a WHERE a.target_kind=%s AND a.actor_id=%s '
            f'AND a.reply_id IN ({values}) AND a.id=(SELECT MAX(newest.id) FROM team_reply_audit newest '
            'WHERE newest.target_kind=a.target_kind AND newest.reply_id=a.reply_id)', (kind, actor, *ids))
        return {row[0] for row in rows}

    def owned_replies(self, actor):
        rows = self.store.query(
            "SELECT a.target_kind,a.reply_id,CASE a.target_kind WHEN 'feedback' THEN f.official_reply "
            "WHEN 'suggestion-thread' THEN s.message ELSE b.comment END AS body,a.created_at "
            "FROM team_reply_audit a LEFT JOIN user_feedback f ON a.target_kind='feedback' AND f.id=a.reply_id "
            "LEFT JOIN feedback_replies s ON a.target_kind='suggestion-thread' AND s.id=a.reply_id AND s.user_id=a.public_user_id "
            "LEFT JOIN book_comments b ON a.target_kind IN ('review','comment') AND b.id=a.reply_id AND b.user_id=a.public_user_id "
            "WHERE a.actor_id=%s AND (f.official_reply IS NOT NULL OR s.id IS NOT NULL OR b.id IS NOT NULL) "
            "AND a.id=(SELECT MAX(newest.id) FROM team_reply_audit newest WHERE newest.target_kind=a.target_kind "
            "AND newest.reply_id=a.reply_id) ORDER BY a.id DESC LIMIT 20", (actor,))
        return [(kind, key, official_review_reply_body(text) if kind == 'review' else text, stamp)
                for kind, key, text, stamp in rows]

    def reply_revision(self, audit_id, body):
        return self.digest(f'reply-revision:{audit_id}:{body}')

    def _check_reply_source(self, cur, kind, target, reply_id, row):
        if kind == 'feedback':
            available = target == reply_id
        elif kind == 'suggestion-thread':
            cur.execute('SELECT p.id FROM feedback_replies p JOIN user_feedback f ON f.id=p.feedback_id '
                        'WHERE p.id=%s AND p.feedback_id=%s FOR UPDATE', (target, row[2]))
            available = bool(cur.fetchone())
        else:
            table = 'reviews' if kind == 'review' else 'book_comments'
            cur.execute(f'SELECT book_id FROM {table} WHERE id=%s FOR UPDATE', (target,))
            source = cur.fetchone()
            parent = -target if kind == 'review' else target
            available = bool(source and source[0] == row[2] and row[3] == parent)
            if available and row[2] is not None:
                cur.execute('SELECT id FROM documents WHERE id=%s AND approved=1 FOR UPDATE', (row[2],))
                available = bool(cur.fetchone())
            elif kind == 'comment':
                available = False
        if not available:
            raise TeamError('Official reply not found.', 404)

    def change_reply(self, actor, kind, reply_id, text=None, *, support_only=False, revision=None):
        if kind not in REPLY_RECORDS or not 0 < reply_id < 2**63:
            raise TeamError('Official reply not found.', 404)
        if text is not None and (not isinstance(text,str) or not text.strip() or len(text)>5000):
            raise TeamError('Enter a reply of 1–5,000 characters.')
        table, field = REPLY_RECORDS[kind]
        with self.store.transaction() as cur:
            allowed = (self._role(cur, actor, 'support', lock=True) if support_only
                       else self.public_staff_role(cur, actor, lock=True))
            if not allowed:
                raise TeamError('Official Support or Studio access is required.', 403)
            fields = field if kind == 'feedback' else field + ',user_id'
            if kind in ('review', 'comment'):
                fields += ',book_id,parent_id'
            elif kind == 'suggestion-thread':
                fields += ',feedback_id'
            cur.execute(f'SELECT {fields} FROM {table} WHERE id=%s FOR UPDATE', (reply_id,))
            row=cur.fetchone()
            cur.execute('SELECT actor_id,public_user_id,target_id,id FROM team_reply_audit WHERE target_kind=%s AND reply_id=%s '
                        'ORDER BY id DESC LIMIT 1 FOR UPDATE', (kind, reply_id))
            audit = cur.fetchone()
            if not row or row[0] is None or not audit or (kind != 'feedback' and row[1] != audit[1]):
                raise TeamError('Official reply not found.',404)
            if audit[0] != actor:
                raise TeamError('Only the staff member who wrote this reply can change it.', 403)
            self._check_reply_source(cur, kind, audit[2], reply_id, row)
            if text is not None and text.strip() == row[0]:
                return
            if revision is not None and not hmac.compare_digest(revision, self.reply_revision(audit[3], row[0])):
                raise TeamError('This reply changed. Reopen it before saving or deleting.', 409)
            if kind == 'feedback':
                cur.execute('UPDATE user_feedback SET official_reply=%s,official_replied_at=%s WHERE id=%s',
                            (text.strip() if text is not None else None, self.clock() if text is not None else None, reply_id))
            elif text is not None:
                cur.execute(f'UPDATE {table} SET {field}=%s WHERE id=%s', (text.strip(), reply_id))
            else:
                if kind == 'suggestion-thread':
                    cur.execute('DELETE FROM reply_likes WHERE reply_id=%s', (reply_id,))
                elif kind == 'comment':
                    cur.execute('UPDATE book_comments SET parent_id=%s WHERE book_id=%s AND parent_id=%s', (row[3], row[2], reply_id))
                cur.execute(f'DELETE FROM {table} WHERE id=%s', (reply_id,))
            self._event(cur,'official_reply_edited' if text is not None else 'official_reply_removed',actor,reply_id)

    def change_feedback_reply(self, actor, target, text=None):
        self.change_reply(actor, 'feedback', target, text)

    def members(self):
        rows=self.store.query('SELECT u.id,u.username,u.email,g.role,g.active FROM team_grants g JOIN users u ON u.id=g.user_id ORDER BY g.updated_at DESC LIMIT 500')
        effective={(row[0],row[3]):row for row in rows}
        try:
            legacy=json.loads(self.get_setting('studio_admin_ids','[]') or '[]')
            ids={int(value) for value in legacy if str(value).isdigit()} if isinstance(legacy,list) else set()
        except (ValueError,TypeError,OverflowError):
            ids=set()
        owner=self.owner_id()
        if owner:
            ids.add(owner)
        if ids:
            selected=sorted(ids)[:500]
            users=self.store.query('SELECT id,username,email FROM users WHERE id IN ('+','.join(['%s']*len(selected))+')',tuple(selected))
            for uid,name,email in users:
                effective.setdefault((uid,'studio'),(uid,name,email,'studio',1))
                if uid==owner:
                    effective[(uid,'support')]=(uid,name,email,'support',1)
        return sorted(effective.values(),key=lambda row:(row[1].lower(),row[3]))

    def activity(self, days=90, offset=0, *, workspace='', member='', reason=''):
        self.expire_sessions()
        filters = ['s.created_at>=%s']
        args = [self.clock() - timedelta(days=days)]
        if workspace == 'support':
            filters.append("s.workspace IN ('support','team')")
        elif workspace == 'studio':
            filters.append("s.workspace='studio'")
        if member:
            term = member.lower().replace('!', '!!').replace('%', '!%').replace('_', '!_')
            filters.append("LOWER(u.username) LIKE %s ESCAPE '!'")
            args.append('%' + term + '%')
        if reason == 'open':
            filters.append('s.ended_at IS NULL AND s.expires_at>%s AND s.last_activity>%s')
            now = self.clock()
            args.extend((now, now - IDLE_TIMEOUT))
        elif reason:
            filters.append('s.end_reason=%s')
            args.append(reason)
        args.append(offset)
        return self.store.query(
            'SELECT u.username,s.workspace,s.created_at,s.last_activity,s.active_seconds,s.ended_at,s.end_reason '
            'FROM team_sessions s JOIN users u ON u.id=s.user_id WHERE '
            + ' AND '.join(filters) + ' ORDER BY s.created_at DESC,s.token_hash LIMIT 26 OFFSET %s',
            tuple(args),
        )

    def expire_sessions(self, limit=100):
        limit=max(1,min(1000,int(limit)))
        now=self.clock()
        with self.store.transaction() as cur:
            cur.execute('SELECT token_hash,user_id,expires_at,last_activity FROM team_sessions WHERE ended_at IS NULL AND (expires_at<=%s OR last_activity<=%s) ORDER BY last_activity LIMIT '+str(limit)+' FOR UPDATE',(now,now-IDLE_TIMEOUT))
            for key,uid,expires,last_active in cur.fetchall():
                ended=min(expires,last_active+IDLE_TIMEOUT)
                cur.execute('UPDATE team_sessions SET ended_at=%s,end_reason=%s WHERE token_hash=%s AND ended_at IS NULL',(ended,'timeout',key))
                self._event(cur,'timeout',uid)

    def observe_studio_session(self, uid, token):
        """Call ONLY after StudioAuth.valid_session has verified the given token.

        Backfills an existing valid Studio session into the activity ledger, then
        enforces server-side grants and idle expiry on every Studio request.
        """
        if not token or not self.has_role(uid,'studio'):
            return False
        row=self.store.query('SELECT user_id FROM team_sessions WHERE token_hash=%s',(self.digest(token),),one=True)
        if row is None:
            self.start_session(uid,'studio',token)
        return self.validate_session(uid,token,'studio')

    def role_flags(self, uid):
        return self.role_flags_for_users((uid,)).get(str(uid), {})

    def role_flags_for_users(self, uids):
        """Resolve page-sized sets against current account and grant records."""
        ids = list(dict.fromkeys(str(uid) for uid in uids if re.fullmatch(r'[1-9][0-9]{0,18}', str(uid))))
        if not ids:
            return {}
        owner_id = self.owner_id()
        legacy = self.legacy_studio_ids()
        results = {}
        for start in range(0, len(ids), 200):
            batch = ids[start:start + 200]
            rows = self.store.query(
                "SELECT u.id,u.verified,d.status,studio.active,support.active FROM users u "
                "LEFT JOIN account_deletions d ON d.user_id=u.id "
                "LEFT JOIN team_grants studio ON studio.user_id=u.id AND studio.role='studio' "
                "LEFT JOIN team_grants support ON support.user_id=u.id AND support.role='support' "
                "WHERE u.id IN (" + ','.join(['%s'] * len(batch)) + ')', tuple(batch))
            for uid, verified, deletion, studio_grant, support_grant in rows:
                if not self.eligible_for_workspace(verified, deletion):
                    continue
                owner = uid == owner_id
                studio = owner or (bool(studio_grant) if studio_grant is not None else uid in legacy)
                support = owner or bool(support_grant)
                results[str(uid)] = {'owner': owner, 'studio': studio, 'support': support,
                                     'badge': 'admin' if studio else 'support' if support else None}
        return results

    def prune(self, limit=500):
        # Bounded maintenance, called by an explicit scheduler, never on a page load.
        limit=max(1,min(1000,int(limit)))
        cutoff=self.clock()-timedelta(days=90)
        self.expire_sessions(limit)
        with self.store.transaction() as cur:
            cur.execute('DELETE FROM team_events WHERE created_at<%s LIMIT '+str(limit),(cutoff,))
            cur.execute('DELETE FROM team_sessions WHERE expires_at<%s LIMIT '+str(limit),(cutoff,))
            cur.execute('DELETE FROM team_reply_audit WHERE created_at<%s LIMIT '+str(limit),(cutoff,))
            cur.execute('DELETE FROM team_invitations WHERE expires_at<%s LIMIT '+str(limit),(cutoff,))
        from community_staff import prune_removals
        prune_removals(self, cutoff, limit)


def cached_role_flags(service, uids):
    keys = tuple(dict.fromkeys(str(uid) for uid in uids if uid))
    cache = g.setdefault('team_badges', {})
    missing = [key for key in keys if key not in cache]
    if missing:
        try:
            resolved = service.role_flags_for_users(missing)
        except Exception:
            resolved = {}
        cache.update((key, resolved.get(key, {})) for key in missing)
    return {key: cache[key] for key in keys}


def public_badge_kinds(uids):
    from flask import current_app
    service = current_app.extensions.get('team_workspace')
    if not service:
        return {}
    return {key: roles.get('badge') for key, roles in cached_role_flags(service, uids).items()}


def register_team_workspace(app, svc):
    """Call after register_accounts. No SQL runs during registration."""
    service=TeamWorkspace(app.extensions['account_store'],app.config['SECRET_KEY'],svc['get_site_setting'])
    def queue_feedback_reply(cur,target,text,key):
        lifecycle=app.extensions.get('account_lifecycle')
        if lifecycle is None:
            return
        cur.execute('SELECT u.id,u.email,u.username,f.subject FROM user_feedback f JOIN users u ON u.id=f.user_id WHERE f.id=%s',(target,))
        row=cur.fetchone()
        if row and row[1]:
            lifecycle.enqueue(cur,'official-feedback:'+hashlib.sha256(key.encode()).hexdigest(),row[0],row[1],
                'DocoDive replied to your suggestion!',
                ['Hi '+str(row[2])+',','The DocoDive team replied to your suggestion: '+str(row[3]),text,'Visit Community Suggestions to continue the conversation.'])
    service.queue_reply=queue_feedback_reply
    app.extensions['team_workspace']=service

    @app.before_request
    def official_reader_boundary():
        personal={'user_favorites','user_history','user_stats','toggle_favorite','track_download_route'}
        community_writes={'add_comment','add_feedback_reply','edit_reply','delete_reply',
            'add_review','user_feedback','edit_feedback','delete_feedback',
            'toggle_review_like','toggle_feedback_like','toggle_reply_like'}
        if request.endpoint not in personal and not (request.method not in ('GET','HEAD','OPTIONS') and request.endpoint in community_writes):
            return
        uid=session.get('user_id')
        if uid and svc['is_official_user'](uid):
            if request.method in ('GET','HEAD'):
                return redirect(url_for('community_staff.dashboard'))
            return jsonify(error='Use the public moderation controls to reply as DocoDive Official.'),403

    @app.context_processor
    def workspace_display():
        # Decoration never opens a connection on otherwise database-free pages.
        def badges(uid):
            if not uid or not g.get('db_conn') or g.get('db_unavailable'):
                return {}
            cache=g.setdefault('team_badges',{})
            key=str(uid)
            if key not in cache:
                try:
                    cache[key]=service.role_flags(uid)
                except Exception:
                    cache[key]={}
            return cache[key]
        def badges_many(uids):
            if not g.get('db_conn') or g.get('db_unavailable'):
                return {}
            return cached_role_flags(service, uids)
        def official_badge():
            if not g.get('db_conn') or g.get('db_unavailable'):
                return None
            try:
                return badges(service.owner_id()).get('badge')
            except Exception:
                return None
        def navigation_avatar(uid):
            if not uid or not g.get('db_conn') or g.get('db_unavailable'):
                return None
            try:
                row = service.store.query('SELECT avatar_url FROM users WHERE id=%s', (uid,), one=True)
            except Exception:
                return None
            return row[0] if row else None
        roles = badges(session.get('user_id'))
        can_remove = bool(roles.get('studio') and session.get('studio_user_id') == session.get('user_id') and session.get('studio_token'))
        return {'workspace_badges':badges,'workspace_badges_many':badges_many,'official_staff_badge':official_badge,
                'workspace_navigation_avatar':navigation_avatar,
                'workspace_enabled':True,
                'can_moderate_community':bool(roles.get('studio') or roles.get('support')),
                'can_remove_community':can_remove,
                'can_request_community_removal':bool(roles.get('support') and not can_remove)}
    auth=StudioAuth(service.store,app.config['SECRET_KEY'],svc['send_email_notification'],app.logger)
    bp=Blueprint('team',__name__)

    def who():
        if hasattr(g,'team_user'):
            return g.team_user
        uid,token=session.get('team_user_id'),session.get('team_token')
        g.team_user=None
        if uid and token and service.validate_session(uid,token):
            row=service.store.query('SELECT id,username,email FROM users WHERE id=%s',(uid,),one=True)
            if row:
                g.team_user=dict(zip(('id','username','email'),row))
                g.team_user.update(owner=service.is_owner(uid),support=service.has_role(uid,'support'),studio=service.has_role(uid,'studio'))
        return g.team_user

    def support_destination():
        endpoint = session.pop('team_after_login', '')
        return url_for(endpoint if endpoint in ('team.inbox', 'team.reports', 'team.help_articles', 'team.support_tickets') else 'team.dashboard')

    def guard(role=None,owner=False):
        def decorate(fn):
            @wraps(fn)
            def wrapped(*args,**kwargs):
                user=who()
                if not user:
                    if request.method == 'GET' and request.endpoint in ('team.inbox', 'team.reports', 'team.help_articles', 'team.support_tickets'):
                        session['team_after_login'] = request.endpoint
                    if session.pop('team_user_id', None):
                        session.pop('team_token', None)
                        flash('Your Support session ended. Sign in again to continue.', 'warning')
                    return redirect(url_for('team.login'))
                if owner and not user['owner'] or role and not user[role]:
                    raise TeamError('Your account does not have access to this Support area.', 403)
                return fn(*args,**kwargs)
            return wrapped
        return decorate

    @bp.before_request
    def csrf():
        if request.method=='POST':
            if request.endpoint in ('team.reply', 'team.my_replies'):
                request.max_content_length = 96 * 1024
            expected=session.get('_csrf_token','')
            actual=request.headers.get('X-CSRF-Token') or request.form.get('_csrf_token','')
            if not expected or not actual or not hmac.compare_digest(str(expected),str(actual)):
                abort(403)
        session.setdefault('_csrf_token',secrets.token_hex(32))

    @bp.after_request
    def private(response):
        response.headers['Cache-Control']='private, no-store'
        response.headers['Referrer-Policy']='same-origin'
        return response

    @bp.errorhandler(TeamError)
    @bp.errorhandler(AuthError)
    def known_error(error):
        if request.is_json or request.accept_mimetypes.best == 'application/json':
            return jsonify(error=str(error)),error.status
        support_access = (g.get('team_user') or {}).get('support')
        return render_template('team/error.html',message=str(error),team_user=None,show_support_link=support_access),error.status

    @bp.errorhandler(Exception)
    def unavailable(error):
        from werkzeug.exceptions import HTTPException
        if isinstance(error,HTTPException):
            return error
        app.logger.error('Official Support request unavailable: endpoint=%s error=%s errno=%s',
                         request.endpoint, type(error).__name__, getattr(error, 'errno', None))
        if request.is_json or request.accept_mimetypes.best == 'application/json':
            return jsonify(error='The workspace is temporarily unavailable. Try again shortly.'),503
        if (g.get('team_user') or {}).get('support'):
            return render_template('team/workflow_error.html', studio=False,
                                   message='The workspace is temporarily unavailable. Try again shortly.'), 503
        return render_template('team/error.html',message='The workspace is temporarily unavailable. Try again shortly.',team_user=None),503

    @bp.context_processor
    def context():
        # Error rendering must not re-enter a failed authorization/database lookup.
        return {'team_user':g.get('team_user'),'reply_key':lambda:secrets.token_urlsafe(24)}

    @bp.route(SUPPORT_SIGN_IN + '/login', methods=['GET','POST'])
    @svc['limiter'].limit('20 per 15 minutes')
    def login():
        member = who()
        ready = bool(member and member['support'] and not session.get('team_invitation'))
        error, status = None, 200
        if request.method=='POST':
            if request.form.get('action') == 'continue':
                if ready:
                    flash('You’re signed in to Official Support.', 'success')
                    return redirect(support_destination(), 303)
                return render_template('team/login.html', error='Your Support session ended. Sign in again to continue.'), 401
            email = request.form.get('email', '').strip().lower()[:254]
            password = request.form.get('password', '')
            ip = request.remote_addr or 'unknown'
            try:
                auth.login_gate(email, ip)
                row = service.store.query('SELECT id,password,verified FROM users WHERE email=%s', (email,), one=True)
                if not row or not row[1] or not check_password_hash(row[1], password):
                    auth.login_failed(email)
                    raise AuthError('The email or password is incorrect.', 401)
                if not row[2]:
                    raise AuthError('Verify your DocoDive email before signing in.', 403)
                if not has_entry(row[0]):
                    raise AuthError('This account does not have Official Support access. Open your invitation email or contact the team owner.', 403)
                binding = secrets.token_urlsafe(32)
                challenge = auth.issue(row[0], 'team_login', binding, email, ip, None, auth.digest(row[1]))
                session['team_binding'], session['team_challenge'] = binding, challenge
                flash('Verification code sent. Use the latest code from your email.', 'success')
                return redirect(url_for('team.verify'))
            except AuthError as exc:
                error, status = str(exc), exc.status
        return render_template('team/login.html', error=error, support_ready=ready), status

    def has_entry(uid):
        return service.has_role(uid, 'support') or bool(session.get('team_invitation') and service.eligible(uid))

    @bp.route(SUPPORT_SIGN_IN + '/verify', methods=['GET','POST'])
    @svc['limiter'].limit('15 per 15 minutes')
    def verify():
        if not session.get('team_challenge'):
            flash('Start with your verified email and password to request a code.', 'info')
            return redirect(url_for('team.login'))
        error, status = None, 200
        if request.method=='POST':
            try:
                uid, _, fingerprint = auth.verify(session['team_challenge'], 'team_login', session.get('team_binding', ''), request.form.get('code', ''))
                session.pop('team_challenge', None)
                session.pop('team_binding', None)
                row = service.store.query('SELECT password,verified FROM users WHERE id=%s', (uid,), one=True)
                if not row or not row[1] or not hmac.compare_digest(fingerprint or '', auth.digest(row[0])) or not has_entry(uid):
                    flash('Account access changed. Sign in again with a verified Support account.', 'danger')
                    return redirect(url_for('team.login'), 303)
                previous_uid, previous_token = session.get('team_user_id'), session.get('team_token')
                if previous_uid and previous_token:
                    service.end_session(previous_uid, previous_token)
                token = service.start_session(uid, 'team')
                session['team_user_id'], session['team_token'] = uid, token
                pending = session.pop('team_invitation', None)
                if pending:
                    flash('Email verified. Review and accept your invitation.', 'success')
                    return redirect(url_for('team.accept_invite', token=pending))
                flash('You’re signed in to Official Support.', 'success')
                return redirect(support_destination())
            except AuthError as exc:
                error, status = str(exc), exc.status
        return render_template('team/verify.html', error=error), status

    @bp.route(SUPPORT_ROOT + '/login', methods=['GET','POST'])
    @bp.route(SUPPORT_ROOT + '/verify', methods=['GET','POST'])
    def legacy_sign_in():
        destination = 'team.verify' if request.path.endswith('/verify') else 'team.login'
        return redirect(url_for(destination), 307 if request.method == 'POST' else 302)

    @bp.post(SUPPORT_ROOT + '/logout')
    def logout():
        uid,token=session.pop('team_user_id',None),session.pop('team_token',None)
        if uid and token:
            service.end_session(uid,token)
        for key in ('team_invitation', 'team_challenge', 'team_binding', 'team_after_login'):
            session.pop(key, None)
        flash('You signed out of Official Support.', 'success')
        return redirect(url_for('team.login'))

    from support_overview import overview_response

    @bp.get(SUPPORT_ROOT + '/')
    @guard('support')
    def dashboard():
        return overview_response(service, who()['id'])

    from support_operations import add_support_views
    add_support_views(bp, app, svc, service, guard, who, SUPPORT_ROOT)
    from community_staff import add_reply_management
    add_reply_management(bp, svc, lambda: service, lambda: who()['id'], guard('support'), SUPPORT_ROOT + '/my-replies', False)

    from support_inbox import SOURCES as INBOX_SOURCES, filters_from, load_inbox
    from database_resilience import DatabaseUnavailable
    from mysql.connector.errors import Error as DatabaseError

    def inbox_page(filters, *, draft='', error='', key=None, status=200):
        result = load_inbox(service, filters)
        if filters['item'] and not result['selected_conversation']:
            status = 404
            error = 'This conversation is unavailable or no longer matches the filters.'
        return render_template('team/inbox.html', inbox=filters, draft=draft, reply_error=error,
                               composer_key=key, removal_key=uuid4().hex, **result), status

    @bp.get(SUPPORT_ROOT + '/inbox')
    @guard('support')
    def inbox():
        return inbox_page(filters_from(request.args))

    from support_reports import report_response

    @bp.get(SUPPORT_ROOT + '/reports')
    @guard('support')
    def reports():
        return report_response(service, who()['id'])

    @bp.get(SUPPORT_ROOT + '/reports.csv')
    @guard('support')
    @svc['limiter'].limit('10 per minute')
    def reports_export():
        return report_response(service, who()['id'], export=True)

    @bp.post(SUPPORT_ROOT + '/removal-request/<kind>/<int:target>')
    @svc['limiter'].limit('10 per minute')
    @guard('support')
    def removal_request(kind, target):
        from mysql.connector.errors import Error as DatabaseError
        from database_resilience import DatabaseUnavailable
        from support_operations import SupportOperations, missing_workflow_table

        reason = request.form.get('reason', '')
        key = request.form.get('request_key', '')
        try:
            ticket = SupportOperations(service).request_removal(who()['id'], kind, target, reason, key)
        except (DatabaseError, DatabaseUnavailable) as error:
            missing = missing_workflow_table(error)
            if missing:
                app.logger.warning('Support workflow table missing: %s (migration 20261114_support_operations.sql)', missing)
            else:
                app.logger.warning('Removal request unavailable: %s errno=%s', type(error).__name__, getattr(error, 'errno', None))
            return render_template('team/workflow_error.html', studio=False, setup_required=bool(missing),
                                   area='Support tickets', unsaved=True, removal_draft=reason[:1000],
                                   request_key=key, message='Ticket creation is temporarily unavailable. You can retry below.'), 503
        flash('Removal request sent to Admin Studio. The content stays visible until approval.', 'success')
        return redirect(url_for('team.support_ticket', key=ticket), 303)

    @bp.post(SUPPORT_ROOT + '/reply/<kind>/<int:target>')
    @svc['limiter'].limit('10 per minute')
    @guard('support')
    def reply(kind,target):
        data=request.get_json(silent=True) if request.is_json else request.form
        if not isinstance(data,dict) and not hasattr(data,'get'):
            raise TeamError('Reply required.')
        text, key = data.get('reply', ''), data.get('request_key', '')
        source = next((name for name, spec in INBOX_SOURCES.items() if spec[0] == kind), None)
        native_inbox = not request.is_json and data.get('from_inbox') == '1' and source
        try:
            result = service.reply(who()['id'], kind, target, text, key)
        except (TeamError, DatabaseError, DatabaseUnavailable) as error:
            if not native_inbox or (isinstance(error, TeamError) and error.status == 403):
                raise
            status = error.status if isinstance(error, TeamError) else 503
            message = str(error) if isinstance(error, TeamError) else 'Your reply could not be confirmed. Retry with the same draft.'
            retry_key = key if re.fullmatch(r'[A-Za-z0-9_-]{20,100}', key) else None
            if status != 503:
                try:
                    return inbox_page(filters_from({'kind': source, 'item': str(target)}),
                                      draft=text[:5000], error=message, key=retry_key, status=status)
                except (DatabaseError, DatabaseUnavailable):
                    status = 503
            return render_template('team/inbox_reply_retry.html', reply_kind=kind, target=target, source=source,
                                   draft=text[:5000], reply_error=message, composer_key=retry_key), status
        if request.is_json:
            return jsonify(success=True, result=result)
        flash('Official reply published.' if result == 'created' else 'This reply was already published.', 'success')
        if native_inbox:
            return redirect(url_for('team.inbox', kind=source, item=target, _anchor='reply-history'), 303)
        return redirect(url_for('team.dashboard'))

    @bp.get(SUPPORT_ROOT + '/team')
    def members():
        return redirect(url_for('admin.support_team'))

    @bp.route(SUPPORT_ROOT + '/invitation/<token>',methods=['GET','POST'])
    def accept_invite(token):
        if not re.fullmatch(r'[A-Za-z0-9_-]{40,60}',token):
            abort(404)
        user=who()
        if not user:
            session['team_invitation']=token
            return redirect(url_for('team.login'))
        if request.method=='POST':
            lifecycle = app.extensions.get('account_lifecycle')

            def queue_welcome(cur, token_hash, email):
                origin = newsletter_site_base(app.config.get('PUBLIC_SITE_URL'))
                message = build_support_welcome_email(origin + url_for('team.login'), origin + url_for('team.inbox'))
                key = 'support-welcome:' + token_hash
                lifecycle.enqueue_message(cur, key, user['id'], email, message['subject'], message['text'], message['html'])
                return key

            welcome_key = service.accept(user['id'], token, queue_welcome=queue_welcome if lifecycle else None)
            session.pop('team_invitation',None)
            session.pop('team_after_login',None)
            if welcome_key:
                try:
                    lifecycle.deliver_mail(limit=1, event_key=welcome_key)
                except Exception:
                    app.logger.warning('Support welcome delivery deferred after invitation acceptance')
            if service.has_role(user['id'], 'support'):
                flash('Invitation accepted. Your Official Support access is ready.', 'success')
                return redirect(url_for('team.login'), 303)
            return redirect(url_for('admin.login'), 303)
        service.check_invitation(user['id'], token)
        return render_template('team/invitation.html')

    @bp.post(SUPPORT_ROOT + '/heartbeat')
    def heartbeat():
        data=request.get_json(silent=True)
        if not isinstance(data,dict):
            raise TeamError('Invalid activity signal.')
        if data.get('workspace')=='studio':
            uid,token=session.get('studio_user_id'),session.get('studio_token')
            if not uid or not token or not app.extensions['studio_auth'].valid_session(token,uid) or not service.observe_studio_session(uid,token):
                return jsonify(error='Studio session ended.'),401
        elif data.get('workspace') in (None,'team'):
            user=who()
            if not user:
                return jsonify(error='Support session ended.'),401
            uid,token=user['id'],session.get('team_token')
        else:
            raise TeamError('Invalid workspace.')
        active=data.get('visible') is True and data.get('focused') is True and data.get('recent_input') is True
        okay=service.heartbeat(uid,token,data.get('sequence'),active)
        return jsonify(success=okay),200 if okay else 401

    app.register_blueprint(bp)
    from community_staff import register_community_staff
    register_community_staff(app, svc, service)
    return service
