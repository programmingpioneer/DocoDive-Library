"""Public community moderation, scoped to a current verified reader session."""
import json
import re
import secrets
from contextlib import nullcontext
from datetime import timedelta

from flask import Blueprint, abort, g, jsonify, redirect, render_template, request, session, url_for
from mysql.connector import errorcode
from mysql.connector.errors import Error as DatabaseError, ProgrammingError

from newsletter_presentation import newsletter_site_base
from team_workspace import TeamError


REMOVAL_TARGETS = {
    "review": ("reviews", "book_id", "review"),
    "comment": ("book_comments", "book_id, parent_id", "discussion comment"),
    "suggestion-thread": ("feedback_replies", "feedback_id", "suggestion discussion reply"),
    "feedback": ("user_feedback", "id", "suggestion"),
}


def public_reply_ownership(kind, ids):
    from flask import current_app, has_request_context

    if not ids or not has_request_context():
        return set()
    actor = session.get('user_id')
    service = current_app.extensions.get('team_workspace')
    if not actor or not service:
        return set()
    try:
        if 'can_manage_own_replies' not in g:
            g.can_manage_own_replies = service.has_role(actor, 'studio') or service.has_role(actor, 'support')
        return service.owned_reply_ids(actor, kind, ids) if g.can_manage_own_replies else set()
    except DatabaseError:
        current_app.logger.warning('Official reply controls temporarily unavailable')
        return set()


def add_reply_management(bp, svc, service_factory, actor_factory, protect, path, studio):
    @bp.route(path, methods=['GET', 'POST'], endpoint='my_replies')
    @protect
    @svc['limiter'].limit('20 per minute', methods=['POST'])
    def manage_replies():
        service, actor = service_factory(), actor_factory()
        if request.method == 'POST':
            expected = session.get('_csrf_token', '')
            supplied = request.form.get('_csrf_token', '')
            if not expected or not supplied or not secrets.compare_digest(str(expected).encode(), supplied.encode()):
                abort(403)
            action = request.form.get('action')
            reply_id = request.form.get('reply_id', type=int)
            if action not in ('edit', 'delete') or not reply_id or not 0 < reply_id < 2**63:
                abort(400)
            if not studio:
                from support_replies import support_replies_view
                return support_replies_view(service, actor, action=action, kind=request.form.get('kind'), reply_id=reply_id)
            try:
                service.change_reply(actor, request.form.get('kind'), reply_id,
                                     request.form.get('reply', '') if action == 'edit' else None)
            except TeamError as error:
                return render_template('team/workflow_error.html', studio=studio, message=str(error)), error.status
            from flask import flash
            flash('Reply updated.' if action == 'edit' else 'Reply deleted.', 'success')
            return redirect(url_for(request.endpoint), 303)
        if not studio:
            from support_replies import support_replies_view
            return support_replies_view(service, actor)
        return render_template('team/my_replies.html', studio=studio, replies=service.owned_replies(actor))


def prune_removals(service, cutoff, limit):
    try:
        with service.store.transaction() as cur:
            cur.execute("DELETE FROM community_removals WHERE created_at<%s LIMIT " + str(limit), (cutoff,))
    except ProgrammingError as error:
        if error.errno != errorcode.ER_NO_SUCH_TABLE:
            raise


def delete_review_likes(cur, target, *, for_book=False):
    """Clean up likes where the legacy review voting table is installed."""
    sql = 'DELETE FROM review_likes WHERE review_id=%s'
    if for_book:
        sql = 'DELETE FROM review_likes WHERE review_id IN (SELECT id FROM reviews WHERE book_id=%s)'
    try:
        cur.execute(sql, (target,))
    except ProgrammingError as error:
        if error.errno != errorcode.ER_NO_SUCH_TABLE or not re.search(
            r"\bTable ['`](?:[^'`]+\.)?review_likes['`]", str(error), re.IGNORECASE
        ):
            raise


def remove_content(service, lifecycle, actor, kind, target, reason, contact_url, *, cursor=None):
    if kind not in REMOVAL_TARGETS:
        raise TeamError("This type of content cannot be removed here.", 404)
    reason = reason.strip() if isinstance(reason, str) else ""
    if not 10 <= len(reason) <= 1000:
        raise TeamError("Enter a reason between 10 and 1,000 characters.")
    if lifecycle is None:
        raise TeamError("Removal notifications are temporarily unavailable.", 503)

    table, columns, label = REMOVAL_TARGETS[kind]
    reference = secrets.token_hex(12)
    mail_key = "community-removal:" + reference
    with (nullcontext(cursor) if cursor is not None else service.store.transaction()) as cur:
        if not service._role(cur, actor, "studio", lock=True):
            raise TeamError("Community moderation access is required.", 403)
        cur.execute(f"SELECT user_id, {columns} FROM {table} WHERE id=%s FOR UPDATE", (target,))
        row = cur.fetchone()
        if not row:
            raise TeamError("This content is no longer available.", 404)
        author, context = row[:2]
        if kind == "comment" and (context is None or (row[2] is not None and row[2] < 0)):
            raise TeamError("This item is not a book discussion comment.", 404)
        if kind in ("review", "comment") and context is not None:
            cur.execute("SELECT id FROM documents WHERE id=%s AND approved=1", (context,))
            if not cur.fetchone():
                raise TeamError("This content is no longer available.", 404)

        cur.execute("SELECT username,email FROM users WHERE id=%s FOR UPDATE", (author,))
        reader = cur.fetchone()
        mail_key = mail_key if reader and reader[1] else None
        now = service.clock()
        cur.execute(
            "INSERT INTO community_removals (reference,actor_id,author_id,target_kind,target_id,reason,mail_key,created_at) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (reference, actor, author, kind, target, reason, mail_key, now),
        )
        if reader:
            message = f"DocoDive removed your {label}. Reason: {reason} Reference: {reference}"
            cur.execute(
                "INSERT INTO notifications (user_id,message,link,type,metadata) VALUES (%s,%s,%s,%s,%s)",
                (author, message, "/contact", "reply", json.dumps({"moderation_reference": reference})),
            )
        if mail_key:
            lifecycle.enqueue(
                cur, mail_key, author, reader[1], "DocoDive removed a community post",
                [f"Hi {reader[0]},", f"The DocoDive team removed your {label}.",
                 f"Reason: {reason}", f"Reference: {reference}", f"Questions? Contact us: {contact_url}"],
            )
        if kind == "review":
            delete_review_likes(cur, target)
            cur.execute("DELETE FROM book_comments WHERE parent_id=%s", (-target,))
        elif kind == "comment":
            # Keep other readers' replies visible when the parent is removed.
            cur.execute("UPDATE book_comments SET parent_id=%s WHERE book_id=%s AND parent_id=%s",
                        (row[2], context, target))
        elif kind == "suggestion-thread":
            cur.execute("DELETE FROM reply_likes WHERE reply_id=%s", (target,))
        else:
            cur.execute("DELETE FROM reply_likes WHERE reply_id IN (SELECT id FROM feedback_replies WHERE feedback_id=%s)", (target,))
            cur.execute("DELETE FROM feedback_replies WHERE feedback_id=%s", (target,))
            cur.execute("DELETE FROM feedback_likes WHERE feedback_id=%s", (target,))
        cur.execute(f"DELETE FROM {table} WHERE id=%s", (target,))
        if cur.rowcount != 1:
            raise TeamError("The removal could not be recorded. Try again.", 409)
    return reference, mail_key


def dashboard_data(service, actor, studio):
    store = service.store
    start = (service.clock() - timedelta(days=13)).date()
    end = start + timedelta(days=14)
    totals = [
        ("Open suggestions", "lightbulb", "SELECT COUNT(*) FROM user_feedback WHERE official_reply IS NULL"),
        ("Written reviews", "star", "SELECT COUNT(*) FROM reviews r WHERE r.comment IS NOT NULL AND TRIM(r.comment)<>'' AND (r.book_id IS NULL OR EXISTS (SELECT 1 FROM documents d WHERE d.id=r.book_id AND d.approved=1))"),
        ("Discussion threads", "message", "SELECT COUNT(*) FROM book_comments c JOIN documents d ON d.id=c.book_id WHERE c.parent_id IS NULL AND d.approved=1"),
    ]
    if studio:
        totals += [
            ("Published books", "book", "SELECT COUNT(*) FROM documents WHERE approved=1"),
            ("Pending book approvals", "inbox", "SELECT COUNT(*) FROM documents WHERE approved=0 AND status='pending'"),
            ("Member accounts", "users", "SELECT COUNT(*) FROM users"),
        ]
    cards = [(label, icon, store.query(sql, one=True)[0]) for label, icon, sql in totals]

    days = [(start + timedelta(days=index)).isoformat() for index in range(14)]
    incoming = store.query(
        "SELECT DATE(created_at),COUNT(*) FROM user_feedback WHERE created_at>=%s AND created_at<%s "
        "GROUP BY DATE(created_at)", (start, end),
    )
    reply_sql = "SELECT DATE(created_at),COUNT(*) FROM team_reply_audit WHERE created_at>=%s AND created_at<%s"
    args = (start, end)
    if not studio:
        reply_sql += " AND actor_id=%s"
        args += (actor,)
    outgoing = store.query(reply_sql + " GROUP BY DATE(created_at)", args)
    received = {str(day): value for day, value in incoming}
    replied = {str(day): value for day, value in outgoing}
    trends = [(day, received.get(day, 0), replied.get(day, 0)) for day in days]

    history = ("SELECT m.reference,m.target_kind,m.reason,m.created_at,m.mail_key,l.sent_at,l.event_key,m.actor_id "
               "FROM community_removals m LEFT JOIN lifecycle_mail l ON l.event_key=m.mail_key")
    history_args = () if studio else (actor,)
    if not studio:
        history += " WHERE m.actor_id=%s"
    removals = store.query(history + " ORDER BY m.created_at DESC,m.reference DESC LIMIT 25", history_args)
    latest = [
        ("Suggestions awaiting reply", store.query(
            "SELECT subject,created_at FROM user_feedback WHERE official_reply IS NULL "
            "ORDER BY created_at DESC,id DESC LIMIT 5"), "/feedback"),
        ("New reader reviews", store.query(
            "SELECT COALESCE(d.title,'DocoDive'),r.created_at FROM reviews r "
            "LEFT JOIN documents d ON d.id=r.book_id AND d.approved=1 "
            "WHERE (r.book_id IS NULL OR d.id IS NOT NULL) AND r.comment IS NOT NULL AND TRIM(r.comment)<>'' "
            "ORDER BY r.created_at DESC,r.id DESC LIMIT 5"), "/reviews"),
        ("New book discussions", store.query(
            "SELECT d.title,c.created_at,d.id,d.slug FROM book_comments c "
            "JOIN documents d ON d.id=c.book_id WHERE d.approved=1 AND c.parent_id IS NULL "
            "ORDER BY c.created_at DESC,c.id DESC LIMIT 5"), "/books"),
    ]
    return cards, trends, latest, removals


def register_community_staff(app, svc, service):
    bp = Blueprint("community_staff", __name__, url_prefix="/community/dashboard")

    @bp.before_request
    def authenticate():
        actor = session.get("user_id")
        if not actor:
            if request.method == "GET":
                return redirect(url_for("user_login"))
            return jsonify(error="Sign in to your DocoDive account first."), 401

        lifecycle = app.extensions.get("account_lifecycle")
        if lifecycle is None or not lifecycle.active_session(actor, session.get("account_version", 0)):
            abort(403)
        studio = service.has_role(actor, "studio")
        if not studio and not service.has_role(actor, "support"):
            abort(403)
        if request.method == "POST":
            request.max_content_length = 40 * 1024
            expected = session.get("_csrf_token")
            supplied = request.headers.get("X-CSRF-Token")
            if not expected or not supplied or not secrets.compare_digest(str(expected).encode(), supplied.encode()):
                abort(403)
        g.community_staff = (actor, studio)

    @bp.after_request
    def private(response):
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    @bp.errorhandler(TeamError)
    def known_error(error):
        return jsonify(error=str(error)), error.status

    @bp.errorhandler(403)
    def forbidden(error):
        if request.method == "POST":
            return jsonify(error="Community moderation access is required. Refresh the page and try again."), 403
        return error

    @bp.errorhandler(413)
    def too_large(error):
        return jsonify(error="The moderation message is too long."), 413

    @bp.errorhandler(Exception)
    def unavailable(error):
        from werkzeug.exceptions import HTTPException
        if isinstance(error, HTTPException):
            return error
        app.logger.warning("Public community moderation unavailable: %s", type(error).__name__)
        if request.method == "POST":
            return jsonify(error="Community moderation is temporarily unavailable. Refresh before retrying."), 503
        return render_template("user/community_dashboard.html", unavailable=True), 503

    @bp.get("/")
    @svc["limiter"].limit("30 per minute")
    def dashboard():
        actor, studio = g.community_staff
        cards, trends, latest, removals = dashboard_data(service, actor, studio)
        peak = max(1, max(max(received, replied) for _, received, replied in trends))
        return render_template("user/community_dashboard.html", studio_scope=studio,
                               cards=cards, trends=trends, latest=latest, removals=removals, peak=peak,
                               removal_labels={kind: target[2] for kind, target in REMOVAL_TARGETS.items()})

    @bp.post("/reply/<kind>/<int:target>")
    @svc["limiter"].limit("10 per minute")
    def reply(kind, target):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise TeamError("Enter a reply before publishing.")
        result = service.reply(g.community_staff[0], kind, target, data.get("reply"),
                               data.get("request_key"), reader_access=True)
        return jsonify(success=True, result=result)

    @bp.post('/reply/<kind>/<int:target>/change')
    @svc['limiter'].limit('10 per minute')
    def change_reply(kind, target):
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or data.get('action') not in ('edit', 'delete'):
            raise TeamError('Choose Edit or Delete.')
        text = data.get('reply') if data['action'] == 'edit' else None
        if data['action'] == 'edit' and not isinstance(text, str):
            raise TeamError('Enter your updated reply.')
        service.change_reply(g.community_staff[0], kind, target, text)
        return jsonify(success=True, message='Reply updated.' if data['action'] == 'edit' else 'Reply deleted.')

    @bp.post('/request-removal/<kind>/<int:target>')
    @svc['limiter'].limit('10 per minute')
    def request_removal(kind, target):
        from database_resilience import DatabaseUnavailable
        from support_operations import SupportOperations, missing_workflow_table
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise TeamError('Enter a reason for the request.')
        try:
            ticket = SupportOperations(service).request_removal(g.community_staff[0], kind, target, data.get('reason'), data.get('request_key'))
        except (DatabaseError, DatabaseUnavailable) as error:
            if missing_workflow_table(error):
                raise TeamError('Support tickets need database setup before you can send a removal request.', 503) from error
            app.logger.warning('Removal ticket unavailable: %s errno=%s', type(error).__name__, getattr(error, 'errno', None))
            raise TeamError('Ticket creation is temporarily unavailable. Please retry.', 503) from error
        return jsonify(success=True, message='Removal ticket sent to Admin Studio for approval.', ticket=ticket)

    @bp.post("/remove/<kind>/<int:target>")
    @svc["limiter"].limit("10 per minute")
    def remove(kind, target):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise TeamError("Enter a reason before removing content.")
        lifecycle = app.extensions.get("account_lifecycle")
        contact = newsletter_site_base(app.config.get("PUBLIC_SITE_URL")) + "/contact"
        from admin.security import identity
        admin = identity()
        if not admin or admin["id"] != g.community_staff[0]:
            abort(403)
        reference, mail_key = remove_content(service, lifecycle, admin["id"], kind,
                                             target, data.get("reason"), contact)
        delivery = "unavailable"
        if mail_key:
            delivery = "queued"
            try:
                lifecycle.deliver_mail(limit=1, event_key=mail_key)
                row = service.store.query("SELECT sent_at FROM lifecycle_mail WHERE event_key=%s", (mail_key,), one=True)
                if row and row[0]:
                    delivery = "sent"
            except Exception:
                app.logger.warning("Community removal email remains queued for retry")
        return jsonify(success=True, reference=reference, delivery=delivery)

    app.register_blueprint(bp)
