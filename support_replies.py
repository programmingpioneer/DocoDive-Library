"""Read models for the signed-in Support author's committed reply history."""

from datetime import date, timedelta
import re

from flask import current_app, flash, redirect, render_template, request, url_for
from mysql.connector.errors import Error as DatabaseError

from community_presentation import official_review_reply_body
from database_resilience import DatabaseUnavailable
from support_inbox import linked_tickets, official_author, optional_ticket_data, person, positive_id
from team_workspace import TeamError


PAGE_SIZE = 5
REPLY_TYPES = {
    'all': 'All', 'suggestions': 'Suggestions', 'reviews': 'Reviews', 'questions': 'Questions',
}
REPLY_LABELS = {
    'feedback': ('Suggestion', 'lightbulb', 'suggestions'),
    'suggestion-thread': ('Suggestion', 'lightbulb', 'suggestions'),
    'review': ('Review', 'star', 'reviews'),
    'comment': ('Question', 'message', 'questions'),
}

TABLES = """
FROM team_reply_audit a
LEFT JOIN feedback_replies reply ON a.target_kind='suggestion-thread'
    AND reply.id=a.reply_id AND reply.user_id=a.public_user_id
LEFT JOIN feedback_replies original ON original.id=a.target_id AND original.feedback_id=reply.feedback_id
LEFT JOIN user_feedback f ON (a.target_kind='feedback' AND f.id=a.reply_id AND f.id=a.target_id)
    OR (a.target_kind='suggestion-thread' AND f.id=original.feedback_id)
LEFT JOIN reviews r ON a.target_kind='review' AND r.id=a.target_id
LEFT JOIN book_comments c ON a.target_kind='comment' AND c.id=a.target_id
LEFT JOIN book_comments b ON a.target_kind IN ('review','comment') AND b.id=a.reply_id
    AND b.user_id=a.public_user_id
    AND ((b.book_id=r.book_id AND b.parent_id=-r.id)
        OR (r.id IS NOT NULL AND b.book_id IS NULL AND r.book_id IS NULL AND b.parent_id=-r.id)
        OR (b.book_id=c.book_id AND b.parent_id=c.id))
LEFT JOIN documents d ON d.id=COALESCE(r.book_id,c.book_id) AND d.approved=1
"""
OWNED = """
WHERE a.actor_id=%s AND (
    (a.target_kind='feedback' AND NULLIF(TRIM(f.official_reply),'') IS NOT NULL)
    OR (a.target_kind='suggestion-thread' AND f.id IS NOT NULL AND reply.id IS NOT NULL)
    OR (b.id IS NOT NULL AND (d.id IS NOT NULL OR (r.id IS NOT NULL AND r.book_id IS NULL)))
) AND NOT EXISTS (
    SELECT 1 FROM team_reply_audit newer WHERE newer.target_kind=a.target_kind AND newer.reply_id=a.reply_id
    AND newer.id>a.id AND (a.target_kind<>'feedback' OR newer.target_id=a.target_id)
)
"""
SCOPE = TABLES + OWNED
SUBJECT = "COALESCE(f.subject,d.title,'DocoDive review')"
BODY = "CASE a.target_kind WHEN 'feedback' THEN f.official_reply WHEN 'suggestion-thread' THEN reply.message ELSE b.comment END"
ORIGINAL_BODY = "CASE a.target_kind WHEN 'suggestion-thread' THEN original.message ELSE COALESCE(f.message,r.comment,c.comment) END"
GROUP = "CASE a.target_kind WHEN 'review' THEN 'reviews' WHEN 'comment' THEN 'questions' ELSE 'suggestions' END"
COLUMNS = f"a.id,a.target_kind,a.reply_id,{SUBJECT},{BODY},a.created_at"


def filters_from(params):
    kind, sort = params.get('kind', 'all'), params.get('sort', 'newest')
    page = params.get('page', '1')
    if kind not in REPLY_TYPES or sort not in ('newest', 'oldest') or not re.fullmatch(r'[1-9][0-9]{0,8}', page):
        raise ValueError('Choose a valid reply type, order and page.')
    dates = []
    for name in ('start', 'end'):
        raw = params.get(name, '')
        value = date.fromisoformat(raw) if raw else None
        if value and (value.isoformat() != raw or not 1000 <= value.year <= 9998):
            raise ValueError('Choose valid UTC dates.')
        dates.append(value)
    start, end = dates
    if start and end and start > end:
        raise ValueError('The end date must be on or after the start date.')
    return dict(kind=kind, sort=sort, q=params.get('q', '').strip()[:100], start=start, end=end, page=int(page))


def reply_row(row):
    audit_id, kind, key, title, body, stamp = row
    label, icon, category = REPLY_LABELS[kind]
    shown = official_review_reply_body(body) if kind == 'review' else body
    return dict(audit_id=audit_id, id=key, kind=kind, label=label, category=category, icon=icon,
                title=title, body=shown, stamp=str(stamp).split('.')[0], day=str(stamp)[:10])


def load_replies(service, actor, filters):
    query = service.store.query
    summary = dict.fromkeys(REPLY_TYPES, 0)
    month = 0
    today = service.clock().date()
    for kind, count, month_count in query(
        f'SELECT {GROUP},COUNT(*),SUM(CASE WHEN a.created_at>=%s AND a.created_at<%s THEN 1 ELSE 0 END) '
        + SCOPE + f' GROUP BY {GROUP}',
        (today.replace(day=1), today + timedelta(days=1), actor),
    ):
        summary[kind] = count
        summary['all'] += count
        month += month_count

    where, args = [], [actor]
    if filters['kind'] != 'all':
        where.append(f'{GROUP}=%s')
        args.append(filters['kind'])
    if filters['q']:
        where.append(f"LOWER(CONCAT({SUBJECT},' ',COALESCE({BODY},''),' ',COALESCE({ORIGINAL_BODY},''))) LIKE %s ESCAPE '!'")
        literal = filters['q'].lower().replace('!', '!!').replace('%', '!%').replace('_', '!_')
        args.append(f'%{literal}%')
    if filters['start']:
        where.append('a.created_at>=%s')
        args.append(filters['start'])
    if filters['end']:
        where.append('a.created_at<%s')
        args.append(filters['end'] + timedelta(days=1))
    scope = SCOPE + (' AND ' + ' AND '.join(where) if where else '')
    total = query('SELECT COUNT(*) ' + scope, tuple(args), one=True)[0] if where else summary['all']
    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(filters['page'], pages)
    offset = (page - 1) * PAGE_SIZE
    direction = 'ASC' if filters['sort'] == 'oldest' else 'DESC'
    rows = query(f'SELECT {COLUMNS} {scope} ORDER BY a.created_at {direction},a.id {direction} LIMIT %s OFFSET %s',
                 (*args, PAGE_SIZE, offset))
    return dict(rows=[reply_row(row) for row in rows], summary=summary, month=month,
                page=page, pages=pages, total=total, first=offset + 1, last=offset + len(rows))


def load_detail(service, actor, audit_id=None, *, kind=None, reply_id=None):
    if audit_id is not None:
        clause, args = 'a.id=%s', (audit_id,)
    else:
        clause, args = 'a.target_kind=%s AND a.reply_id=%s', (kind, reply_id)
    row = service.store.query(
        f'SELECT {COLUMNS},{ORIGINAL_BODY},f.id,r.id,c.id,c.parent_id,d.id,d.slug,d.title,a.public_user_id,'
        'reader.username,reader.first_name,reader.last_name,public_author.username,public_author.first_name,'
        'public_author.last_name,public_author.avatar_url ' + TABLES
        + 'LEFT JOIN users reader ON reader.id=COALESCE(original.user_id,f.user_id,r.user_id,c.user_id) '
        + 'LEFT JOIN users public_author ON public_author.id=a.public_user_id ' + OWNED
        + f' AND {clause}', (actor, *args), one=True,
    )
    if row is None:
        return None
    result = reply_row(row[:6])
    (original, feedback, review, comment, parent, book_id, slug, book, public_id, reader_name, reader_first,
     reader_last, author_name, author_first, author_last, avatar) = row[6:]
    # The audit's public author is historical. Only the current representative earns a current badge.
    owner = service.owner_id()
    author = (official_author(service, owner) if public_id == owner
              else {**person(author_name, author_first, author_last, avatar, 'Recorded Official account'), 'verified': False})
    inbox_item = feedback or review or (comment if parent in (None, 0) else None)
    inbox_kind = 'comments' if result['category'] == 'questions' else result['category']
    tickets = optional_ticket_data('linked tickets', lambda: linked_tickets(service.store.query, inbox_kind, inbox_item)) if inbox_item else []
    result.update(original=original, author=author, reader=person(reader_name, reader_first, reader_last, None),
                  inbox_item=inbox_item, inbox_kind=inbox_kind, book=book, book_id=book_id, slug=slug,
                  tickets=tickets, revision=service.reply_revision(result['audit_id'], row[4]))
    return result


def reply_page(data=None, selected=None, filters=None, *, view='', error='', status=200, draft=None, opened=False, reopen=None):
    return render_template('team/support_replies.html', data=data, selected=selected, filters=filters,
                           types=REPLY_TYPES, view=view, error=error, status=status,
                           draft=draft, opened=opened, reopen=reopen), status


def support_replies_view(service, actor, *, action=None, kind=None, reply_id=None):
    try:
        filters = filters_from(request.args)
    except ValueError:
        return reply_page(error='Choose valid reply filters. Dates are in UTC and the end must follow the start.', status=400)

    selected = None
    draft = request.form.get('reply', '')[:5000] if action == 'edit' else None
    try:
        if action:
            selected = load_detail(service, actor, kind=kind, reply_id=reply_id)
            if not selected:
                return reply_page(error='This reply is unavailable in My Official Replies.', status=404)
            revision = request.form.get('revision')
            if revision is not None and not re.fullmatch(r'[0-9a-f]{64}', revision):
                raise TeamError('Open the reply again before submitting changes.', 400)
            service.change_reply(actor, kind, reply_id, request.form.get('reply', '') if action == 'edit' else None,
                                 support_only=True, revision=revision)
            flash('Reply updated.' if action == 'edit' else 'Reply deleted.', 'success')
            return redirect(url_for('team.my_replies', **filters,
                                    item=selected['audit_id'] if action == 'edit' else None), 303)

        raw = request.args.get('item')
        item = positive_id(raw)
        view = request.args.get('view', '')
        if view not in ('', 'edit', 'delete') or (view and item is None):
            return reply_page(error='Open an available reply before choosing an action.', status=400)
        if raw is not None:
            selected = load_detail(service, actor, item) if item else None
            if not selected:
                return reply_page(error='This reply is unavailable in My Official Replies.', status=404)
        data = load_replies(service, actor, filters)
        if selected is None and data['rows']:
            selected = load_detail(service, actor, data['rows'][0]['audit_id'])
        return reply_page(data, selected, filters, view=view, opened=raw is not None)
    except TeamError as error:
        # A concurrent change can make the pre-write lookup stale. Do not render it in the error state.
        if error.status in (403, 404):
            return reply_page(error='This reply is unavailable in My Official Replies.', status=error.status)
        if error.status == 409:
            return reply_page(filters=filters, error=str(error), status=409, draft=draft,
                              reopen=selected['audit_id'] if selected else None)
        return reply_page(selected=selected, filters=filters, view=action or '', error=str(error),
                          status=error.status, draft=draft, opened=bool(selected))
    except (DatabaseError, DatabaseUnavailable) as error:
        current_app.logger.warning('Support reply workspace unavailable: %s', type(error).__name__)
        return reply_page(filters=filters, error='Changes could not be confirmed. Reopen the reply before trying again.' if action
                          else 'My Official Replies is temporarily unavailable. Try again shortly.',
                          status=503, draft=draft, reopen=selected['audit_id'] if selected and action else None)
