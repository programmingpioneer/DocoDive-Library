"""Exercise private assessment HTML using the real CSRF hook and limiter."""

import hmac
import secrets
import unittest

from bs4 import BeautifulSoup
from flask import Flask, abort, request, session
from flask_limiter import Limiter

from account_store import Store
from assessment_routes import register_assessment
from seo import register_seo
import test_assessment_pilot
from test_security_regressions import ROOT, load_function


PATH = "/learn/python/assessment/"


class AssessmentRouteTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_assessment_pilot.AssessmentPilotTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def client(self, *, reads=True, writes=True, actor=1, version=4, start_limit="5 per minute"):
        app = Flask(__name__, template_folder=str(ROOT / "templates"), static_folder=str(ROOT / "static"))
        app.config.update(
            SECRET_KEY="disposable-assessment-fixture", TESTING=True,
            ASSESSMENT_PILOT_ENABLED=reads, ASSESSMENT_PILOT_WRITES_ENABLED=writes,
            ASSESSMENT_START_LIMIT=start_limit,
        )
        app.extensions["account_store"] = Store(self.fixture)
        app.add_url_rule("/learn/python/practice", endpoint="python_practice", view_func=lambda: "")
        app.add_url_rule("/user/login", endpoint="user_login", view_func=lambda: "")
        app.before_request(load_function("csrf_protect", dict(
            request=request, session=session, abort=abort, hmac=hmac, secrets=secrets,
        )))
        limiter = Limiter(lambda: "fixture", app=app, storage_uri="memory://")
        register_assessment(app, limiter)
        register_seo(app, {})
        client = app.test_client()
        with client.session_transaction() as state:
            if actor is not None:
                state["user_id"] = actor
                state["account_version"] = version
            state["_csrf_token"] = "fixture-csrf"
        return client

    def post(self, client, suffix, **data):
        return client.post(PATH + suffix, data={"_csrf_token": "fixture-csrf", **data})

    def start(self, client):
        response = self.post(client, "start", start_key="a" * 32)
        self.assertEqual(response.status_code, 303)
        return response.location

    def test_disabled_pilot_registers_no_route_even_if_writes_requested(self):
        client = self.client(reads=False, writes=True)
        self.assertEqual(client.get(PATH).status_code, 404)
        self.assertEqual(self.post(client, "start", start_key="a" * 32).status_code, 404)

    def test_write_switch_preserves_owned_reads_and_denies_mutations(self):
        location = self.start(self.client())
        client = self.client(writes=False)
        response = client.get(location)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Answer changes are temporarily unavailable", response.data)
        for path in ("start", location.removeprefix(PATH) + "/save", location.removeprefix(PATH) + "/submit"):
            self.assertEqual(self.post(client, path, version=0).status_code, 503)
        self.assertEqual(self.fixture.db.execute("SELECT COUNT(*) FROM verified_activity").fetchone(), (0,))

    def test_reader_identity_and_foreign_attempts_are_checked_per_request(self):
        location = self.start(self.client())
        self.assertEqual(self.client(actor=None).get(location).status_code, 401)
        self.assertEqual(self.client(actor=2, version=0).get(location).status_code, 404)
        self.assertEqual(self.client(actor=1, version=3).get(location).status_code, 401)

    def test_form_csrf_rate_limit_and_request_size(self):
        client = self.client(start_limit="1 per minute")
        self.assertEqual(client.post(PATH + "start", data={"start_key": "a" * 32}).status_code, 403)
        self.assertEqual(self.post(client, "start", start_key="x" * 10000).status_code, 413)
        self.start(client)
        self.assertEqual(self.post(client, "start", start_key="b" * 32).status_code, 429)

    def test_accessible_no_script_flow_redacts_answers_until_commit(self):
        client = self.client()
        location = self.start(client)
        opened = client.get(location)
        self.assertEqual(opened.headers["Cache-Control"], "private, no-store")
        self.assertEqual(opened.headers["X-Robots-Tag"], "noindex, nofollow")
        self.assertEqual(opened.headers["Referrer-Policy"], "no-referrer")
        self.assertNotIn(b"unquoted 7 is an integer", opened.data)
        document = BeautifulSoup(opened.data, "html.parser")
        self.assertEqual(len(document.select("fieldset label input[type=radio]")), 4)
        self.assertIn("assigns the integer", document.select_one("legend").text)
        identifier = location.removeprefix(PATH)
        response = self.post(client, identifier + "/save", version=0, question_id="assign-value",
                             option="assign-value-0", intent="save")
        self.assertEqual(response.status_code, 303)
        self.assertEqual(client.get(location + "?review=1").status_code, 200)
        self.assertEqual(self.post(client, identifier + "/submit", version=1).status_code, 303)
        settled = client.get(location)
        self.assertIn(b"1 / 4", settled.data)
        self.assertIn(b"unquoted 7 is an integer", settled.data)
        self.assertEqual(self.post(client, identifier + "/submit", version=1).status_code, 303)
        self.assertEqual(self.fixture.db.execute("SELECT COUNT(*) FROM verified_activity").fetchone(), (1,))
