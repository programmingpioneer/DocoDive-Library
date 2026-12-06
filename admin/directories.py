"""Read-only Studio directories, bounded exports and parameterized filters."""

import csv
import io
from datetime import datetime, timedelta, timezone
from flask import abort, current_app, render_template, request, Response, url_for
from account_store import Store
from database_resilience import DatabaseUnavailable
from mysql.connector.errors import Error as ConnectorError, InterfaceError, OperationalError
from .page_charts import positive_id

USER_COLUMNS = (
    "id",
    "username",
    "email",
    "verified",
    "created_at",
    "name",
    "uploads",
    "downloads",
    "reviews",
    "last_seen",
    "deletion_status",
    "avatar_url",
)
USER_SELECT = """SELECT u.id,u.username,u.email,u.verified,u.created_at,
CONCAT(COALESCE(u.first_name,''),' ',COALESCE(u.last_name,'')),
(SELECT COUNT(*) FROM documents WHERE uploaded_by=u.id),
(SELECT COUNT(*) FROM download_history WHERE user_id=u.id),
(SELECT COUNT(*) FROM reviews WHERE user_id=u.id),
(SELECT MAX(last_seen) FROM activity_daily WHERE user_id=u.id),
(SELECT status FROM account_deletions WHERE user_id=u.id),u.avatar_url FROM users u"""

BOOK_STATUS = ("CASE WHEN d.approved=1 THEN 'approved' WHEN d.approved=0 AND d.status='pending' THEN 'pending' "
               "WHEN d.approved=0 AND d.status='rejected' THEN 'rejected' ELSE 'other' END")


def csv_response(name, headers, rows):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(headers)
    for row in rows:
        cells = []
        for value in row:
            text = "" if value is None else str(value)
            if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(
                ("\t", "\r", "\n")
            ):
                text = "'" + text
            cells.append(text)
        writer.writerow(cells)
    response = Response("\ufeff" + output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = 'attachment; filename="' + name + '.csv"'
    response.headers["Cache-Control"] = "private, no-store"
    return response


def users_page(mysql):
    db = Store(mysql)
    q = request.args.get("q", "").strip()[:100]
    joined = request.args.get("joined", "")
    status = request.args.get("status", "")
    activity = request.args.get("activity", "")
    period = request.args.get("period", "")
    sort = request.args.get("sort", "newest")
    if (
        status not in ("", "verified", "unverified", "pending")
        or activity not in ("", "creators", "downloads")
        or period not in ("", "7", "30", "90")
    ):
        abort(400)
    name = "CONCAT(COALESCE(u.first_name,''),' ',COALESCE(u.last_name,''))"
    ordering = {
        "newest": "u.created_at IS NULL,u.created_at DESC,u.id DESC",
        "oldest": "u.created_at IS NULL,u.created_at ASC,u.id ASC",
        "name": f"LOWER(COALESCE(NULLIF(TRIM({name}),''),u.username)) ASC,u.id ASC",
    }
    if sort not in ordering:
        abort(400)
    selected_param = request.args.get("member")
    selected_id = positive_id(selected_param) if selected_param else None
    if selected_param and selected_id is None:
        abort(404)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    where, args = "1=1", []
    if q:
        where += f" AND (LOWER(u.username) LIKE %s ESCAPE '!' OR LOWER(u.email) LIKE %s ESCAPE '!' OR LOWER({name}) LIKE %s ESCAPE '!')"
        term = "%" + q.lower().replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
        args.extend((term,) * 3)
    if joined:
        try:
            start = datetime.strptime(joined, "%Y-%m-%d")
            end = start + timedelta(days=1)
        except (OverflowError, ValueError):
            abort(400)
        if start.date().isoformat() != joined:
            abort(400)
        where += " AND u.created_at>=%s AND u.created_at<%s"
        args.extend((joined, end.date().isoformat()))
    if period:
        where += " AND u.created_at>=%s"
        args.append(now - timedelta(days=int(period)))
    if status in ("verified", "unverified"):
        where += " AND u.verified=%s"
        args.append(int(status == "verified"))
    if status == "pending":
        where += " AND EXISTS (SELECT 1 FROM account_deletions ad WHERE ad.user_id=u.id AND ad.status IN ('requested','approved'))"
    if activity == "creators":
        where += " AND EXISTS (SELECT 1 FROM documents d WHERE d.uploaded_by=u.id)"
    if activity == "downloads":
        where += " AND EXISTS (SELECT 1 FROM download_history dh WHERE dh.user_id=u.id)"
    source = USER_SELECT + " WHERE " + where + " ORDER BY " + ordering[sort]
    exporting = request.args.get("export") == "csv"
    if exporting:
        rows = db.query(source + " LIMIT 5000", args)
        return csv_response(
            "docodive-members",
            [
                "ID",
                "Username",
                "Email",
                "Verified",
                "Joined",
                "Name",
                "Uploads",
                "Downloads",
                "Reviews",
                "Last seen UTC",
                "Deletion status",
            ],
            [row[:11] for row in rows],
        )
    total = db.query("SELECT COUNT(*) FROM users u WHERE " + where, args, one=True)[0]
    total_pages = max(1, (total + 29) // 30)
    page = min(max(1, request.args.get("page", 1, type=int)), total_pages)
    rows = db.query(source + " LIMIT %s OFFSET %s", (*args, 30, (page - 1) * 30))
    users = [dict(zip(USER_COLUMNS, row)) for row in rows]
    raw = db.query(
        "SELECT COUNT(*),COALESCE(SUM(verified=1),0),"
        "(SELECT COUNT(DISTINCT d.uploaded_by) FROM documents d JOIN users m ON m.id=d.uploaded_by),"
        "(SELECT COUNT(DISTINCT a.user_id) FROM activity_daily a JOIN users m ON m.id=a.user_id "
        "WHERE a.activity_day>=%s AND a.activity_day<=%s AND (a.page_views>0 OR a.reads>0 OR a.downloads>0)) FROM users",
        ((now - timedelta(days=29)).date().isoformat(), now.date().isoformat()), one=True,
    )
    stats = dict(zip(("total", "verified", "creators", "active"), raw or ()))
    selected = None
    if selected_id:
        selected = next((u for u in users if u["id"] == selected_id), None)
        if selected is None:
            row = db.query(USER_SELECT + " WHERE u.id=%s", (selected_id,), one=True)
            if not row:
                abort(404)
            selected = dict(zip(USER_COLUMNS, row))
    return render_template(
        "admin/admin_users.html",
        users=users,
        selected=selected,
        stats=stats,
        page=page,
        total=total,
        total_pages=total_pages,
        per_page=30,
        has_next=page * 30 < total,
        q=q,
        joined=joined,
        status=status,
        activity=activity,
        period=period,
        sort=sort,
    )


def member_directory_response(view, **kwargs):
    """Use Studio recovery states for stale links and temporary database errors."""
    from werkzeug.exceptions import BadRequest, NotFound

    try:
        return view(**kwargs)
    except BadRequest:
        message, code = "Choose a valid search filter and try again.", 400
    except NotFound:
        message, code = "This member is no longer available in the directory.", 404
    except (ConnectorError, DatabaseUnavailable) as error:
        errno = getattr(error, "errno", None)
        if not isinstance(error, (DatabaseUnavailable, InterfaceError, OperationalError)) and errno not in (
            1146, 1205, 1213, 2006, 2013,
        ):
            raise
        current_app.logger.warning("Studio member records unavailable: %s errno=%s", type(error).__name__, errno)
        message, code = "Member records are temporarily unavailable. Try again shortly.", 503
    retry_url = request.full_path.rstrip("?") if code == 503 and request.args.get("export") != "csv" else url_for("admin.list_users")
    return render_template("team/workflow_error.html", studio=True, message=message, retry_url=retry_url,
                           retry_label="Retry member view" if code == 503 else "Return to users"), code


def books_page(mysql):
    db = Store(mysql)
    q = request.args.get("q", "").strip()[:100]
    status = request.args.get("status", "")
    category = request.args.get("category", "")
    sort = request.args.get("sort", "newest")
    ordering = {
        "newest": "d.created_at DESC,d.id DESC",
        "oldest": "d.created_at IS NULL,d.created_at ASC,d.id ASC",
        "title": "d.title ASC,d.id ASC",
        "reads": "COALESCE(d.view_count,0) DESC,d.id DESC",
    }
    if (
        status not in ("", "pending", "approved", "rejected", "unknown")
        or sort not in ordering
    ):
        abort(400)
    if category and (not category.isascii() or not category.isdecimal() or len(category) > 10):
        abort(400)
    conditions, args = [], []
    if q:
        conditions.append("(LOWER(d.title) LIKE %s ESCAPE '!' OR LOWER(d.author) LIKE %s ESCAPE '!' OR LOWER(c.level) LIKE %s ESCAPE '!')")
        term = "%" + q.lower().replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
        args.extend((term, term, term))
    if status:
        conditions.append(f"({BOOK_STATUS})=%s")
        args.append("other" if status == "unknown" else status)
    if category:
        conditions.append("d.category_id=%s")
        args.append(int(category))
    source = " FROM documents d LEFT JOIN categories c ON c.id=d.category_id"
    if conditions:
        source += " WHERE " + " AND ".join(conditions)
    total = db.query("SELECT COUNT(*)" + source, args, one=True)[0]
    page = min(max(1, request.args.get("page", 1, type=int)), max(1, (total + 8) // 9))
    exporting = request.args.get("export") == "csv"
    rows = db.query(
        "SELECT d.id,d.title,c.level,d.author,d.created_at,d.image_url,d.slug,"
        + BOOK_STATUS + ",COALESCE(d.view_count,0),COALESCE(d.download_count,0)"
        + source
        + " ORDER BY "
        + ordering[sort]
        + " LIMIT %s OFFSET %s",
        (*args, 5000 if exporting else 9, 0 if exporting else (page - 1) * 9),
    )
    if exporting:
        return csv_response(
            "docodive-books",
            [
                "ID",
                "Title",
                "Category",
                "Author",
                "Uploaded",
                "Cover",
                "Slug",
                "Status",
                "Reading opens",
                "Download links",
            ],
            rows,
        )
    fields = (
        "id",
        "title",
        "level",
        "author",
        "created_at",
        "image_url",
        "slug",
        "status",
        "reads",
        "downloads",
    )
    books = [dict(zip(fields, row)) for row in rows]
    counts = dict(db.query(f"SELECT {BOOK_STATUS},COUNT(*) FROM documents d GROUP BY 1"))
    stats = dict(total=sum(counts.values()), published=counts.get("approved", 0),
                 pending=counts.get("pending", 0), rejected=counts.get("rejected", 0),
                 other=counts.get("other", 0))
    categories = db.query("SELECT id,level FROM categories ORDER BY level")
    recent = db.query("SELECT d.id,d.title," + BOOK_STATUS +
                      " FROM documents d ORDER BY d.created_at DESC,d.id DESC LIMIT 3")
    removals = None
    if request.args.get("view") == "removals":
        removals = db.query(
            "SELECT subject_id,actor_id,note,created_at FROM support_workflow_events "
            "WHERE subject_kind='book' AND action='book_removed' ORDER BY created_at DESC,id DESC LIMIT 30"
        )
    return render_template(
        "admin/admin_books.html",
        books=books,
        stats=stats,
        categories=categories,
        page=page,
        total=total,
        total_pages=max(1, (total + 8) // 9),
        per_page=9,
        has_next=page * 9 < total,
        q=q,
        status=status,
        category=category,
        sort=sort,
        recent=recent,
        removals=removals,
    )
