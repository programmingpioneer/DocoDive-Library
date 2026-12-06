"""Real aggregate activity and content reports with accessible drill-down links."""

from datetime import datetime
from flask import current_app, render_template, request, url_for, jsonify, abort, flash, redirect
from .security import has_role, identity
from .directories import BOOK_STATUS, USER_COLUMNS, USER_SELECT, member_directory_response
from studio_auth import AuthError
from account_lifecycle import GRACE, RETENTION, deletion_visibility
from database_resilience import DatabaseUnavailable
from mysql.connector.errors import Error as ConnectorError
from support_operations import valid_id


DELETION_VIEWS = {
    "": "Pending requests", "requested": "Awaiting approval", "approved": "Scheduled queue",
    "restored": "Restored", "cancelled": "Cancelled", "deleted": "Retention archive",
}
DELETION_FIELDS = (
    "id", "user_id", "name", "email", "reason", "status", "requested_at", "deadline",
    "approved_by", "approved_at", "deleted_at", "retention_until",
)
DELETION_SELECT = "SELECT request_id,user_id,display_name,email,reason,status,requested_at,deadline," \
                  "approved_by,approved_at,deleted_at,retention_until FROM account_deletions"


def store():
    return current_app.extensions["account_store"]


def add_insights_pages(bp, svc):
    @bp.get("/tracking")
    def tracking():
        from .tracking import tracking_response

        return tracking_response(store())

    @bp.get("/users/<int:user_id>/activity")
    def user_activity(user_id):
        return member_directory_response(member_activity_page, user_id=user_id)

    def member_activity_page(user_id):
        if not 0 < user_id <= 9223372036854775807:
            abort(404)
        db = store()
        row = db.query(USER_SELECT + " WHERE u.id=%s", (user_id,), one=True)
        if not row:
            abort(404)
        member = dict(zip(USER_COLUMNS, row))
        rows = db.query(
            "SELECT activity_day,page_views,reads,downloads,last_seen FROM activity_daily WHERE user_id=%s ORDER BY activity_day DESC LIMIT 90",
            (user_id,),
        )
        contributions = db.query(
            "SELECT d.id,d.title,d.created_at," + BOOK_STATUS
            + " FROM documents d WHERE d.uploaded_by=%s ORDER BY d.created_at DESC,d.id DESC LIMIT 10",
            (user_id,),
        )
        lifecycle = db.query(
            "SELECT request_id,status,requested_at,deadline,approved_at "
            "FROM account_deletions WHERE user_id=%s AND status IN ('requested','approved','cancelled','restored')",
            (user_id,), one=True,
        )
        pending = member["deletion_status"] in ("requested", "approved")
        actor = identity()
        workspace = current_app.extensions.get("team_workspace")
        can_edit = not pending and (actor["owner"] or actor["id"] == user_id
                                    or not (workspace.managed_identity(user_id) if workspace else has_role(user_id)))
        return render_template(
            "admin/user_activity.html", member=member, rows=rows, pending=pending,
            contributions=contributions, lifecycle=lifecycle, can_edit=can_edit,
        )

    @bp.get("/deletions")
    def pending_deletions():
        status = request.args.get("status", "")
        q = request.args.get("q", "").strip()[:100]
        sort = request.args.get("sort", "newest")
        selected_id = request.args.get("request")
        orders = {"newest": "requested_at DESC", "oldest": "requested_at ASC", "deadline": "deadline ASC"}
        if status not in DELETION_VIEWS or sort not in orders:
            abort(400)
        if selected_id is not None and not valid_id(selected_id):
            abort(404)
        lifecycle = current_app.extensions.get("account_lifecycle")
        now = lifecycle.clock() if lifecycle is not None else datetime.utcnow()
        visible, visibility_args = deletion_visibility(now)
        where = " WHERE " + visible + (" AND status=%s" if status else " AND status IN ('requested','approved')")
        args = (*visibility_args, status) if status else visibility_args
        if q:
            term = "%" + q.lower().replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
            where += " AND (LOWER(display_name) LIKE %s ESCAPE '!' OR LOWER(email) LIKE %s ESCAPE '!' OR request_id LIKE %s ESCAPE '!')"
            args += (term, term, term)
        db = store()
        try:
            total = db.query("SELECT COUNT(*) FROM account_deletions" + where, args, one=True)[0]
            pages = max(1, (total + 29) // 30)
            page = min(max(1, request.args.get("page", 1, type=int)), pages)
            rows = db.query(DELETION_SELECT + where + " ORDER BY " + orders[sort] + ",request_id LIMIT %s OFFSET %s",
                            (*args, 30, (page - 1) * 30))
            stats = dict(db.query("SELECT status,COUNT(*) FROM account_deletions WHERE " + visible + " GROUP BY status",
                                  visibility_args))
            selected, decisions, protected_target = None, [], False
            if selected_id:
                row = db.query(DELETION_SELECT + " WHERE request_id=%s AND " + visible,
                               (selected_id, *visibility_args), one=True)
                if not row:
                    return deletion_error("This request is unavailable.", 404)
                selected = dict(zip(DELETION_FIELDS, row))
                if selected["status"] in ("requested", "approved") and lifecycle is not None:
                    protected_target = lifecycle.protected(selected["user_id"])
                decisions = db.query(
                    "SELECT action,actor_id,created_at FROM support_workflow_events WHERE subject_kind='deletion' "
                    "AND subject_id=%s ORDER BY created_at,id", (selected_id,),
                )
                if not decisions and selected["approved_at"]:
                    decisions = [("recorded decision", selected["approved_by"], selected["approved_at"])]
                if selected["status"] == "restored":
                    restored = db.query("SELECT created_at FROM lifecycle_mail WHERE event_key=%s",
                                        ("restored:" + selected_id,), one=True)
                    if restored:
                        decisions.append(("restore", None, restored[0]))
        except (ConnectorError, DatabaseUnavailable) as exc:
            current_app.logger.warning("Deletion records unavailable: %s errno=%s",
                                       type(exc).__name__, getattr(exc, "errno", None))
            return deletion_error("Deletion records are temporarily unavailable. Try again shortly.", 503)
        return render_template("admin/deletions.html", rows=[dict(zip(DELETION_FIELDS, row)) for row in rows],
                               selected=selected, decisions=decisions, total=total, total_pages=pages, per_page=30,
                               stats=stats, page=page, has_next=page < pages, status=status, q=q, sort=sort,
                               views=DELETION_VIEWS, grace_days=GRACE.days, retention_days=RETENTION.days, now=now,
                               protected_target=protected_target)

    def deletion_error(message, status, request_id=None):
        return render_template("team/workflow_error.html", studio=True, message=message,
                               retry_url=url_for("admin.pending_deletions", request=request_id),
                               retry_label="Review deletion requests"), status

    @bp.post("/deletions/<request_id>/<action>")
    def decide_deletion(request_id, action):
        if not valid_id(request_id) or action not in ("approve", "cancel"):
            abort(404)
        intended = request.form.get("expected")
        html = request.accept_mimetypes.best == "text/html"
        actor = identity()["id"]
        workspace = current_app.extensions.get("team_workspace")
        try:
            if intended not in ("requested", "approved"):
                raise AuthError("Open the deletion request before recording a decision.")
            changed = current_app.extensions["account_lifecycle"].decide(
                request_id, actor, action == "approve", expected=intended,
                authorize=(lambda cur: workspace._role(cur, actor, "studio", lock=True)) if workspace else None,
            )
        except AuthError as exc:
            return deletion_error(str(exc), exc.status, request_id) if html else (jsonify(error=str(exc)), exc.status)
        except (ConnectorError, DatabaseUnavailable) as exc:
            current_app.logger.warning("Deletion decision not confirmed: %s errno=%s",
                                       type(exc).__name__, getattr(exc, "errno", None))
            message = "The decision could not be confirmed. Reopen the request before retrying."
            return deletion_error(message, 503, request_id) if html else (jsonify(error=message), 503)
        message = ("Deletion approved for maintenance after the deadline." if action == "approve"
                   else "Request cancelled. The account can sign in again.") if changed else "This decision was already recorded."
        flash(message, "success" if changed else "info")
        if html:
            return redirect(url_for("admin.pending_deletions", request=request_id), 303)
        return jsonify(success=True, message=message)
