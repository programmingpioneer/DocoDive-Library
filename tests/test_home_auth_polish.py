"""The shared popup keeps its form and control contracts without app services."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

from jinja2 import Environment, FileSystemLoader, select_autoescape


ROOT = Path(__file__).resolve().parents[1]


class PopupElements(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.ids = {}
        self.forms = {}
        self.links = []
        self.labels = []
        self._form = None
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids[attrs["id"]] = (tag, attrs)
        if tag == "form":
            self._form = attrs["id"]
            self.forms[self._form] = {"attrs": attrs, "inputs": []}
        if tag == "input" and self._form:
            self.forms[self._form]["inputs"].append(attrs)
        if tag == "a":
            self.links.append(attrs)
        if tag == "label":
            self.labels.append(attrs)

    def handle_endtag(self, tag):
        if tag == "form":
            self._form = None


class HomeAuthPolishTests(unittest.TestCase):
    def setUp(self):
        env = Environment(loader=FileSystemLoader(ROOT / "templates"),
                          autoescape=select_autoescape(["html"]))
        env.globals['url_for'] = lambda endpoint, filename: f'/{endpoint}/{filename}'
        self.html = env.get_template("user/_auth_modal.html").render(
            session={"_csrf_token": "isolated-csrf"},
            next_url='/books?search_query=<script>alert(1)</script>')
        self.elements = PopupElements(self.html)

    def test_forms_keep_native_post_routes_and_ajax_hooks(self):
        for form_id, route, mode, fields in (
            ("modalLoginForm", "/user/login", "login", {"email", "password"}),
            ("modalSignupForm", "/user/signup", "signup",
             {"first_name", "last_name", "email", "password"}),
            ("modalVerifyForm", "/user/signup/verify", "verify", {"code"}),
        ):
            form = self.elements.forms[form_id]
            self.assertEqual(form["attrs"]["action"], route)
            self.assertEqual(form["attrs"]["method"].lower(), "post")
            self.assertEqual(form["attrs"]["data-form"], mode)
            self.assertEqual(form["attrs"]["data-ajax"], "true")
            inputs = {field.get("name"): field for field in form["inputs"]}
            self.assertTrue(fields <= inputs.keys())
            self.assertEqual(inputs["_csrf_token"]["value"], "isolated-csrf")
            if mode == "login":
                self.assertEqual(inputs["next_url"]["value"],
                                 '/books?search_query=<script>alert(1)</script>')
            self.assertIn("auth-form", form["attrs"]["class"])
        self.assertNotIn("<script>", self.html)

    def test_signup_has_no_username_field_and_password_controls_are_shared(self):
        fields = self.elements.forms["modalSignupForm"]["inputs"]
        self.assertNotIn("username", {field.get("name") for field in fields})
        for field_id in ("modalFirstName", "modalLastName", "modalEmail",
                         "modalLoginPassword", "modalSignupPassword", "modalFlash"):
            self.assertIn(field_id, self.elements.ids)
        for mode in ("Login", "Signup"):
            password = self.elements.ids[f"modal{mode}Password"][1]
            toggle = self.elements.ids[f"modal{mode}PasswordToggle"][1]
            self.assertEqual(password["type"], "password")
            self.assertEqual(toggle["data-auth-password"], f"modal{mode}Password")
        self.assertIn("data-auth-strength-text", self.html)
        self.assertIn("data-auth-suggest", self.html)

    def test_verification_uses_one_labeled_code_input_and_native_recovery_actions(self):
        form = self.elements.forms["modalVerifyForm"]
        self.assertIn("hidden", form["attrs"])
        controls = [field for field in form["inputs"] if field["type"] != "hidden"]
        self.assertEqual(len(controls), 1)
        self.assertEqual(controls[0]["autocomplete"], "one-time-code")
        self.assertEqual(controls[0]["inputmode"], "numeric")
        self.assertEqual(controls[0]["maxlength"], "6")
        for action in ("resend", "change-email"):
            control = self.elements.ids[f"modalOtp-{action}"][1]
            self.assertEqual(control["formaction"], f"/user/signup/{action}")
            self.assertIn("formnovalidate", control)

    def test_inputs_have_associated_labels_and_password_autocomplete(self):
        labeled = {label["for"] for label in self.elements.labels}
        for form in self.elements.forms.values():
            for field in form["inputs"]:
                if field["type"] != "hidden":
                    self.assertIn(field["id"], labeled)
        self.assertEqual(self.elements.ids["modalLoginPassword"][1]["autocomplete"],
                         "current-password")
        self.assertEqual(self.elements.ids["modalSignupPassword"][1]["autocomplete"],
                         "new-password")
        self.assertEqual(self.elements.ids["modalFlash"][1]["aria-live"], "polite")

    def test_existing_navigation_and_provider_routes_are_kept(self):
        links = {link["href"]: link for link in self.elements.links}
        for route in ("/user/login", "/user/signup", "/forgot-password", "/login/google",
                      "/login/github", "/login/facebook", "/privacy", "/terms",
                      "/data-deletion"):
            self.assertIn(route, links)
        self.assertEqual(links["/user/signup"]["data-modal-auth-switch"], "signup")
        self.assertEqual(links["/user/login"]["data-modal-auth-switch"], "login")

    def test_close_control_and_icons_do_not_depend_on_icon_font(self):
        self.assertEqual(self.elements.ids["authModal"][1]["aria-labelledby"],
                         "authModalTitle")
        self.assertIn('data-bs-dismiss="modal"', self.html)
        self.assertIn('aria-label="Close account dialog"', self.html)
        self.assertNotIn('data-bs-keyboard="false"', self.html)
        self.assertGreaterEqual(self.html.count("<svg"), 12)
        self.assertNotIn('class="bi ', self.html)


if __name__ == "__main__":
    unittest.main()
