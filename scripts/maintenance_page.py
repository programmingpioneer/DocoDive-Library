"""Standalone maintenance WSGI app. Never imports the main app or opens a database."""
import html
import os
import re
from pathlib import Path

_TEMPLATE = (Path(__file__).resolve().parent.parent / "templates" / "maintenance_standalone.html").read_text(encoding="utf-8")
_EMAIL = re.compile(r"[A-Za-z0-9_+.-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+")
_MAIL_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'


def render_page(support_email=""):
    """Expose only an explicitly configured, validated public support address."""
    email = support_email.strip()
    action = info = ""
    if len(email) <= 254 and _EMAIL.fullmatch(email):
        safe = html.escape(email, quote=True)
        action = f'<a class="contact" href="mailto:{safe}">{_MAIL_ICON}Contact support</a>'
        info = (f'<div class="support-info">{_MAIL_ICON}<div class="support-text">'
                f'<a class="email-address" id="support-address" href="mailto:{safe}">{safe}</a>'
                '<span>Need help? Email our support team.</span></div></div>')
    return (_TEMPLATE.replace("<!-- SUPPORT_ACTION -->", action)
            .replace("<!-- SUPPORT_INFO -->", info).encode("utf-8"))


DEFAULT_SUPPORT_EMAIL = "support@programmingpioneer.com"
_PAGE = render_page(os.environ.get("SUPPORT_EMAIL", DEFAULT_SUPPORT_EMAIL))
_HEALTH = b"maintenance responder ok\n"
_SECURITY = (
    ("Cache-Control", "no-store"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"),
    ("X-DocoDive-Maintenance", "active"),
)


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    health = method in ("GET", "HEAD") and environ.get("PATH_INFO") == "/healthz"
    body = _HEALTH if health else _PAGE
    headers = list(_SECURITY)
    headers.extend((
        ("Content-Type", "text/plain; charset=utf-8" if health else "text/html; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ))
    if not health:
        # Retry guidance, not an estimate of when maintenance will end.
        headers.append(("Retry-After", "120"))
    start_response("200 OK" if health else "503 Service Unavailable", headers)
    return [] if method == "HEAD" else [body]


if __name__ == "__main__":
    # Local preview only. Render should use Gunicorn.
    import os
    from wsgiref.simple_server import make_server

    with make_server("127.0.0.1", int(os.environ.get("PORT", "8000")), app) as server:
        print(f"Maintenance preview: http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
