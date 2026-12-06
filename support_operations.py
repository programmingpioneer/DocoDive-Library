"""Support tickets and revision-based publishing on the existing workspace store."""
import re
from datetime import timedelta
from functools import wraps
from uuid import uuid4

from flask import abort, flash, jsonify, redirect, render_template, request, session, url_for
from mysql.connector import errorcode
from mysql.connector.errors import Error as ConnectorError, InterfaceError, OperationalError, ProgrammingError

from admin.security import identity
from database_resilience import DatabaseUnavailable
from support_help import SUPPORT_ARTICLE_STATES, SORT_LABELS, article_filters, support_help_list
from team_workspace import TeamError


ARTICLE_KINDS = {
    'faq': 'FAQ', 'instructions': 'Help instructions', 'guide': 'Reader guide',
    'announcement': 'Assistance announcement', 'correction': 'Help correction',
}
ARTICLE_QUEUE_STATES = {
    'pending': 'Pending review', 'approved': 'Approved', 'published': 'Published versions',
    'changes_requested': 'Changes requested', 'rejected': 'Rejected',
}
TICKET_KINDS = {
    'broken_link': 'Broken book link', 'corrupt_pdf': 'Unreadable PDF',
    'download': 'Failed download', 'metadata': 'Incorrect metadata',
    'website': 'Website issue', 'general': 'General support', 'moderation': 'Moderation referral',
}
TICKET_STATES = {
    'open': 'Open', 'in_progress': 'In progress', 'escalated': 'Escalated',
    'resolved': 'Resolved', 'reopened': 'Reopened',
}
TICKET_PRIORITIES = {'normal': 'Normal', 'high': 'High', 'low': 'Low'}
TICKET_DRAFT_LENGTHS = {
    'title': 160, 'body': 8000, 'kind': 24, 'priority': 12,
    'book_id': 18, 'source': 12, 'source_id': 18,
}
RETRYABLE_TICKET_ERRORS = {
    errorcode.ER_LOCK_WAIT_TIMEOUT, errorcode.ER_LOCK_DEADLOCK,
    errorcode.CR_SERVER_GONE_ERROR, errorcode.CR_SERVER_LOST,
}
REMOVAL_TICKET = 'removal'
REMOVAL_SOURCES = {'review': 'reviews', 'comment': 'comments', 'feedback': 'suggestions', 'suggestion-thread': 'thread'}
WORKFLOW_TABLES = ('support_articles', 'support_article_revisions', 'support_tickets', 'support_workflow_events')


def missing_workflow_table(error):
    if getattr(error, 'errno', None) != errorcode.ER_NO_SUCH_TABLE:
        return None
    return next((table for table in WORKFLOW_TABLES if re.search(rf'\b{table}\b', str(error))), None)
ARTICLE_TRANSITIONS = {
    'submit': ({'draft'}, 'pending'),
    'request_changes': ({'pending'}, 'changes_requested'),
    'reject': ({'pending'}, 'rejected'),
    'approve': ({'pending'}, 'approved'),
    'publish': ({'approved'}, 'published'),
}
TICKET_TRANSITIONS = {
    'start': ({'open', 'reopened'}, 'in_progress'),
    'escalate': ({'open', 'in_progress', 'reopened'}, 'escalated'),
    'resolve': ({'open', 'in_progress', 'reopened', 'escalated'}, 'resolved'),
    'reopen': ({'resolved'}, 'reopened'),
}
ARTICLE_COLUMNS = ('id', 'owner', 'revision', 'published', 'title', 'body', 'kind',
                   'state', 'author', 'reviewer', 'reviewed', 'publisher', 'published_at', 'updated')
TICKET_COLUMNS = ('id', 'title', 'body', 'kind', 'priority', 'state', 'creator', 'assignee', 'book',
                  'inbox_kind', 'inbox_id', 'created', 'updated')
ARTICLE_SELECT = (
    'SELECT a.id,a.author_id,r.revision,a.published_revision,r.title,r.body,r.kind,r.state,'
    'r.author_id,r.reviewed_by,r.reviewed_at,r.published_by,r.published_at,a.updated_at '
    'FROM support_articles a JOIN support_article_revisions r ON r.article_id=a.id '
)
TICKET_SELECT = ('SELECT id,title,body,kind,priority,state,created_by,assignee_id,book_id,inbox_kind,inbox_id,created_at,updated_at '
                 'FROM support_tickets')
INBOX_SOURCES = {
    'suggestions': ('feedback', 'SELECT id FROM user_feedback WHERE id=%s'),
    'reviews': ('review', 'SELECT r.id FROM reviews r LEFT JOIN documents d ON d.id=r.book_id '
                'WHERE r.id=%s AND (r.book_id IS NULL OR d.approved=1)'),
    'comments': ('comment', 'SELECT c.id FROM book_comments c JOIN documents d ON d.id=c.book_id '
                 'WHERE c.id=%s AND (c.parent_id IS NULL OR c.parent_id=0) AND d.approved=1'),
}


def valid_id(value):
    return isinstance(value, str) and bool(re.fullmatch(r'[a-f0-9]{32}', value))


def field(form, name, length, required=True):
    value = form.get(name, '').strip()
    if (required and not value) or len(value) > length or '\x00' in value:
        raise TeamError(f'Enter a valid {name} of up to {length:,} characters.')
    return value


def requested_revision(form):
    value = form.get('revision', '')
    if not re.fullmatch(r'[1-9][0-9]{0,8}', value):
        raise TeamError('Select an exact revision.')
    return int(value)


def event(cur, service, kind, key, revision, action, actor, note='', *, event_id=None):
    cur.execute('INSERT INTO support_workflow_events VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
                (event_id or uuid4().hex, kind, key, revision, action, actor, note, service.clock()))


class SupportOperations:
    def __init__(self, service):
        self.service = service
        self.store = service.store

    def role(self, cur, actor, studio):
        if not self.service._role(cur, actor, 'studio' if studio else 'support', lock=True):
            raise TeamError('This workspace action is forbidden.', 403)

    def articles(self, actor, studio, state=''):
        revision = 'a.published_revision' if studio and state == 'published' else 'a.current_revision'
        conditions = [f'r.revision={revision}']
        args = []
        if not studio:
            conditions.append("(r.author_id=%s OR r.state='published')")
            args.append(actor)
        elif state:
            conditions.append('r.state=%s')
            args.append(state)
        rows = self.store.query(
            ARTICLE_SELECT + 'WHERE ' + ' AND '.join(conditions) +
            " ORDER BY CASE r.state WHEN 'pending' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END, a.updated_at DESC, a.id LIMIT 50",
            tuple(args))
        return [dict(zip(ARTICLE_COLUMNS, row)) for row in rows]

    def article_queue_counts(self):
        rows = self.store.query(
            'SELECT r.state,COUNT(*),SUM(CASE WHEN live.revision IS NULL THEN 0 ELSE 1 END) '
            'FROM support_articles a JOIN support_article_revisions r '
            'ON r.article_id=a.id AND r.revision=a.current_revision '
            'LEFT JOIN support_article_revisions live '
            "ON live.article_id=a.id AND live.revision=a.published_revision AND live.state='published' "
            'GROUP BY r.state'
        )
        counts = {state: count for state, count, _ in rows}
        counts['published'] = sum(live for _, _, live in rows)
        counts[''] = sum(count for _, count, _ in rows)
        return counts

    def article_activity(self, actor, studio):
        today = self.service.clock().date()
        start = today - timedelta(days=29)
        scope = '' if studio else ' AND r.author_id=%s'
        args = (start, today + timedelta(days=1)) if studio else (start, today + timedelta(days=1), actor)
        rows = self.store.query(
            'SELECT DATE(e.created_at),e.action,COUNT(*) FROM support_workflow_events e '
            'JOIN support_article_revisions r ON r.article_id=e.subject_id AND r.revision=e.revision '
            "WHERE e.subject_kind='article' AND e.action IN ('submit','publish') "
            'AND e.created_at>=%s AND e.created_at<%s' + scope +
            ' GROUP BY DATE(e.created_at),e.action ORDER BY DATE(e.created_at)', args)
        return {action: [(day, count) for day, name, count in rows if name == action]
                for action in ('submit', 'publish')}

    def article(self, key, actor, studio, selected=None):
        condition = '' if studio else " AND (r.author_id=%s OR r.state='published')"
        args = (key,) if studio else (key, actor)
        focus = ('r.revision=a.current_revision' if studio else
                 "((r.revision=a.current_revision AND r.author_id=%s) OR "
                 "(r.revision=a.published_revision AND r.state='published')) ORDER BY r.revision DESC LIMIT 1")
        row = self.store.query(ARTICLE_SELECT + 'WHERE a.id=%s AND ' + focus, args, one=True)
        if not row:
            raise TeamError('Article unavailable.', 404)
        item = dict(zip(ARTICLE_COLUMNS, row))
        if not studio:
            item['can_edit'] = bool(self.store.query(
                'SELECT 1 FROM support_articles WHERE id=%s AND current_revision=%s',
                (key, item['revision']), one=True,
            ))
        revisions = [dict(zip(ARTICLE_COLUMNS, row)) for row in self.store.query(
            ARTICLE_SELECT + 'WHERE a.id=%s' + condition + ' ORDER BY r.revision DESC LIMIT 50', args)
        ]
        if selected is None:
            return item, revisions, item
        preview = next((entry for entry in revisions if entry['revision'] == selected), None)
        if preview is None:
            row = self.store.query(ARTICLE_SELECT + 'WHERE a.id=%s AND r.revision=%s' + condition,
                                   (key, selected, *args[1:]), one=True)
            if row is None:
                raise TeamError('This revision is unavailable.', 404)
            preview = dict(zip(ARTICLE_COLUMNS, row))
            revisions.append(preview)
        return item, revisions, preview

    def history(self, kind, key):
        return self.store.query(
            'SELECT revision,action,actor_id,note,created_at FROM support_workflow_events '
            'WHERE subject_kind=%s AND subject_id=%s ORDER BY created_at DESC,id DESC LIMIT 100', (kind, key))

    def article_history(self, key, actor, studio):
        if studio:
            return self.history('article', key)
        return self.store.query(
            "SELECT e.revision,e.action,e.actor_id,e.note,e.created_at FROM support_workflow_events e "
            "JOIN support_article_revisions r ON r.article_id=e.subject_id AND r.revision=e.revision "
            "WHERE e.subject_kind='article' AND e.subject_id=%s AND r.author_id=%s "
            "ORDER BY e.created_at DESC,e.id DESC LIMIT 100", (key, actor))

    def _lock_article(self, cur, key, actor, studio):
        cur.execute('SELECT author_id,current_revision,published_revision FROM support_articles WHERE id=%s FOR UPDATE', (key,))
        row = cur.fetchone()
        if not row:
            raise TeamError('Article unavailable.', 404)
        cur.execute('SELECT title,body,kind,state,author_id FROM support_article_revisions WHERE article_id=%s AND revision=%s FOR UPDATE',
                    (key, row[1]))
        revision = cur.fetchone()
        if not revision or (not studio and revision[4] != actor and revision[3] != 'published'):
            raise TeamError('Article unavailable.', 404)
        return (revision[4], row[1], row[2], *revision[:4])

    def save_article(self, actor, key, form, *, create=False, submit=False):
        title, body, kind = field(form, 'title', 160), field(form, 'body', 16000), field(form, 'kind', 24)
        if kind not in ARTICLE_KINDS:
            raise TeamError('Choose a supported article type.')
        now = self.service.clock()
        with self.store.transaction() as cur:
            self.role(cur, actor, False)
            needs_revision = True
            if create:
                cur.execute('SELECT author_id FROM support_articles WHERE id=%s FOR UPDATE', (key,))
                existing = cur.fetchone()
                if existing:
                    if existing[0] != actor:
                        raise TeamError('Article unavailable.', 404)
                    cur.execute('SELECT title,body,kind,state FROM support_article_revisions '
                                'WHERE article_id=%s AND revision=1', (key,))
                    first = cur.fetchone()
                    if first and tuple(first[:3]) == (title, body, kind) and (not submit or first[3] != 'draft'):
                        return 1, None
                    raise TeamError('This draft already exists. Open it to make changes.', 409)
                revision = 1
                cur.execute('INSERT INTO support_articles VALUES (%s,%s,1,NULL,%s,%s)', (key, actor, now, now))
            else:
                writer, current, _, old_title, old_body, old_kind, state = self._lock_article(cur, key, actor, False)
                expected = requested_revision(form)
                identical = (title, body, kind) == (old_title, old_body, old_kind)
                if (current == expected + 1 and writer == actor and identical
                        and (not submit or state != 'draft')):
                    return current, None
                if current == expected and writer == actor and identical and submit and state == 'pending':
                    return current, None
                if expected != current or state not in ('draft', 'changes_requested', 'rejected', 'published'):
                    raise TeamError('The current revision changed or is locked for review. Reload and try again.', 409)
                if identical and state != 'draft':
                    raise TeamError('Make an edit to create a new revision.', 409)
                needs_revision = not identical
                revision = current + int(needs_revision)
                if needs_revision or submit:
                    cur.execute('UPDATE support_articles SET current_revision=%s,updated_at=%s WHERE id=%s',
                                (revision, now, key))
            if needs_revision:
                cur.execute('INSERT INTO support_article_revisions '
                            '(article_id,revision,title,body,kind,state,author_id,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
                            (key, revision, title, body, kind, 'draft', actor, now))
                event(cur, self.service, 'article', key, revision, 'draft_saved', actor)
            if submit:
                cur.execute("UPDATE support_article_revisions SET state='pending' WHERE article_id=%s AND revision=%s",
                            (key, revision))
                event(cur, self.service, 'article', key, revision, 'submit', actor)
            return revision, (actor, title) if submit else None

    def transition_article(self, actor, key, action, form, studio):
        if action not in ARTICLE_TRANSITIONS or (studio == (action == 'submit')):
            raise TeamError('This action is not available in this workspace.', 403)
        expected = requested_revision(form)
        note = field(form, 'note', 2000, required=action in ('request_changes', 'reject'))
        allowed, destination = ARTICLE_TRANSITIONS[action]
        now = self.service.clock()
        with self.store.transaction() as cur:
            self.role(cur, actor, studio)
            owner, current, _, title, _, _, state = self._lock_article(cur, key, actor, studio)
            if current != expected:
                raise TeamError('This revision is out of date. Reload the article.', 409)
            if state == destination:
                cur.execute('SELECT note FROM support_workflow_events '
                            "WHERE subject_kind='article' AND subject_id=%s AND revision=%s AND action=%s "
                            'ORDER BY created_at DESC,id DESC LIMIT 1', (key, current, action))
                recorded = cur.fetchone()
                if recorded is None or recorded[0] != note:
                    raise TeamError('A decision already exists for this revision. Review the recorded feedback.', 409)
                return None
            if state not in allowed:
                raise TeamError('This revision is no longer eligible for that action.', 409)
            if action == 'publish':
                cur.execute('UPDATE support_article_revisions SET state=%s,published_by=%s,published_at=%s '
                            'WHERE article_id=%s AND revision=%s', (destination, actor, now, key, current))
                cur.execute('UPDATE support_articles SET published_revision=%s WHERE id=%s', (current, key))
            elif studio:
                cur.execute('UPDATE support_article_revisions SET state=%s,reviewed_by=%s,reviewed_at=%s '
                            'WHERE article_id=%s AND revision=%s', (destination, actor, now, key, current))
            else:
                cur.execute('UPDATE support_article_revisions SET state=%s WHERE article_id=%s AND revision=%s',
                            (destination, key, current))
            cur.execute('UPDATE support_articles SET updated_at=%s WHERE id=%s', (now, key))
            event(cur, self.service, 'article', key, current, action, actor, note)
        return owner, title

    def tickets(self, studio, state):
        conditions, args = [], []
        if state:
            conditions.append('state=%s')
            args.append(state)
        elif studio:
            conditions.append("state='escalated'")
        where = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
        rows = self.store.query(TICKET_SELECT + where + ' ORDER BY updated_at DESC,id LIMIT 50', tuple(args))
        return [dict(zip(TICKET_COLUMNS, row)) for row in rows]

    def ticket(self, key):
        row = self.store.query(TICKET_SELECT + ' WHERE id=%s', (key,), one=True)
        if not row:
            raise TeamError('Ticket unavailable.', 404)
        return dict(zip(TICKET_COLUMNS, row))

    def request_removal(self, actor, kind, target, reason, key):
        from community_staff import REMOVAL_TARGETS

        if kind not in REMOVAL_SOURCES or not 0 < target < 2**63:
            raise TeamError('This content is no longer available.', 404)
        if not valid_id(key) or not isinstance(reason, str) or not 10 <= len(reason.strip()) <= 1000:
            raise TeamError('Enter a reason between 10 and 1,000 characters.')
        table, fields, label = REMOVAL_TARGETS[kind]
        source = REMOVAL_SOURCES[kind]
        with self.store.transaction() as cur:
            self.role(cur, actor, False)
            cur.execute('SELECT kind,created_by,inbox_kind,inbox_id FROM support_tickets WHERE id=%s', (key,))
            previous = cur.fetchone()
            if previous:
                if tuple(previous) == (REMOVAL_TICKET, actor, source, target):
                    return key
                raise TeamError('This request key has already been used.', 409)
            cur.execute(f'SELECT {fields} FROM {table} WHERE id=%s FOR UPDATE', (target,))
            row = cur.fetchone()
            if not row or (kind == 'comment' and (row[0] is None or (row[1] is not None and row[1] < 0))):
                raise TeamError('This content is no longer available.', 404)
            if kind in ('review', 'comment') and row[0] is not None:
                cur.execute('SELECT id FROM documents WHERE id=%s AND approved=1', (row[0],))
                if not cur.fetchone():
                    raise TeamError('This content is no longer available.', 404)
            cur.execute('SELECT id FROM support_tickets WHERE kind=%s AND state=%s AND inbox_kind=%s AND inbox_id=%s '
                        'LIMIT 1 FOR UPDATE', (REMOVAL_TICKET, 'escalated', source, target))
            existing = cur.fetchone()
            if existing:
                return existing[0]
            now = self.service.clock()
            cur.execute('INSERT INTO support_tickets (id,title,body,kind,priority,state,created_by,book_id,inbox_kind,inbox_id,created_at,updated_at) '
                        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                        (key, f'Removal request for {label} #{target}', reason.strip(), REMOVAL_TICKET,
                         'normal', 'escalated', actor, row[0] if kind in ('review', 'comment') else None, source, target, now, now))
            event(cur, self.service, 'ticket', key, None, 'removal_requested', actor)
        return key

    def decide_removal(self, actor, key, approve, lifecycle, contact):
        from community_staff import remove_content

        with self.store.transaction() as cur:
            self.role(cur, actor, True)
            cur.execute('SELECT state,inbox_kind,inbox_id,body FROM support_tickets WHERE id=%s AND kind=%s FOR UPDATE', (key, REMOVAL_TICKET))
            row = cur.fetchone()
            if not row or row[0] != 'escalated':
                raise TeamError('This request has already been decided or is unavailable.', 409)
            if approve:
                kind = next((kind for kind, source in REMOVAL_SOURCES.items() if source == row[1]), None)
                reference, mail_key = remove_content(self.service, lifecycle, actor, kind, row[2], row[3], contact, cursor=cur)
                event(cur, self.service, 'ticket', key, None, 'removal_approved', actor, reference)
            else:
                reference = mail_key = None
                event(cur, self.service, 'ticket', key, None, 'removal_declined', actor)
            cur.execute('UPDATE support_tickets SET state=%s,assignee_id=%s,updated_at=%s WHERE id=%s',
                        ('resolved', actor, self.service.clock(), key))
        return reference, mail_key

    def removal_record(self, item):
        from community_staff import REMOVAL_TARGETS

        if item['kind'] != REMOVAL_TICKET or item['state'] != 'escalated':
            return None
        kind = next((kind for kind, source in REMOVAL_SOURCES.items() if source == item['inbox_kind']), None)
        if not kind:
            return None
        table = REMOVAL_TARGETS[kind][0]
        field = {'feedback':'message', 'suggestion-thread':'message'}.get(kind, 'comment')
        return self.store.query(f'SELECT id,{field} FROM {table} WHERE id=%s', (item['inbox_id'],), one=True)

    def create_ticket(self, actor, key, form):
        title, body, kind = field(form, 'title', 160), field(form, 'body', 8000), field(form, 'kind', 24)
        priority = field(form, 'priority', 12)
        if kind not in TICKET_KINDS or priority not in TICKET_PRIORITIES:
            raise TeamError('Choose a supported ticket type and priority.')
        book = field(form, 'book_id', 18, required=False)
        if book and (not book.isascii() or not book.isdecimal() or int(book) == 0):
            raise TeamError('Enter a valid catalogue book ID.')
        source = field(form, 'source', 12, required=False)
        source_id = field(form, 'source_id', 18, required=False)
        if (source or source_id) and (source not in INBOX_SOURCES or not re.fullmatch(r'[1-9][0-9]{0,17}', source_id)):
            raise TeamError('Choose a valid inbox record.')
        source_id = int(source_id) if source_id else None
        now = self.service.clock()
        with self.store.transaction() as cur:
            self.role(cur, actor, False)
            cur.execute('SELECT created_by FROM support_tickets WHERE id=%s FOR UPDATE', (key,))
            row = cur.fetchone()
            if row:
                if row[0] == actor:
                    return
                raise TeamError('Ticket unavailable.', 404)
            if book:
                cur.execute('SELECT id FROM documents WHERE id=%s AND approved=1', (int(book),))
                if not cur.fetchone():
                    raise TeamError('Published book not found.', 404)
            if source:
                cur.execute(INBOX_SOURCES[source][1], (source_id,))
                if not cur.fetchone():
                    raise TeamError('Inbox record unavailable.', 404)
            cur.execute('INSERT INTO support_tickets '
                        '(id,title,body,kind,priority,state,created_by,book_id,inbox_kind,inbox_id,created_at,updated_at) '
                        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                        (key, title, body, kind, priority, 'open', actor, int(book) if book else None,
                         source or None, source_id, now, now))
            event(cur, self.service, 'ticket', key, None, 'opened', actor)

    def ticket_replies(self, item):
        source = item['inbox_kind']
        source_id = item['inbox_id']
        if source not in INBOX_SOURCES or not source_id:
            return []
        if not self.store.query(INBOX_SOURCES[source][1], (source_id,), one=True):
            return []
        if source == 'suggestions':
            from team_workspace import public_badge_kinds
            row = self.store.query('SELECT official_reply FROM user_feedback WHERE id=%s', (source_id,), one=True)
            official = self.service.owner_id()
            badge = public_badge_kinds([official]).get(str(official)) if row and row[0] else None
            return [(row[0], None, 'DocoDive Official', badge)] if row and row[0] else []
        threads = self.service.inbox_threads(source, [(source_id,)], include_identity=True)
        return threads.get(source_id, [])

    def update_ticket(self, actor, key, action, form, studio):
        if action not in (*TICKET_TRANSITIONS, 'note', 'take'):
            raise TeamError('Unknown ticket action.')
        note = field(form, 'note', 3000, required=action in ('note', 'escalate'))
        request_key = form.get('request_key', '')
        if request_key and not valid_id(request_key):
            raise TeamError('Refresh the ticket before submitting again.', 409)
        with self.store.transaction() as cur:
            self.role(cur, actor, studio)
            cur.execute('SELECT state,assignee_id,kind FROM support_tickets WHERE id=%s FOR UPDATE', (key,))
            row = cur.fetchone()
            if not row:
                raise TeamError('Ticket unavailable.', 404)
            if request_key:
                cur.execute(
                    'SELECT subject_kind,subject_id,action,actor_id,note '
                    'FROM support_workflow_events WHERE id=%s FOR UPDATE',
                    (request_key,),
                )
                prior = cur.fetchone()
                if prior:
                    if tuple(prior) == ('ticket', key, action, actor, note):
                        return
                    raise TeamError('This submission has already been used. Review the ticket before saving again.', 409)
            state, assignee, kind = row
            if kind == REMOVAL_TICKET and action != 'note':
                raise TeamError('A Studio admin must approve or decline the removal request.', 403)
            if state == 'escalated' and not studio and action != 'note':
                raise TeamError('Only Studio can change an escalated ticket.', 403)
            if action == 'take':
                if state == 'resolved':
                    raise TeamError('Reopen this ticket before taking it.', 409)
                if assignee == actor:
                    return
                if assignee and not studio:
                    raise TeamError('Another teammate already owns this ticket.', 409)
                assignee = actor
            elif action in TICKET_TRANSITIONS:
                allowed, destination = TICKET_TRANSITIONS[action]
                if state == destination:
                    return
                if state not in allowed:
                    raise TeamError('The ticket changed. Refresh and try again.', 409)
                state = destination
            cur.execute('UPDATE support_tickets SET state=%s,assignee_id=%s,updated_at=%s WHERE id=%s',
                        (state, assignee, self.service.clock(), key))
            event(cur, self.service, 'ticket', key, None, action, actor, note, event_id=request_key)

    def ticket_metrics(self):
        today = self.service.clock().date()
        start = today - timedelta(days=29)
        counts = dict(self.store.query('SELECT state,COUNT(*) FROM support_tickets GROUP BY state'))
        days = self.store.query(
            "SELECT DATE(created_at),COUNT(*) FROM support_workflow_events WHERE subject_kind='ticket' "
            "AND action IN ('resolve','removal_approved','removal_declined') "
            "AND created_at>=%s AND created_at<%s GROUP BY DATE(created_at) ORDER BY DATE(created_at)",
            (start, today + timedelta(days=1)))
        categories = self.store.query('SELECT kind,COUNT(*) FROM support_tickets GROUP BY kind ORDER BY COUNT(*) DESC')
        return counts, days, categories


def bind_views(bp, app, svc, service_factory, actor_factory, protect, studio, prefix=''):
    """Use fixed routes and separate workspace authorization for shared templates."""
    panel = 'admin' if studio else 'team'
    article_base = prefix + ('/support-content' if studio else '/help-content')
    ticket_base = prefix + ('/support-issues' if studio else '/tickets')
    rate_limit = svc['limiter'].limit('20 per minute', methods=['POST'])

    def new_ticket(key, draft, *, status=200, message=None, setup_required=False):
        return render_template('team/ticket_new.html', studio=False, panel=panel, new_key=key,
                               kinds=TICKET_KINDS, priorities=TICKET_PRIORITIES, draft=draft,
                               form_error=message, setup_required=setup_required), status

    def ticket_failure(message, status, *, setup_required=False):
        key = (request.view_args or {}).get('key')
        action = request.form.get('action') if request.method == 'POST' else None
        if valid_id(key) and action == 'create' and not studio and status != 403:
            draft = {name: request.form.get(name, '')[:length]
                     for name, length in TICKET_DRAFT_LENGTHS.items()}
            return new_ticket(key, draft, status=status, message=message, setup_required=setup_required)
        retry_url = url_for(panel + '.support_ticket', key=key) if valid_id(key) and status in (409, 503) else None
        retry_key = request.form.get('request_key', '') if action else ''
        retry_note = None
        if retry_url and status == 503 and not setup_required and action in ('note', 'escalate') and valid_id(retry_key):
            retry_note = request.form.get('note', '')[:3000]
        return render_template('team/workflow_error.html', studio=studio, message=message,
                               area='Support tickets', setup_required=setup_required,
                               unsaved=bool(action), retry_url=retry_url,
                               retry_note=retry_note, retry_action=action, retry_key=retry_key), status

    def article_failure(message, status, *, setup_required=False):
        key = (request.view_args or {}).get('key')
        action = request.form.get('action') if request.method == 'POST' else None
        if not studio and valid_id(key) and action in ('create', 'create_submit', 'save', 'save_submit') and status != 403:
            creating = action.startswith('create')
            draft = {name: request.form.get(name, '')[:limit]
                     for name, limit in (('title', 160), ('body', 16000), ('kind', 24))}
            revision = request.form.get('revision', '')[:9]
            return render_template('team/support_help_form.html', key=key, kinds=ARTICLE_KINDS,
                                   creating=creating, draft=draft, revision=revision, form_error=message,
                                   blocked=status in (404, 409) or setup_required, failed_status=status), status
        state = request.args.get('queue' if key else 'state')
        state = state if studio and state in ARTICLE_QUEUE_STATES else None
        if valid_id(key):
            revision = request.args.get('revision', type=int)
            if request.method == 'POST':
                try:
                    revision = requested_revision(request.form)
                except TeamError:
                    revision = None
            retry_url = url_for(panel + '.help_article', key=key, revision=revision, queue=state)
            label = 'Review revision'
        else:
            retry_url = url_for(panel + '.help_articles', state=state)
            label = 'Return to Help Content'
        return render_template('team/workflow_error.html', studio=studio, message=message, area='Help content',
                               setup_required=setup_required, unsaved=request.method == 'POST',
                               retry_url=retry_url, retry_label=label), status

    def workflow(fn):
        @wraps(fn)
        def run(*args, **kwargs):
            if request.method == 'POST':
                import secrets
                request.max_content_length = 128 * 1024
                expected = session.get('_csrf_token', '')
                token = request.headers.get('X-CSRF-Token') or request.form.get('_csrf_token', '')
                if not expected or not token or not secrets.compare_digest(str(expected).encode(), token.encode()):
                    abort(403)
            is_ticket = request.endpoint.endswith(('support_tickets', 'support_ticket'))
            is_article = request.endpoint.endswith(('help_articles', 'help_article'))
            try:
                return fn(SupportOperations(service_factory()), actor_factory(), *args, **kwargs)
            except TeamError as error:
                if is_ticket:
                    return ticket_failure(str(error), error.status)
                if is_article:
                    return article_failure(str(error), error.status)
                return render_template('team/workflow_error.html', studio=studio, message=str(error)), error.status
            except (ConnectorError, DatabaseUnavailable) as error:
                missing = missing_workflow_table(error)
                errno = getattr(error, 'errno', None)
                temporary = (missing or errno in RETRYABLE_TICKET_ERRORS
                             or isinstance(error, (DatabaseUnavailable, InterfaceError, OperationalError)))
                if is_ticket and temporary:
                    app.logger.warning('Ticket workflow unavailable: %s errno=%s', type(error).__name__, errno)
                    return ticket_failure('Ticket services are temporarily unavailable. Try again shortly.',
                                          503, setup_required=bool(missing))
                if is_article and temporary:
                    app.logger.warning('Help content unavailable: %s errno=%s', type(error).__name__, errno)
                    message = ('This change could not be confirmed. Check the saved revision before retrying.'
                               if request.method == 'POST' else 'Help Content is temporarily unavailable. Try again shortly.')
                    return article_failure(message, 503, setup_required=bool(missing))
                if missing is None:
                    raise
                app.logger.warning('Support workflow table missing: %s (migration 20261114_support_operations.sql)', missing)
                return render_template('team/workflow_error.html', studio=studio, setup_required=True,
                                       area='Help content', unsaved=request.method == 'POST'), 503
        return protect(rate_limit(run))

    def key_or_404(value):
        if not valid_id(value):
            abort(404)
        return value

    @bp.get(article_base, endpoint='help_articles')
    @workflow
    def articles(ops, actor):
        if not studio:
            view = request.args.get('view', '')
            if view not in ('', 'new'):
                abort(400)
            filters = article_filters(request.args, ARTICLE_KINDS)
            if view == 'new':
                return render_template('team/support_help_form.html', key=uuid4().hex, kinds=ARTICLE_KINDS,
                                       creating=True, draft={'kind': filters['kind'] or 'faq'}, filters=filters)
            return render_template('team/support_help.html',
                                   **support_help_list(ops.store.query, actor, filters), filters=filters,
                                   states=SUPPORT_ARTICLE_STATES, sorts=SORT_LABELS, new_key=uuid4().hex,
                                   kinds=ARTICLE_KINDS, article_activity=ops.article_activity(actor, False))
        state = request.args.get('state', '') if studio else ''
        if state and state not in ARTICLE_QUEUE_STATES:
            abort(400)
        items = ops.articles(actor, studio, state)
        return render_template('team/help_articles.html', studio=studio, panel=panel, items=items, new_key=uuid4().hex,
                               kinds=ARTICLE_KINDS, actor=actor, article_activity=ops.article_activity(actor, studio),
                               queue_states=ARTICLE_QUEUE_STATES, queue_state=state,
                               queue_counts=ops.article_queue_counts() if studio else None)

    def render_article_detail(ops, actor, key, queue, selected, *, error=None, feedback='', status=200):
        item, revisions, preview = ops.article(key, actor, studio, selected)
        if not studio:
            history = ops.article_history(key, actor, False)
            return render_template('team/support_help_article.html', item=item, preview=preview, revisions=revisions,
                                   kinds=ARTICLE_KINDS, states=SUPPORT_ARTICLE_STATES, history=history), status
        return render_template(
            'team/help_article.html', studio=studio, panel=panel, item=item, preview=preview,
            revisions=revisions, history=ops.article_history(key, actor, studio), kinds=ARTICLE_KINDS,
            queue=queue, queue_items=ops.articles(actor, True, queue or '') if studio else (),
            queue_states=ARTICLE_QUEUE_STATES, feedback=feedback, review_error=error,
        ), status

    @bp.route(article_base + '/<key>', methods=['GET', 'POST'], endpoint='help_article')
    @workflow
    def article(ops, actor, key):
        key_or_404(key)
        requested_queue = request.args.get('queue') if studio else None
        queue = requested_queue if requested_queue in ARTICLE_QUEUE_STATES else None
        if request.method == 'POST':
            action = request.form.get('action')
            if action in ('create', 'create_submit', 'save', 'save_submit') and not studio:
                submit = action.endswith('_submit')
                _, result = ops.save_article(actor, key, request.form, create=action.startswith('create'), submit=submit)
                action = 'submit' if submit else action
                flash('Draft saved.' if not submit else
                      ('Revision submitted for Studio review.' if result else 'This revision was already submitted.'), 'success')
            else:
                try:
                    result = ops.transition_article(actor, key, action, request.form, studio)
                except TeamError as error:
                    if not studio or error.status != 400 or action not in ('approve', 'request_changes', 'reject'):
                        raise
                    selected = requested_revision(request.form)
                    return render_article_detail(ops, actor, key, queue, selected, error=str(error),
                                                 feedback=request.form.get('note', '')[:2000], status=400)
                flash('Article status saved.' if result else 'This decision was already recorded.',
                      'success' if result else 'info')
            if result:
                owner, title = result
                destination, target = panel + '.help_article', owner
                if action == 'submit':
                    destination, target = 'admin.help_article', ops.service.owner_id()
                elif action == 'publish':
                    destination = 'help_article_public'
                try:
                    notify = svc.get('create_notification')
                    if notify and target:
                        label = ARTICLE_TRANSITIONS[action][1].replace('_', ' ')
                        notify(target, 'reply', f'Help article {label}: {title}', url_for(destination, key=key))
                except Exception:
                    app.logger.warning('Support content notification unavailable after saved transition')
            return redirect(url_for(panel + '.help_article', key=key, queue=queue), 303)
        raw_revision = request.args.get('revision')
        if raw_revision is not None and not re.fullmatch(r'[1-9][0-9]{0,8}', raw_revision):
            abort(404)
        selected = int(raw_revision) if raw_revision else None
        return render_article_detail(ops, actor, key, queue, selected)

    @bp.get(ticket_base, endpoint='support_tickets')
    @workflow
    def tickets(ops, actor):
        state = request.args.get('state', '')
        if state and state != 'all' and state not in TICKET_STATES:
            abort(400)
        source = request.args.get('source', '')
        source_id = request.args.get('source_id', type=int)
        draft = {}
        if source in INBOX_SOURCES and source_id and 0 < source_id < 10**18:
            draft = dict(source=source, source_id=source_id, kind='moderation',
                         body=f'Inbox {source} record #{source_id}\n\n')
        if not studio and request.args.get('view') == 'new':
            return new_ticket(uuid4().hex, draft)
        items = ops.tickets(studio and state != 'all', '' if state == 'all' else state)
        counts, days, categories = ops.ticket_metrics()
        selected = request.args.get('ticket', '')
        preview = next((item for item in items if item['id'] == selected), items[0] if items else None)
        resolution = None
        if studio and preview and preview['state'] == 'resolved':
            resolution = next((row for row in ops.history('ticket', preview['id'])
                               if row[1] in ('resolve', 'removal_approved', 'removal_declined')), None)
        return render_template('team/tickets.html', studio=studio, panel=panel, items=items, new_key=uuid4().hex,
                               kinds=TICKET_KINDS, priorities=TICKET_PRIORITIES, states=TICKET_STATES,
                               counts=counts, days=days, categories=categories, selected=state,
                               draft=draft, preview=preview, resolution=resolution)

    def ticket_detail(ops, key, *, note='', form_error=None, status=200):
        item = ops.ticket(key)
        history = ops.history('ticket', key)
        decision = next((row for row in history if row[1] in ('removal_approved', 'removal_declined')), None)
        return render_template('team/ticket.html', studio=studio, panel=panel, item=item,
                               history=history, decision=decision, replies=ops.ticket_replies(item),
                               kinds={**TICKET_KINDS, REMOVAL_TICKET:'Content removal request'},
                               removal_record=ops.removal_record(item) if studio else None,
                               note=note, note_key=uuid4().hex, form_error=form_error), status

    @bp.route(ticket_base + '/<key>', methods=['GET', 'POST'], endpoint='support_ticket')
    @workflow
    def ticket(ops, actor, key):
        key_or_404(key)
        if request.method == 'POST':
            action = request.form.get('action')
            if action in ('approve_removal', 'decline_removal'):
                if not studio:
                    abort(403)
                approve = action == 'approve_removal'
                contact = None
                if approve:
                    from newsletter_presentation import newsletter_site_base
                    try:
                        contact = newsletter_site_base(app.config.get('PUBLIC_SITE_URL')) + '/contact'
                    except ValueError:
                        raise TeamError('Removal notifications are temporarily unavailable.', 503) from None
                lifecycle = app.extensions.get('account_lifecycle')
                reference, mail_key = ops.decide_removal(actor, key, approve, lifecycle, contact)
                if mail_key:
                    try:
                        lifecycle.deliver_mail(limit=1, event_key=mail_key)
                    except Exception:
                        app.logger.warning('Approved removal email remains queued for retry')
                flash(f'Content removed. Reference {reference}.' if reference else 'Removal request declined.', 'success')
                return redirect(url_for(panel + '.support_ticket', key=key), 303)
            if action == 'create' and not studio:
                ops.create_ticket(actor, key, request.form)
            else:
                try:
                    ops.update_ticket(actor, key, action, request.form, studio)
                except TeamError as error:
                    if error.status not in (400, 409) or action not in ('note', 'escalate'):
                        raise
                    return ticket_detail(ops, key, note=request.form.get('note', '')[:3000],
                                         form_error=str(error), status=error.status)
            flash('Ticket updated.', 'success')
            return redirect(url_for(panel + '.support_ticket', key=key), 303)
        return ticket_detail(ops, key)


def add_support_views(bp, app, svc, service, guard, who, prefix):
    bind_views(bp, app, svc, lambda: service, lambda: who()['id'], guard('support'), False, prefix)


def add_admin_views(bp, app, svc):
    def active_service():
        service = app.extensions.get('team_workspace')
        if service is None:
            abort(503)
        return service

    from admin.security import required
    from community_staff import add_reply_management
    bind_views(bp, app, svc, active_service, lambda: identity()['id'], required, True)
    add_reply_management(bp, svc, active_service, lambda: identity()['id'], required, '/support-replies', True)

    @bp.route('/support-moderation', methods=['GET', 'POST'])
    @svc['limiter'].limit('10 per minute', methods=['POST'])
    @required
    def support_moderation():
        from community_staff import REMOVAL_TARGETS, remove_content
        from newsletter_presentation import newsletter_site_base

        endpoint = 'admin.support_moderation'

        def unavailable(message, status, **lookup):
            return render_template('team/workflow_error.html', studio=True, message=message,
                                   retry_url=url_for(endpoint, **lookup), retry_label='Return to moderation audit'), status

        def known_database_error(error):
            errno = getattr(error, 'errno', None)
            if (isinstance(error, (DatabaseUnavailable, InterfaceError, OperationalError))
                    or errno in RETRYABLE_TICKET_ERRORS or errno == errorcode.ER_NO_SUCH_TABLE):
                app.logger.warning('Moderation audit unavailable: %s errno=%s', type(error).__name__, errno)
                return True
            return False

        service = active_service()
        if request.method == 'POST':
            request.max_content_length = 128 * 1024
        values = request.form if request.method == 'POST' else request.args
        kind = values.get('kind', 'review')
        target = values.get('target', type=int)
        if kind not in REMOVAL_TARGETS or (values.get('target') and (target is None or not 0 < target < 2**63)):
            abort(400)
        if request.method == 'POST':
            import secrets
            csrf = request.headers.get('X-CSRF-Token') or request.form.get('_csrf_token', '')
            expected = session.get('_csrf_token', '')
            if not csrf or not expected or not secrets.compare_digest(csrf.encode(), str(expected).encode()):
                abort(403)
            if target is None:
                abort(400)
            try:
                contact = newsletter_site_base(app.config.get('PUBLIC_SITE_URL')) + '/contact'
            except ValueError:
                return unavailable('Removal notifications are temporarily unavailable.', 503, kind=kind, target=target)
            try:
                reference, mail_key = remove_content(service, app.extensions.get('account_lifecycle'), identity()['id'],
                                                     kind, target, values.get('reason'), contact)
            except TeamError as error:
                return unavailable(str(error), error.status, kind=kind, target=target)
            except (DatabaseUnavailable, ConnectorError) as error:
                if not known_database_error(error):
                    raise
                return unavailable('The removal could not be confirmed. Check the record before retrying.',
                                   503, kind=kind, target=target)
            flash(f'Record removed. Reference {reference}.' + (' Author email queued.' if mail_key else ''), 'success')
            return redirect(url_for(endpoint, reference=reference), 303)

        history_kind = values.get('history_kind', '')
        delivery = values.get('delivery', '')
        delivery_filters = {'sent': 'l.sent_at IS NOT NULL',
                            'pending': 'm.mail_key IS NOT NULL AND l.sent_at IS NULL',
                            'none': 'm.mail_key IS NULL'}
        if (history_kind and history_kind not in REMOVAL_TARGETS) or (delivery and delivery not in delivery_filters):
            abort(400)
        reference = values.get('reference', '')
        if reference and not re.fullmatch(r'[0-9a-f]{24}', reference):
            return unavailable('This removal record is unavailable.', 404)
        audit_select = (
            'SELECT m.reference,m.target_kind,m.target_id,m.actor_id,m.created_at,m.reason,l.sent_at,'
            'm.mail_key IS NOT NULL FROM community_removals m LEFT JOIN lifecycle_mail l ON l.event_key=m.mail_key')
        record = detail = None
        try:
            if target:
                table = REMOVAL_TARGETS[kind][0]
                body_column = 'message' if kind in ('suggestion-thread', 'feedback') else 'comment'
                record = service.store.query(f'SELECT id,{body_column} FROM {table} WHERE id=%s', (target,), one=True)
            if reference:
                detail = service.store.query(audit_select + ' WHERE m.reference=%s', (reference,), one=True)
                if detail is None:
                    return unavailable('This removal record is unavailable.', 404)
            conditions, params = [], []
            if history_kind:
                conditions.append('m.target_kind=%s')
                params.append(history_kind)
            if delivery:
                conditions.append(delivery_filters[delivery])
            where = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
            history = service.store.query(audit_select + where + ' ORDER BY m.created_at DESC,m.reference LIMIT 30',
                                          tuple(params))
        except (DatabaseUnavailable, ConnectorError) as error:
            if not known_database_error(error):
                raise
            return unavailable('Moderation records are temporarily unavailable. Try again shortly.', 503,
                               kind=kind, target=target, history_kind=history_kind, delivery=delivery, reference=reference)
        return render_template('admin/support_moderation.html', history=history, kind=kind, target=target,
                               record=record, removal_targets=REMOVAL_TARGETS, detail=detail,
                               history_kind=history_kind, delivery=delivery)


def add_public_help(app):
    from database_resilience import DatabaseUnavailable
    from mysql.connector.errors import InterfaceError, OperationalError, ReadTimeoutError, WriteTimeoutError

    def unavailable(key):
        if key is not None:
            abort(503)
        return (
            render_template('user/help_center.html', articles=[], detail=False,
                            kinds=ARTICLE_KINDS, articles_unavailable=True),
            503,
            {'Retry-After': '15', 'Cache-Control': 'private, no-store'},
        )

    def published(key=None):
        if key is not None and not valid_id(key):
            abort(404)
        store = app.extensions.get('account_store')
        if store is None:
            return unavailable(key)
        query = ARTICLE_SELECT + "WHERE r.revision=a.published_revision AND r.state='published'"
        if key:
            query += ' AND a.id=%s'
        try:
            rows = store.query(query + ' ORDER BY r.published_at DESC,a.id LIMIT 100', (key,) if key else ())
        except (DatabaseUnavailable, InterfaceError, OperationalError, ReadTimeoutError, WriteTimeoutError):
            return unavailable(key)
        except ProgrammingError as error:
            if error.errno != errorcode.ER_NO_SUCH_TABLE:
                raise
            return unavailable(key)
        if key and not rows:
            abort(404)
        return render_template('user/help_center.html', articles=[dict(zip(ARTICLE_COLUMNS, row)) for row in rows],
                               detail=bool(key), kinds=ARTICLE_KINDS)

    app.add_url_rule('/help', 'help_center', published)
    app.add_url_rule('/help/<key>', 'help_article_public', published)
