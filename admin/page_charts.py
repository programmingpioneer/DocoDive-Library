"""One Studio chart per page, derived only from retained, dated records."""

from datetime import datetime, timedelta, timezone
import re

from flask import current_app, jsonify, request

from .security import identity, owner_id


PAGE_COPY = {
    "dashboard": ("Library and community overview", "Recorded registrations, active members, book additions, reviews, suggestions and download links."),
    "users": ("Member activity", "Registrations and daily active signed-in members."),
    "deletions": ("Deletion request history", "Retained request, administrator decision and deletion dates."),
    "tracking": ("Recorded site activity", "Daily page responses, reading opens and download links."),
    "books": ("Catalogue history", "Books added and approvals with recorded dates."),
    "upload": ("Upload history", "Recorded book additions and approvals."),
    "approvals": ("Submission and approval history", "Books added and recorded approval dates."),
    "official": ("Official account history", "Recorded book additions and comments by the current owner account."),
    "activity": ("Member activity history", "Daily recorded activity for this member only."),
}

BASE_NOTE = "UTC dates. Only retained records are shown; days without records are omitted."
ACTIVITY_NOTE = (
    "Activity begins when tracking was installed. Page responses, reading opens and download links "
    "include guests and members; they do not measure unique visitors or completed downloads. "
    "Active members count existing signed-in accounts with recorded activity."
)


def positive_id(value):
    """Accept canonical positive IDs without unbounded integer conversion."""
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,18}", value):
        return None
    uid = int(value)
    return uid if uid <= 9223372036854775807 else None


def activity_bounds(days, today):
    return ((today - timedelta(days=days - 1)).isoformat(),
            (today + timedelta(days=1)).isoformat())


TRACKING_METRICS = (
    ("page_responses", "Page responses"),
    ("reading_opens", "Reading opens"),
    ("download_links", "Download links"),
    ("active_members", "Daily active members"),
)


def tracking_rollup(query, bounds, *, by_day=False, exclude_user=None):
    """Group the single daily counter source without including deleted identities."""
    date_column = "a.activity_day," if by_day else ""
    group_by = " GROUP BY a.activity_day ORDER BY a.activity_day LIMIT 90" if by_day else ""
    exclusion = " AND a.user_id<>%s" if exclude_user is not None else ""
    args = (*bounds, exclude_user) if exclusion else bounds
    return query(
        f"SELECT {date_column}COALESCE(SUM(a.page_views),0),COALESCE(SUM(a.reads),0),"
        "COALESCE(SUM(a.downloads),0),COUNT(DISTINCT CASE WHEN u.id IS NOT NULL AND a.user_id>0 "
        "AND (a.page_views>0 OR a.reads>0 OR a.downloads>0) THEN a.user_id END),"
        "COUNT(DISTINCT CASE WHEN u.id IS NOT NULL AND a.user_id>0 AND a.reads>0 THEN a.user_id END) "
        "FROM activity_daily a LEFT JOIN users u ON u.id=a.user_id "
        "WHERE a.activity_day>=%s AND a.activity_day<%s AND (a.user_id=0 OR u.id IS NOT NULL)"
        + exclusion + group_by, args, one=not by_day,
    )


def chart_data(query, page, days, user_id=None, today=None):
    """Aggregate at most 90 recorded UTC days; SQL identifiers are code-owned."""
    today = today or datetime.now(timezone.utc).date()
    bounds = activity_bounds(days, today)
    title, description = PAGE_COPY[page]
    metrics = []
    notes = [BASE_NOTE]

    def metric(key, label, sql, args):
        rows = query(sql, args)
        metrics.append({"key": key, "label": label,
                        "labels": [str(row[0]) for row in rows],
                        "values": [int(row[1]) for row in rows]})

    def events(key, label, table, stamp, user_column=None):
        # These identifiers are fixed literals at the call sites below, never request values.
        where = f"{stamp}>=%s AND {stamp}<%s"
        args = [*bounds]
        if user_column is not None:
            where += f" AND {user_column}=%s"
            args.append(user_id)
        metric(key, label,
               f"SELECT DATE({stamp}),COUNT(*) FROM {table} WHERE {where} "
               f"GROUP BY DATE({stamp}) ORDER BY DATE({stamp}) LIMIT %s", (*args, 90))

    def member_activity():
        where = "a.activity_day>=%s AND a.activity_day<%s AND a.user_id=%s"
        for key, label, column in (
                ("page_responses", "Page responses", "page_views"),
                ("reading_opens", "Reading opens", "reads"),
                ("download_links", "Download links", "downloads")):
            metric(key, label,
                   f"SELECT a.activity_day,SUM(a.{column}) FROM activity_daily a WHERE {where} "
                   "GROUP BY a.activity_day ORDER BY a.activity_day LIMIT %s", (*bounds, user_id, 90))

    def activity_metric(daily, column):
        key, label = TRACKING_METRICS[column - 1]
        rows = [row for row in daily if row[column]] if key == "active_members" else daily
        metrics.append({"key": key, "label": label, "labels": [str(row[0]) for row in rows],
                        "values": [int(row[column]) for row in rows]})

    if page in ("dashboard", "users"):
        events("signups", "New registrations", "users", "created_at")
        daily = tracking_rollup(query, bounds, by_day=True)
        activity_metric(daily, 4)
        notes.append("Registrations include verified and unverified accounts still retained in the directory.")
        if page == "dashboard":
            events("uploads", "Books added", "documents", "created_at")
            events("reviews", "Reviews submitted", "reviews", "created_at")
            events("suggestions", "Suggestions submitted", "user_feedback", "created_at")
            activity_metric(daily, 3)
            notes.append("Book additions include all current statuses. " + ACTIVITY_NOTE)
    elif page in ("books", "upload", "approvals"):
        events("uploads", "Books added", "documents", "created_at")
        events("approvals", "Recorded approvals", "documents", "approved_at")
        notes.append("Book additions include every current status. Approval dates are retained timestamps; "
                     "rejection dates and a complete moderation event history are not recorded.")
    elif page == "deletions":
        events("requests", "Deletion requests", "account_deletions", "requested_at")
        events("decisions", "Recorded administrator decisions", "account_deletions", "approved_at")
        events("completed", "Completed deletions", "account_deletions", "deleted_at")
        notes.append("Administrator decision dates include approvals and cancellations. Only the latest "
                     "retained decision date is available; this is not a historical approval total. "
                     "Retention and replacement of request records can limit this history.")
    elif page == "tracking":
        daily = tracking_rollup(query, bounds, by_day=True)
        for column in range(1, len(TRACKING_METRICS) + 1):
            activity_metric(daily, column)
        notes.append(ACTIVITY_NOTE + " Reading opens also count as page responses.")
    elif page == "activity":
        member_activity()
        notes.append("This member's recorded page responses, reading opens and download links only. "
                     "Download links do not establish completed downloads.")
    elif page == "official":
        events("uploads", "Official books added", "documents", "created_at", "uploaded_by")
        events("comments", "Official comments", "book_comments", "created_at", "user_id")
        metric("points", "Official points snapshots",
               "SELECT h.snapshot_day,h.points FROM leaderboard_snapshots h "
               "WHERE h.snapshot_day>=%s AND h.snapshot_day<%s AND h.user_id=%s "
               "ORDER BY h.snapshot_day LIMIT %s", (*bounds, user_id, 90))
        notes.append("Only the current owner account is included. Former official accounts are excluded.")
    return {"title": title, "description": description, "metrics": metrics, "note": " ".join(notes)}


def add_page_chart_api(bp, services):
    mysql = services["mysql"]

    def query(sql, args=(), one=False):
        cursor = mysql.connection.cursor()
        try:
            cursor.execute(sql, args)
            return cursor.fetchone() if one else cursor.fetchall()
        finally:
            cursor.close()

    @bp.get("/api/page-chart")
    def page_chart():
        # The shared blueprint before_request guard authenticates every request first.
        if any(len(request.args.getlist(key)) > 1 for key in ("page", "days", "user_id")):
            return jsonify(error="Choose one page, date range and member."), 400
        page = request.args.get("page")
        raw_days = request.args.get("days", "30")
        if page not in PAGE_COPY or raw_days not in ("7", "30", "90"):
            return jsonify(error="Choose a valid chart page and a 7, 30 or 90 day range."), 400
        uid = None
        if page == "activity":
            uid = positive_id(request.args.get("user_id"))
            if uid is None:
                return jsonify(error="Choose a valid member."), 400
        elif "user_id" in request.args:
            return jsonify(error="A member filter is supported only for member activity."), 400
        if page == "official":
            if not identity()["owner"]:
                return jsonify(error="Owner access is required."), 403
            uid = positive_id(owner_id())
        try:
            if page == "activity" and not query("SELECT id FROM users WHERE id=%s", (uid,), one=True):
                return jsonify(error="Member not found."), 404
            return jsonify(chart_data(query, page, int(raw_days), uid))
        except Exception:
            current_app.logger.warning("Studio page chart unavailable for page %s", page)
            return jsonify(error="Chart data is temporarily unavailable. Please try again."), 503
