"""Bounded, read-only reporting from the existing daily activity counters."""

from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

from flask import abort, current_app, render_template, request, url_for
from mysql.connector.errors import Error as ConnectorError
from werkzeug.exceptions import BadRequest

from database_resilience import DatabaseUnavailable
from .directories import csv_response
from .page_charts import activity_bounds, tracking_rollup


PERIODS = ("7", "30", "90")
PAGE_SIZES = ("10", "30", "50")
ACTIVITY = {
    "": ("Recent activity", "page_views", "activity"),
    "pages": ("Page responses", "page_views", "eye"),
    "reading": ("Reading activity", "reads", "book"),
    "downloads": ("Download activity", "downloads", "download"),
}
ANY_ACTIVITY = "(a.page_views>0 OR a.reads>0 OR a.downloads>0)"
MEMBER_SUMS = "SUM(a.page_views),SUM(a.reads),SUM(a.downloads)"


def tracking_response(db):
    try:
        return tracking_page(db)
    except BadRequest:
        return tracking_error("Choose a valid range, activity type or UTC date.", 400)
    except (ConnectorError, DatabaseUnavailable) as error:
        current_app.logger.warning("Studio tracking unavailable: %s errno=%s",
                                   type(error).__name__, getattr(error, "errno", None))
        return tracking_error("Recorded activity is temporarily unavailable. Try again shortly.", 503)


def tracking_error(message, status):
    return render_template("team/workflow_error.html", studio=True, message=message,
                           retry_url=url_for("admin.tracking"),
                           retry_label="Retry tracking" if status == 503 else "Back to tracking"), status


def tracking_page(db):
    if any(len(request.args.getlist(key)) > 1 for key in ("days", "day", "kind", "q", "size", "page", "export")):
        abort(400)
    days = request.args.get("days", "30")
    kind = request.args.get("kind", "")
    size = request.args.get("size", "30")
    day = request.args.get("day", "")
    q = request.args.get("q", "").strip()[:100]
    if days not in PERIODS or kind not in ACTIVITY or size not in PAGE_SIZES:
        abort(400)

    today = datetime.now(timezone.utc).date()
    bounds = activity_bounds(int(days), today)
    member_bounds = bounds
    if day:
        try:
            chosen = date.fromisoformat(day)
        except ValueError:
            abort(400)
        if chosen.isoformat() != day or not date(1000, 1, 1) <= chosen <= today:
            abort(400)
        member_bounds = (day, (chosen + timedelta(days=1)).isoformat())

    source = (" FROM activity_daily a JOIN users u ON u.id=a.user_id "
              "WHERE a.activity_day>=%s AND a.activity_day<%s AND a.user_id>0 AND " + ANY_ACTIVITY)
    args = list(member_bounds)
    if q:
        term = "%" + q.lower().replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
        source += " AND (LOWER(u.username) LIKE %s ESCAPE '!' OR LOWER(u.email) LIKE %s ESCAPE '!')"
        args.extend((term, term))
    column = ACTIVITY[kind][1]
    group = " GROUP BY u.id,u.username"
    if kind:
        group += f" HAVING SUM(a.{column})>0"
    select = ("SELECT u.id,u.username," + MEMBER_SUMS + ",MAX(a.last_seen)" + source + group
              + " ORDER BY MAX(a.last_seen) DESC,u.id DESC")

    if request.args.get("export") == "csv":
        rows = db.query(select + " LIMIT 5000", args)
        return csv_response("docodive-member-activity",
                            ("Username", "Page responses", "Reading opens", "Download links", "Last seen UTC"),
                            (row[1:] for row in rows))

    total_row = db.query("SELECT COUNT(*) FROM (SELECT u.id" + source + group + ") matched", args, one=True)
    total = total_row[0] if total_row else 0
    per_page = int(size)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(max(1, request.args.get("page", 1, type=int)), total_pages)
    rows = db.query(select + " LIMIT %s OFFSET %s", (*args, per_page, (page - 1) * per_page))
    kpis = tracking_rollup(db.query, bounds) or (None,) * 5
    active, readers = kpis[3:5]
    breakdown = None if not active else (readers, active - readers, 100 * readers / active)
    return render_template(
        "admin/tracking.html", rows=rows, kpis=kpis, breakdown=breakdown, days=days, kind=kind,
        activity_types=ACTIVITY, q=q, day=day, today=today.isoformat(), size=size, total=total, page=page,
        total_pages=total_pages, per_page=per_page, has_next=page < total_pages,
        trends=member_trends(db, rows, member_bounds, column),
    )


def member_trends(db, rows, bounds, column):
    """Fetch a single week of counters for the current page of members."""
    if not rows:
        return {}
    end = date.fromisoformat(bounds[1])
    start = max(date.fromisoformat(bounds[0]), end - timedelta(days=7))
    if (end - start).days < 2:
        return {}
    ids = tuple(row[0] for row in rows)
    placeholders = ",".join(("%s",) * len(ids))
    recent = db.query(
        f"SELECT a.user_id,a.activity_day,a.{column} FROM activity_daily a "
        f"WHERE a.user_id IN ({placeholders}) AND a.activity_day>=%s AND a.activity_day<%s "
        "ORDER BY a.activity_day",
        (*ids, start.isoformat(), end.isoformat()),
    )
    history = defaultdict(list)
    for uid, recorded_day, value in recent:
        history[uid].append((date.fromisoformat(str(recorded_day)), int(value)))
    trends = {}
    for uid, values in history.items():
        if len(values) < 2:
            continue
        peak = max(1, *(value for _, value in values))
        points = " ".join(f"{4 + 14 * (day - start).days},{round(25 - 21 * value / peak, 1)}"
                          for day, value in values)
        trends[uid] = (points, ", ".join(f"{day.isoformat()} {value}" for day, value in values))
    return trends
