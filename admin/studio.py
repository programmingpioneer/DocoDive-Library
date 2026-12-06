"""Studio pages added around the application's existing administrative workflows."""

import json
import secrets
from flask import (
    abort,
    current_app,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from password_security import check_password_hash, generate_password_hash, needs_rehash
from studio_auth import AuthError
from account_store import Store
from database_resilience import DatabaseUnavailable
from mysql.connector.errors import Error as ConnectorError, IntegrityError
import time
from .security import identity, required, owner_id, admin_ids, has_role, owner_required


def pagination():
    page = max(1, request.args.get("page", 1, type=int))
    return page, 30, (page - 1) * 30


def add_studio_pages(bp, svc):
    mysql = svc["mysql"]

    def query(sql, args=(), one=False):
        cur = mysql.connection.cursor()
        try:
            cur.execute(sql, args)
            return cur.fetchone() if one else cur.fetchall()
        finally:
            cur.close()

    @bp.before_request
    def protect_studio():
        if (
            request.endpoint
            not in ("admin.login", "admin.verify_login", "admin.resend_code")
            and not identity()
        ):
            session.pop("studio_user_id", None)
            if (
                request.endpoint == "admin.support_team"
                and request.method in ("GET", "HEAD")
                and "team.login" in current_app.view_functions
            ):
                return redirect(url_for("team.login"))
            return redirect(url_for("admin.login"))

    @bp.after_request
    def private_response(response):
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @bp.context_processor
    def studio_context():
        return {
            "filter_url": lambda **changes: url_for(
                request.endpoint, **{**request.args.to_dict(), "page": 1, **changes}
            ),
            "studio_user": g.get("studio_identity"),
            "is_moderator": True,
            "current_user_is_official": False,
            "page_url": lambda number: url_for(
                request.endpoint, **dict(request.args.to_dict(), page=number)
            ),
        }

    @bp.route("/")
    def index():
        return redirect(url_for("admin.admin_dashboard"))

    def auth_service():
        return current_app.extensions["studio_auth"]

    def clear_pending():
        for key in ("studio_challenge", "studio_binding", "studio_pending_since"):
            session.pop(key, None)

    @bp.route("/login", methods=["GET", "POST"])
    @svc["limiter"].limit("20 per 15 minutes")
    def login():
        if identity():
            return redirect(url_for("admin.admin_dashboard"))
        if request.args.get("restart"):
            clear_pending()
        error, status = None, 200
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()[:254]
            password = request.form.get("password", "")
            auth = auth_service()
            try:
                auth.login_gate(email, request.remote_addr or "unknown")
                row = query(
                    "SELECT id, password, verified FROM users WHERE email = %s",
                    (email,),
                    one=True,
                )
                valid = bool(row and row[1] and check_password_hash(row[1], password))
                if not valid:
                    auth.login_failed(email)
                    raise AuthError("Unable to sign in with these details.", 401)
                if not row[2] or not has_role(row[0]):
                    raise AuthError("This account does not have verified Admin Studio access.", 401)
                clear_pending()
                binding = secrets.token_urlsafe(32)
                upgraded = (
                    generate_password_hash(password) if needs_rehash(row[1]) else row[1]
                )
                challenge = auth.issue(
                    row[0],
                    "admin_login",
                    binding,
                    email,
                    request.remote_addr or "unknown",
                    upgraded,
                    auth.digest(row[1]),
                )
                session["studio_binding"] = binding
                session["studio_challenge"] = challenge
                session["studio_pending_since"] = time.time()
                auth.audit("admin_password_verified", row[0])
                flash("Verification code sent. Use the latest code from your email.", "success")
                return redirect(url_for("admin.verify_login"))
            except AuthError as exc:
                error, status = str(exc), exc.status
        return render_template("admin/admin_login.html", error=error), status

    @bp.route("/verify", methods=["GET", "POST"])
    @svc["limiter"].limit("15 per 15 minutes")
    def verify_login():
        if (
            not session.get("studio_challenge")
            or time.time() - session.get("studio_pending_since", 0) > 600
        ):
            clear_pending()
            return redirect(url_for("admin.login"))
        error, status = None, 200
        if request.method == "POST":
            auth = auth_service()
            try:
                uid, upgraded, fingerprint = auth.verify(
                    session["studio_challenge"],
                    "admin_login",
                    session.get("studio_binding", ""),
                    request.form.get("code", ""),
                )
                row = query(
                    "SELECT password,verified,email FROM users WHERE id=%s",
                    (uid,),
                    one=True,
                )
                if (
                    not row
                    or not row[1]
                    or not has_role(uid)
                    or not secrets.compare_digest(
                        auth.digest(row[0]), fingerprint or ""
                    )
                ):
                    clear_pending()
                    raise AuthError("Account access changed. Sign in again.", 403)
                # Atomically update only the password hash that passed the password step.
                cur = mysql.connection.cursor()
                try:
                    cur.execute(
                        "UPDATE users SET password=%s WHERE id=%s AND password=%s",
                        (upgraded, uid, row[0]),
                    )
                    mysql.connection.commit()
                finally:
                    cur.close()
                token = auth.new_session(uid, auth.digest(upgraded))
                session["studio_user_id"] = uid
                session["studio_token"] = token
                workspace = current_app.extensions.get("team_workspace")
                if workspace is not None:
                    workspace.start_session(uid, "studio", token)
                session.permanent = True
                clear_pending()
                flash("You’re signed in to Admin Studio.", "success")
                return redirect(url_for("admin.admin_dashboard"))
            except AuthError as exc:
                error, status = str(exc), exc.status
        return render_template("admin/admin_verify.html", error=error), status

    @bp.post("/verify/resend")
    @svc["limiter"].limit("20 per hour")
    def resend_code():
        if time.time() - session.get("studio_pending_since", 0) > 600:
            clear_pending()
            return redirect(url_for("admin.login"))
        auth = auth_service()
        row = query(
            "SELECT o.user_id,u.email,o.password_hash,o.pw_fingerprint,o.binding_hash FROM security_otp o JOIN users u ON u.id=o.user_id WHERE o.challenge_id=%s AND o.purpose=%s",
            (session.get("studio_challenge", ""), "admin_login"),
            one=True,
        )
        if (
            not row
            or not secrets.compare_digest(
                row[4], auth.digest(session.get("studio_binding", ""))
            )
            or not has_role(row[0])
        ):
            return redirect(url_for("admin.login"))
        try:
            session["studio_challenge"] = auth.issue(
                row[0],
                "admin_login",
                session["studio_binding"],
                row[1],
                request.remote_addr or "unknown",
                row[2],
                row[3],
            )
            flash("A new verification code was sent.", "success")
            return redirect(url_for("admin.verify_login"))
        except AuthError as exc:
            return (
                render_template("admin/admin_verify.html", error=str(exc)),
                exc.status,
            )

    @bp.post("/logout")
    def logout():
        workspace = current_app.extensions.get("team_workspace")
        if workspace is not None and session.get("studio_user_id"):
            workspace.end_session(session.get("studio_user_id"), session.get("studio_token"))
        auth_service().revoke(session.get("studio_token"))
        session.pop("studio_user_id", None)
        session.pop("studio_token", None)
        clear_pending()
        flash("You signed out of Admin Studio.", "success")
        return redirect(url_for("admin.login"))

    @bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
    def edit_user(user_id):
        if not 0 < user_id <= 9223372036854775807:
            abort(404)
        actor = identity()

        def stale_edit(message, status=409):
            return render_template(
                "team/workflow_error.html", studio=True, message=message,
                retry_url=url_for("admin.user_activity", user_id=user_id),
                retry_label="Return to member activity",
            ), status

        workspace = current_app.extensions.get("team_workspace")
        managed = workspace.managed_identity(user_id) if workspace is not None else has_role(user_id)
        if managed and user_id != actor["id"]:
            owner_required()
        pending = query(
            "SELECT status FROM account_deletions WHERE user_id=%s",
            (user_id,),
            one=True,
        )
        if pending and pending[0] in ("requested", "approved"):
            return stale_edit("Account editing is disabled while deletion is pending.")

        row = query(
            "SELECT id, username, email, first_name, last_name, verified FROM users WHERE id=%s",
            (user_id,),
            one=True,
        )
        if not row:
            abort(404)
        user = dict(
            zip(("id", "username", "email", "first_name", "last_name", "verified"), row)
        )
        user["role"] = "admin" if has_role(user_id) else "user"
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip()
            first = request.form.get("first_name", "").strip()
            last = request.form.get("last_name", "").strip()
            role = request.form.get("role", user["role"])
            verified = 1 if request.form.get("verified") else 0
            error = None
            if (
                not username
                or len(username) > 30
                or any(
                    c
                    not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
                    for c in username
                )
            ):
                error = "Use a username of 1–30 letters, numbers, dots, underscores or hyphens."
            elif (
                not svc["is_valid_email"](email)
                or len(email) > 254
                or max(len(first), len(last)) > 100
            ):
                error = (
                    "Please enter a valid email and names of at most 100 characters."
                )
            elif role not in ("user", "admin"):
                error = "Invalid role."
            elif workspace is not None and role != user["role"]:
                error = "Manage independent Studio and Support access in Community Support team."
            elif (str(user_id) == owner_id() or user_id == identity()["id"]) and (
                not verified or role != "admin"
            ):
                error = (
                    "You cannot disable your own Studio access or the owner account."
                )
            elif query(
                "SELECT id FROM users WHERE (username=%s OR email=%s) AND id != %s",
                (username, email, user_id),
                one=True,
            ):
                error = "That username or email is already in use."
            if role != user["role"]:
                owner_required()
            if error:
                flash(error, "danger")
                user.update(
                    username=username, email=email, first_name=first, last_name=last
                )
                return render_template("admin/user_edit.html", user=user), 400
            try:
                with Store(mysql).transaction() as cur:
                    if workspace is not None and not workspace._role(cur, actor["id"], "studio", lock=True):
                        abort(403)
                    cur.execute("SELECT status FROM account_deletions WHERE user_id=%s FOR UPDATE", (user_id,))
                    deletion = cur.fetchone()
                    if deletion and deletion[0] in ("requested", "approved"):
                        raise AuthError("Account editing is disabled while deletion is pending.", 409)
                    cur.execute(
                        "SELECT id, username, email, first_name, last_name, verified FROM users WHERE id=%s FOR UPDATE",
                        (user_id,),
                    )
                    latest = cur.fetchone()
                    if latest is None:
                        raise AuthError("This member is no longer available in the directory.", 404)
                    if latest != row:
                        raise AuthError("This account changed. Open the latest details before editing again.", 409)
                    if workspace is not None and workspace.managed_identity(user_id) and user_id != actor["id"]:
                        owner_required()
                    fields = (username, email, first, last, verified)
                    if fields != latest[1:]:
                        cur.execute(
                            "UPDATE users SET username=%s,email=%s,first_name=%s,last_name=%s,verified=%s WHERE id=%s",
                            (*fields, user_id),
                        )
                        if workspace is not None:
                            workspace._event(cur, "member_profile_updated", actor["id"], user_id)
                    if role != user["role"] and workspace is None:
                        ids = admin_ids()
                        if role == "admin":
                            ids.add(str(user_id))
                        else:
                            ids.discard(str(user_id))
                        cur.execute(
                            "REPLACE INTO site_settings (`key`,`value`) VALUES (%s,%s)",
                            ("studio_admin_ids", json.dumps(sorted(ids))),
                        )
            except AuthError as error:
                return stale_edit(str(error), error.status)
            except IntegrityError as error:
                if error.errno != 1062:
                    raise
                flash("That username or email is already in use.", "danger")
                user.update(username=username, email=email, first_name=first, last_name=last)
                return render_template("admin/user_edit.html", user=user), 400
            except (DatabaseUnavailable, ConnectorError) as error:
                current_app.logger.warning("Studio member update could not be confirmed: %s errno=%s",
                                           type(error).__name__, getattr(error, "errno", None))
                return stale_edit("The update could not be confirmed. Review the latest account details before retrying.", 503)
            flash("User updated.", "success")
            return redirect(url_for("admin.list_users"))
        return render_template("admin/user_edit.html", user=user)

    @bp.get("/api/user-stats")
    def official_stats():
        from .page_charts import positive_id

        owner_required()
        uid = positive_id(request.args.get("user_id"))
        if uid is None:
            abort(400)
        if uid != identity()["id"]:
            abort(404)
        row = query(
            "SELECT (SELECT COUNT(*) FROM documents WHERE uploaded_by=%s), (SELECT COUNT(*) FROM book_comments WHERE user_id=%s), (SELECT COALESCE(SUM(points),0) FROM user_points WHERE user_id=%s)",
            (uid, uid, uid),
            one=True,
        )
        return jsonify(dict(zip(("uploads", "comments", "points"), row)))
