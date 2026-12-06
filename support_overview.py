"""Read-only Support overview. Conversation actions remain in the inbox and tickets."""

from collections import Counter
from sqlite3 import Error as SQLiteError

from flask import current_app, render_template, request
from mysql.connector.errors import Error as DatabaseError

from admin.page_charts import activity_bounds, tracking_rollup
from database_resilience import DatabaseUnavailable
from support_inbox import SOURCES, inbox_preview, official_author
from support_operations import TICKET_STATES
from support_reports import ISSUE_TYPES, PERIODS, community_activity, issue_categories, published_help_count, workflow_data


def overview_filters(params):
    raw = params.get('days', '30')
    mode, kind = params.get('view', ''), params.get('kind', 'all')
    if raw not in tuple(str(days) for days in PERIODS) or mode not in ('', 'inbox') or kind not in ('all', *SOURCES):
        raise ValueError('Invalid Support overview filters')
    return dict(days=int(raw), mode=mode, kind=kind)


def optional_section(label, read):
    try:
        return read()
    except (DatabaseError, DatabaseUnavailable, SQLiteError) as error:
        current_app.logger.warning('Support overview %s unavailable: %s', label, type(error).__name__)
        return None


def ticket_overview(query, actor):
    # The dashboard cards use the current queue across all dates. The S05 report
    # keeps its independent created-date cohort.
    kind_codes = ','.join(['%s'] * len(ISSUE_TYPES))
    states, types = Counter(), Counter()
    for state, kind, count in query(
        f"SELECT state,CASE WHEN kind IN ({kind_codes}) THEN kind ELSE 'other' END AS issue_kind,COUNT(*) "
        'FROM support_tickets GROUP BY state,issue_kind', tuple(ISSUE_TYPES),
    ):
        states[state] += count
        types[kind] += count
    total = sum(states.values())
    assigned = [dict(id=key, title=title, state=TICKET_STATES.get(state, 'Other status'),
                     stamp=str(stamp).split('.')[0]) for key, title, state, stamp in query(
        'SELECT id,title,state,updated_at FROM support_tickets WHERE assignee_id=%s '
        'ORDER BY updated_at DESC,id DESC LIMIT 3', (actor,),
    )]
    return dict(counts=states, total=total, categories=issue_categories(types, total), assigned=assigned)


def load_overview(service, actor, filters):
    query = service.store.query
    owner = service.owner_id()
    preview = filters['mode'] == 'inbox'
    kinds = (filters['kind'],) if preview and filters['kind'] != 'all' else SOURCES
    queues = {}
    for kind in kinds:
        # All uses one item from each source. Each dedicated preview uses three.
        limit = (3 if filters['kind'] != 'all' else 1) if preview else (2 if kind == 'reviews' else 1)
        queues[kind] = optional_section(kind, lambda: inbox_preview(
            query, kind, owner, limit, pending_only=(kind == 'comments' and not preview),
        ))
    context = dict(queues=queues)
    if preview:
        return context
    bounds = activity_bounds(filters['days'], service.clock().date())
    context.update(
        official=optional_section('representative', lambda: official_author(service, owner)),
        tickets=optional_section('tickets', lambda: workflow_data(lambda: ticket_overview(query, actor), ('support_tickets',))),
        community=optional_section('community counters', lambda: community_activity(query, bounds, filters['days'], actor)),
        help_count=optional_section('Help publications', lambda: published_help_count(query, bounds)),
        readers=optional_section('reader counters', lambda: tracking_rollup(query, bounds, by_day=True, exclude_user=owner)),
        ranks=optional_section('content rankings', service.report_rankings),
    )
    return context


def overview_response(service, actor):
    try:
        filters = overview_filters(request.args)
    except ValueError:
        return render_template('team/support_overview.html', filters=None, periods=PERIODS,
                               overview_error='Choose a supported period and inbox view.'), 400
    context = load_overview(service, actor, filters)
    return render_template('team/support_overview.html', filters=filters, periods=PERIODS, **context)
