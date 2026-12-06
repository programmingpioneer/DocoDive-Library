"""Existing administrative workflows, isolated from public routes."""

import os
import hashlib
import hmac
import json
from base64 import b64encode
from uuid import uuid4
from flask import (
    Blueprint,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.exceptions import HTTPException
from database_resilience import DatabaseUnavailable
from mysql.connector.errors import Error as ConnectorError, InterfaceError, OperationalError
from .security import (
    required as official_admin_required,
    identity,
    owner_required,
    admin_ids,
    owner_id,
    has_role,
    is_studio_request as is_moderator,
)


def register_admin(app, services):
    app.extensions["studio_services"] = services
    bp = Blueprint("admin", __name__, url_prefix="/admin-studio")
    allowed_file = services["allowed_file"]
    allowed_image_file = services["allowed_image_file"]
    clean_professional_name = services["clean_professional_name"]
    compress_image = services["compress_image"]
    delete_from_r2 = services["delete_from_r2"]
    extract_r2_key = services["extract_r2_key"]
    generate_description = services["generate_description"]
    generate_r2_key = services["generate_r2_key"]
    get_site_setting = services["get_site_setting"]
    is_duplicate = services["is_duplicate"]
    is_valid_pdf = services["is_valid_pdf"]
    limiter = services["limiter"]
    make_approval_email = services["make_approval_email"]
    mysql = services["mysql"]
    slugify = services["slugify"]
    unique_slug = services["unique_slug"]
    upload_book_asset = services.get("upload_book_asset")

    def cover_reference(book_id, key):
        return url_for("book_cover", book_id=book_id, filename=key.rsplit("/", 1)[1])

    def record_book_event(cur, action, actor, book_id, note=""):
        cur.execute(
            "INSERT INTO support_workflow_events "
            "(id,subject_kind,subject_id,revision,action,actor_id,note,created_at) "
            "VALUES (%s,%s,%s,NULL,%s,%s,%s,UTC_TIMESTAMP())",
            (uuid4().hex, "book", str(book_id), action, actor, note),
        )

    def catalogue_unavailable(error, message, *, endpoint="admin.admin_books_list", **params):
        errno = getattr(error, "errno", None)
        if not isinstance(error, (DatabaseUnavailable, InterfaceError, OperationalError)) and errno not in (
            1146, 1205, 1213, 2006, 2013,
        ):
            raise error
        app.logger.warning("Studio catalogue unavailable: %s errno=%s", type(error).__name__, errno)
        return render_template("team/workflow_error.html", studio=True, message=message,
                               retry_url=url_for(endpoint, **params), retry_label="Return to catalogue"), 503

    def persist_official_reply(kind, target, text, payload):
        from team_workspace import TeamError
        workspace = app.extensions.get("team_workspace")
        if workspace is None:
            return jsonify(error="Official Support is unavailable."), 503
        actor = identity()["id"]
        supplied = payload.get("request_key")
        # Older clients receive deterministic retry protection for the same body.
        key = supplied or hashlib.sha256((str(actor)+":"+kind+":"+str(target)+":"+text).encode()).hexdigest()
        try:
            result = workspace.reply(actor, kind, target, text, key)
        except TeamError as error:
            return jsonify(error=str(error)), error.status
        return jsonify(success=True, result=result)

    def cleanup_unreferenced_files(keys, book_id):
        """Protect shared references, including aliases for the same R2 key."""
        import re
        eligible = {key for key in keys if key and re.fullmatch(
            r"docodive/(?:private/)?(?:uploads|covers)/[^/]+_[0-9a-f]{32}\.(?:pdf|png|jpe?g|gif|webp)", key, re.I
        )}
        if not eligible:
            return True
        try:
            cur = mysql.connection.cursor()
            try:
                cur.execute("SELECT telegram_link,image_url FROM documents "
                            "WHERE id<>%s AND (telegram_link IS NOT NULL OR image_url IS NOT NULL)", (book_id,))
                for links in cur.fetchall():
                    eligible.difference_update(extract_r2_key(link) for link in links if link)
            finally:
                cur.close()
            results = [delete_from_r2(key) for key in sorted(eligible)]
            return all(result is not False for result in results)
        except Exception:
            app.logger.exception("Storage cleanup could not complete for book %s", book_id)
            return False

    def publication_summary():
        row = app.extensions["account_store"].query(
            "SELECT COALESCE(SUM(created_at>=DATE_SUB(UTC_DATE(),INTERVAL 29 DAY)),0),"
            "COALESCE(SUM(status='pending' AND approved=0),0),"
            "COALESCE(SUM(approved_at>=DATE_SUB(UTC_DATE(),INTERVAL 29 DAY)),0),"
            "COALESCE(SUM(status='rejected'),0) FROM documents", one=True)
        return dict(zip(("uploads", "pending", "approved", "rejected"), row or (0,0,0,0)))

    def catalogue_category(suggestion):
        rows = app.extensions["account_store"].query("SELECT level FROM categories ORDER BY level")
        options = {str(row[0]).casefold(): str(row[0]) for row in rows}
        return options.get(suggestion.casefold()) or options.get("others")

    @bp.post("/upload/inspect")
    @limiter.limit("6 per minute")
    @official_admin_required
    def inspect_upload():
        from document_intelligence import analyze_pdf, PDFAnalysisError
        pdf = request.files.get("pdf_file")
        if pdf is None or not allowed_file(pdf.filename):
            return jsonify(error="Choose a PDF to inspect."), 400
        try:
            fields = analyze_pdf(pdf.stream, pdf.filename, include_cover=True, max_bytes=20 * 1024 * 1024)
        except PDFAnalysisError as error:
            message = "Manual preview is available for PDFs up to 20 MiB." if error.status == 413 else str(error)
            return jsonify(error=message), error.status
        category = catalogue_category(fields.category)
        language = next((value for field, value, _ in fields.facts if field == "language"), "")
        response = jsonify(title=fields.title if fields.title_source != "fallback" else "",
                           title_source=fields.title_source,
                           author=fields.author if fields.author != "Unknown" else "",
                           description=fields.description, category=category,
                           category_suggested=bool(category and fields.category != "Others"
                                                   and category.casefold() == fields.category.casefold()),
                           pages=fields.page_count,
                           file_size=fields.file_size,
                           file_format=fields.file_format,
                           language=language,
                           facts=fields.facts,
                           topics=fields.topics,
                           reading_minutes=fields.reading_minutes,
                           has_text=bool(fields.sample_text.strip()),
                           cover_page=fields.cover_page_index + 1 if fields.cover_page_index is not None else None,
                           cover_png=b64encode(fields.cover_bytes).decode("ascii") if fields.cover_bytes else None)
        response.headers["Cache-Control"] = "private, no-store"
        return response

    def upload_form(values=None, submission_id=None, error=None):
        categories = app.extensions["account_store"].query("SELECT level FROM categories ORDER BY level")
        return render_template("admin/admin.html", categories=[row[0] for row in categories],
                               publication=publication_summary(), upload_values=values or {},
                               submission_id=submission_id or uuid4().hex, upload_error=error)

    def receive_upload(values, submission_id):
        from document_intelligence import analyze_pdf
        from .upload import COVER_LIMIT, PDF_LIMIT, RECEIPT_QUERY, UploadError, read_receipt, stage_pdf, upload_fingerprint

        if request.form.get("rights_confirmed") != "1":
            raise UploadError("Confirm you have permission to distribute the PDF.")
        pdf = request.files.get("pdf_file")
        if not pdf or not allowed_file(pdf.filename):
            raise UploadError("Choose one PDF file.")
        cover = request.files.get("cover_image")
        raw_cover = None
        if cover and cover.filename:
            if not allowed_image_file(cover.filename):
                raise UploadError("Choose a JPG, PNG, GIF or WebP cover.")
            raw_cover = cover.read(COVER_LIMIT + 1)
            if not raw_cover or len(raw_cover) > COVER_LIMIT:
                raise UploadError("Choose a nonempty cover up to 10 MiB.")

        title, author, selected, supplied = (values[field] for field in ("title", "author", "category", "description"))
        language = values["language"]
        if (len(title) > 255 or len(author) > 255 or len(selected) > 255 or len(supplied) > 20000
                or len(language) > 80 or any("\x00" in value for value in values.values())):
            raise UploadError("Check the length and contents of the book details.")
        store = app.extensions["account_store"]
        actor = identity()["id"]
        with stage_pdf(pdf.stream, is_valid_pdf, PDF_LIMIT - len(raw_cover or b"")) as (path, digest):
            fingerprint = upload_fingerprint(digest, pdf.filename, raw_cover, values)
            previous = read_receipt(store.query(RECEIPT_QUERY, (submission_id,), one=True), actor, fingerprint)
            if previous:
                return previous
            fields = analyze_pdf(path, pdf.filename, manual_category=selected, include_cover=raw_cover is None)
            title, author = title or fields.title, author or fields.author
            if not language and values["language_override"] != "1":
                language = next((value for field, value, _ in fields.facts if field == "language"), "")
            if selected:
                offered = store.query("SELECT level FROM categories WHERE level = %s LIMIT 1", (selected,), one=True)
                if not offered:
                    raise UploadError("Choose a category from the list, or use auto detection.")
                category = offered[0]
            else:
                category = catalogue_category(fields.category)
                if category is None:
                    raise UploadError("Choose a catalogue category for this PDF.")
            description = supplied or generate_description(title, category, fields.sample_text, fields.page_count)
            if raw_cover is None:
                cover_bytes, ext, mime = fields.cover_bytes, ".png", "image/png"
                if not cover_bytes:
                    raise UploadError("No usable cover was found. Upload a cover image.")
            else:
                try:
                    cover_bytes = compress_image(raw_cover, max_size=(800, 800), quality=80)
                except Exception as error:
                    raise UploadError("Choose a readable JPG, PNG, GIF or WebP cover.") from error
                if len(cover_bytes) > 5 * 1024 * 1024:
                    raise UploadError("The processed cover exceeds 5 MiB.")
                ext, mime = ".jpg", "image/jpeg"
            canonical = {}
            for name, supplied_value, automatic in (
                ("title", values["title"], fields.title), ("author", values["author"], fields.author),
                ("category", selected, fields.category), ("description", supplied, fields.description),
            ):
                if supplied_value and supplied_value != automatic:
                    canonical[name] = "studio-reviewed"
            if values["language_override"] == "1":
                canonical["language"] = "studio-reviewed"
            metadata = (fields, digest, "generated" if raw_cover is None else "uploaded", canonical)
            return save_private_upload(path, cover_bytes, ext, mime, submission_id, fingerprint,
                                       actor, title, author, category, description, language, metadata)

    def save_private_upload(path, cover, ext, mime, submission_id, fingerprint, actor, title, author, category,
                            description, language, metadata):
        from book_pdf_metadata import CONFIG as metadata_config, save_analysis
        from .upload import RECEIPT_QUERY, UploadError, read_receipt

        store = app.extensions["account_store"]
        candidate_keys = []

        def discard_candidates():
            # New, unexposed UUID keys belong exclusively to this request.
            for key in candidate_keys:
                if delete_from_r2(key) is False:
                    app.logger.warning("A private Studio upload candidate requires cleanup")

        name = clean_professional_name(title)
        try:
            pdf_key = generate_r2_key("private/uploads", name, ".pdf")
            candidate_keys.append(pdf_key)
            with path.open("rb") as payload:
                pdf_url = upload_book_asset(payload, pdf_key, content_type="application/pdf")
            cover_key = generate_r2_key("private/covers", name, ext)
            candidate_keys.append(cover_key)
            upload_book_asset(cover, cover_key, content_type=mime)
        except Exception as error:
            discard_candidates()
            raise UploadError("Private storage is temporarily unavailable. Retry this submission.", 503) from error

        committing = False
        book_id = None
        try:
            with store.transaction() as cur:
                workspace = app.extensions.get("team_workspace")
                if workspace is not None and not workspace._role(cur, actor, "studio", lock=True):
                    abort(403)
                # Serialize Studio duplicate checks across different categories too.
                cur.execute("SELECT id FROM categories ORDER BY id LIMIT 1 FOR UPDATE")
                if not cur.fetchone():
                    raise UploadError("The catalogue categories have changed. Choose a category again.", 409)
                cur.execute("SELECT id FROM support_workflow_events WHERE id=%s FOR UPDATE", (submission_id,))
                if not cur.fetchone():
                    if is_duplicate(title, author, cur, lock=True):
                        raise UploadError("This book already exists. Check the approval queue or catalogue.", 409)
                    cur.execute("SELECT id FROM categories WHERE level=%s FOR UPDATE", (category,))
                    cat = cur.fetchone()
                    if not cat:
                        raise UploadError("The selected category has changed. Choose a category again.", 409)
                    new_slug = unique_slug(slugify(title), cur)
                    cur.execute(
                        "INSERT INTO documents (category_id,title,telegram_link,author,description,image_url,language,"
                        "slug,approved,uploaded_by,download_count,view_count,status) "
                        "VALUES (%s,%s,%s,%s,%s,'',%s,%s,0,%s,0,0,'pending')",
                        (cat[0], title, pdf_url, author, description, language, new_slug, actor),
                    )
                    book_id = cur.lastrowid
                    cur.execute("UPDATE documents SET image_url=%s WHERE id=%s", (cover_reference(book_id, cover_key), book_id))
                    if app.config.get(metadata_config):
                        analysis, digest, cover_source, canonical = metadata
                        save_analysis(cur, book_id, pdf_url, analysis, digest=digest,
                                      cover_source=cover_source, canonical=canonical)
                    cur.execute(
                        "INSERT INTO support_workflow_events (id,subject_kind,subject_id,action,actor_id,note,created_at) "
                        "VALUES (%s,'upload',%s,'submitted',%s,%s,UTC_TIMESTAMP(6))",
                        (submission_id, str(book_id), actor, fingerprint),
                    )
                    committing = True
        except (UploadError, HTTPException):
            if not committing:
                discard_candidates()
            raise
        except Exception as error:
            if not committing:
                discard_candidates()
            else:
                # A lost commit acknowledgement does not make these objects safe to delete.
                try:
                    recorded = store.query(RECEIPT_QUERY, (submission_id,), one=True)
                except (ConnectorError, DatabaseUnavailable):
                    recorded = None
                recorded = read_receipt(recorded, actor, fingerprint)
                if recorded:
                    return recorded
            app.logger.warning("Private Studio upload could not be confirmed")
            raise UploadError("The submission could not be confirmed. Retry with the same files and details.", 503) from error

        if book_id is not None:
            return book_id, title, category, "pending"
        discard_candidates()
        recorded = read_receipt(store.query(RECEIPT_QUERY, (submission_id,), one=True), actor, fingerprint)
        if not recorded:
            raise UploadError("This submission could not be confirmed. Start a new upload.", 409)
        return recorded

    @bp.route("/upload", methods=["GET", "POST"])
    @official_admin_required
    def admin():
        if request.method == "GET":
            return upload_form()
        import re
        from .upload import UploadError
        from document_intelligence import PDFAnalysisError

        values = {field: request.form.get(field, "").strip()
                  for field in ("title", "author", "category", "description", "language", "language_override")}
        submission_id = request.form.get("submission_id") or uuid4().hex
        wants_html = request.accept_mimetypes.best == "text/html"
        try:
            if not re.fullmatch(r"[0-9a-f]{32}", submission_id):
                raise UploadError("This upload form has expired. Start a new upload.", 400)
            book_id, title, category, status = receive_upload(values, submission_id)
        except (PDFAnalysisError, UploadError) as error:
            if wants_html:
                return upload_form(values, submission_id, str(error)), getattr(error, "status", 400)
            return jsonify(error=str(error)), getattr(error, "status", 400)
        except (ConnectorError, DatabaseUnavailable, OSError):
            error = "The upload service is temporarily unavailable. Keep the same files and details for retry."
            if wants_html:
                return render_template("team/workflow_error.html", studio=True, message=error,
                                       retry_url=url_for("admin.admin"), retry_label="Return to upload"), 503
            return jsonify(error=error), 503

        target = url_for("admin.edit_book", book_id=book_id)
        if wants_html:
            flash("The upload was saved.", "success")
            return redirect(target, code=303)
        return jsonify(success=True, status=status, title=title, category=category,
                       message="The upload was saved." if status != "pending" else "Upload saved. It is awaiting approval.",
                       review_url=target, next_submission_id=uuid4().hex)

    @bp.route("/pending/count", methods=["GET"])
    @official_admin_required
    def pending_count():
        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM documents WHERE approved = 0 AND status = 'pending'"
        )
        count = cur.fetchone()[0]
        cur.close()
        return jsonify({"count": count})

    @bp.route("/pending", methods=["GET"])
    @official_admin_required
    def pending_books():
        from book_pdf_metadata import CONFIG as metadata_config, ROW_SELECT, editorial_snapshot
        from .directories import BOOK_STATUS

        statuses = {"pending": "Pending", "approved": "Approved", "rejected": "Rejected", "other": "Other"}
        status = request.args.get("status", "pending")
        if status not in (*statuses, "all"):
            abort(400)
        q = request.args.get("q", "").strip()[:100]
        category = request.args.get("category", "")
        if category and (not category.isascii() or not category.isdecimal() or len(category) > 10):
            abort(400)
        limit = 9
        store = app.extensions["account_store"]
        bucket = BOOK_STATUS
        source = " FROM documents d LEFT JOIN categories c ON d.category_id=c.id"
        fields = ("id", "title", "level", "author", "created_at", "slug", "image_url", "review_state")
        columns = "SELECT d.id,d.title,c.level,d.author,d.created_at,d.slug,d.image_url," + bucket
        conditions, args = [], []
        if status != "all":
            conditions.append(f"({bucket})=%s")
            args.append(status)
        if q:
            term = "%" + q.lower().replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
            conditions.append("(LOWER(d.title) LIKE %s ESCAPE '!' OR LOWER(d.author) LIKE %s ESCAPE '!')")
            args.extend((term, term))
        if category:
            conditions.append("d.category_id=%s")
            args.append(int(category))
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        total = store.query("SELECT COUNT(*)" + source + where, tuple(args), one=True)[0]
        total_pages = max(1, (total + limit - 1) // limit)
        page = min(max(1, request.args.get("page", 1, type=int)), total_pages)
        rows = store.query(columns + source + where + " ORDER BY d.id DESC LIMIT %s OFFSET %s",
                           (*args, limit, (page - 1) * limit))
        counts = dict(store.query(f"SELECT {bucket}, COUNT(*) FROM documents d GROUP BY 1"))
        selected_id = request.args.get("book", type=int)
        if selected_id is None and "book" in request.args:
            abort(400)
        selected, history = None, []
        if selected_id is not None:
            if not 0 < selected_id < 2**63:
                abort(404)
            extra = ("description", "language")
            row = store.query(columns + ",d.description,d.language,d.telegram_link" + source + " WHERE d.id=%s",
                              (selected_id,), one=True)
            if not row:
                abort(404)
            selected = dict(zip(fields + extra, row[:-1]))
            if app.config.get(metadata_config):
                selected["pdf_metadata"] = editorial_snapshot(store.query(ROW_SELECT, (selected_id,), one=True), row[-1])
            if selected["review_state"] in ("approved", "rejected"):
                history = store.query(
                    "SELECT action,actor_id,note,created_at FROM support_workflow_events "
                    "WHERE subject_kind='book' AND subject_id=%s AND action IN ('book_approved','book_rejected') "
                    "ORDER BY created_at DESC,id DESC LIMIT 10",
                    (str(selected_id),),
                )
        return render_template(
            "admin/pending.html",
            books=[dict(zip(fields, row)) for row in rows],
            counts=counts,
            statuses=statuses,
            status=status,
            q=q,
            category=category,
            categories=store.query("SELECT id,level FROM categories ORDER BY level"),
            selected=selected,
            history=history,
            page=page,
            total=total,
            total_pages=total_pages,
            per_page=9,
            has_next=page < total_pages,
        )

    @bp.route("/pending/<int:book_id>/pdf", methods=["GET", "HEAD"])
    @limiter.limit("30 per minute")
    @official_admin_required
    def preview_pending_pdf(book_id):
        return services["_serve_book_pdf"](book_id, studio_preview=True)

    def decide_book(book_id, publish):
        from notification_text import notification_text

        if not 0 < book_id < 2**63:
            return jsonify(error="Book not found."), 404
        workspace = app.extensions.get("team_workspace")
        lifecycle = app.extensions.get("account_lifecycle")
        actor = identity()["id"]
        reason = request.form.get("reason", "").strip() if not publish else ""
        status = "approved" if publish else "rejected"
        action = "book_" + status
        mail_key = None
        try:
            with app.extensions["account_store"].transaction() as cur:
                if workspace is not None and not workspace._role(cur, actor, "studio", lock=True):
                    return jsonify(error="Studio access is required."), 403
                cur.execute("SELECT title,uploaded_by,slug,telegram_link,status,approved,image_url FROM documents "
                            "WHERE id=%s FOR UPDATE", (book_id,))
                row = cur.fetchone()
                if row is None:
                    return jsonify(error="Book not found."), 404
                title, uploader_id, slug, file_link, previous_status, previous_approved, cover_link = row
                if previous_status != "pending" or previous_approved != 0:
                    return jsonify(error="This submission was already reviewed. Refresh the queue."), 409
                if not publish and (not 1 <= len(reason) <= 1000 or "\x00" in reason):
                    return jsonify(error="Enter a rejection reason of up to 1,000 characters."), 400
                if publish:
                    cur.execute("UPDATE documents SET approved=1,status='approved',approved_at=UTC_TIMESTAMP() "
                                "WHERE id=%s AND approved=0 AND status='pending'", (book_id,))
                else:
                    cur.execute("UPDATE documents SET approved=0,status='rejected',approved_at=NULL "
                                "WHERE id=%s AND approved=0 AND status='pending'", (book_id,))
                if cur.rowcount != 1:
                    return jsonify(error="This submission was already reviewed. Refresh the queue."), 409
                if workspace is not None:
                    workspace._event(cur, action, actor, book_id)
                record_book_event(cur, action, actor, book_id, reason)
                if uploader_id:
                    cur.execute("SELECT email FROM users WHERE id=%s", (uploader_id,))
                    user = cur.fetchone()
                    if user:
                        link = f"/book/{slug or book_id}/{book_id}" if publish else url_for("user_upload")
                        explanation = f"{title} was {status}." + (f" Reason: {reason}" if reason else "")
                        cur.execute(
                            "INSERT INTO notifications (user_id,message,link,type,metadata) VALUES (%s,%s,%s,%s,%s)",
                            (uploader_id, notification_text(explanation), link, "approval" if publish else "rejection",
                             json.dumps({"book_id": book_id, "action_by": "admin", "uploader_id": uploader_id})),
                        )
                        if user[0]:
                            if lifecycle is None:
                                raise DatabaseUnavailable()
                            mail_key = f"book-decision:{book_id}:{status}"
                            detail = f"Your book was {status}." + (f" Reason: {reason}" if reason else "")
                            lifecycle.enqueue_message(cur, mail_key, uploader_id, user[0],
                                                      f"Book {status.title()} - DocoDive", explanation,
                                                      make_approval_email(title, status, detail))
        except (ConnectorError, DatabaseUnavailable) as error:
            errno = getattr(error, "errno", None)
            if not isinstance(error, (DatabaseUnavailable, InterfaceError, OperationalError)) and errno not in (1146, 1205, 1213, 2006, 2013):
                raise
            app.logger.warning("Book decision unavailable: %s errno=%s", type(error).__name__, errno)
            return jsonify(error="The decision could not be confirmed. Refresh the submission before retrying."), 503

        cleanup_ok = publish or cleanup_unreferenced_files(
            [extract_r2_key(link) for link in (file_link, cover_link) if link], book_id)
        if mail_key:
            try:
                lifecycle.deliver_mail(limit=1, event_key=mail_key)
            except Exception:
                app.logger.warning("Book decision email remains queued for book %s", book_id)
        message = "Book approved and published." if publish else "Submission rejected."
        if not cleanup_ok:
            message += " Some submission files could not be cleaned up."
        flash(message, "success" if cleanup_ok else "warning")
        return jsonify(success=True, message=message)

    @bp.route("/approve/<int:book_id>", methods=["POST"])
    @official_admin_required
    def approve_book(book_id):
        return decide_book(book_id, publish=True)

    @bp.route("/reject/<int:book_id>", methods=["POST"])
    @official_admin_required
    def reject_book(book_id):
        return decide_book(book_id, publish=False)

    @bp.route("/approve-all", methods=["POST"])
    @official_admin_required
    def approve_all_books():
        return jsonify(error="Review each submission before publishing it."), 410

    @bp.route("/books", methods=["GET"])
    @official_admin_required
    def admin_books_list():
        from .directories import books_page

        try:
            return books_page(mysql)
        except (DatabaseUnavailable, ConnectorError) as error:
            return catalogue_unavailable(error, "The catalogue is temporarily unavailable. Try again shortly.",
                                         **{key: request.args[key] for key in
                                            ("q", "status", "category", "sort", "page", "view") if key in request.args})

    @bp.route("/edit/<int:book_id>", methods=["GET", "POST"])
    @official_admin_required
    def edit_book(book_id):
        from book_pdf_metadata import (CONFIG as metadata_config, EDITOR_FIELDS, ROW_SELECT,
                                      editorial_snapshot, parse_correction, save_analysis, save_corrections)

        if not 0 < book_id < 2**63:
            abort(404)
        edit_url = url_for("admin.edit_book", book_id=book_id)
        store = app.extensions["account_store"]
        fields = ("pdf", "image_url", "approved", "category_id", "title", "author", "description", "language", "status")
        snapshot_query = ("SELECT telegram_link,image_url,approved,category_id,title,author,description,language,status "
                          "FROM documents WHERE id=%s")
        try:
            current = store.query(snapshot_query, (book_id,), one=True)
            category_rows = store.query("SELECT id,level FROM categories ORDER BY level,id") if current else ()
            metadata_enabled = app.config.get(metadata_config)
            current_meta = store.query(ROW_SELECT, (book_id,), one=True) if current and metadata_enabled else None
        except (DatabaseUnavailable, ConnectorError) as error:
            return catalogue_unavailable(error, "Book details are temporarily unavailable. Try again shortly.",
                                         endpoint="admin.edit_book", book_id=book_id)
        if current is None:
            abort(404)

        def version(snapshot, metadata):
            data = json.dumps([book_id, *snapshot, metadata], ensure_ascii=False, default=str).encode()
            key = app.secret_key
            return hmac.new(key.encode() if isinstance(key, str) else key, data, "sha256").hexdigest()

        categories = [dict(id=key, level=label) for key, label in category_rows]

        def edit_page(snapshot=current, *, meta=current_meta, draft=None, message=None, status=200):
            book = dict(zip(fields, snapshot), id=book_id)
            book["has_pdf"] = bool(book.pop("pdf"))
            return render_template("admin/edit_book.html", book=book, categories=categories,
                                   edit_version=version(snapshot, meta), draft=draft, error=message,
                                   metadata_fields=EDITOR_FIELDS if metadata_enabled else {},
                                   metadata_values=editorial_snapshot(meta, snapshot[0])), status

        if request.method == "POST":
            from urllib.parse import urlsplit

            submitted_version = request.form.get("edit_version", "")
            if len(submitted_version) != 64 or not hmac.compare_digest(submitted_version.encode(), version(current, current_meta).encode()):
                return edit_page(message="This book changed or the edit form expired. Review the current details before saving.",
                                 status=409)

            title = request.form.get("title", "").strip()
            category = request.form.get("category", "").strip()
            author = request.form.get("author", "").strip()
            description = request.form.get("desc", "").strip()
            external_cover = request.form.get("img", "").strip()
            language = request.form.get("language", current[7] or "").strip()
            draft = dict(title=title[:255], category=category[:255], author=author[:255],
                         description=description[:20000], language=language[:80], cover_url=external_cover[:255])
            correction_input = {name: request.form[name] for name in EDITOR_FIELDS
                                if metadata_enabled and name in request.form}
            draft["metadata"] = {name: raw[:EDITOR_FIELDS[name][1]] for name, raw in correction_input.items()}

            def invalid(message, status=400):
                return edit_page(draft=draft, message=message, status=status)

            original_fields = editorial_snapshot(current_meta, current[0])
            reconfirm = request.form.get("reconfirm_metadata") == "1"
            try:
                corrections = {name: parse_correction(name, raw) for name, raw in correction_input.items()
                               if raw.strip() != (original_fields.get(name) or "") or (reconfirm and raw.strip())}
            except ValueError as error:
                return invalid(str(error))

            if (not title or len(title) > 255 or len(author) > 255 or len(description) > 20000
                    or len(language) > 80 or any("\x00" in value for value in (title, author, description, language))):
                return invalid("Enter a title and check the maximum lengths shown on the form.")
            category_id = next((key for key, label in category_rows if label == category), None)
            if category_id is None:
                return invalid("Select an existing category.")
            if external_cover:
                try:
                    parsed = urlsplit(external_cover)
                    valid_url = (parsed.scheme in ("http", "https") and bool(parsed.hostname)
                                 and "@" not in parsed.netloc and not any(ord(char) <= 32 for char in external_cover))
                except ValueError:
                    valid_url = False
                if not valid_url or len(external_cover) > 255:
                    return invalid("Enter a valid HTTP or HTTPS cover image URL.")
            if external_cover and not current[2]:
                return invalid("Choose a cover file for an unpublished book.")

            pdf = request.files.get("pdf_file")
            cover = request.files.get("cover_image")
            replacement_pdf = cover_bytes = analysis = None
            if pdf and pdf.filename:
                if not allowed_file(pdf.filename):
                    return invalid("Choose a valid replacement PDF.")
                from document_intelligence import analyze_pdf, PDFAnalysisError
                try:
                    analysis = analyze_pdf(pdf.stream, pdf.filename, include_cover=False)
                except PDFAnalysisError as error:
                    return invalid(str(error), error.status)
                replacement_pdf = pdf.stream
            if cover and cover.filename:
                cover_bytes = cover.read(10 * 1024 * 1024 + 1)
                if len(cover_bytes) > 10 * 1024 * 1024 or not allowed_image_file(cover.filename):
                    return invalid("Choose a cover image up to 10 MB.")
                try:
                    cover_bytes = compress_image(cover_bytes, max_size=(800, 800), quality=80)
                except (OSError, ValueError):
                    return invalid("Choose a readable JPG, PNG, GIF or WebP cover.")

            name = clean_professional_name(title)
            new_pdf = current[0]
            new_cover = external_cover or current[1]
            new_keys = []
            try:
                if replacement_pdf is not None:
                    key = generate_r2_key("private/uploads", name, ".pdf")
                    new_pdf = upload_book_asset(replacement_pdf, key, content_type="application/pdf")
                    new_keys.append(key)
                if cover_bytes is not None:
                    key = generate_r2_key("private/covers", name, ".jpg")
                    upload_book_asset(cover_bytes, key, content_type="image/jpeg")
                    new_keys.append(key)
                    new_cover = cover_reference(book_id, key)
            except Exception as error:
                for key in new_keys:
                    delete_from_r2(key)
                app.logger.warning("Private replacement upload failed for book %s: %s", book_id, type(error).__name__)
                return invalid("Book storage is temporarily unavailable. Re-select your file before retrying.", 503)

            workspace = app.extensions.get("team_workspace")
            actor = identity()["id"]
            try:
                with store.transaction() as cur:
                    if workspace is not None and not workspace._role(cur, actor, "studio", lock=True):
                        abort(403)
                    cur.execute(snapshot_query + " FOR UPDATE", (book_id,))
                    latest = cur.fetchone()
                    latest_meta = None
                    if latest and metadata_enabled:
                        cur.execute(ROW_SELECT + " FOR UPDATE", (book_id,))
                        latest_meta = cur.fetchone()
                    replacement = (new_pdf, new_cover, current[2], category_id, title, author, description, language, current[8])
                    if latest == current and latest_meta == current_meta and (replacement != tuple(current) or corrections):
                        cur.execute(
                            "UPDATE documents SET category_id=%s,title=%s,telegram_link=%s,author=%s,"
                            "description=%s,image_url=%s,language=%s WHERE id=%s",
                            (category_id, title, new_pdf, author, description, new_cover, language, book_id),
                        )
                        if replacement_pdf is not None:
                            cur.execute("UPDATE documents SET approved=0,status='pending',approved_at=NULL WHERE id=%s",
                                        (book_id,))
                        if metadata_enabled:
                            for pos, name in ((3, "category"), (4, "title"), (5, "author"), (6, "description"),
                                              (7, "language"), (1, "cover")):
                                if replacement[pos] != current[pos]:
                                    corrections[name] = replacement[pos]
                            if analysis is not None:
                                save_analysis(cur, book_id, new_pdf, analysis,
                                              cover_source="uploaded" if new_cover != current[1] else "previous revision")
                            if corrections:
                                save_corrections(cur, book_id, new_pdf, corrections, actor=actor)
                        record_book_event(cur, "book_edited", actor, book_id)
            except HTTPException:
                for key in new_keys:
                    delete_from_r2(key)
                raise
            except Exception as error:
                # Retain new objects if the commit result is uncertain.
                app.logger.warning("Book edit could not be confirmed for %s: %s errno=%s",
                                   book_id, type(error).__name__, getattr(error, "errno", None))
                return render_template("team/workflow_error.html", studio=True,
                                       message="The change could not be confirmed. Review the persisted book before retrying.",
                                       retry_url=edit_url, retry_label="Review book details"), 503
            if latest != current or latest_meta != current_meta:
                for key in new_keys:
                    delete_from_r2(key)
                if latest is None:
                    abort(404)
                return edit_page(latest, meta=latest_meta, message="This book changed while you were editing it. Review it before saving.", status=409)
            if replacement == tuple(current) and not corrections:
                flash("There were no changes to save.", "info")
                return redirect(url_for("admin.admin_books_list"))
            old_keys = [extract_r2_key(old) for old, new in zip(current[:2], (new_pdf, new_cover)) if old and old != new]
            if not cleanup_unreferenced_files(old_keys, book_id):
                flash("Book updated. Some previous files could not be cleaned up.", "warning")
            elif replacement_pdf is not None:
                flash("Replacement PDF saved for review.", "success")
            else:
                flash("Book updated.", "success")
            return redirect(url_for("admin.admin_books_list"))

        return edit_page()

    @bp.route("/delete/<int:book_id>", methods=["POST"])
    @official_admin_required
    def delete_book(book_id):
        from mysql.connector import errorcode
        from mysql.connector.errors import IntegrityError
        from community_staff import delete_review_likes

        if not 0 < book_id < 2**63:
            return jsonify(error="Book not found."), 404
        reason = request.form.get("reason", "").strip()
        if not 10 <= len(reason) <= 1000 or "\x00" in reason:
            return jsonify(error="Enter a removal reason between 10 and 1,000 characters."), 400

        actor = identity()["id"]
        storage_keys = set()
        try:
            with app.extensions["account_store"].transaction() as cur:
                workspace = app.extensions.get("team_workspace")
                if workspace is not None and not workspace._role(cur, actor, "studio", lock=True):
                    return jsonify(error="Studio access is required."), 403
                cur.execute(
                    "SELECT telegram_link,image_url FROM documents WHERE id=%s FOR UPDATE",
                    (book_id,),
                )
                row = cur.fetchone()
                if row is None:
                    return jsonify(error="Book not found."), 404
                storage_keys = {key for link in row if link and (key := extract_r2_key(link))}
                delete_review_likes(cur, book_id, for_book=True)
                for table in ("book_comments", "reviews", "favorites", "download_history", "user_points"):
                    cur.execute(f"DELETE FROM {table} WHERE book_id=%s", (book_id,))
                cur.execute("DELETE FROM documents WHERE id=%s", (book_id,))
                if cur.rowcount != 1:
                    raise RuntimeError("Locked catalogue entry did not delete")
                record_book_event(cur, "book_removed", actor, book_id, reason)
        except IntegrityError as error:
            app.logger.warning("Book deletion conflict for %s (code %s)", book_id, error.errno)
            if error.errno in (errorcode.ER_ROW_IS_REFERENCED, errorcode.ER_ROW_IS_REFERENCED_2):
                return jsonify(error="This book is still referenced by other records. Nothing was deleted."), 409
            return jsonify(error="Book deletion could not be saved. Nothing was deleted."), 500
        except (DatabaseUnavailable, ConnectorError) as error:
            app.logger.warning("Book removal could not be confirmed for %s: %s errno=%s",
                               book_id, type(error).__name__, getattr(error, "errno", None))
            return jsonify(error="Removal could not be confirmed. Refresh the catalogue before retrying."), 503
        except Exception:
            app.logger.exception("Book deletion failed for %s", book_id)
            return jsonify(error="Book could not be deleted. Please try again."), 500

        cleanup_failed = not cleanup_unreferenced_files(storage_keys, book_id)
        if cleanup_failed:
            app.logger.warning("Catalogue entry removed but storage cleanup incomplete for book %s", book_id)
        message = ("Book removed from the catalogue. Some files could not be cleaned up."
                   if cleanup_failed else "Book removed from the catalogue.")
        flash(message, "warning" if cleanup_failed else "success")
        return jsonify(success=True, message=message, cleanup_incomplete=cleanup_failed)

    @bp.route("/dashboard", methods=["GET"])
    @official_admin_required
    def admin_dashboard():
        return render_template("admin/admin_dashboard.html")

    @bp.route("/api/admin/stats", methods=["GET"])
    @official_admin_required
    def admin_stats():
        from account_store import Store
        from .overview import overview_data

        try:
            totals = overview_data(Store(mysql).query, identity()["id"], owner_id())
            totals["total_admins"] = len(admin_ids() | {owner_id()})
            return jsonify(totals)
        except Exception:
            app.logger.warning("Studio overview temporarily unavailable")
            return jsonify(error="Overview is temporarily unavailable. Please retry."), 503

    @bp.route("/users", methods=["GET"])
    @official_admin_required
    def list_users():
        from .directories import member_directory_response, users_page

        return member_directory_response(users_page, mysql=mysql)

    @bp.route("/users/delete/<int:user_id>", methods=["POST"])
    @official_admin_required
    def delete_user(user_id):
        return (
            jsonify(
                error="Direct deletion is disabled. Use a verified user request in Pending Deletions."
            ),
            410,
        )

    @bp.route("/trickle-counts", methods=["POST"])
    @official_admin_required
    def trickle_counts():
        return (
            jsonify(
                error="Artificial activity counters are disabled. See recorded activity in User tracking."
            ),
            410,
        )

    @bp.route("/official-profile", methods=["GET", "POST"])
    @official_admin_required
    def admin_official_profile():
        owner_required()
        if request.method == "POST":
            actor = identity()["id"]
            username = request.form.get("username", "").strip()
            if not username or request.form.get("confirm_username", "").strip() != username:
                flash("Enter the same verified username in both fields to confirm the transfer.", "danger")
                return redirect(url_for("admin.admin_official_profile"))
            from team_workspace import TeamError
            workspace = app.extensions.get("team_workspace")
            if workspace is None:
                abort(503)
            try:
                with workspace.store.transaction() as cur:
                    cur.execute("SELECT `value` FROM site_settings WHERE `key`='official_user_id' FOR UPDATE")
                    current = cur.fetchone()
                    if not current or str(current[0]) != str(actor):
                        raise TeamError("Only the current owner may transfer the representative.", 403)
                    cur.execute("SELECT id,username FROM users WHERE username=%s AND verified=1 FOR UPDATE", (username,))
                    target = cur.fetchone()
                    if not target or target[1] != username:
                        raise TeamError("Enter the exact username of an existing verified account.", 404)
                    if str(target[0]) == str(actor):
                        raise TeamError("This account is already the representative.", 409)
                    cur.execute("SELECT status FROM account_deletions WHERE user_id=%s FOR UPDATE", (target[0],))
                    deletion = cur.fetchone()
                    if deletion and deletion[0] in ("requested", "approved", "deleted"):
                        raise TeamError("This account has a pending deletion or is unavailable.", 409)
                    cur.execute("UPDATE site_settings SET `value`=%s WHERE `key`='official_user_id'", (str(target[0]),))
                    workspace._event(cur, "owner_transferred", actor, target[0])
                    cur.execute("UPDATE team_sessions SET ended_at=%s,end_reason='owner_transferred' "
                                "WHERE user_id=%s AND ended_at IS NULL", (workspace.clock(), actor))
                    cur.execute("DELETE FROM admin_login_sessions WHERE user_id=%s", (actor,))
            except TeamError as error:
                flash(str(error), "danger")
                return redirect(url_for("admin.admin_official_profile"))
            for key in ("studio_user_id", "studio_token", "team_user_id", "team_token"):
                session.pop(key, None)
            flash("Official account transferred. Sign in again to use your remaining grants.", "success")
            return redirect(url_for("admin.login"))

        from account_store import Store
        from .official_profile import official_activity, representative

        db = Store(mysql)
        actor = identity()["id"]
        try:
            official_user = representative(db, actor)
        except (ConnectorError, DatabaseUnavailable):
            return render_template(
                "team/workflow_error.html", studio=True, message="The official profile is temporarily unavailable.",
                retry_url=url_for("admin.admin_official_profile"), retry_label="Retry official account",
            ), 503
        summary, history = official_activity(db, actor) if official_user else (None, None)
        return render_template(
            "admin/admin_official_profile.html", official_user=official_user, summary=summary, history=history,
        )

    @bp.route("/feedback/<int:feedback_id>/official-reply", methods=["POST"])
    @limiter.limit("10 per minute")
    @official_admin_required
    def official_feedback_reply(feedback_id):
        if not is_moderator():
            return jsonify({"error": "Unauthorized"}), 403
        reply_text = request.form.get("reply", "").strip()
        if not reply_text or len(reply_text) > 5000:
            return jsonify({"error": "Reply cannot be empty"}), 400
        return persist_official_reply("feedback", feedback_id, reply_text, request.form)

    @bp.route("/feedback/<int:feedback_id>/official-reply/edit", methods=["POST"])
    @official_admin_required
    def edit_official_reply(feedback_id):
        if not is_moderator():
            return jsonify({"error": "Unauthorized"}), 403
        new_reply = request.form.get("reply", "").strip()
        if not new_reply or len(new_reply) > 5000:
            return jsonify({"error": "Reply cannot be empty"}), 400
        from team_workspace import TeamError
        workspace = app.extensions.get("team_workspace")
        if workspace is None:
            return jsonify(error="Official Support is unavailable."), 503
        try:
            workspace.change_feedback_reply(identity()["id"], feedback_id, new_reply)
        except TeamError as error:
            return jsonify(error=str(error)), error.status
        return jsonify(success=True)

    @bp.route("/feedback/<int:feedback_id>/official-reply/delete", methods=["POST"])
    @official_admin_required
    def delete_official_reply(feedback_id):
        if not is_moderator():
            return jsonify({"error": "Unauthorized"}), 403
        from team_workspace import TeamError
        workspace = app.extensions.get("team_workspace")
        if workspace is None:
            return jsonify(error="Official Support is unavailable."), 503
        try:
            workspace.change_feedback_reply(identity()["id"], feedback_id, None)
        except TeamError as error:
            return jsonify(error=str(error)), error.status
        return jsonify(success=True)

    from .studio import add_studio_pages

    add_studio_pages(bp, services)
    from .insights import add_insights_pages

    add_insights_pages(bp, services)
    from .official_profile import add_official_editor

    add_official_editor(bp, services)
    from .page_charts import add_page_chart_api

    add_page_chart_api(bp, services)
    from .support_team import add_team_management
    from support_operations import add_admin_views, add_public_help

    add_team_management(bp, app, services)
    add_admin_views(bp, app, services)
    app.register_blueprint(bp)
    add_public_help(app)

    # Preserve bookmarks and endpoint names; authorize before forwarding old URLs.
    def legacy_redirect(endpoint):
        @official_admin_required
        def forward(**values):
            target = url_for("admin." + endpoint, **values)
            if request.query_string:
                target += "?" + request.query_string.decode("utf-8", errors="replace")
            return redirect(target, code=307 if request.method != "GET" else 302)

        return forward

    app.add_url_rule(
        "/admin",
        endpoint="admin",
        view_func=legacy_redirect("admin"),
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/admin/pending/count",
        endpoint="pending_count",
        view_func=legacy_redirect("pending_count"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/admin/pending",
        endpoint="pending_books",
        view_func=legacy_redirect("pending_books"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/admin/approve/<int:book_id>",
        endpoint="approve_book",
        view_func=legacy_redirect("approve_book"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/admin/reject/<int:book_id>",
        endpoint="reject_book",
        view_func=legacy_redirect("reject_book"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/admin/approve-all",
        endpoint="approve_all_books",
        view_func=legacy_redirect("approve_all_books"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/admin/books",
        endpoint="admin_books_list",
        view_func=legacy_redirect("admin_books_list"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/admin/edit/<int:book_id>",
        endpoint="edit_book",
        view_func=legacy_redirect("edit_book"),
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/admin/delete/<int:book_id>",
        endpoint="delete_book",
        view_func=legacy_redirect("delete_book"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/admin/dashboard",
        endpoint="admin_dashboard",
        view_func=legacy_redirect("admin_dashboard"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/api/admin/stats",
        endpoint="admin_stats",
        view_func=legacy_redirect("admin_stats"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/admin/users",
        endpoint="list_users",
        view_func=legacy_redirect("list_users"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/admin/users/delete/<int:user_id>",
        endpoint="delete_user",
        view_func=legacy_redirect("delete_user"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/admin/trickle-counts",
        endpoint="trickle_counts",
        view_func=legacy_redirect("admin_dashboard"),
        methods=["GET"],
    )
    app.add_url_rule(
        "/admin/trickle-counts",
        endpoint="trickle_counts_post",
        view_func=legacy_redirect("trickle_counts"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/admin/official-profile",
        endpoint="admin_official_profile",
        view_func=legacy_redirect("admin_official_profile"),
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/feedback/<int:feedback_id>/official-reply",
        endpoint="official_feedback_reply",
        view_func=legacy_redirect("official_feedback_reply"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/feedback/<int:feedback_id>/official-reply/edit",
        endpoint="edit_official_reply",
        view_func=legacy_redirect("edit_official_reply"),
        methods=["POST"],
    )
    app.add_url_rule(
        "/feedback/<int:feedback_id>/official-reply/delete",
        endpoint="delete_official_reply",
        view_func=legacy_redirect("delete_official_reply"),
        methods=["POST"],
    )
