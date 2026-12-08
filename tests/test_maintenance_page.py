"""Dependency-free maintenance responder tests (no application or database fixtures)."""
import unittest
from unittest.mock import patch

from scripts.maintenance_page import app, render_page


def request(path="/", method="GET"):
    result = {}

    def start_response(status, headers):
        result["status"] = status
        result["headers"] = dict(headers)

    result["body"] = b"".join(app({"PATH_INFO": path, "REQUEST_METHOD": method}, start_response))
    return result


class MaintenanceTests(unittest.TestCase):
    def test_public_pages_return_503(self):
        for path in ("/", "/books", "/book/123/pdf", "/admin", "/unknown"):
            with self.subTest(path=path):
                r = request(path)
                self.assertEqual(r["status"], "503 Service Unavailable")
                self.assertIn(b"DocoDive", r["body"])
                self.assertIn(b"Maintenance in progress", r["body"])
                self.assertEqual(r["headers"]["Retry-After"], "120")

    def test_health_is_distinct_from_application_health(self):
        r = request("/healthz")
        self.assertEqual(r["status"], "200 OK")
        self.assertEqual(r["headers"]["X-DocoDive-Maintenance"], "active")
        self.assertNotIn("Retry-After", r["headers"])
        self.assertIn(b"maintenance responder", r["body"])

    def test_head_has_no_body_and_same_metadata(self):
        for path in ("/", "/healthz"):
            get = request(path)
            head = request(path, "HEAD")
            self.assertEqual(head["status"], get["status"])
            self.assertEqual(head["headers"], get["headers"])
            self.assertEqual(head["body"], b"")

    def test_write_methods_never_reach_main_app(self):
        for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
            for path in ("/", "/healthz"):
                self.assertEqual(request(path, method)["status"], "503 Service Unavailable")

    def test_no_cache_and_security_headers(self):
        r = request()
        self.assertEqual(r["headers"]["Cache-Control"], "no-store")
        self.assertEqual(r["headers"]["X-Content-Type-Options"], "nosniff")
        self.assertIn("default-src 'none'", r["headers"]["Content-Security-Policy"])
        self.assertEqual(int(r["headers"]["Content-Length"]), len(r["body"]))

    def test_accessibility_and_no_external_assets(self):
        page = render_page("").decode("utf-8")
        self.assertIn('lang="en"', page)
        self.assertIn('aria-labelledby="maintenance-title"', page)
        self.assertIn("prefers-reduced-motion", page)
        self.assertIn('href="/"', page)
        self.assertNotIn("<script", page)
        self.assertNotIn("https://", page)


    def test_configured_support_email(self):
        email = "support@example.test"
        with patch("scripts.maintenance_page._PAGE", render_page(email)):
            r = request()
            page = r["body"].decode("utf-8")
            self.assertIn("Contact support", page)
            self.assertIn('href="mailto:support@example.test"', page)
            self.assertIn("Need help? Email our support team.", page)
            self.assertNotIn("copy-email", page)
            self.assertNotIn("<script", page)
            self.assertEqual(int(r["headers"]["Content-Length"]), len(r["body"]))
            self.assertIn("script-src 'none'", r["headers"]["Content-Security-Policy"])

    def test_missing_or_invalid_email_never_renders_contact(self):
        for value in ("", "not-an-email", 'a@example.test" onclick="bad', "a@example.test?bcc=other@example.test",
                      "a@example.test\r\nBcc:other@example.test", "a@-invalid.test"):
            with self.subTest(value=value):
                page = render_page(value).decode("utf-8")
                self.assertNotIn("mailto:", page)
                self.assertNotIn("Contact support", page)
                self.assertNotIn("<script", page)


if __name__ == "__main__":
    unittest.main()
