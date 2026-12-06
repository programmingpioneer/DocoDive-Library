"""Bounded, read-only aggregates for the Official Support Reports workspace."""

from collections import Counter
from datetime import date, timedelta
from math import ceil
import re
from sqlite3 import OperationalError as SQLiteError

from flask import current_app, render_template, request
from mysql.connector.errors import Error as DatabaseError

from admin.directories import csv_response
from admin.page_charts import activity_bounds, tracking_rollup
from database_resilience import DatabaseUnavailable
from support_operations import REMOVAL_TICKET, TICKET_KINDS, TICKET_STATES, missing_workflow_table


PERIODS = (7, 30, 90)
ASSIGNMENTS = {'all': 'All tickets', 'mine': 'Assigned to me', 'unassigned': 'Unassigned'}
ISSUE_TYPES = {**TICKET_KINDS, REMOVAL_TICKET: 'Removal request', 'other': 'Other'}
PAGE_SIZE = 5


def report_filters(args):
    days = args.get('days', '30')
    assignment, state = args.get('assignment', 'all'), args.get('state', '')
    trend, view = args.get('trend', 'opened'), args.get('view', '')
    sort, page = args.get('sort', 'newest'), args.get('page', '1')
    if (days not in tuple(map(str, PERIODS)) or assignment not in ASSIGNMENTS or state not in ('', *TICKET_STATES)
            or trend not in ('opened', 'resolved') or view not in ('', 'details', 'activity')
            or sort not in ('newest', 'oldest') or not re.fullmatch(r'[1-9][0-9]{0,8}', page)):
        raise ValueError('Invalid report filters')
    return dict(days=int(days), assignment=assignment, state=state, trend=trend,
                view=view, sort=sort, page=int(page), q=args.get('q', '').strip()[:100])


def ticket_report(query, bounds, filters, actor, *, include_rows):
    where = 'WHERE t.created_at>=%s AND t.created_at<%s'
    args = bounds
    if filters['assignment'] == 'mine':
        where += ' AND t.assignee_id=%s'
        args = (*args, actor)
    elif filters['assignment'] == 'unassigned':
        where += ' AND t.assignee_id IS NULL'

    # Group bounded UTC days, known states and known kinds in one pass over the ticket cohort.
    kinds_sql = ','.join(['%s'] * len(ISSUE_TYPES))
    states_sql = ','.join(['%s'] * len(TICKET_STATES))
    counts, types, opened = Counter(), Counter(), Counter()
    for day, state, kind, number in query(
        f"SELECT DATE(t.created_at),CASE WHEN t.state IN ({states_sql}) THEN t.state ELSE 'other' END AS state_group,"
        f"CASE WHEN t.kind IN ({kinds_sql}) THEN t.kind ELSE 'other' END AS kind_group,COUNT(*) "
        f"FROM support_tickets t {where} GROUP BY DATE(t.created_at),state_group,kind_group",
        (*TICKET_STATES, *ISSUE_TYPES, *args),
    ):
        counts[state] += number
        types[kind] += number
        opened[str(day)] += number
    total = sum(counts.values())
    resolved = {str(day): value for day, value in query(
        "SELECT DATE(r.last_resolution),COUNT(*) FROM (SELECT MAX(e.created_at) AS last_resolution "
        "FROM support_workflow_events e JOIN support_tickets t ON t.id=e.subject_id "
        f"{where} AND t.state='resolved' AND e.subject_kind='ticket' "
        "AND e.action IN ('resolve','removal_approved','removal_declined') AND e.created_at>=%s AND e.created_at<%s "
        "GROUP BY t.id) r GROUP BY DATE(r.last_resolution)", (*args, *bounds),
    )}
    categories = issue_categories(types, total)
    rows, page, pages, first, matching = [], 1, 1, 0, total
    if include_rows:
        if filters['state']:
            where += ' AND t.state=%s'
            args = (*args, filters['state'])
        if filters['q']:
            literal = filters['q'].lower().replace('!', '!!').replace('%', '!%').replace('_', '!_')
            where += " AND LOWER(t.title) LIKE %s ESCAPE '!'"
            args = (*args, f'%{literal}%')
        if filters['state'] or filters['q']:
            matching = query(f'SELECT COUNT(*) FROM support_tickets t {where}', args, one=True)[0]
        pages = max(1, ceil(matching / PAGE_SIZE))
        page = min(filters['page'], pages)
        offset = (page - 1) * PAGE_SIZE
        first = offset + 1 if matching else 0
        direction = 'ASC' if filters['sort'] == 'oldest' else 'DESC'
        for key, title, kind, state, stamp in query(
            f'SELECT t.id,t.title,t.kind,t.state,t.updated_at FROM support_tickets t {where} '
            f'ORDER BY t.updated_at {direction},t.id {direction} LIMIT %s OFFSET %s', (*args, PAGE_SIZE, offset),
        ):
            rows.append(dict(id=key, title=title, kind=ISSUE_TYPES.get(kind, 'Other'), state=state,
                             label=TICKET_STATES.get(state, 'Other status'), stamp=str(stamp).split('.')[0]))
    return dict(total=total, counts=counts, categories=categories, opened=opened, resolved=resolved,
                rows=rows, page=page, pages=pages, first=first, matching=matching,
                rate=round(counts['resolved'] * 100 / total, 1) if total else None)


def issue_categories(types, total):
    categories, position = [], 0
    for kind, number in sorted(types.items(), key=lambda row: (-row[1], ISSUE_TYPES[row[0]])):
        percent = 100 * number / total
        categories.append(dict(label=ISSUE_TYPES[kind], count=number, percent=percent, start=position))
        position += percent
    return categories


def workflow_data(read, tables):
    try:
        return read()
    except DatabaseError as error:
        if missing_workflow_table(error) not in tables:
            raise
    except SQLiteError as error:
        if str(error).removeprefix('no such table: ') not in tables:
            raise
    return None


def paired_days(bounds, days, first, second):
    start = date.fromisoformat(bounds[0])
    for index in range(days):
        day = (start + timedelta(days=index)).isoformat()
        yield day, first.get(day, 0), second.get(day, 0)


def community_activity(query, bounds, days, actor=None):
    suggestions = {str(day): count for day, count in query(
        'SELECT DATE(created_at),COUNT(*) FROM user_feedback '
        'WHERE created_at>=%s AND created_at<%s GROUP BY DATE(created_at)', bounds,
    )}
    own_column = ',SUM(CASE WHEN actor_id=%s THEN 1 ELSE 0 END)' if actor is not None else ''
    args = bounds if actor is None else (actor, *bounds)
    audited = query('SELECT DATE(created_at),COUNT(*)' + own_column + ' FROM team_reply_audit '
                    'WHERE created_at>=%s AND created_at<%s GROUP BY DATE(created_at)', args)
    replies = {str(row[0]): row[1] for row in audited}
    daily = list(paired_days(bounds, days, suggestions, replies))
    return dict(days=daily, plot=plot_data(daily), suggestions=sum(suggestions.values()),
                replies=sum(replies.values()), own=sum(row[2] for row in audited) if actor is not None else None)


def published_help_count(query, bounds):
    return workflow_data(lambda: query(
        'SELECT COUNT(*) FROM support_articles a JOIN support_article_revisions r '
        'ON r.article_id=a.id AND r.revision=a.published_revision '
        "WHERE r.state='published' AND r.published_at>=%s AND r.published_at<%s", bounds, one=True,
    )[0], ('support_articles', 'support_article_revisions'))


def plot_data(rows):
    """Fit up to ten contiguous UTC buckets in a small chart, retaining exact daily data."""
    size = ceil(len(rows) / 10)
    buckets = []
    for start in range(0, len(rows), size):
        section = rows[start:start + size]
        left, right = section[0][0], section[-1][0]
        totals = [sum(row[column] for row in section) for column in (1, 2)]
        buckets.append((left, right, *totals))
    peak = max(1, max(max(row[2:]) for row in buckets))
    step = max(1, ceil(peak / 4))
    top = step * 4
    width = 420 / len(buckets)
    points = []
    for index, (left, right, first, second) in enumerate(buckets):
        x = round(42 + (index + .5) * width, 1)
        points.append(dict(x=x, y=round(137 - first * 115 / top, 1), h1=round(first * 115 / top, 1),
                           h2=round(second * 115 / top, 1), label=date.fromisoformat(left).strftime('%b %d'),
                           date=left if left == right else f'{left} through {right}', first=first, second=second))
    return dict(points=points, line=' '.join(f"{p['x']},{p['y']}" for p in points),
                line_alt=' '.join(f"{p['x']},{round(137 - p['h2'], 1)}" for p in points),
                grid=[(round(137 - index * 115 / 4, 1), index * step) for index in range(5)],
                visible=any(a or b for _, a, b in rows))


def load_report(service, actor, filters, *, export=False):
    bounds = activity_bounds(filters['days'], service.clock().date())
    with service.store.transaction() as cur:
        def query(sql, args=(), one=False):
            cur.execute(sql, args)
            return cur.fetchone() if one else cur.fetchall()

        tickets = workflow_data(lambda: ticket_report(query, bounds, filters, actor, include_rows=not export),
                                ('support_tickets', 'support_workflow_events'))
        help_count = published_help_count(query, bounds)
        community = community_activity(query, bounds, filters['days'])
        readers = tracking_rollup(query, bounds, by_day=True, exclude_user=service.owner_id())
        ranks = service.report_rankings(query) if not export and not filters['view'] else {}

    trend_days = list(paired_days(bounds, filters['days'], tickets['opened'], tickets['resolved'])) if tickets else []
    selected = [(day, resolved if filters['trend'] == 'resolved' else opened, 0)
                for day, opened, resolved in trend_days]
    return dict(tickets=tickets, help_count=help_count, readers=readers, ranks=ranks,
                start=bounds[0], end=(date.fromisoformat(bounds[1]) - timedelta(days=1)).isoformat(),
                suggestions=community['suggestions'], replies=community['replies'],
                community_days=community['days'], trend_days=trend_days,
                community_plot=community['plot'], trend_plot=plot_data(selected) if selected else None)


def report_csv(report, filters):
    tickets = report['tickets']
    rows = [('Scope', 'UTC start', report['start']), ('Scope', 'UTC end inclusive', report['end']),
            ('Scope', 'Ticket assignment', ASSIGNMENTS[filters['assignment']]),
            ('Tickets', 'Total opened', tickets['total']), ('Help', 'Live versions published', report['help_count'])]
    rows.extend(('Ticket status', TICKET_STATES.get(key, 'Other status'), value) for key, value in tickets['counts'].items())
    rows.extend(('Issue type', row['label'], row['count']) for row in tickets['categories'])
    for day, opened, resolved in report['trend_days']:
        rows.extend((('Tickets opened', day, opened), ('Tickets with last recorded resolution', day, resolved)))
    for day, suggestions, replies in report['community_days']:
        rows.extend((('Suggestions', day, suggestions), ('Audited replies', day, replies)))
    for day, views, reads, downloads, members, _ in report['readers']:
        rows.extend((('Page responses', day, views), ('Reading opens', day, reads),
                     ('Download links', day, downloads), ('Signed-in active readers', day, members)))
    return csv_response('support-report-' + report['end'], ('Metric', 'Date or scope', 'Value'), rows)


def report_response(service, actor, *, export=False):
    values = dict(periods=PERIODS, assignments=ASSIGNMENTS, states=TICKET_STATES, filters=None)
    try:
        filters = report_filters(request.args)
    except ValueError:
        return render_template('team/reports.html', **values, error='Choose valid report filters.'), 400
    values['filters'] = filters
    try:
        report = load_report(service, actor, filters, export=export)
    except (DatabaseError, DatabaseUnavailable) as error:
        current_app.logger.warning('Support report unavailable: %s', type(error).__name__)
        return render_template('team/reports.html', **values, error='Reports are temporarily unavailable. Try again shortly.'), 503
    if export:
        if report['tickets'] is None or report['help_count'] is None:
            return render_template('team/reports.html', **values, error='Some report sources are unavailable. Try the export again later.'), 503
        return report_csv(report, filters)
    return render_template('team/reports.html', **values, report=report)
