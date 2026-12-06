"""Build and queue private operations reports from retained UTC records."""

from datetime import datetime, time, timedelta, timezone
from html import escape

from mysql.connector import errorcode
from mysql.connector.errors import Error

from email_design import email_button, email_layout, email_text
from newsletter_presentation import newsletter_site_base


PKT = timezone(timedelta(hours=5))
SEND_AT = time(8)
SCHEMA_UNAVAILABLE = (errorcode.ER_NO_SUCH_TABLE, errorcode.ER_BAD_FIELD_ERROR)


def due_periods(now):
    local = now.astimezone(PKT)
    send_day = local.date() - timedelta(days=local.time() < SEND_AT)
    monday = send_day - timedelta(days=send_day.weekday())
    return (('Daily', send_day - timedelta(days=1), send_day),
            ('Weekly', monday - timedelta(days=7), monday))


def report_sections(store, start, end):
    bounds = (datetime.combine(start, time.min), datetime.combine(end, time.min))

    def select(sql, args=(), size=1):
        try:
            return store.query(sql, args, one=True)
        except Error as error:
            if error.errno not in SCHEMA_UNAVAILABLE:
                raise
            return (None,) * size

    def count(table, column='created_at'):
        # Both identifiers come exclusively from the static calls below.
        return select(f'SELECT COUNT(*) FROM {table} WHERE {column}>=%s AND {column}<%s', bounds)[0]

    views, reads, downloads, readers = select(
        'SELECT COALESCE(SUM(page_views),0), COALESCE(SUM(reads),0), COALESCE(SUM(downloads),0), '
        'COUNT(DISTINCT CASE WHEN user_id>0 THEN user_id END) '
        'FROM activity_daily WHERE activity_day>=%s AND activity_day<%s', (start, end), size=4)
    opened, requested, approved, declined, escalated = select(
        "SELECT COUNT(CASE WHEN action='opened' THEN 1 END), "
        "COUNT(CASE WHEN action='removal_requested' THEN 1 END), "
        "COUNT(CASE WHEN action='removal_approved' THEN 1 END), "
        "COUNT(CASE WHEN action='removal_declined' THEN 1 END), "
        "COUNT(CASE WHEN action='escalate' THEN 1 END) FROM support_workflow_events "
        "WHERE subject_kind='ticket' AND created_at>=%s AND created_at<%s", bounds, size=5)
    return (
        ('Website', '#1E40AF', '#EFF6FF', '↗', (
            ('Page responses', views), ('Reading opens', reads), ('Download links issued', downloads),
            ('Active signed-in readers', readers), ('New accounts retained', count('users')),
            ('Reviews submitted and retained', count('reviews')), ('Suggestions submitted and retained', count('user_feedback')),
        )),
        ('Admin Studio', '#5B21B6', '#F5F3FF', '▦', (
            ('Books added and retained', count('documents')), ('Recorded book approvals', count('documents', 'approved_at')),
            ('Books pending now', select("SELECT COUNT(*) FROM documents WHERE status='pending'")[0]),
            ('Account deletion requests', count('account_deletions', 'requested_at')),
            ('Recorded account deletion approvals', count('account_deletions', 'approved_at')),
            ('Community posts removed', count('community_removals')),
        )),
        ('Official Support', '#115E59', '#F0FDFA', '✉', (
            ('Tickets opened', opened), ('Tickets escalated', escalated), ('Removal requests sent to Studio', requested),
            ('Removal requests approved', approved), ('Removal requests declined', declined),
            ('Official replies published', count('team_reply_audit')),
            ('Team invitations accepted', select("SELECT COUNT(*) FROM team_events WHERE event='invitation_accepted' "
                                                'AND created_at>=%s AND created_at<%s', bounds)[0]),
        )),
    )


def metric_panel(title, color, surface, icon, metrics):
    rows = ''.join(
        '<tr><td style="padding:9px 12px;border-bottom:1px solid #E2E8F0;color:#334155;">'
        f'{escape(label)}</td><td align="right" style="padding:9px 12px;border-bottom:1px solid #E2E8F0;color:#17223D;">'
        f'<strong>{f"{value:,}" if value is not None else "Unavailable"}</strong></td></tr>'
        for label, value in metrics
    )
    return (f'<h2 style="margin:24px 0 0;padding:10px 12px;border-radius:8px;background:{surface};'
            f'color:{color};font-size:16px;"><span aria-hidden="true">{escape(icon)}</span> {escape(title)}</h2>'
            f'<table width="100%" role="presentation" cellspacing="0" cellpadding="0" style="font-size:14px;line-height:20px;">{rows}</table>')


def build_report(cadence, start, end, sections, base):
    last_day = end - timedelta(days=1)
    title = f'{cadence} operations report'
    period = f'{start:%d %b %Y}' if start == last_day else f'{start:%d %b %Y} – {last_day:%d %b %Y}'
    content = f'<p style="margin:0 0 12px;"><strong>{period}</strong> · UTC reporting period</p>'
    content += ''.join(metric_panel(*section) for section in sections)
    content += ('<p style="margin:22px 0 0;font-size:13px;line-height:20px;color:#475569;">'
                'Totals use retained records. Pending books show the count when this report was generated. '
                'Download links count requests for a link. Some metrics can be unavailable while database setup is incomplete.</p>')
    content += email_button(base + '/admin-studio/', 'Open Admin Studio')
    content += email_button(base + '/official-support/', 'Open Official Support', '#115E59')
    html = email_layout(f'{cadence} website, Studio and Support activity for {period}.', 'Workspace reports', title, content,
                        footer_note='Private report for the verified DocoDive workspace owner.', icon='▦')
    return f'DocoDive {title.lower()} | {period}', email_text(html), html


def queue_due_reports(lifecycle, workspace, public_site_url, now=None):
    now = now or datetime.now(timezone.utc)
    store = lifecycle.store
    pending = []
    for cadence, start, end in due_periods(now):
        key = f'admin-digest:{cadence.lower()}:{end.isoformat()}'
        if not store.query('SELECT 1 FROM lifecycle_mail WHERE event_key=%s', (key,), one=True):
            pending.append((key, cadence, start, end))
    if not pending:
        return
    owner = workspace.owner_id()
    if not workspace.is_owner(owner):
        return
    base = newsletter_site_base(public_site_url)
    for key, cadence, start, end in pending:
        report = build_report(cadence, start, end, report_sections(store, start, end), base)
        with store.transaction() as cur:
            if owner != workspace.owner_id() or not workspace._role(cur, owner, 'studio', lock=True):
                return
            cur.execute('SELECT email FROM users WHERE id=%s', (owner,))
            row = cur.fetchone()
            if row and row[0]:
                lifecycle.enqueue_message(cur, key, owner, row[0], *report)
