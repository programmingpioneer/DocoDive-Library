"""Account lifecycle routes and server-side maintenance entry points."""

import secrets
import time
import threading
from datetime import datetime
from flask import (
    request,
    session,
    redirect,
    url_for,
    render_template,
    jsonify,
    flash,
    g,
)
from account_store import Store
from account_lifecycle import AccountLifecycle, GRACE, RETENTION
from admin_digest import queue_due_reports
from studio_auth import StudioAuth, AuthError
from reader_settings import ReaderSettings
from database_resilience import DatabaseUnavailable
from database_schema import require_account_deletion
from mysql.connector.errors import Error as ConnectorError, ProgrammingError


def register_accounts(app, svc):
    from admin.security import protected_account

    store = Store(svc["mysql"])
    auth = StudioAuth(
        store, app.config["SECRET_KEY"], svc["send_email_notification"], app.logger
    )

    def digest_recipient(email):
        workspace = app.extensions.get('team_workspace')
        if workspace is None:
            return False
        owner = workspace.owner_id()
        if not workspace.is_owner(owner):
            return False
        return store.query('SELECT email FROM users WHERE id=%s', (owner,), one=True) == (email,)

    lifecycle = AccountLifecycle(
        store, svc["send_email_notification"], app.logger, protected_account,
        digest_recipient=digest_recipient, deletion_schema_check=require_account_deletion,
    )
    app.extensions.update(
        account_store=store, studio_auth=auth, account_lifecycle=lifecycle
    )
    settings = ReaderSettings(store, auth, lifecycle)
    app.extensions["reader_settings"] = settings
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

    @app.after_request
    def private_account_pages(response):
        if request.endpoint in ("account_settings", "account_deletion"):
            response.headers["Cache-Control"] = "private, no-store"
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    @app.errorhandler(AuthError)
    def account_error(error):
        if (
            request.is_json
            or request.headers.get("X-Requested-With") == "XMLHttpRequest"
        ):
            return jsonify(error=str(error)), error.status
        return (
            render_template("user/account_error.html", message=str(error)),
            error.status,
        )

    @app.before_request
    def revoke_old_reader_sessions():
        from database_resilience import is_public_static_request

        # Studio and Support verify their own sessions. Reader revocation still
        # runs for public account actions, including public moderation routes.
        if request.blueprint in ('admin', 'team') or is_public_static_request(request):
            return
        uid = session.get("user_id")
        if (
            uid
            and not request.path.startswith("/static/")
            and not lifecycle.active_session(uid, session.get("account_version", 0))
        ):
            for key in (
                "user_id",
                "user_name",
                "user_display_name",
                "email",
                "avatar_url",
                "account_version",
            ):
                session.pop(key, None)

    @app.route("/user/settings", methods=["GET", "POST"])
    def account_settings():
        uid = session.get("user_id")
        if not uid:
            return redirect(url_for("user_login"))
        user = store.query("SELECT username,email FROM users WHERE id=%s", (uid,), one=True)
        if not user:
            raise AuthError("Account not found.", 404)
        error, status = None, 200
        if request.method == "POST":
            try:
                settings.change_password(
                    uid, request.form.get("current_password", ""),
                    request.form.get("password", ""), request.form.get("confirm_password", ""),
                    request.remote_addr or "unknown",
                )
            except AuthError as exc:
                error, status = str(exc), exc.status
            else:
                session.clear()
                flash("Password changed. All sessions have been signed out. Sign in with your new password.", "success")
                return redirect(url_for("user_login"))
        return deletion_page(uid, user, True, status=status, password_error=error)

    def deletion_page(uid, user, settings_page, *, status=200, password_error=None,
                      deletion_error=None, field=None, reason="", code_notice=None):
        return render_template(
            "user/account_settings.html" if settings_page else "user/account_deletion.html",
            username=user[0], email=user[1], protected=protected_account(uid),
            code_sent=bool(session.get("deletion_challenge")), deletion_return="settings" if settings_page else "",
            grace_days=GRACE.days, retention_days=RETENTION.days, error=password_error,
            deletion_error=deletion_error, deletion_field=field, deletion_reason=reason, code_notice=code_notice,
        ), status

    @app.route("/user/account-deletion", methods=["GET", "POST"])
    def account_deletion():
        uid = session.get("user_id")
        if not uid:
            receipt_id = session.get("deletion_receipt")
            if request.method == "GET" and receipt_id:
                receipt = lifecycle.deletion_receipt(receipt_id)
                if receipt:
                    return render_template("user/deletion_requested.html", receipt=receipt,
                                           restore_open=lifecycle.clock() < receipt[2])
                session.pop("deletion_receipt", None)
            return redirect(url_for("user_login"))
        user = store.query(
            "SELECT username,email FROM users WHERE id=%s", (uid,), one=True
        )
        if not user:
            raise AuthError("Account not found.", 404)
        if request.method == "GET":
            return deletion_page(uid, user, False)
        action = request.form.get("action")
        settings_page = request.form.get("return_to") == "settings"
        raw_reason = request.form.get("reason", "")
        reason = raw_reason.strip()
        field = None
        receipt_id = None
        try:
            if protected_account(uid):
                raise AuthError("Ask the owner to remove your workspace access before requesting deletion.", 403)
            if action == "send":
                binding = session.setdefault(
                    "deletion_binding", secrets.token_urlsafe(32)
                )
                session["deletion_challenge"] = auth.issue(
                    uid,
                    "account_delete",
                    binding,
                    user[1],
                    request.remote_addr or "unknown",
                )
                notice = "Verification code sent. It expires in 5 minutes."
                if raw_reason:
                    return deletion_page(uid, user, settings_page, reason=raw_reason[:2000], code_notice=notice)
                flash(notice, "success")
                destination = "account_settings" if settings_page else "account_deletion"
                return redirect(url_for(destination) + ("#delete-account" if destination == "account_settings" else ""))
            if action != "confirm":
                raise AuthError("Invalid action.")
            field = "reason"
            if not 10 <= len(reason) <= 2000 or "\x00" in reason:
                raise AuthError("Enter a reason of 10–2,000 characters.")
            field = "acknowledge"
            if request.form.get("acknowledge") != "1":
                raise AuthError("Confirm that submitting the request signs you out on all devices.")

            def record_request(cursor, confirmed):
                nonlocal receipt_id
                if confirmed != uid:
                    raise AuthError("Verification does not match this account.", 403)
                receipt_id = lifecycle.request_deletion(uid, reason, cursor=cursor)

            field = "code"
            auth.verify(session.get("deletion_challenge", ""), "account_delete",
                        session.get("deletion_binding", ""), request.form.get("code", ""),
                        on_verified=record_request)
        except AuthError as exc:
            return deletion_page(uid, user, settings_page, status=exc.status, reason=raw_reason[:2000],
                                 deletion_error=str(exc), field=field if exc.status == 400 else None)
        except (DatabaseUnavailable, ConnectorError) as exc:
            app.logger.warning("Account deletion request could not be confirmed: %s errno=%s",
                               type(exc).__name__, getattr(exc, "errno", None))
            return deletion_page(uid, user, settings_page, status=503, reason=raw_reason[:2000],
                                 deletion_error="The request could not be confirmed. Check your account before retrying.")
        session.clear()
        session["deletion_receipt"] = receipt_id
        try:
            lifecycle.deliver_mail(limit=1, event_key="requested:" + receipt_id)
        except Exception:
            app.logger.warning("Deletion notification remains queued.")
        return redirect(url_for("account_deletion"), 303)

    @app.after_request
    def track_activity(response):
        from database_resilience import is_public_static_request

        # Optional analytics must not make local pages depend on a DB connection
        # or add another attempt after an outage/error response.
        if (is_public_static_request(request) or g.get("db_unavailable")
                or response.status_code >= 400):
            return response
        page_view = (
            request.method == "GET"
            and response.status_code == 200
            and response.mimetype == "text/html"
            and request.blueprint not in ("admin", "team")
            and not request.path.startswith(("/static/", "/user/account-deletion"))
        )
        download = bool(getattr(g, "download_recorded", False))
        if page_view or download:
            now = datetime.utcnow()
            uid = session.get("user_id", 0)
            try:
                if uid and svc["is_official_user"](uid):
                    return response
                with store.transaction() as cur:
                    cur.execute(
                        "INSERT IGNORE INTO activity_daily (activity_day,user_id,page_views,reads,downloads,last_seen) VALUES (%s,%s,0,0,0,%s)",
                        (now.date(), uid, now),
                    )
                    cur.execute(
                        "UPDATE activity_daily SET page_views=page_views+%s,reads=reads+%s,downloads=downloads+%s,last_seen=%s WHERE activity_day=%s AND user_id=%s",
                        (
                            int(page_view),
                            int(page_view and request.endpoint == "read_book"),
                            int(download),
                            now,
                            now.date(),
                            uid,
                        ),
                    )
            except Exception:
                app.logger.warning(
                    "Activity recording unavailable; check the account migration."
                )
        return response

    def maintenance():
        count = lifecycle.delete_due()
        lifecycle.capture_scores()
        workspace = app.extensions.get("team_workspace")
        if workspace is not None:
            try:
                queue_due_reports(lifecycle, workspace, app.config.get('PUBLIC_SITE_URL'))
            except Exception as error:
                app.logger.warning('Operations reports could not be queued: %s errno=%s',
                                   type(error).__name__, getattr(error, 'errno', None))
        lifecycle.deliver_mail()
        if workspace is not None:
            workspace.prune()
        signup = app.extensions.get("reader_signup")
        if signup is not None:
            try:
                signup.prune()
            except ProgrammingError as error:
                if error.errno != 1146:
                    raise
                app.logger.warning("Pending reader signup cleanup is waiting for its migration.")
        return count

    app.extensions["account_maintenance"] = maintenance

    @app.cli.command("account-maintenance")
    def maintenance_command():
        """Run approved account cleanup, retention purge and queued mail delivery."""
        count = maintenance()
        print("Account maintenance complete; deleted:", count)


def start_account_scheduler(app):
    """Local python app.py worker. Production should schedule the CLI every minute."""

    def run():
        while True:
            try:
                with app.app_context():
                    app.extensions["account_maintenance"]()
            except Exception:
                app.logger.exception(
                    "Account maintenance failed; no completion claimed."
                )
            time.sleep(60)

    threading.Thread(target=run, daemon=True, name="account-maintenance").start()
