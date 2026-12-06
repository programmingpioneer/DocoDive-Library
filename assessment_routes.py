"""Optional private Python assessment routes using the registered reader session."""

from secrets import token_hex

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for
from mysql.connector.errors import Error as ConnectorError

from assessment_pilot import AssessmentError, AssessmentPilot, ReaderSession
from database_resilience import DatabaseUnavailable


def register_assessment(app, limiter, *, schema_check=None):
    if not app.config.get("ASSESSMENT_PILOT_ENABLED", False):
        return

    routes = Blueprint("assessment", __name__, url_prefix="/learn/python/assessment")
    store = app.extensions["account_store"]
    pilot = AssessmentPilot(store)

    def reader():
        return ReaderSession(session.get("user_id"), session.get("account_version", 0))

    def writes_enabled():
        return current_app.config.get("ASSESSMENT_PILOT_WRITES_ENABLED", False)

    def page(**context):
        return render_template("user/python/assessment.html", writes_enabled=writes_enabled(), **context)

    @routes.before_request
    def enforce_write_switch():
        if request.method == "POST" and not writes_enabled():
            raise AssessmentError("Assessment changes are temporarily unavailable.", 503)
        if session.get("user_id") and schema_check is not None:
            schema_check(store)

    @routes.after_request
    def private_response(response):
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'none'; form-action 'self'; "
            "frame-ancestors 'none'; object-src 'none'"
        )
        return response

    @routes.errorhandler(AssessmentError)
    def assessment_error(error):
        return page(error=str(error), sign_in=error.status == 401), error.status

    @routes.errorhandler(ConnectorError)
    @routes.errorhandler(DatabaseUnavailable)
    def storage_unavailable(_error):
        return page(error="The assessment is temporarily unavailable. Reopen it to check your saved work."), 503

    @routes.get("/")
    @limiter.limit(app.config.get("ASSESSMENT_READ_LIMIT", "60 per minute"))
    def index():
        draft = pilot.resume_open(reader())
        if draft:
            return redirect(url_for(".attempt", attempt_id=draft["id"]))
        return page(start_key=token_hex(16))

    @routes.post("/start")
    @limiter.limit(app.config.get("ASSESSMENT_START_LIMIT", "5 per minute"))
    def start():
        draft = pilot.start(reader(), request.form.get("start_key"))
        return redirect(url_for(".attempt", attempt_id=draft["id"]), code=303)

    @routes.get("/<attempt_id>")
    @limiter.limit(app.config.get("ASSESSMENT_READ_LIMIT", "60 per minute"))
    def attempt(attempt_id):
        draft = pilot.resume(reader(), attempt_id)
        if draft["result"]:
            return page(draft=draft)
        if request.args.get("review") == "1":
            return page(draft=draft, review=True)
        number = request.args.get("question", 1, type=int)
        if not 1 <= number <= len(draft["questions"]):
            abort(404)
        return page(draft=draft, question=draft["questions"][number - 1], number=number)

    @routes.post("/<attempt_id>/save")
    @limiter.limit(app.config.get("ASSESSMENT_WRITE_LIMIT", "20 per minute"))
    def save(attempt_id):
        intent = request.form.get("intent")
        option = request.form.get("option") if intent == "save" else None
        if intent not in ("save", "skip") or (intent == "save" and not option):
            raise AssessmentError("Choose an answer or skip this question.", 400)
        key = request.form.get("question_id")
        draft = pilot.save(reader(), attempt_id, request.form.get("version", type=int), key, option)
        position = next(index for index, question in enumerate(draft["questions"], 1) if question["id"] == key)
        next_step = {"question": position + 1} if position < len(draft["questions"]) else {"review": 1}
        return redirect(url_for(".attempt", attempt_id=attempt_id, **next_step), code=303)

    @routes.post("/<attempt_id>/submit")
    @limiter.limit(app.config.get("ASSESSMENT_WRITE_LIMIT", "20 per minute"))
    def submit(attempt_id):
        pilot.submit(reader(), attempt_id, request.form.get("version", type=int))
        return redirect(url_for(".attempt", attempt_id=attempt_id), code=303)

    app.register_blueprint(routes)
