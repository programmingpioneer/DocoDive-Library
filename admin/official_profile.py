"""Owner-only profile presentation and updates for the current representative."""

import hashlib
import hmac
import io
import json
from datetime import datetime, timedelta, timezone

from flask import abort, current_app, flash, redirect, render_template, request, session, url_for
from mysql.connector.errors import Error as ConnectorError
from PIL import Image

from account_store import Store
from database_resilience import DatabaseUnavailable
from team_workspace import TeamError
from .security import identity, owner_required, required


PROFILE_SQL = ("SELECT id,username,avatar_url,first_name,last_name,bio,verified,created_at "
               "FROM users WHERE id=%s")
MAX_AVATAR = 10 * 1024 * 1024
IMAGE_FORMATS = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "webp": "WEBP", "gif": "GIF"}


def representative(db, uid):
    row = db.query(PROFILE_SQL, (uid,), one=True)
    return profile_view(row) if row else None


def profile_view(row):
    user_id, username, avatar, first, last, bio, verified, joined = row
    name = " ".join(part for part in (first, last) if part).strip() or username
    return dict(id=user_id, username=username, avatar=avatar, display_name=name, bio=bio or "",
                verified=verified, joined=joined)


def profile_revision(row):
    fields = json.dumps(row[:7], ensure_ascii=False, separators=(",", ":"))
    key = current_app.secret_key
    if isinstance(key, str):
        key = key.encode("utf-8")
    return hmac.new(key, b"official-profile\0" + fields.encode("utf-8"), hashlib.sha256).hexdigest()


def prepare_avatar(upload, compress):
    data = upload.stream.read(MAX_AVATAR + 1)
    if len(data) > MAX_AVATAR:
        raise ValueError("Choose a profile image of 10 MB or less.")
    extension = upload.filename.rsplit(".", 1)[-1].lower()
    expected = IMAGE_FORMATS.get(extension)
    try:
        if expected is None:
            raise ValueError
        with Image.open(io.BytesIO(data), formats=(expected,)) as image:
            if image.format != expected or image.width * image.height > 16_000_000:
                raise ValueError
            image.verify()
        result = compress(data, max_size=(200, 200), quality=80)
        if not result or len(result) > 2 * 1024 * 1024:
            raise ValueError
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise ValueError("Choose a valid JPEG, PNG, GIF or WebP image with up to 16 megapixels.") from error
    return result


def official_activity(db, uid):
    utc_today = datetime.now(timezone.utc).date()
    start, end = (utc_today - timedelta(days=29)).isoformat(), (utc_today + timedelta(days=1)).isoformat()
    try:
        counts = db.query(
            "SELECT (SELECT COUNT(*) FROM documents WHERE uploaded_by=%s AND created_at>=%s AND created_at<%s),"
            "(SELECT COUNT(*) FROM book_comments WHERE user_id=%s AND created_at>=%s AND created_at<%s),"
            "(SELECT COUNT(*) FROM team_reply_audit WHERE public_user_id=%s AND created_at>=%s AND created_at<%s)",
            (uid, start, end) * 3, one=True,
        )
        history = db.query(
            "SELECT event,created_at FROM team_events WHERE subject_id=%s "
            "AND event IN ('official_profile_updated','owner_transferred') ORDER BY created_at DESC,id DESC LIMIT 5",
            (uid,),
        )
        return counts, history
    except (ConnectorError, DatabaseUnavailable) as error:
        current_app.logger.warning("Official account activity unavailable: %s errno=%s",
                                   type(error).__name__, getattr(error, "errno", None))
        return None, None


def add_official_editor(bp, services):
    db = Store(services["mysql"])

    @bp.route("/official-profile/edit", methods=["GET", "POST"])
    @required
    def edit_official_profile():
        owner_required()
        actor = identity()["id"]
        try:
            row = db.query(PROFILE_SQL, (actor,), one=True)
        except (ConnectorError, DatabaseUnavailable):
            return render_template(
                "team/workflow_error.html", studio=True,
                message="The official profile is temporarily unavailable.",
                retry_url=url_for("admin.edit_official_profile"), retry_label="Retry profile editor",
            ), 503
        if not row or not row[6]:
            abort(404)
        profile = profile_view(row)
        revision = profile_revision(row)

        def editor(error=None, status=200, field=None, **draft):
            return render_template(
                "admin/official_profile_edit.html", profile=profile, revision=revision,
                error=error, error_field=field, draft=profile | draft,
            ), status

        if request.method == "GET":
            return editor()
        draft = {key: request.form.get(key, "").strip() for key in ("display_name", "bio")}
        name, bio = draft.values()
        expected = request.form.get("revision", "")
        if not expected.isascii() or not hmac.compare_digest(expected, revision):
            return editor("The official profile changed. Review the current profile before saving your draft.",
                          status=409, blocked=True, **draft)
        names = row[3:5]
        if name != profile["display_name"]:
            first, _, last = " ".join(name.split()).partition(" ")
            if not first or max(len(first), len(last)) > 50 or any(c in "<>" for c in name):
                return editor("Enter a display name with up to 50 characters in each name part.",
                              status=400, field="display_name", **draft)
            names = (first, last)
        if len(bio) > 500 or "\x00" in bio:
            return editor("Enter a bio of up to 500 characters.", status=400, field="bio", **draft)
        avatar = request.files.get("avatar")
        image = None
        if avatar and avatar.filename:
            try:
                image = prepare_avatar(avatar, services["compress_image"])
            except ValueError as error:
                return editor(str(error), status=400, field="avatar", **draft)

        workspace = current_app.extensions.get("team_workspace")
        if workspace is None:
            return editor("Profile editing is temporarily unavailable. Try again shortly.",
                          status=503, **draft)

        new_key = None
        commit_possible = False
        try:
            with workspace.store.transaction() as cur:
                cur.execute("SELECT `value` FROM site_settings WHERE `key`='official_user_id' FOR UPDATE")
                current = cur.fetchone()
                if not current or str(current[0]) != str(actor):
                    raise TeamError("This session cannot manage the current official account.", 403)
                workspace._owner(cur, actor)
                if not workspace._valid_session(cur, actor, session.get("studio_token"), "studio"):
                    raise TeamError("Sign in to Studio again before editing the official profile.", 403)
                cur.execute(PROFILE_SQL + " FOR UPDATE", (actor,))
                latest = cur.fetchone()
                if not latest or profile_revision(latest) != revision:
                    raise TeamError("The official profile changed while you were editing it.", 409)
                if image is not None:
                    new_key = services["generate_r2_key"]("avatars", "official", ".jpg")
                    try:
                        avatar_url = services["upload_to_r2"](image, new_key, content_type="image/jpeg")
                        if not avatar_url:
                            raise ValueError("Missing avatar reference")
                    except Exception as error:
                        raise TeamError("The new image could not be saved. Select it again to retry.", 503) from error
                else:
                    avatar_url = latest[2]
                if names != latest[3:5] or bio != (latest[5] or "") or new_key:
                    cur.execute("UPDATE users SET first_name=%s,last_name=%s,bio=%s,avatar_url=%s WHERE id=%s",
                                (*names, bio, avatar_url, actor))
                    workspace._event(cur, "official_profile_updated", actor, actor)
                commit_possible = True
        except (TeamError, ConnectorError, DatabaseUnavailable) as error:
            if new_key and not commit_possible:
                services["delete_from_r2"](new_key)
            status = error.status if isinstance(error, TeamError) else 503
            if status == 403:
                abort(403)
            if status == 503:
                current_app.logger.warning("Official profile save unconfirmed: %s errno=%s",
                                           type(error).__name__, getattr(error, "errno", None))
            message = str(error) if isinstance(error, TeamError) else "The save could not be confirmed. Review the profile before retrying."
            return editor(message, status=status, blocked=status == 409 or commit_possible, **draft)
        flash("Official profile updated.", "success")
        return redirect(url_for("admin.admin_official_profile"), 303)
