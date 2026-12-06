import os
import base64
import io
import re
import json
import random
from collections import defaultdict
import secrets
import socket
import fitz
import requests
import threading
import time
import sentry_sdk
from bs4 import BeautifulSoup
from sentry_sdk.integrations.flask import FlaskIntegration
from datetime import datetime, timedelta, timezone
from functools import wraps
from html import escape
from urllib.parse import quote
import hashlib
import hmac
from jinja2 import TemplateNotFound
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    jsonify,
    session,
    abort,
    flash,
    g,
    Response,
)

from PIL import Image
from flask_caching import Cache

import qrcode
from io import BytesIO
from flask import send_file

import boto3
from botocore.config import Config
from pdf_delivery import PDFDeliveryError, open_pdf_object, resolve_r2_key, trusted_public_pdf_url
from book_catalogue import related_pdf_books
import mysql.connector as mysql_connector_module
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from password_security import generate_password_hash, check_password_hash
from reader_recovery import ReaderRecovery, recovery_origin, recovery_telemetry
from studio_auth import AuthError
from dotenv import load_dotenv

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman

# Social login
from authlib.integrations.flask_client import OAuth

load_dotenv()

try:
    import google.genai as genai

    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False

try:
    from flask_mail import Mail, Message

    HAS_MAIL = True
except ImportError:
    HAS_MAIL = False

app = Flask(__name__)


@app.after_request
def private_recovery_pages(response):
    if request.endpoint in {"forgot_password", "verify_code", "reset_password", "legacy_reset_password"}:
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


@app.after_request
def private_notification_pages(response):
    if request.endpoint in {"user_notifications", "user_notification_detail", "user_preferences",
                            "get_notifications", "unread_notification_count", "mark_notification_read",
                            "delete_notification", "mark_all_notifications_read"}:
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


@app.before_request
def serve_healthcheck():
    """Keep process health probes ahead of redirects, sessions and rate limits."""
    if request.method in ("GET", "HEAD") and request.path in ("/healthz", "/healthhz"):
        return Response("ok\n", mimetype="text/plain", headers={
            "Cache-Control": "no-store", "X-Robots-Tag": "noindex",
        })


IS_PRODUCTION = os.getenv("FLASK_ENV", "").lower() == "production"


def _env_bool(name, default=False):
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes", "on")


# -------------------- SENTRY INITIALIZATION --------------------
sentry_dsn = os.getenv("SENTRY_DSN")
if sentry_dsn:
    sentry_sdk.init(
        dsn=sentry_dsn,
        integrations=[FlaskIntegration()],
        traces_sample_rate=1.0,
        environment=os.getenv("FLASK_ENV", "development"),
        send_default_pii=False,
        before_send=recovery_telemetry,
        before_send_transaction=recovery_telemetry,
    )
    app.logger.info("Sentry initialized")
else:
    app.logger.warning("SENTRY_DSN not set – error tracking disabled")

Talisman(
    app,
    content_security_policy=None,
    force_https=IS_PRODUCTION,
    strict_transport_security=IS_PRODUCTION,
    session_cookie_secure=IS_PRODUCTION,
)

# ---- Rate limiter (thresholds .env se, hardcoded nahi) ----
_ratelimit_day = os.getenv("RATELIMIT_DEFAULT_DAY", "5000 per day")
_ratelimit_hour = os.getenv("RATELIMIT_DEFAULT_HOUR", "500 per hour")
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=[_ratelimit_day, _ratelimit_hour],
)

# Tiered limits — env se configurable
AUTH_RATELIMIT = os.getenv("RATELIMIT_AUTH", "5 per minute")
PUBLIC_RATELIMIT = os.getenv("RATELIMIT_PUBLIC", "60 per minute")
USER_ACTION_RATELIMIT = os.getenv("RATELIMIT_USER_ACTION", "20 per minute")

app.config["CACHE_TYPE"] = "SimpleCache"
app.config["CACHE_DEFAULT_TIMEOUT"] = 300
app.config["BOOK_PDF_METADATA_ENABLED"] = _env_bool("BOOK_PDF_METADATA_ENABLED")
app.config["ASSESSMENT_PILOT_ENABLED"] = _env_bool("ASSESSMENT_PILOT_ENABLED")
app.config["ASSESSMENT_PILOT_WRITES_ENABLED"] = _env_bool("ASSESSMENT_PILOT_WRITES_ENABLED")

# Use HTTPS in production and HTTP for the local development server.
app.config["PREFERRED_URL_SCHEME"] = "https" if IS_PRODUCTION else "http"

cache = Cache(app)


@app.before_request
def enforce_canonical_host():
    """www -> non-www + http -> https redirect (single canonical domain for SEO)."""
    host = request.host
    url = request.url

    # www -> non-www
    if host.startswith("www."):
        url = url.replace("://www.", "://", 1)
        return redirect(url, code=301)

    # http -> https (sirf production me, local dev me nahi)
    if IS_PRODUCTION and request.scheme == "http":
        url = url.replace("http://", "https://", 1)
        return redirect(url, code=301)


@app.after_request
def add_cache_headers(response):
    if request.path.startswith("/static/"):
        response.headers["Cache-Control"] = "public, max-age=3600"
    else:
        response.headers["Cache-Control"] = "private, no-store"

    return response


secret_key = os.getenv("FLASK_SECRET_KEY")
if not secret_key:
    raise RuntimeError(
        "FLASK_SECRET_KEY is required. Set it in your .env file "
        '(generate one with: python -c "import secrets; print(secrets.token_urlsafe(32))").'
    )
app.config["SECRET_KEY"] = secret_key

CRON_SECRET = os.getenv("CRON_SECRET")
if not CRON_SECRET:
    CRON_SECRET = secrets.token_urlsafe(32)
    app.logger.warning("CRON_SECRET not set; generated a random secret (value hidden)")

app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)

app.config["FACEBOOK_APP_SECRET"] = os.getenv("FACEBOOK_CLIENT_SECRET")

# ================== DATABASE CONFIGURATION (MYSQL_* with DB_* fallback) ==================
app.config["MYSQL_HOST"] = os.environ.get("DB_HOST") or os.environ.get(
    "MYSQL_HOST", "localhost"
)
app.config["MYSQL_PORT"] = int(
    os.environ.get("DB_PORT") or os.environ.get("MYSQL_PORT", "3306")
)
app.config["MYSQL_USER"] = os.environ.get("DB_USER") or os.environ.get(
    "MYSQL_USER", "root"
)
app.config["MYSQL_PASSWORD"] = os.environ.get("DB_PASSWORD") or os.environ.get(
    "MYSQL_PASSWORD", ""
)
app.config["MYSQL_DB"] = os.environ.get("DB_NAME") or os.environ.get(
    "MYSQL_DB", "docodive_dev"
)

from database_config import database_tls
from database_resilience import BoundedConnections, DatabaseUnavailable
from database_schema import require_assessment, require_review_likes

db_config = {
    "host": app.config["MYSQL_HOST"],
    "user": app.config["MYSQL_USER"],
    "password": app.config["MYSQL_PASSWORD"],
    "database": app.config["MYSQL_DB"],
    "port": app.config["MYSQL_PORT"],
    "use_pure": True,
    "autocommit": True,
    "connection_timeout": 3,
    "read_timeout": 3,
    "write_timeout": 3,
}
db_config.update(database_tls(db_config["host"], os.environ))


pool = BoundedConnections(mysql_connector_module.connect, db_config, limit=20, logger=app.logger)


class MySQLWrapper:
    def __init__(self, app_config):
        self.config = app_config

    @property
    def connection(self):
        from database_resilience import request_connection

        return request_connection(pool, g)

    @property
    def connector(self):
        return self.connection

@app.teardown_appcontext
def close_db_connection(exception):
    db_conn = g.pop("db_conn", None)
    if db_conn is not None:
        try:
            db_conn.close()
        except Exception:
            pass


mysql = MySQLWrapper(app.config)


@app.before_request
def csrf_protect():
    # External callbacks authenticate with their own signatures, not a browser session.
    if request.path.startswith("/internal/notification-digest/") or request.path in (
        "/api/brevo/webhook",
        "/facebook/data-deletion",
    ):
        return
    if request.method in ("POST", "PUT", "DELETE", "PATCH"):
        if getattr(request, "blueprint", None) == "assessment":
            request.max_content_length = 8 * 1024
        if getattr(request, "endpoint", None) == "admin.inspect_upload":
            request.max_content_length = 21 * 1024 * 1024
        if getattr(request, "endpoint", None) == "admin.edit_official_profile":
            request.max_content_length = 11 * 1024 * 1024
        if getattr(request, "endpoint", None) in {
            "user_signup", "user_signup_verify", "user_signup_resend", "user_signup_change_email",
            "forgot_password", "verify_code", "reset_password", "legacy_reset_password",
        }:
            request.max_content_length = 16 * 1024
        if getattr(request, "endpoint", None) in {
            "admin.help_article", "admin.support_ticket", "admin.support_moderation",
            "admin.support_team", "team.help_article", "team.support_ticket",
            "team.removal_request", "team.my_replies", "admin.my_replies",
        }:
            request.max_content_length = 128 * 1024
        token = session.get("_csrf_token", "")
        supplied = request.headers.get("X-CSRF-Token") or request.form.get(
            "_csrf_token", ""
        )
        if (
            not token
            or not supplied
            or not hmac.compare_digest(str(token), str(supplied))
        ):
            abort(403)
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(32)


# ================== OAuth SETUP ==================
oauth = OAuth(app)

oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    access_token_url="https://accounts.google.com/o/oauth2/token",
    authorize_url="https://accounts.google.com/o/oauth2/auth",
    api_base_url="https://www.googleapis.com/oauth2/v1/",
    client_kwargs={"scope": "openid email profile"},
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
)

oauth.register(
    name="github",
    client_id=os.getenv("GITHUB_CLIENT_ID"),
    client_secret=os.getenv("GITHUB_CLIENT_SECRET"),
    access_token_url="https://github.com/login/oauth/access_token",
    authorize_url="https://github.com/login/oauth/authorize",
    api_base_url="https://api.github.com/",
    client_kwargs={"scope": "user:email"},
)

oauth.register(
    name="facebook",
    client_id=os.getenv("FACEBOOK_CLIENT_ID"),
    client_secret=os.getenv("FACEBOOK_CLIENT_SECRET"),
    access_token_url="https://graph.facebook.com/oauth/access_token",
    authorize_url="https://www.facebook.com/dialog/oauth",
    api_base_url="https://graph.facebook.com/",
    client_kwargs={"scope": "email public_profile"},
)


def compress_image(image_bytes, max_size=(600, 600), quality=85):
    formats = ("JPEG", "PNG", "GIF", "WEBP")
    try:
        with Image.open(io.BytesIO(image_bytes), formats=formats) as image:
            if image.format not in formats:
                raise ValueError("Unsupported image format.")
            image.thumbnail(max_size, Image.LANCZOS)
            output = io.BytesIO()
            if image.mode in ("L", "RGB", "CMYK"):
                image.save(output, format="JPEG", quality=quality, optimize=True)
            else:
                with image.convert("RGB") as rgb:
                    rgb.save(output, format="JPEG", quality=quality, optimize=True)
            return output.getvalue()
    except (OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("The image could not be decoded.") from error


def get_book_of_the_day():
    today = datetime.now(timezone.utc).date()
    cur = mysql.connection.cursor()
    published_pdfs = """
        FROM documents d JOIN categories c ON d.category_id = c.id
        WHERE d.approved = 1 AND COALESCE(d.status, 'approved') = 'approved'
          AND COALESCE(d.resource_type, 'pdf') = 'pdf'
    """
    try:
        cur.execute(f"SELECT COUNT(*) {published_pdfs}")
        total = cur.fetchone()[0]
        if not total:
            return None
        offset = random.Random(today.toordinal()).randrange(total)
        cur.execute(
            f"""
            SELECT d.id, d.title, d.author, c.level, d.image_url, d.telegram_link, d.description
            {published_pdfs}
            ORDER BY d.id
            LIMIT 1 OFFSET %s
            """,
            (offset,),
        )
        return cur.fetchone()
    finally:
        cur.close()


app.config["ADMIN_NOTIFICATION_EMAIL"] = os.getenv("ADMIN_NOTIFICATION_EMAIL")
app.config["SUPPORT_EMAIL"] = os.getenv("SUPPORT_EMAIL", "")
app.config["MAIL_FROM_NAME"] = os.getenv("MAIL_FROM_NAME", "DocoDive")
app.config["MAIL_FROM_EMAIL"] = os.getenv(
    "MAIL_FROM_EMAIL", "noreply@programmingpioneer.com"
)

ALLOWED_EXTENSIONS = {"pdf"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024

mail = None
if HAS_MAIL:
    app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp-relay.brevo.com")
    app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", "587"))
    app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS", "true").lower() == "true"
    app.config["MAIL_USE_SSL"] = os.getenv("MAIL_USE_SSL", "false").lower() == "true"
    app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
    app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
    app.config["MAIL_TIMEOUT"] = int(os.getenv("MAIL_TIMEOUT", "15"))
    if app.config["MAIL_USE_TLS"] and app.config["MAIL_USE_SSL"]:
        raise RuntimeError("Enable only one of MAIL_USE_TLS or MAIL_USE_SSL.")
    app.config["MAIL_DEFAULT_SENDER"] = (
        app.config["MAIL_FROM_NAME"],
        app.config["MAIL_FROM_EMAIL"],
    )
    mail = Mail(app)

genai_client = None
if HAS_GEMINI and os.getenv("GEMINI_API_KEY"):
    genai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# -------------------- CLOUDFLARE R2 CLIENT (FIXED) --------------------
r2_client = boto3.client(
    "s3",
    endpoint_url=os.getenv("R2_ENDPOINT_URL"),
    aws_access_key_id=os.getenv("R2_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("R2_SECRET_ACCESS_KEY"),
    config=Config(signature_version="s3v4", connect_timeout=5, read_timeout=30,
                  retries={"max_attempts": 1, "mode": "standard"}),
    region_name="auto",
)
R2_BUCKET = os.getenv("R2_BUCKET_NAME", "docodive")
R2_PRIVATE_BOOKS_BUCKET = os.getenv("R2_PRIVATE_BOOKS_BUCKET", "").strip()
R2_PUBLIC_BASE = os.getenv(
    "R2_PUBLIC_DOMAIN", "https://pub-8f5fcc3c01514e53b12396f444c45448.r2.dev"
).rstrip("/")


def upload_to_r2(file_bytes, key, content_type="application/octet-stream"):
    r2_client.put_object(
        Bucket=R2_BUCKET,
        Key=key,
        Body=file_bytes,
        ContentType=content_type,
        CacheControl="public, max-age=2592000, immutable",
    )
    if not R2_PUBLIC_BASE:
        return key
    return f"{R2_PUBLIC_BASE}/{key}"


def upload_book_asset(file_bytes, key, content_type):
    """Keep submissions in a separate, non-public bucket throughout their lifetime."""
    bucket = book_asset_bucket(key)
    if bucket is None or bucket == R2_BUCKET:
        raise RuntimeError("Private book storage is unavailable")
    r2_client.put_object(Bucket=bucket, Key=key, Body=file_bytes, ContentType=content_type,
                         CacheControl="private, no-store")
    return key


def book_asset_bucket(key):
    if key.startswith("docodive/private/"):
        return R2_PRIVATE_BOOKS_BUCKET if R2_PRIVATE_BOOKS_BUCKET and R2_PRIVATE_BOOKS_BUCKET != R2_BUCKET else None
    return R2_BUCKET


def delete_from_r2(key):
    try:
        bucket = book_asset_bucket(key)
        if not bucket:
            return False
        r2_client.delete_object(Bucket=bucket, Key=key)
        return True
    except Exception:
        app.logger.warning("R2 object cleanup failed")
        return False


def generate_r2_key(folder, base_name, ext):
    return f"docodive/{folder}/{base_name}_{secrets.token_hex(16)}{ext}"


def is_valid_pdf(file_bytes):
    """Check magic bytes — extension par bharosa nahi."""
    return file_bytes[:4] == b"%PDF"


def is_valid_image(file_bytes):
    """Check image magic bytes (JPEG/PNG/WebP/GIF)."""
    if file_bytes[:3] == b"\xff\xd8\xff":  # JPEG
        return True
    if file_bytes[:8] == b"\x89PNG\r\n\x1a\n":  # PNG
        return True
    if file_bytes[:4] == b"RIFF" and file_bytes[8:12] == b"WEBP":
        return True
    if file_bytes[:4] == b"GIF8":  # GIF (GIF87a/GIF89a)
        return True
    return False


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def allowed_image_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS
    )


# -------------------- BREVO API EMAIL SENDING (FIXED) --------------------
def send_email_via_api(subject, recipient, body, html_body=None):
    api_key = os.getenv("BREVO_API_KEY")
    if not api_key:
        app.logger.error("BREVO_API_KEY not set, cannot send via API")
        return False
    sender_email = app.config.get("MAIL_FROM_EMAIL") or "noreply@programmingpioneer.com"
    sender_name = app.config.get("MAIL_FROM_NAME") or "DocoDive"
    try:
        data = {
            "sender": {"email": sender_email, "name": sender_name},
            "to": [{"email": recipient}],
            "subject": subject,
            "htmlContent": html_body or body,
            "textContent": body,
        }
        resp = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            json=data,
            headers={"api-key": api_key, "Content-Type": "application/json"},
            timeout=10,
        )
        if resp.status_code == 201:
            return True
        else:
            app.logger.error("Brevo API delivery failed, status=%s", resp.status_code)
            return False
    except requests.RequestException:
        app.logger.warning("Brevo API request failed")
        return False


def send_email_notification(subject, recipient, body, html_body=None):
    from email_design import build_account_email, email_layout, email_text
    recipient = (recipient or "").strip()
    subject = " ".join((subject or "").splitlines()).strip()
    if not recipient or "\r" in recipient or "\n" in recipient:
        return False
    if not html_body:
        html_body = build_account_email(subject, [body or ""])['html']
    elif 'data-docodive-email="v1"' not in html_body:
        parsed = BeautifulSoup(html_body, "html.parser")
        content = parsed.body.decode_contents() if parsed.body else str(parsed)
        html_body = email_layout(subject, "DocoDive update", subject, content,
                                 support_email=app.config.get("SUPPORT_EMAIL"))
    body = email_text(html_body) or body or ""
    return send_email_via_api(subject, recipient, body, html_body)


def is_valid_email(email):
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        return False
    disposable = [
        "mailinator.com",
        "tempmail.com",
        "throwaway.com",
        "guerrillamail.com",
        "sharklasers.com",
        "10minutemail.com",
        "yopmail.com",
        "trashmail.com",
    ]
    return email.split("@")[1].lower() not in disposable


def sync_brevo_contact(email, first_name="", last_name=""):
    """Create or update a Brevo contact. Non-fatal: logs errors but never crashes."""
    api_key = os.getenv("BREVO_API_KEY")
    if not api_key:
        app.logger.warning("BREVO_API_KEY not set, skipping contact sync")
        return False
    try:
        payload = {
            "email": email,
            "attributes": {"FIRSTNAME": first_name or "", "LASTNAME": last_name or ""},
            "updateEnabled": True,
        }
        resp = requests.post(
            "https://api.brevo.com/v3/contacts",
            json=payload,
            headers={"api-key": api_key, "Content-Type": "application/json"},
            timeout=10,
        )
        if resp.status_code in (200, 201, 204):
            app.logger.info("Brevo contact synced: %s", email)
            return True
        app.logger.error("Brevo contact sync failed: %s", resp.text)
        return False
    except Exception as e:
        app.logger.exception("Brevo contact sync error: %s", e)
        return False


def track_download(book_id):
    if "user_id" in session and not is_official_user(session["user_id"]):
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO download_history (user_id, book_id) VALUES (%s, %s)",
            (session["user_id"], book_id),
        )
        mysql.connection.commit()
        cur.close()


def award_points(user_id, points, book_id=None, action="activity"):
    if is_official_user(user_id):
        return
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO user_points (user_id, points, action, book_id) VALUES (%s, %s, %s, %s)",
        (user_id, points, action, book_id),
    )
    mysql.connection.commit()
    cur.close()


def create_notification(user_id, type, message, link=None, metadata=None):
    from notification_text import notification_text
    message = notification_text(message)
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO notifications (user_id, message, link, type, metadata) VALUES (%s, %s, %s, %s, %s)",
        (user_id, message, link, type, json.dumps(metadata) if metadata else None),
    )
    mysql.connection.commit()
    cur.close()


BANNED_SUBSTRINGS = ["techbymehdi"]


def clean_professional_name(raw_name):
    name = raw_name
    for banned in BANNED_SUBSTRINGS:
        name = re.sub(re.escape(banned), "", name, flags=re.IGNORECASE)
    name = re.sub(r"\(.*?\)", "", name)
    name = re.sub(r"\[.*?\]", "", name)
    name = re.sub(r"\{.*?\}", "", name)
    name = re.sub(
        r"\b(version\s?\d+(\.\d+)?|v\d+(\.\d+)?|final|draft)\b", "", name, flags=re.I
    )
    name = re.sub(r"[_\-.]+", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    if not name:
        name = "Untitled"
    name = name.title()
    name = re.sub(r"[^\w]", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    if len(name) > 60:
        name = name[:60].rstrip("_")
    return f"{name}_@DocoDive"


def normalize_for_duplicate_check(title):
    t = re.sub(r"\s*\(\d+\)\s*$", "", title)
    t = re.sub(r"\s*-\s*Copy(\s*\(\d+\))?\s*$", "", t, flags=re.I)
    t = re.sub(r"\s*-\s*copy(\s*\(\d+\))?\s*$", "", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip().lower()


def is_duplicate(title, author, conn, *, lock=False):
    norm_title = normalize_for_duplicate_check(title)
    cur = conn if hasattr(conn, "execute") else conn.cursor()
    try:
        cur.execute(
            "SELECT id, title FROM documents WHERE LOWER(author) = %s" + (" FOR UPDATE" if lock else ""),
            (author.lower(),),
        )
        rows = cur.fetchall()
        for row in rows:
            if normalize_for_duplicate_check(row[1]) == norm_title:
                return True
        return False
    finally:
        if cur is not conn:
            cur.close()


KEYWORDS = {
    "Python": [
        "import ",
        "def ",
        "class ",
        "print(",
        "pandas",
        "numpy",
        "python",
        "django",
        "flask",
        "tkinter",
    ],
    "JavaScript": [
        "var ",
        "const ",
        "function",
        "document.",
        "console.log",
        "react",
        "angular",
        "node",
        "express",
    ],
    "Java": ["public class", "system.out", "java", "spring", "hibernate", "swing"],
    "C / C++": [
        "#include",
        "int main",
        "printf",
        "cout",
        "std::",
        "iostream",
        "malloc",
    ],
    "Web Development": [
        "html",
        "css",
        "<div",
        "react",
        "angular",
        "bootstrap",
        "jquery",
        "responsive",
    ],
    "Data Science": [
        "dataframe",
        "scikit",
        "matplotlib",
        "pandas",
        "numpy",
        "seaborn",
        "analytics",
    ],
    "Machine Learning": [
        "model.fit",
        "train_test_split",
        "tensorflow",
        "keras",
        "pytorch",
        "deep learning",
    ],
    "Algorithms": [
        "algorithm",
        "sort",
        "complexity",
        "big o",
        "binary search",
        "graph",
    ],
    "Databases": ["sql", "query", "select *", "mysql", "postgresql", "oracle", "nosql"],
    "Cyber Security": [
        "encrypt",
        "hack",
        "firewall",
        "penetration",
        "malware",
        "sql injection",
    ],
    "Mobile Apps": ["android", "ios", "swift", "kotlin", "flutter", "react native"],
    "DevOps": ["docker", "kubernetes", "ci/cd", "terraform", "jenkins", "ansible"],
}


def extract_text_from_pdf(reader, max_pages=5):
    text = ""
    for page in reader.pages[:max_pages]:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text.lower()


def guess_category(text):
    scores = {
        cat: sum(1 for kw in kwds if kw in text) for cat, kwds in KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Others"


def guess_category_intelligent(pdf_text, raw_name):
    combined = pdf_text + " " + raw_name.lower()
    for word in raw_name.lower().split():
        combined += " " + word
    return guess_category(combined)


def ai_enhance_metadata(title, author, text):
    if not genai_client:
        return (
            title,
            author,
            f"A comprehensive resource about '{title}'. Covers essential topics.",
        )
    try:
        prompt = f"""
Improve the following book title, author, and generate a short description.
Title: {title}
Author: {author}
First page text: {text[:2000]}
Return JSON with keys: title, author, description.
"""
        response = genai_client.models.generate_content(
            model="gemini-1.5-flash", contents=prompt
        )
        response_text = response.text
        json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            return (
                data.get("title", title),
                data.get("author", author),
                data.get("description", ""),
            )
    except Exception as e:
        app.logger.error(f"AI metadata failed: {e}")
    return (
        title,
        author,
        f"A comprehensive resource about '{title}'. Covers essential topics.",
    )


# ==================== LOGIN BACKOFF ====================
_login_attempts = {}  # key: "ip|email" -> (fail_count, locked_until)


def check_login_backoff(ip, email):
    """Returns (is_blocked, wait_seconds). Exponential backoff, no hard lockout."""
    key = f"{ip}|{email.lower()}"
    if key in _login_attempts:
        count, locked_until = _login_attempts[key]
        now = time.time()
        if now < locked_until:
            return True, int(locked_until - now)
        # lock expired, reset
        if now - locked_until > 300:
            _login_attempts.pop(key, None)
    return False, 0


def record_login_failure(ip, email):
    """Har fail par backoff double karo: 2s -> 4s -> 8s -> 16s -> 32s."""
    key = f"{ip}|{email.lower()}"
    count, _ = _login_attempts.get(key, (0, 0))
    count += 1
    wait = min(2**count, 60)  # max 60 seconds cap
    _login_attempts[key] = (count, time.time() + wait)
    return wait


def clear_login_backoff(ip, email):
    """Successful login par record hatao."""
    _login_attempts.pop(f"{ip}|{email.lower()}", None)


def setup_session(user_id):
    account_version = app.extensions["account_lifecycle"].on_login(user_id)
    studio_token = session.get("studio_token")
    studio_id = session.get("studio_user_id")
    session.clear()
    if studio_id is not None:
        session["studio_user_id"] = studio_id
        session["studio_token"] = studio_token
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT username, first_name, last_name, avatar_url, email FROM users WHERE id = %s",
        (user_id,),
    )
    user = cur.fetchone()
    cur.close()
    if user:
        session.permanent = True
        session["user_id"] = user_id
        session["account_version"] = account_version
        session["user_name"] = user[0]
        full_name = (user[1] or "") + " " + (user[2] or "")
        session["user_display_name"] = full_name.strip() or user[0]
        session["avatar_url"] = user[3]
        session["email"] = user[4]
        session.modified = True


def handle_social_login(provider_name, user_info):
    provider_id_field = f"{provider_name}_id"
    email = user_info.get("email")
    name = user_info.get("name") or user_info.get("login")
    avatar = user_info.get("picture") or user_info.get("avatar_url")

    if not email:
        email = f"{user_info['sub']}@{provider_name}.local"

    first_name = ""
    last_name = ""
    if name:
        parts = name.split(" ", 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ""

    cur = mysql.connection.cursor()

    cur.execute(
        f"SELECT id FROM users WHERE {provider_id_field} = %s", (user_info["sub"],)
    )
    user = cur.fetchone()
    if user:
        cur.close()
        return user[0], False

    if email and "@" in email:
        cur.execute(
            f"SELECT id, {provider_id_field} FROM users WHERE email = %s", (email,)
        )
        existing = cur.fetchone()
        if existing:
            if (
                provider_name not in ("google", "github")
                or user_info.get("email_verified") is not True
                or existing[1]
            ):
                cur.close()
                return None, False
            cur.execute(
                f"UPDATE users SET {provider_id_field} = %s, avatar_url = %s WHERE id = %s AND ({provider_id_field} IS NULL OR {provider_id_field} = '')",
                (user_info["sub"], avatar, existing[0]),
            )
            if cur.rowcount != 1:
                cur.close()
                return None, False
            mysql.connection.commit()
            cur.close()
            return existing[0], False

    username = email.split("@")[0] if email else user_info["sub"]
    base_username = username[:20]
    i = 1
    while True:
        cur.execute("SELECT id FROM users WHERE username = %s", (username,))
        if not cur.fetchone():
            break
        username = f"{base_username}{i}"[:20]
        i += 1

    hashed = generate_password_hash(secrets.token_urlsafe(16))

    cur.execute(
        f"""
        INSERT INTO users (username, email, password, verified, verification_token,
                          first_name, last_name, avatar_url, {provider_id_field})
        VALUES (%s, %s, %s, 1, NULL, %s, %s, %s, %s)
    """,
        (username, email, hashed, first_name, last_name, avatar, user_info["sub"]),
    )
    mysql.connection.commit()
    user_id = cur.lastrowid
    cur.close()

    sync_brevo_contact(email, first_name, last_name)

    return user_id, True


# ================== EMAIL TEMPLATES ==================
BRAND_NAME = "DocoDive"
BRAND_COLOR = "#4F46E5"
BRAND_DARK = "#111827"
BRAND_LIGHT = "#EEF2FF"


def _safe(value):
    return escape(str(value or ""))


def _email_button(url, label, color=BRAND_COLOR):
    from email_design import email_button
    return email_button(url, label, color)


def _email_link(url):
    from email_design import email_link
    return email_link(url)


def _email_layout(preheader, label, title, content):
    from email_design import email_layout
    return email_layout(preheader, label, title, content,
                        support_email=app.config.get("SUPPORT_EMAIL"))


def make_verification_email(username, verify_link):
    content = f"""
        <p style="margin:0;">Hi {_safe(username)},</p>
        <p style="margin:16px 0 0;">Thanks for joining DocoDive. Confirm your email to activate your account and access the library.</p>
        {_email_button(verify_link, "Verify email address")}
        {_email_link(verify_link)}
        <div style="margin-top:28px;padding:16px;border-left:4px solid {BRAND_COLOR};background:{BRAND_LIGHT};
                    color:#3730A3;font-size:13px;line-height:20px;">
          Didn't create a DocoDive account? You can safely ignore this message.
        </div>
    """
    return _email_layout(
        "Confirm your email to activate your DocoDive account.",
        "Account security",
        "Confirm your email address",
        content,
    )


def make_welcome_email(user_name, provider):
    provider_display = {
        "google": "Google",
        "github": "GitHub",
        "facebook": "Facebook",
    }.get(provider.lower(), provider)
    content = f"""
        <p style="margin:0;">Hi {_safe(user_name)},</p>
        <p style="margin:16px 0 0;">Welcome to <strong>DocoDive</strong> – your gateway to 50,000+ free books &amp; resources!</p>
        <p style="margin:10px 0;">Your account was created via <strong>{provider_display}</strong>. You are now verified and can start exploring the library instantly.</p>
        {_email_button(url_for('home', _external=True), "Explore the Library")}
        <p style="margin-top:24px; font-size:13px; color:#6b7280;">Happy learning!<br>— Team DocoDive</p>
    """
    return _email_layout(
        "Welcome to DocoDive – you're verified!",
        "Welcome aboard",
        f"Hello {_safe(user_name)}!",
        content,
    )


def make_upload_notification_email(title, author, category):
    pending_url = url_for("pending_books", _external=True)
    content = f"""
        <p style="margin:0;">A user submission is waiting for approval.</p>
        <table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0"
               style="margin:24px 0;background:#F9FAFB;border:1px solid #E5E7EB;border-radius:10px;">
          <tr><td style="padding:18px;">
            <p style="margin:0 0 10px;color:#6B7280;font-size:12px;font-weight:700;letter-spacing:.7px;">DOCUMENT DETAILS</p>
            <p style="margin:0 0 7px;"><strong style="color:{BRAND_DARK};">Title:</strong> {_safe(title)}</p>
            <p style="margin:0 0 7px;"><strong style="color:{BRAND_DARK};">Author:</strong> {_safe(author)}</p>
            <p style="margin:0;"><strong style="color:{BRAND_DARK};">Category:</strong> {_safe(category)}</p>
          </td></tr>
        </table>
        {_email_button(pending_url, "Review pending documents")}
    """
    return _email_layout(
        "A DocoDive document needs your review.",
        "Admin notification",
        "New document ready for review",
        content,
    )


@app.route("/reviews")
def reviews_page():
    """Public reviews page with rating breakdown, category metrics, and paginated reviews."""
    from public_presentation import PUBLIC_REVIEW_BOOK, PUBLIC_WRITTEN_REVIEWS

    cur = mysql.connection.cursor()

    cur.execute(f"SELECT r.rating, COUNT(*) {PUBLIC_WRITTEN_REVIEWS} GROUP BY r.rating")
    breakdown = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    rating_counts = cur.fetchall()
    total_reviews = sum(count for _, count in rating_counts)
    for rating, count in rating_counts:
        if rating in breakdown:
            breakdown[rating] = count

    # Real average rating
    weighted_sum = sum(star * count for star, count in breakdown.items())
    total_count = sum(breakdown.values()) or 1
    avg_rating = round(weighted_sum / total_count, 1)

    page = max(1, request.args.get("page", 1, type=int))
    per_page = 20
    total_pages = max(1, (total_reviews + per_page - 1) // per_page)
    page = min(page, total_pages)
    offset = (page - 1) * per_page

    # Recent reviews list (full name + avatar)
    cur.execute(
        f"""
        SELECT r.id,
               u.username,
               COALESCE(
                   NULLIF(
                       CONCAT(COALESCE(u.first_name, ''), ' ', COALESCE(u.last_name, '')),
                       ' '
                   ),
                   u.username
               ) AS display_name,
               u.avatar_url,
               r.rating,
               r.comment,
               r.created_at,
               r.book_id,
               d.title,
               d.slug,
               u.id
        {PUBLIC_WRITTEN_REVIEWS}
        ORDER BY r.created_at DESC, r.id DESC
        LIMIT %s OFFSET %s
        """,
        (per_page, offset),
    )
    reviews = [
        {
            "review_id": r[0],
            "username": r[1],
            "full_name": r[2],
            "avatar": r[3],
            "rating": r[4] or 0,
            "comment": r[5],
            "created_at": r[6].strftime("%b %d, %Y") if r[6] else "",
            "book_id": r[7],
            "book_title": r[8],
            "book_slug": r[9],
            "user_id": r[10],
            "is_official": is_official_user(r[10]),
        }
        for r in cur.fetchall()
    ]

    from community_presentation import official_review_reply_body
    from community_staff import public_reply_ownership

    # Published Official responses, bounded to three per visible review.
    if reviews:
        parents=tuple(-item["review_id"] for item in reviews)
        cur.execute(
            "SELECT id,parent_id,comment FROM (SELECT bc.id,bc.parent_id,bc.comment,bc.created_at,"
            "ROW_NUMBER() OVER (PARTITION BY bc.parent_id ORDER BY bc.created_at DESC,bc.id DESC) AS reply_order "
            "FROM book_comments bc JOIN site_settings s ON s.`key`='official_user_id' "
            "AND bc.user_id=CAST(s.`value` AS UNSIGNED) WHERE bc.parent_id IN ("+
            ",".join(["%s"]*len(parents))+") ) replies WHERE reply_order<=3 ORDER BY created_at,id",parents)
        replies={}
        reply_rows = cur.fetchall()
        owned = public_reply_ownership('review', [row[0] for row in reply_rows])
        for reply_id, parent, text in reply_rows:
            replies.setdefault(-parent,[]).append(dict(id=reply_id, text=official_review_reply_body(text), owned=reply_id in owned))
        for item in reviews:
            item["official_replies"]=replies.get(item["review_id"],[])

    # Books list for Add Review dropdown
    cur.execute(
        f"SELECT d.id, d.title FROM documents d WHERE {PUBLIC_REVIEW_BOOK} ORDER BY d.title, d.id LIMIT 100"
    )
    books = [{"id": b[0], "title": b[1]} for b in cur.fetchall()]

    cur.close()

    return render_template(
        "user/reviews.html",
        avg_rating=avg_rating,
        breakdown=breakdown,
        total_reviews=total_reviews,
        reviews=reviews,
        books=books,
        page=page,
        total_pages=total_pages,
    )


@app.route("/api/review-books")
@limiter.limit(PUBLIC_RATELIMIT)
def review_book_search():
    """Search the approved catalog for the optional review book picker."""
    from public_presentation import PUBLIC_REVIEW_BOOK

    query = request.args.get("q", "").strip()
    if len(query) > 100:
        return jsonify({"error": "Search must be at most 100 characters"}), 400
    # Treat user-entered LIKE metacharacters literally, using a portable escape.
    pattern = "%" + query.replace("=", "==").replace("%", "=%").replace("_", "=_") + "%"
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            f"""
            SELECT d.id, d.title, d.author FROM documents d
            WHERE {PUBLIC_REVIEW_BOOK}
              AND (d.title LIKE %s ESCAPE '=' OR COALESCE(d.author, '') LIKE %s ESCAPE '=')
            ORDER BY d.title, d.id LIMIT 21
            """,
            (pattern, pattern),
        )
        rows = cur.fetchall()
    finally:
        cur.close()
    return jsonify({
        "books": [{"id": row[0], "title": row[1], "author": row[2]} for row in rows[:20]],
        "has_more": len(rows) > 20,
    })


# _================== REVIEW LIKE TOGGLE API ==================
@app.route("/api/review/<int:review_id>/like", methods=["POST"])
def toggle_review_like(review_id):
    from public_presentation import PUBLIC_WRITTEN_REVIEWS

    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    user_id = session["user_id"]
    store = Store(mysql)
    require_review_likes(store)
    with store.transaction() as cur:
        cur.execute("SELECT id FROM users WHERE id=%s FOR UPDATE", (user_id,))
        if not cur.fetchone():
            return jsonify({"error": "Login required"}), 401
        cur.execute(f"SELECT r.id {PUBLIC_WRITTEN_REVIEWS} AND r.id=%s FOR UPDATE", (review_id,))
        if not cur.fetchone():
            return jsonify({"error": "Review not found"}), 404
        cur.execute(
            "DELETE FROM review_likes WHERE user_id=%s AND review_id=%s", (user_id, review_id)
        )
        liked = cur.rowcount == 0
        if liked:
            cur.execute("INSERT INTO review_likes (user_id,review_id) VALUES (%s,%s)", (user_id, review_id))
        cur.execute(
            "UPDATE reviews SET like_count=(SELECT COUNT(*) FROM review_likes WHERE review_id=%s) WHERE id=%s",
            (review_id, review_id),
        )
        cur.execute("SELECT like_count FROM reviews WHERE id=%s FOR UPDATE", (review_id,))
        like_count = cur.fetchone()[0]
    return jsonify({"liked": liked, "like_count": like_count})


def make_reset_link_email(reset_link):
    content = f"""
        <p style="margin:0;">Your code was confirmed. Use the secure link below to choose a new DocoDive password.</p>
        {_email_button(reset_link, "Reset password")}
        {_email_link(reset_link)}
        <p>If the page asks for a reset key, copy this key from this email only:<br>
        <strong style="overflow-wrap:anywhere;">{_safe(reset_link.rsplit('#', 1)[1])}</strong></p>
    """
    return _email_layout(
        "Use this secure link to reset your DocoDive password.",
        "Password reset",
        "Set a new password",
        content,
    )


def make_approval_email(title, status, message):
    approved = status.lower() == "approved"
    status_label = "Approved" if approved else "Not approved"
    color = "#059669" if approved else "#DC2626"
    heading = "Your document is live" if approved else "Your document needs changes"
    action = "Browse the library" if approved else "Visit DocoDive"
    content = f"""
        <p style="margin:0;">{_safe(message)}</p>
        <table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0"
               style="margin:24px 0;background:#F9FAFB;border:1px solid #E5E7EB;border-radius:10px;">
          <tr><td style="padding:18px;">
            <p style="margin:0;color:{BRAND_DARK};font-size:16px;font-weight:700;">{_safe(title)}</p>
            <p style="margin:8px 0 0;color:{color};font-size:14px;font-weight:700;">Status: {status_label}</p>
          </td></tr>
        </table>
        {_email_button(url_for('home', _external=True), action, color)}
    """
    return _email_layout(
        f"Your DocoDive submission is {status_label.lower()}.",
        "Document review",
        heading,
        content,
    )


# ================== SITE SETTINGS & OFFICIAL HELPERS ==================
def get_site_setting(key, default=None):
    # Cache both absence and errors only for this request, including auth keys.
    values = g.setdefault("site_setting_rows", {})
    errors = g.setdefault("site_setting_errors", {})
    if key in errors:
        raise errors[key]
    if key not in values:
        cur = None
        try:
            cur = mysql.connection.cursor()
            cur.execute("SELECT `value` FROM site_settings WHERE `key` = %s", (key,))
            values[key] = cur.fetchone()
        except Exception as error:
            errors[key] = error
            raise
        finally:
            if cur is not None:
                cur.close()
    row = values[key]
    return row[0] if row else default


def set_site_setting(key, value):
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "REPLACE INTO site_settings (`key`, `value`) VALUES (%s, %s)", (key, value)
        )
        mysql.connection.commit()
    finally:
        cur.close()
    g.setdefault("site_setting_rows", {}).pop(key, None)
    g.setdefault("site_setting_errors", {}).pop(key, None)
    if key == "official_user_id":
        g.pop("official_user_id", None)
    g.pop("content_" + key, None)


# ================== HOME STATS (cached aggregates only) ==================
_HOME_STATS_CACHE = {"ts": None, "data": None}


def get_home_stats():
    """Cache aggregate statistics only. Review content must be read per request."""
    now = datetime.now()
    cache = _HOME_STATS_CACHE
    if cache["ts"] and (now - cache["ts"]).total_seconds() < 300:
        return cache["data"]

    # Baseline counters — real counts inse add honge
    BOOKS_BASE = 0
    USERS_BASE = 0
    DOWNLOADS_BASE = 0

    cur = mysql.connection.cursor()

    # Count published PDFs, matching the public catalogue.
    cur.execute(
        "SELECT COUNT(*) FROM documents WHERE approved = 1 "
        "AND COALESCE(status, 'approved') = 'approved' AND COALESCE(resource_type, 'pdf') = 'pdf'"
    )
    real_books = cur.fetchone()[0] or 0

    # Real downloads sum
    cur.execute(
        "SELECT COALESCE(SUM(download_count), 0) FROM documents "
        "WHERE approved = 1 AND COALESCE(status, 'approved') = 'approved' "
        "AND COALESCE(resource_type, 'pdf') = 'pdf'"
    )
    real_downloads = cur.fetchone()[0] or 0

    # Real users count
    cur.execute("SELECT COUNT(*) FROM users")
    real_users = cur.fetchone()[0] or 0
    from public_metrics import monthly_active_members
    from account_store import Store
    try:
        monthly_users = monthly_active_members(Store(mysql))
    except Exception:
        monthly_users = None
        app.logger.warning("Monthly member activity is unavailable; check the activity migration.")

    # Real categories count
    cur.execute("SELECT COUNT(*) FROM categories")
    total_categories = cur.fetchone()[0] or 0

    cur.close()

    from public_presentation import community_display_count
    data = {
        "total_books": BOOKS_BASE + real_books,
        "total_downloads": DOWNLOADS_BASE + real_downloads,
        "total_users": USERS_BASE + real_users,
        "monthly_users": monthly_users,
        "total_categories": total_categories,
        "community_counter": community_display_count(real_users),
    }

    cache["ts"] = now
    cache["data"] = data
    return data


def is_official_user(user_id):
    if not user_id:
        return False
    if not hasattr(g, "official_user_id"):
        g.official_user_id = get_site_setting("official_user_id")
    return bool(g.official_user_id and str(user_id) == str(g.official_user_id))


def is_moderator():
    from admin.security import is_studio_request

    return is_studio_request()


def official_admin_required(f):
    from admin.security import required

    return required(f)


def slugify(text, max_length=200):
    """SEO-friendly URL slug. 'Automate the Boring Stuff! (2nd Ed.)' -> 'automate-the-boring-stuff-2nd-ed'"""
    if not text:
        return ""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[-\s]+", "-", text)
    text = text.strip("-")
    return text[:max_length].rstrip("-")


def unique_slug(base_slug, cur, exclude_id=None):
    """Agar slug exist karta ho to '-2', '-3' suffix lagao."""
    if not base_slug:
        base_slug = "resource"
    slug = base_slug
    counter = 2
    while True:
        if exclude_id:
            cur.execute(
                "SELECT id FROM documents WHERE slug = %s AND id != %s",
                (slug, exclude_id),
            )
        else:
            cur.execute("SELECT id FROM documents WHERE slug = %s", (slug,))
        if not cur.fetchone():
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1
        if counter > 100:
            return f"{base_slug}-{secrets.token_hex(4)}"


def studio_content_setting(key):
    cache_key = "content_" + key
    if not hasattr(g, cache_key):
        try:
            value = json.loads(get_site_setting(key, "{}") or "{}")
        except (ValueError, TypeError):
            value = {}
        setattr(g, cache_key, value if isinstance(value, dict) else {})
    return getattr(g, cache_key)


@app.context_processor
def inject_common():
    from flask import g, request
    from database_resilience import is_public_static_request

    # Optional decoration never starts a connection or retries a failed lookup.
    if is_public_static_request(request) or not g.get("db_conn") or g.get("db_unavailable"):
        return dict(current_user_is_official=bool(session.get("reader_is_official")), is_moderator=False, site_content={})
    try:
        official = is_official_user(session.get("user_id", 0))
        session["reader_is_official"] = official
    except Exception:
        official = False
        app.logger.warning("Official display marker unavailable during page rendering")
    try:
        content = studio_content_setting("studio_content")
    except Exception:
        content = {}
        app.logger.warning("Custom display content unavailable during page rendering")
    return dict(
        current_user_is_official=official,
        is_moderator=False,
        site_content=content,
    )


@app.context_processor
def inject_user_logged_in():
    return dict(user_logged_in=bool(session.get("user_id")))


# ================== UTILITY FUNCTIONS ==================
def clean_title_extra(title):
    """Remove @Pdfmatrix, TechByMehdi etc."""
    title = re.sub(r"@pdfmatrix", "", title, flags=re.IGNORECASE)
    title = re.sub(r"[-_]?TechByMehdi", "", title, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", title).strip()


def extract_cover_from_pdf(pdf_bytes):
    from document_intelligence import generate_pdf_cover
    return generate_pdf_cover(pdf_bytes)


def generate_description(title, category, sample_text="", page_count=None):
    from document_intelligence import build_description
    return build_description(title, category, sample_text, page_count)


def guess_category_from_text(pdf_text):
    from document_intelligence import classify_category
    return classify_category(sample_text=pdf_text)


def guess_category_from_filename(filename):
    from document_intelligence import classify_category
    return classify_category(filename=filename)


def lazy_trickle(book_id):
    """Compatibility hook: activity counters are no longer artificially increased."""
    return None


def extract_r2_key(url):
    """Resolve stored keys/known storage URLs without guessing object filenames."""
    if url and re.fullmatch(r"/book-cover/[1-9][0-9]*/[^/]+", url):
        return resolve_r2_key("docodive/private/covers/" + url.rsplit("/", 1)[1])
    return resolve_r2_key(url, public_base=R2_PUBLIC_BASE, bucket=R2_BUCKET,
                          endpoint_url=r2_client.meta.endpoint_url)


def get_presigned_url(key, expiration=300):
    """Generate a presigned URL for an R2 object."""
    try:
        return r2_client.generate_presigned_url(
            "get_object", Params={"Bucket": R2_BUCKET, "Key": key}, ExpiresIn=expiration
        )
    except Exception as e:
        app.logger.error(f"Presigned URL generation failed: {e}")
        return None


# ================== USER UPLOAD (R2) ==================
@app.route("/user/upload", methods=["GET", "POST"])
@limiter.limit(AUTH_RATELIMIT)
def user_upload():
    from book_pdf_metadata import CONFIG as metadata_config, save_analysis
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    if request.method == "POST":
        if "pdf_file" not in request.files:
            msg = "No PDF file selected."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 400
            flash(msg, "danger")
            return redirect(url_for("user_upload"))
        file = request.files["pdf_file"]
        if file.filename == "" or not allowed_file(file.filename):
            msg = "Invalid file. Only PDF allowed."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 400
            flash(msg, "danger")
            return redirect(url_for("user_upload"))

        from document_intelligence import analyze_pdf, PDFAnalysisError
        try:
            analysis = analyze_pdf(file.stream, file.filename,
                manual_category=request.form.get("category", "").strip(),
                include_cover=not bool(request.files.get("cover_image") and request.files["cover_image"].filename))
        except PDFAnalysisError as error:
            msg = str(error)
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), error.status
            flash(msg, "danger")
            return redirect(url_for("user_upload"))
        display_title, author = analysis.title, analysis.author
        language = next((value for name, value, _ in analysis.facts if name == "language"), "")
        category, description = analysis.category, analysis.description
        clean_base = clean_professional_name(display_title)

        cur = mysql.connection.cursor()
        selected_category = request.form.get("category", "").strip()
        if selected_category:
            cur.execute("SELECT level FROM categories WHERE level = %s LIMIT 1", (selected_category,))
            offered = cur.fetchone()
            if not offered:
                cur.close()
                msg = "Choose a category from the list, or use auto detection."
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify(error=msg), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))
            category = str(offered[0])
            description = generate_description(display_title, category, analysis.sample_text, analysis.page_count)
        if is_duplicate(display_title, author, cur):
            cur.close()
            msg = "This book already exists in the library."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 400
            flash(msg, "danger")
            return redirect(url_for("user_upload"))
        cur.close()

        cover_bytes = None
        cover_extension = ".png"
        if (
            "cover_image" in request.files
            and request.files["cover_image"].filename != ""
        ):
            cover_file = request.files["cover_image"]
            if not allowed_image_file(cover_file.filename):
                msg = "Invalid cover image format."
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"error": msg}), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))

            cover_bytes = cover_file.read(10 * 1024 * 1024 + 1)
            # Original size check (compress se pehle — memory bachao)
            if len(cover_bytes) > 10 * 1024 * 1024:  # 10 MB raw limit
                msg = "Cover image too large. Maximum 10 MB allowed."
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"error": msg}), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))

            # Magic byte content validation
            if not is_valid_image(cover_bytes):
                msg = (
                    "Invalid cover image content. Only JPEG, PNG, GIF, or WebP allowed."
                )
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"error": msg}), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))

            try:
                cover_bytes = compress_image(cover_bytes, max_size=(400, 400), quality=75)
            except ValueError:
                msg = "The cover image could not be read. Choose a different image."
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"error": msg}), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))

            # Compressed size check (final)
            if len(cover_bytes) > 2 * 1024 * 1024:
                msg = "Cover image must be less than 2 MB."
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"error": msg}), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))
            cover_extension = ".jpg"  # compress_image encodes JPEG regardless of the input format.
        else:
            cover_bytes = analysis.cover_bytes
            if not cover_bytes:
                msg = "Could not generate cover from PDF. Please upload a cover image manually."
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"error": msg}), 400
                flash(msg, "danger")
                return redirect(url_for("user_upload"))

        try:
            pdf_key = generate_r2_key("private/uploads", clean_base, ".pdf")
            pdf_url = upload_book_asset(file.stream, pdf_key, content_type="application/pdf")
        except Exception:
            app.logger.warning("Private submission PDF upload failed", exc_info=True)
            msg = "Book storage is temporarily unavailable. Please try again later."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 503
            flash(msg, "danger")
            return redirect(url_for("user_upload"))

        mime_map = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }
        mime = mime_map.get(cover_extension, "application/octet-stream")
        try:
            cover_key = generate_r2_key("private/covers", clean_base, cover_extension)
            upload_book_asset(cover_bytes, cover_key, content_type=mime)
        except Exception:
            delete_from_r2(pdf_key)
            app.logger.warning("Private submission cover upload failed", exc_info=True)
            msg = "Failed to upload cover image."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 500
            flash(msg, "danger")
            return redirect(url_for("user_upload"))

        committing = False
        try:
            with app.extensions["account_store"].transaction() as cur:
                cur.execute("SELECT id FROM categories WHERE level = %s", (category,))
                cat = cur.fetchone()
                if not cat:
                    cur.execute("INSERT INTO categories (level) VALUES (%s)", (category,))
                cat_id = cat[0] if cat else cur.lastrowid
                new_slug = unique_slug(slugify(display_title), cur)
                cur.execute(
                    "INSERT INTO documents (category_id,title,telegram_link,author,description,image_url,language,"
                    "slug,approved,uploaded_by,download_count,view_count,status) "
                    "VALUES (%s,%s,%s,%s,%s,'',%s,%s,0,%s,0,0,'pending')",
                    (cat_id, display_title, pdf_url, author, description, language, new_slug, session["user_id"]),
                )
                book_id = cur.lastrowid
                cur.execute("UPDATE documents SET image_url=%s WHERE id=%s",
                            (url_for("book_cover", book_id=book_id, filename=cover_key.rsplit("/", 1)[1]), book_id))
                if app.config.get(metadata_config):
                    save_analysis(cur, book_id, pdf_url, analysis,
                                  cover_source="generated" if cover_extension == ".png" else "uploaded",
                                  canonical={"category": "selected" if selected_category else "suggested"})
                committing = True
        except Exception as error:
            if not committing:
                for key in (pdf_key, cover_key):
                    delete_from_r2(key)
            app.logger.warning("Reader book submission could not be confirmed: %s", type(error).__name__)
            msg = "The submission could not be confirmed. Check Your Uploads before retrying."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify(error=msg), 503
            flash(msg, "danger")
            return redirect(url_for("user_upload"))

        try:
            award_points(session["user_id"], 10, action="upload")
            send_email_notification(
                "New PDF Uploaded by User - Pending Approval",
                app.config["ADMIN_NOTIFICATION_EMAIL"],
                f"A new book '{display_title}' by {author} has been uploaded by a user and is waiting for approval.",
                html_body=make_upload_notification_email(display_title, author, category),
            )
        except Exception:
            app.logger.warning("Reader upload saved but a follow-up failed for book %s", book_id, exc_info=True)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify(
                {
                    "success": True,
                    "message": f"✅ '{display_title}' uploaded successfully! It will appear after admin approval.",
                }
            )

        flash(
            f"✅ '{display_title}' uploaded successfully! It will appear after admin approval.",
            "success",
        )
        return redirect(url_for("user_upload"))

    cur = mysql.connection.cursor()
    cur.execute("SELECT level FROM categories ORDER BY level")
    categories = [row[0] for row in cur.fetchall()]
    cur.close()
    return render_template("user/user_upload.html", categories=categories)


@app.route("/api/user/uploads")
def user_uploads():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    try:
        page = int(request.args.get("page", "1"))
    except (TypeError, ValueError):
        return jsonify({"error": "Choose a valid upload history page."}), 400
    if page < 1:
        return jsonify({"error": "Choose a valid upload history page."}), 400
    _, history = _owned_upload_page(session["user_id"], page, request.args.get("status"))
    return jsonify(history)


@app.get("/user/contributions")
@limiter.limit(PUBLIC_RATELIMIT)
def reader_contributions():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("user_login"))
    page = max(1, request.args.get("page", 1, type=int))
    status, history = _owned_upload_page(user_id, page, request.args.get("status"))
    return render_template("user/contributions.html", status=status, **history)


def _owned_upload_page(user_id, page, status):
    per_page = 5
    statuses = ("pending", "approved", "rejected")
    if status not in statuses:
        status = "all"
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT COUNT(*), status FROM documents WHERE uploaded_by = %s GROUP BY status", (user_id,))
        counts_by_status = {stored_status: count for count, stored_status in cur.fetchall()}
        counts = {key: counts_by_status.get(key, 0) for key in statuses}
        counts["all"] = sum(counts_by_status.values())
        total = counts[status]
        pages = max(1, (total + per_page - 1) // per_page)
        page = min(page, pages)
        status_clause, status_params = (" AND status = %s", (status,)) if status != "all" else ("", ())
        cur.execute(
            "SELECT id, title, author, status, created_at FROM documents WHERE uploaded_by = %s"
            f"{status_clause} ORDER BY created_at DESC, id DESC LIMIT %s OFFSET %s",
            (user_id, *status_params, per_page, (page - 1) * per_page),
        )
        books = cur.fetchall()
    finally:
        cur.close()
    return status, dict(
        uploads=[
            {
                "id": b[0],
                "title": b[1],
                "author": b[2],
                "status": b[3],
                "created_at": str(b[4]),
            }
            for b in books
        ],
        total=total,
        page=page,
        pages=pages,
        per_page=per_page,
        counts=counts,
    )


@app.route("/api/user/pending-uploads")
def user_pending_uploads():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT id, title, author, created_at FROM documents WHERE uploaded_by = %s AND approved = 0 ORDER BY created_at DESC",
        (user_id,),
    )
    books = cur.fetchall()
    cur.close()
    return jsonify(
        [
            {"id": b[0], "title": b[1], "author": b[2], "created_at": str(b[3])}
            for b in books
        ]
    )


def _username_quality_issue(username):
    u = username.lower()

    if u.isdigit():
        return "Username should not contain only numbers. Mix letters with your name."

    if len(set(u)) <= 2:
        return "Username is too repetitive. Try something more personal."

    weak_usernames = [
        "qwerty",
        "asdf",
        "zxcv",
        "abcdef",
        "123456",
        "password",
        "admin",
        "administrator",
        "moderator",
        "official",
        "support",
        "test",
        "user",
        "login",
        "guest",
        "unknown",
        "abc",
        "root",
        "owner",
        "staff",
    ]
    for w in weak_usernames:
        if w in u:
            return "This username is too common or not allowed."

    return None


def _contains_reserved_word(username):
    u = username.lower()
    u = (
        u.replace("0", "o")
        .replace("1", "i")
        .replace("3", "e")
        .replace("4", "a")
        .replace("5", "s")
        .replace("7", "t")
        .replace("$", "s")
        .replace("@", "a")
    )
    u = re.sub(r"[\s_.\-]+", "", u)

    reserved = os.getenv("RESERVED_USERNAMES", "")
    if not reserved:
        return False

    reserved_list = [r.strip().lower() for r in reserved.split(",") if r.strip()]

    for word in reserved_list:
        if (
            u == word
            or u.startswith(word + "official")
            or u.startswith(word + "account")
            or word in u
        ):
            return True

    return False


# -------------------- USERNAME SUGGESTIONS --------------------
def _generate_username_suggestions(value, first_name, last_name):
    def clean(s):
        return re.sub(r"[^a-zA-Z0-9]", "", s or "").lower()

    first = clean(first_name)
    last = clean(last_name)
    entered = clean(value)

    candidates = []

    def add(c):
        if not c:
            return
        c = c[:20].lower()
        if len(c) < 3:
            return
        if not re.fullmatch(r"[a-z][a-z0-9]{2,19}", c):
            return
        if c not in candidates:
            candidates.append(c)

    # ---------- 1. Full name based (meaningful) ----------
    if first and last:
        add(first + last)  # sufyankhan
        add(last + first)  # khansufyan
        add(first + last[0])  # sufyank
    elif first:
        add(first)
    elif last:
        add(last)

    # ---------- 2. Entered username ke saath mix ----------
    if entered:
        add(entered)
        if first and entered != first:
            add(first + entered)
            add(entered + first)
        if last and entered != last:
            add(last + entered)
            add(entered + last)

    # ---------- 3. Numbers sirf backup ----------
    base_candidates = list(candidates)
    for base in base_candidates[:10]:
        for n in range(1, 10):
            add(base + str(n))

    # ---------- 4. Reserved/taken hatao ----------
    available = []
    cur = mysql.connection.cursor()
    try:
        for c in candidates:
            if _contains_reserved_word(c):
                continue
            cur.execute("SELECT id FROM users WHERE username = %s", (c,))
            if cur.fetchone() is None:
                available.append(c)
            if len(available) >= 6:
                break
    except Exception:
        pass
    finally:
        cur.close()

    return available


# -------------------- API: CHECK USERNAME/EMAIL AVAILABILITY --------------------
@app.route("/api/check-availability")
def check_availability():
    field = request.args.get("field", "")
    value = request.args.get("value", "").strip()
    first_name = request.args.get("first_name", "").strip()
    last_name = request.args.get("last_name", "").strip()

    if not field or not value:
        return jsonify({"error": "Invalid request"}), 400

    if field == "username":
        # ---------- Format check ----------
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{2,19}", value):
            return jsonify(
                {
                    "exists": False,
                    "reserved": False,
                    "format_error": True,
                    "message": "Username must start with a letter and be 3-20 letters/numbers only.",
                }
            )

        # ---------- Reserved words ----------
        if _contains_reserved_word(value):
            return jsonify(
                {
                    "exists": True,
                    "reserved": True,
                    "message": "This username is not allowed. Please choose a different one.",
                }
            )

        # ---------- Quality check ----------
        quality = _username_quality_issue(value)
        if quality:
            return jsonify(
                {
                    "exists": False,
                    "reserved": False,
                    "simple": True,
                    "message": quality,
                    "suggestions": _generate_username_suggestions(
                        value, first_name, last_name
                    ),
                }
            )

        # ---------- DB existence ----------
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE username = %s", (value,))
        exists = cur.fetchone() is not None
        cur.close()

        suggestions = []
        if exists:
            suggestions = _generate_username_suggestions(value, first_name, last_name)

        return jsonify(
            {
                "exists": exists,
                "reserved": False,
                "message": (
                    "Username already taken. Try a different one."
                    if exists
                    else "Username is available!"
                ),
                "suggestions": suggestions,
            }
        )

    elif field == "email":
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email = %s", (value,))
        exists = cur.fetchone() is not None
        cur.close()
        return jsonify(
            {
                "exists": exists,
                "message": (
                    "Email already registered." if exists else "Email is available!"
                ),
            }
        )

    return jsonify({"error": "Invalid field"}), 400


# -------------------- READER PASSWORD RECOVERY --------------------
def _recovery_response(template, error, status):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify(error=error), status
    return render_template("user/" + template, error=error), status


@app.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit(AUTH_RATELIMIT)
def forgot_password():
    if request.method == "GET":
        return render_template("user/forgot_password.html")
    email = request.form.get("email", "").strip()
    if len(email) > 254 or not is_valid_email(email):
        return _recovery_response("forgot_password.html", "Enter a valid email address.", 400)
    try:
        recovery_origin(app.config.get("PUBLIC_SITE_URL"), production=IS_PRODUCTION)
    except ValueError:
        return _recovery_response("forgot_password.html", "Password recovery is temporarily unavailable.", 503)

    browser = session.get("reader_recovery_browser") or secrets.token_hex(32)
    session["reader_recovery_browser"] = browser
    try:
        app.extensions["reader_recovery"].start(email, browser, request.remote_addr or "unknown")
    except AuthError as error:
        return _recovery_response("forgot_password.html", str(error), error.status)
    except (DatabaseUnavailable, mysql_connector_module.Error):
        # Account-specific write errors must not change the public response.
        app.logger.warning("Reader recovery issuance unavailable")
    session["reader_recovery_email"] = email
    message = "If this address is eligible, check your inbox for a recovery code. Allow a minute between requests."
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify(success=True, message=message)
    return redirect(url_for("verify_code"), code=303)


@app.route("/verify-code", methods=["GET", "POST"])
@limiter.limit(AUTH_RATELIMIT)
def verify_code():
    email, browser = session.get("reader_recovery_email"), session.get("reader_recovery_browser")
    if not email or not browser:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify(error="Start password recovery again in this browser."), 400
        return redirect(url_for("forgot_password"))
    if request.method == "GET":
        return render_template("user/verify_code.html")
    try:
        origin = recovery_origin(app.config.get("PUBLIC_SITE_URL"), production=IS_PRODUCTION)
    except ValueError:
        return _recovery_response("verify_code.html", "Password recovery is temporarily unavailable.", 503)
    try:
        app.extensions["reader_recovery"].verify(
            email, browser, request.form.get("code", "").strip(), request.remote_addr or "unknown",
            link_for=lambda token: origin + url_for("reset_password", _external=False) + "#" + token,
            render_mail=make_reset_link_email,
        )
    except AuthError as error:
        return _recovery_response("verify_code.html", str(error), error.status)
    except (DatabaseUnavailable, mysql_connector_module.Error):
        return _recovery_response("verify_code.html", "Password recovery is temporarily unavailable. Try again shortly.", 503)
    session.pop("reader_recovery_email", None)
    if request.headers.get("X-Requested-With") != "XMLHttpRequest":
        return render_template("user/password_recovery_sent.html")
    return jsonify(success=True, message="A password reset link has been sent to your email.")


@app.route("/reset-password", methods=["GET", "POST"])
@limiter.limit(AUTH_RATELIMIT)
def reset_password():
    if request.method == "POST":
        try:
            app.extensions["reader_settings"].reset_password(
                request.form.get("reset_key", "").strip(), request.form.get("password", ""),
                request.form.get("confirm_password", ""),
            )
        except AuthError as error:
            return _recovery_response("reset_password.html", str(error), error.status)
        except (DatabaseUnavailable, mysql_connector_module.Error):
            return _recovery_response("reset_password.html", "Password recovery is temporarily unavailable. Try again shortly.", 503)
        is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
        session.clear()
        flash("Password updated. All sessions have been signed out. Please sign in.", "success")
        if is_ajax:
            return jsonify(success=True, url=url_for("user_login"))
        return redirect(url_for("user_login"), code=303)
    return render_template("user/reset_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
@limiter.limit(AUTH_RATELIMIT)
def legacy_reset_password(token):
    flash("This reset link has expired. Request a new recovery code.", "warning")
    return redirect(url_for("forgot_password"), code=303)


# -------------------- BREVO WEBHOOK --------------------
@app.route("/api/brevo/webhook", methods=["POST"])
def brevo_webhook():
    secret = os.getenv("BREVO_WEBHOOK_SECRET")
    if not secret:
        return "", 503
    signature = request.headers.get("X-Webhook-Secret")
    if not signature or not hmac.compare_digest(signature, secret):
        return "", 403
    data = request.get_json()
    if not data:
        return "", 400
    app.logger.info("Brevo webhook event received")
    return jsonify({"status": "received"}), 200


# ==================== SOCIAL LOGIN ROUTES ====================
@app.route("/login/google")
@limiter.limit(AUTH_RATELIMIT)
def google_login():
    redirect_uri = url_for("google_callback", _external=True)
    state = secrets.token_urlsafe(32)
    session["google_oauth_state"] = state
    return oauth.google.authorize_redirect(redirect_uri, state=state)


@app.route("/auth/google/callback")
def google_callback():
    expected_state = session.pop("google_oauth_state", None)
    returned_state = request.args.get("state", "")
    if not expected_state or not hmac.compare_digest(expected_state, returned_state):
        flash("Login session expired. Please sign in again.", "danger")
        return redirect(url_for("user_login"))
    code = request.args.get("code")
    if not code:
        flash("Missing authorization code.", "danger")
        return redirect(url_for("user_login"))
    token_url = "https://oauth2.googleapis.com/token"
    payload = {
        "code": code,
        "client_id": os.getenv("GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
        "redirect_uri": url_for("google_callback", _external=True),
        "grant_type": "authorization_code",
    }
    try:
        token_resp = requests.post(token_url, data=payload, timeout=10)
        token_data = token_resp.json()
    except Exception:
        flash("Login failed. Please try again.", "danger")
        return redirect(url_for("user_login"))
    if "access_token" not in token_data:
        flash("Could not authenticate with Google.", "danger")
        return redirect(url_for("user_login"))
    access_token = token_data["access_token"]
    try:
        user_resp = requests.get(
            "https://www.googleapis.com/oauth2/v1/userinfo?alt=json",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10,
        )
        user_info = user_resp.json()
    except Exception:
        flash("Could not retrieve your Google profile.", "danger")
        return redirect(url_for("user_login"))
    user_info["sub"] = user_info.get("id") or user_info.get("sub")
    user_info["picture"] = user_info.get("picture")
    user_info["email"] = user_info.get("email")
    user_info["email_verified"] = user_info.get("verified_email") is True
    user_info["name"] = user_info.get("name")

    uid, is_new = handle_social_login("google", user_info)
    if uid:
        setup_session(uid)
        if is_new:
            try:
                html_body = make_welcome_email(user_info.get("name", "User"), "Google")
                send_email_notification(
                    "Welcome to DocoDive! 🚀",
                    user_info["email"],
                    f"Hi {user_info.get('name', 'User')}, your account has been created via Google.",
                    html_body=html_body,
                )
            except Exception:
                pass
            flash("Account verified! Welcome to DocoDive 🤝", "success")
        else:
            flash("Logged in successfully!", "success")
        return redirect(url_for("home"))
    flash("Google login failed.", "danger")
    return redirect(url_for("user_login"))


@app.route("/login/github")
@limiter.limit(AUTH_RATELIMIT)
def github_login():
    redirect_uri = url_for("github_callback", _external=True)
    return oauth.github.authorize_redirect(redirect_uri)


@app.route("/auth/github/callback")
def github_callback():
    token = oauth.github.authorize_access_token()
    resp = oauth.github.get("user")
    user_info = resp.json()
    try:
        emails_resp = oauth.github.get("user/emails")
        emails = emails_resp.json()
    except Exception:
        emails = []
    if not isinstance(emails, list):
        emails = []
    primary = next(
        (
            e["email"]
            for e in emails
            if isinstance(e, dict)
            and e.get("primary") is True
            and e.get("verified") is True
            and isinstance(e.get("email"), str)
            and e["email"]
        ),
        None,
    )
    user_info["email"] = primary
    user_info["email_verified"] = primary is not None
    user_info["sub"] = str(user_info["id"])
    user_info["name"] = user_info.get("name") or user_info["login"]
    user_info["picture"] = user_info.get("avatar_url")
    uid, is_new = handle_social_login("github", user_info)
    if uid:
        setup_session(uid)
        if is_new:
            try:
                html_body = make_welcome_email(user_info.get("name", "User"), "GitHub")
                send_email_notification(
                    "Welcome to DocoDive! 🚀",
                    user_info["email"],
                    f"Hi {user_info.get('name', 'User')}, your account has been created via GitHub.",
                    html_body=html_body,
                )
            except Exception:
                pass
            flash("Account verified! Welcome to DocoDive 🤝", "success")
        else:
            flash("Logged in successfully!", "success")
        return redirect(url_for("home"))
    flash("GitHub login failed.", "danger")
    return redirect(url_for("user_login"))


@app.route("/login/facebook")
@limiter.limit(AUTH_RATELIMIT)
def facebook_login():
    redirect_uri = url_for("facebook_callback", _external=True)
    return oauth.facebook.authorize_redirect(redirect_uri)


@app.route("/auth/facebook/callback")
def facebook_callback():
    token = oauth.facebook.authorize_access_token()
    resp = oauth.facebook.get("me?fields=id,name,email,picture")
    user_info = resp.json()
    user_info["sub"] = user_info["id"]
    user_info["picture"] = user_info.get("picture", {}).get("data", {}).get("url")
    uid, is_new = handle_social_login("facebook", user_info)
    if uid:
        setup_session(uid)
        if is_new:
            try:
                html_body = make_welcome_email(
                    user_info.get("name", "User"), "Facebook"
                )
                send_email_notification(
                    "Welcome to DocoDive! 🚀",
                    user_info["email"],
                    f"Hi {user_info.get('name', 'User')}, your account has been created via Facebook.",
                    html_body=html_body,
                )
            except Exception:
                pass
            flash("Account verified! Welcome to DocoDive 🤝", "success")
        else:
            flash("Logged in successfully!", "success")
        return redirect(url_for("home"))
    flash("Facebook login failed.", "danger")
    return redirect(url_for("user_login"))


@app.route("/facebook/data-deletion", methods=["POST"])
def facebook_data_deletion():
    signed_request = request.form.get("signed_request")
    if not signed_request:
        return jsonify({"error": "Missing signed request"}), 400
    secret = app.config["FACEBOOK_APP_SECRET"]
    try:
        sig, payload = signed_request.split(".", 1)
        expected_sig = (
            base64.urlsafe_b64encode(
                hmac.new(secret.encode(), payload.encode(), hashlib.sha256).digest()
            )
            .rstrip(b"=")
            .decode()
        )
        if not hmac.compare_digest(sig, expected_sig):
            return jsonify({"error": "Invalid signature"}), 403
        data = json.loads(base64.urlsafe_b64decode(payload + "==").decode())
        user_id = data.get("user_id")
        confirmation_code = "abc123"
        return jsonify(
            {
                "url": f"{request.host_url}data-deletion?code={confirmation_code}",
                "confirmation_code": confirmation_code,
            }
        )
    except Exception as e:
        app.logger.error(f"Data deletion request failed: {e}", exc_info=True)
        return jsonify({"error": "Invalid request. Please try again."}), 400


# ================== ERROR HANDLERS ==================
@app.errorhandler(RequestEntityTooLarge)
def too_large(e):
    return jsonify({"error": "File size too large. Maximum 500 MB allowed."}), 413


@app.errorhandler(400)
def bad_request(e):
    return render_template("user/400.html"), 400


@app.errorhandler(401)
def unauthorized(e):
    return render_template("user/401.html"), 401


@app.errorhandler(403)
def forbidden(e):
    if request.endpoint == "team.accept_invite" and request.method == "POST":
        return render_template(
            "team/error.html",
            message="The invitation form could not be verified. Reopen the invitation and try again.",
            retry_invitation=True,
        ), 403
    return render_template("user/403.html"), 403


@app.errorhandler(404)
def not_found(e):
    # A missing URL must not trigger a database lookup for recommendations.
    return render_template("user/404.html", trending_books=[]), 404


@app.errorhandler(429)
def too_many_requests(e):
    return render_template("user/429.html"), 429


@app.errorhandler(500)
def internal_error(e):
    return render_template("user/500.html"), 500


@app.errorhandler(503)
def service_unavailable(e):
    return render_template("user/503.html"), 503


@app.errorhandler(DatabaseUnavailable)
def database_unavailable(error):
    from flask import g

    g.db_unavailable = True
    headers = {"Retry-After": "15", "Cache-Control": "private, no-store"}
    message = "Live library and account services are temporarily unavailable. Please try again shortly."
    if (request.path.startswith("/api/") or request.is_json
            or request.headers.get("X-Requested-With") == "XMLHttpRequest"
            or request.accept_mimetypes.best == "application/json"):
        return jsonify(error=message, code="database_unavailable"), 503, headers
    return render_template("user/database_unavailable.html"), 503, headers


@app.errorhandler(mysql_connector_module.Error)
def database_connector_error(error):
    # SQL/data bugs retain a 500; network/driver timeouts have an honest 503.
    connection_errors = {
        "InterfaceError", "OperationalError", "PoolError", "ReadTimeoutError", "WriteTimeoutError"
    }
    if (type(error).__name__ in connection_errors
            or getattr(error, "errno", None) in {1040, 1042, 1053, 1205, 2002, 2003, 2006, 2013, 2055}):
        return database_unavailable(error)
    app.logger.error("A database operation failed; no success response was issued.")
    return internal_error(error)


# Learning data lives in a configuration-free module.
from learning_content import (
    ALGORITHMS_ADVANCED_LESSONS,
    ALGORITHMS_BEGINNER_LESSONS,
    ALGORITHMS_INTERMEDIATE_LESSONS,
    ALGORITHMS_PRACTICE,
    CPP_BEGINNER_LESSONS,
    CPP_INTERMEDIATE_LESSONS,
    CYBERSECURITY_ADVANCED_LESSONS,
    CYBERSECURITY_BEGINNER_LESSONS,
    CYBERSECURITY_INTERMEDIATE_LESSONS,
    CYBERSECURITY_PRACTICE,
    C_BEGINNER_LESSONS,
    C_CPP_ADVANCED_LESSONS,
    C_CPP_PRACTICE,
    C_INTERMEDIATE_LESSONS,
    DATABASES_ADVANCED_LESSONS,
    DATABASES_BEGINNER_LESSONS,
    DATABASES_INTERMEDIATE_LESSONS,
    DATABASES_PRACTICE,
    DATA_SCIENCE_ADVANCED_LESSONS,
    DATA_SCIENCE_BEGINNER_LESSONS,
    DATA_SCIENCE_INTERMEDIATE_LESSONS,
    DATA_SCIENCE_PRACTICE,
    GENERIC_MODULES,
    IELTS_LISTENING_LESSONS,
    IELTS_MODULES,
    IELTS_READING_LESSONS,
    IELTS_SPEAKING_BAND_GUIDE,
    IELTS_SPEAKING_LESSONS,
    IELTS_SPEAKING_MISTAKES,
    IELTS_SPEAKING_PRACTICE,
    IELTS_SPEAKING_TIPS,
    IELTS_TASK2_PRACTICE,
    IELTS_WRITING_LESSONS,
    IELTS_WRITING_LESSONS_TASK1,
    IELTS_WRITING_LESSONS_TASK2,
    IELTS_WRITING_PRACTICE,
    IELTS_WRITING_PRACTICE_P2,
    IELTS_WRITING_PRACTICE_P3,
    IELTS_WRITING_PRACTICE_P4,
    IELTS_WRITING_PRACTICE_P5,
    JAVASCRIPT_ADVANCED_LESSONS,
    JAVASCRIPT_BEGINNER_LESSONS,
    JAVASCRIPT_INTERMEDIATE_LESSONS,
    JAVASCRIPT_PRACTICE,
    JAVA_ADVANCED_LESSONS,
    JAVA_BEGINNER_LESSONS,
    JAVA_INTERMEDIATE_LESSONS,
    JAVA_PRACTICE,
    ML_ADVANCED_LESSONS,
    ML_BEGINNER_LESSONS,
    ML_INTERMEDIATE_LESSONS,
    ML_PRACTICE,
    MOBILE_APPS_ADVANCED_LESSONS,
    MOBILE_APPS_BEGINNER_LESSONS,
    MOBILE_APPS_CAPSTONE,
    MOBILE_APPS_DEBUGGING_CHALLENGES,
    MOBILE_APPS_INTERMEDIATE_LESSONS,
    MOBILE_APPS_PRACTICE_CHALLENGES,
    MOBILE_APPS_PRACTICE_PROJECTS,
    PYTHON_ADVANCED_LESSONS,
    PYTHON_BEGINNER_LESSONS,
    PYTHON_INTERMEDIATE_LESSONS,
    PYTHON_PRACTICE,
    PYTHON_PROJECTS,
    WEB_DEV_ADVANCED_LESSONS,
    WEB_DEV_BEGINNER_LESSONS,
    WEB_DEV_INTERMEDIATE_LESSONS,
    WEB_DEV_PRACTICE,
)


def category_to_slug(category):
    slug = category.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    return slug


def ensure_default_categories():
    """Ensure all default categories exist in DB (idempotent)."""
    defaults = [
        "Python",
        "JavaScript",
        "Java",
        "C / C++",
        "Web Development",
        "Data Science",
        "Machine Learning",
        "Algorithms",
        "Databases",
        "Cyber Security",
        "Mobile Apps",
        "DevOps",
        "Others",
        "IELTS",
    ]
    cur = mysql.connection.cursor()
    cur.execute("SELECT level FROM categories")
    existing = {row[0] for row in cur.fetchall()}
    missing = [cat for cat in defaults if cat not in existing]
    for cat in missing:
        cur.execute("INSERT INTO categories (level) VALUES (%s)", (cat,))
    if missing:
        mysql.connection.commit()
    cur.close()


def slug_to_category_name(slug, cursor):
    cursor.execute("SELECT level FROM categories ORDER BY level")
    rows = cursor.fetchall()
    for (level,) in rows:
        if category_to_slug(level) == slug:
            return level
    return None


app.jinja_env.filters["slugify"] = category_to_slug


def _reader_book_recommendations(user_id, popular_fallback=False):
    if not user_id and not popular_fallback:
        return [], False

    cursor = mysql.connection.cursor()
    try:
        categories = []
        if user_id:
            cursor.execute(
                """
                SELECT d.category_id FROM favorites f JOIN documents d ON f.book_id = d.id
                    WHERE f.user_id = %s
                        AND d.approved = 1 AND COALESCE(d.resource_type, 'pdf') = 'pdf'
                        AND COALESCE(d.status, 'approved') = 'approved'
                UNION
                SELECT d.category_id FROM download_history h JOIN documents d ON h.book_id = d.id
                    WHERE h.user_id = %s
                        AND d.approved = 1 AND COALESCE(d.resource_type, 'pdf') = 'pdf'
                        AND COALESCE(d.status, 'approved') = 'approved'
                """,
                (user_id, user_id),
            )
            categories = [row[0] for row in cursor.fetchall() if row[0] is not None]
        if not categories and not popular_fallback:
            return [], False

        category_filter = ""
        if categories:
            category_filter = " AND d.category_id IN (" + ",".join(["%s"] * len(categories)) + ")"
        order = "d.created_at DESC, d.id DESC" if categories else "d.download_count DESC, d.id DESC"
        cursor.execute(
            f"""
            SELECT d.id, d.title, d.author, c.level, d.image_url, d.telegram_link,
                   COALESCE(d.download_count, 0), COALESCE(d.view_count, 0),
                   COALESCE(scores.avg_rating, 0), d.slug, d.description,
                   COALESCE(scores.rating_count, 0)
            FROM documents d JOIN categories c ON d.category_id = c.id
            LEFT JOIN (SELECT book_id, AVG(rating) AS avg_rating, COUNT(rating) AS rating_count
                       FROM reviews GROUP BY book_id) scores
                ON d.id = scores.book_id
            WHERE d.approved = 1 AND COALESCE(d.resource_type, 'pdf') = 'pdf'
                AND COALESCE(d.status, 'approved') = 'approved'{category_filter}
            ORDER BY {order} LIMIT 10
            """,
            tuple(categories),
        )
        books = [dict(id=book_id, title=title, author=author, level=level, image_url=cover,
                      link=link, download_count=downloads, view_count=views,
                      avg_rating=round(float(rating), 1), slug=slug,
                      description=description, rating_count=rating_count)
                 for (book_id, title, author, level, cover, link, downloads, views,
                      rating, slug, description, rating_count) in cursor.fetchall()]
        return books, bool(categories and books)
    finally:
        cursor.close()


@app.get("/recommendations")
@limiter.limit(PUBLIC_RATELIMIT)
def reader_recommendations():
    view = request.args.get("view", "all")
    if view not in ("all", "books", "learning", "practice"):
        view = "all"
    books, personalized = ([], False)
    if view in ("all", "books"):
        books, personalized = _reader_book_recommendations(session.get("user_id"), popular_fallback=True)
    lesson_ids = {
        "beginner": [lesson["id"] for lesson in PYTHON_BEGINNER_LESSONS],
        "intermediate": [lesson["id"] for lesson in PYTHON_INTERMEDIATE_LESSONS],
        "advanced": [lesson["id"] for lesson in PYTHON_ADVANCED_LESSONS],
    } if view in ("all", "learning") else {}
    return render_template("user/recommendations.html", books=books, personalized=personalized,
                           view=view, learning_modules=GENERIC_MODULES, lesson_ids=lesson_ids)


# ================== PUBLIC ROUTES (Home) ==================
@app.route("/")
def home():
    from public_presentation import homepage_recent_reviews

    search_query = request.args.get("search_query", "").strip()
    category = request.args.get("category", "").strip()
    author_filter = request.args.get("author", "").strip()
    lang_filter = request.args.get("language", "").strip()

    # ---------- Input length validation (reject, not truncate) ----------
    if len(search_query) > 200:
        abort(400)
    if len(category) > 100:
        abort(400)
    if len(author_filter) > 100:
        abort(400)
    if len(lang_filter) > 50:
        abort(400)

    page = max(1, request.args.get("page", 1, type=int))
    per_page = max(1, min(50, request.args.get("per_page", 12, type=int)))
    if per_page < 1:
        per_page = 12
    offset = (page - 1) * per_page

    cur = mysql.connection.cursor()
    conditions = [
        "d.approved = 1",
        "COALESCE(d.status, 'approved') = 'approved'",
        "COALESCE(d.resource_type, 'pdf') = 'pdf'",
    ]
    params = []
    if search_query:
        conditions.append("(d.title LIKE %s OR d.author LIKE %s)")
        params.extend([f"%{search_query}%", f"%{search_query}%"])
    if category:
        conditions.append("c.level = %s")
        params.append(category)
    if author_filter:
        conditions.append("d.author LIKE %s")
        params.append(f"%{author_filter}%")
    if lang_filter:
        conditions.append("d.language = %s")
        params.append(lang_filter)
    where_clause = " AND ".join(conditions)

    count_query = f"SELECT COUNT(*) FROM documents d JOIN categories c ON d.category_id = c.id WHERE {where_clause}"
    cur.execute(count_query, params)
    total_books = cur.fetchone()[0]
    total_pages = max(1, (total_books + per_page - 1) // per_page)

    if page > total_pages:
        page = total_pages
        offset = (page - 1) * per_page

    books_query = """
        SELECT d.id, d.title, c.level, d.telegram_link, d.author, d.description, d.image_url, d.language,
               COALESCE(d.download_count, 0) as download_count,
               COALESCE(d.view_count, 0) as view_count,
               COALESCE(avg_r.avg_rating, 0) as avg_rating,
               d.slug, COALESCE(avg_r.rating_count, 0)
        FROM documents d
        JOIN categories c ON d.category_id = c.id
        LEFT JOIN (
            SELECT book_id, AVG(rating) as avg_rating, COUNT(rating) AS rating_count
            FROM reviews GROUP BY book_id
        ) avg_r ON d.id = avg_r.book_id
    """
    cur.execute(f"{books_query} WHERE {where_clause} ORDER BY d.id DESC LIMIT %s OFFSET %s",
                params + [per_page, offset])
    books_data = cur.fetchall()

    show_home_sections = not any((search_query, category, author_filter, lang_filter)) and page == 1
    arrivals_data = []
    if show_home_sections:
        recent_since = datetime.now(timezone.utc).date() - timedelta(days=29)
        cur.execute(f"""{books_query} WHERE {where_clause} AND d.created_at >= %s
                        ORDER BY d.created_at DESC, d.id DESC LIMIT 8""",
                    params + [recent_since.isoformat()])
        arrivals_data = cur.fetchall()

    cur.execute("""
        SELECT c.id, c.level, COUNT(d.id) AS total
        FROM categories c LEFT JOIN documents d ON c.id = d.category_id AND d.approved = 1
          AND COALESCE(d.status, 'approved') = 'approved' AND COALESCE(d.resource_type, 'pdf') = 'pdf'
        GROUP BY c.id ORDER BY c.id
    """)
    cat_data = cur.fetchall()
    recent_reviews = homepage_recent_reviews(cur) if show_home_sections else []
    cur.close()

    def public_books(rows):
        return [
            dict(id=book_id, title=title, level=level, link=link, author=author,
                 description=description, image_url=cover, language=language,
                 download_count=downloads, view_count=views,
                 avg_rating=round(float(rating), 1), slug=slug, rating_count=rating_count)
            for (book_id, title, level, link, author, description, cover, language,
                 downloads, views, rating, slug, rating_count) in rows
        ]
    real_pdfs = public_books(books_data)
    categories = [{"id": r[0], "level": r[1], "count": r[2]} for r in cat_data]

    home_stats = get_home_stats()

    featured_book = get_book_of_the_day() if show_home_sections else None

    streak = longest = 0
    user_downloads = user_favorites = user_reviews = 0
    if "user_id" in session:
        uid = session["user_id"]
        cur = mysql.connection.cursor()
        try:
            cur.execute(
                "SELECT streak_count, longest_streak FROM user_streaks WHERE user_id = %s",
                (uid,),
            )
            row = cur.fetchone()
            if row:
                streak, longest = row
            cur.execute(
                "SELECT COUNT(*) FROM download_history WHERE user_id = %s", (uid,)
            )
            user_downloads = cur.fetchone()[0] or 0
            cur.execute("SELECT COUNT(*) FROM favorites WHERE user_id = %s", (uid,))
            user_favorites = cur.fetchone()[0] or 0
            cur.execute("SELECT COUNT(*) FROM reviews WHERE user_id = %s", (uid,))
            user_reviews = cur.fetchone()[0] or 0
        finally:
            cur.close()

    recommended_books = []
    if show_home_sections:
        recommended_books, _ = _reader_book_recommendations(session.get("user_id"), popular_fallback=True)

    return render_template(
        "user/index.html",
        pdfs=real_pdfs,
        search_query=search_query,
        category=category,
        author_filter=author_filter,
        lang_filter=lang_filter,
        categories=categories,
        page=page,
        total_pages=total_pages,
        featured_book=featured_book,
        streak=streak,
        longest=longest,
        recommended_books=recommended_books,
        new_arrivals=public_books(arrivals_data),
        total_books=home_stats["total_books"],
        total_downloads=home_stats["total_downloads"],
        total_users=home_stats["total_users"],
        monthly_users=home_stats["monthly_users"],
        total_categories=home_stats["total_categories"],
        recent_reviews=recent_reviews,
        community_counter=home_stats["community_counter"],
        user_downloads=user_downloads,
        user_favorites=user_favorites,
        user_reviews=user_reviews,
    )


# ================== LEARNING HUBS (Category Pages) ==================
@app.route("/learn")
def learning_directory():
    """Discover existing learning subjects without a hidden navigation menu."""
    from database_resilience import DatabaseUnavailable, SUBJECTS
    from mysql.connector.errors import InterfaceError, OperationalError, ReadTimeoutError, WriteTimeoutError

    cur = None
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT level FROM categories ORDER BY level")
        subjects = [dict(name=row[0], slug=category_to_slug(row[0])) for row in cur.fetchall()]
    except (DatabaseUnavailable, InterfaceError, OperationalError, ReadTimeoutError, WriteTimeoutError):
        subjects = [dict(name=name, slug=slug) for slug, name in SUBJECTS.items()]
    finally:
        if cur is not None:
            cur.close()
    return render_template("user/learning_directory.html", subjects=subjects)


@app.route("/learn/<category_slug>")
def learning_hub(category_slug):
    ensure_default_categories()
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 24
    offset = (page - 1) * per_page
    sort, order_clause = _public_book_sort(request.args.get("sort"), "downloads")
    resource_format = request.args.get("format", "")
    if resource_format not in ("pdf", "link"):
        resource_format = ""
    min_rating = request.args.get("min_rating", 0, type=int)
    if not 1 <= min_rating <= 5:
        min_rating = 0

    cur = mysql.connection.cursor()
    category_name = slug_to_category_name(category_slug, cur)

    if category_name is None:
        cur.close()
        abort(404)

    cur.execute(
        """
        SELECT COUNT(*), COALESCE(SUM(d.download_count), 0),
               COALESCE(SUM(CASE WHEN COALESCE(d.resource_type, 'pdf') = 'pdf' THEN 1 ELSE 0 END), 0),
               COALESCE(SUM(CASE WHEN d.resource_type = 'link' THEN 1 ELSE 0 END), 0)
        FROM documents d
        JOIN categories c ON d.category_id = c.id
        WHERE c.level = %s AND d.approved = 1 AND COALESCE(d.status, 'approved') = 'approved'
    """,
        (category_name,),
    )
    hub_book_total, total_downloads, pdf_count, link_count = map(int, cur.fetchone())
    total_books = hub_book_total
    where = "c.level = %s AND d.approved = 1 AND COALESCE(d.status, 'approved') = 'approved'"
    params = [category_name]
    if resource_format:
        where += " AND COALESCE(d.resource_type, 'pdf') = %s"
        params.append(resource_format)
    if min_rating:
        where += " AND d.id IN (SELECT book_id FROM reviews GROUP BY book_id HAVING AVG(rating) >= %s)"
        params.append(min_rating)
    if resource_format or min_rating:
        cur.execute(f"SELECT COUNT(*) FROM documents d JOIN categories c ON d.category_id = c.id WHERE {where}", params)
        total_books = cur.fetchone()[0]

    total_pages = max(1, (total_books + per_page - 1) // per_page)
    if page > total_pages:
        page = total_pages
        offset = (page - 1) * per_page

    cur.execute(
        f"""
        SELECT d.id, d.title, d.author, d.image_url, d.telegram_link,
               COALESCE(d.download_count, 0) AS download_count,
               COALESCE(d.view_count, 0) AS view_count,
               c.level,
               COALESCE(avg_r.avg_rating, 0) AS avg_rating,
               d.slug
        FROM documents d
        JOIN categories c ON d.category_id = c.id
        LEFT JOIN (
            SELECT book_id, AVG(rating) AS avg_rating
            FROM reviews
            GROUP BY book_id
        ) avg_r ON d.id = avg_r.book_id
        WHERE {where}
        ORDER BY {order_clause}
        LIMIT %s OFFSET %s
    """,
        (*params, per_page, offset),
    )
    rows = cur.fetchall()

    cur.execute("""
        SELECT c.level, COUNT(d.id) AS total
        FROM categories c
        LEFT JOIN documents d ON c.id = d.category_id AND d.approved = 1 AND COALESCE(d.resource_type, 'pdf') = 'pdf'
            AND COALESCE(d.status, 'approved') = 'approved'
        GROUP BY c.id, c.level
        HAVING total > 0
        ORDER BY total DESC
    """)
    all_categories = [
        {"level": r[0], "count": r[1], "slug": category_to_slug(r[0])}
        for r in cur.fetchall()
    ]
    cur.close()

    books = [
        {
            "id": r[0],
            "title": r[1],
            "author": r[2],
            "image_url": r[3],
            "link": r[4],
            "download_count": r[5] or 0,
            "view_count": r[6] or 0,
            "level": r[7],
            "avg_rating": round(float(r[8]), 1) if r[8] else 0,
            "slug": r[9],
        }
        for r in rows
    ]

    hub_content = studio_content_setting("studio_learning").get(category_slug, {})
    if not isinstance(hub_content, dict):
        hub_content = {}
    overrides = hub_content.get("modules", {})
    modules = []
    for original in (IELTS_MODULES if category_name == "IELTS" else GENERIC_MODULES):
        module = dict(original)
        custom = (
            overrides.get(module["slug"], {}) if isinstance(overrides, dict) else {}
        )
        for field in ("title", "desc"):
            if (
                isinstance(custom, dict)
                and isinstance(custom.get(field), str)
                and custom[field].strip()
            ):
                module[field] = custom[field]
        modules.append(module)

    return render_template(
        "user/learning_hub.html",
        category=category_name,
        category_slug=category_slug,
        books=books,
        total_books=total_books,
        total_downloads=total_downloads,
        page=page,
        total_pages=total_pages,
        sort=sort,
        hub_book_total=hub_book_total,
        resource_totals={"pdf": pdf_count, "link": link_count},
        resource_format=resource_format,
        min_rating=min_rating,
        all_categories=all_categories,
        category_modules=modules,
        hub_content=hub_content,
    )


@app.route("/learn/python/practice")
def python_practice():
    return render_template(
        "user/python/practice.html",
        category="Python",
        category_slug="python",
        info=next(module for module in GENERIC_MODULES if module["slug"] == "practice"),
        lessons=None,
        practice_items=PYTHON_PRACTICE,
        practice_projects=PYTHON_PROJECTS,
    )


# ================== ALL BOOKS (Browse Everything) ==================
def _public_book_sort(sort, default="latest"):
    sorts = {
        "latest": "d.created_at DESC, d.id DESC",
        "downloads": "d.download_count DESC, d.id DESC",
        "views": "d.view_count DESC, d.id DESC",
        "rating": "avg_r.avg_rating DESC, d.id DESC",
    }
    value = sort if sort in sorts else default
    return value, sorts[value]


def _catalog_text_filter(query):
    match = f"%{query}%"
    return "(d.title LIKE %s OR d.author LIKE %s OR d.description LIKE %s)", (match, match, match)


def _catalog_categories(cursor, query="", *, upload_period=(), require_published=False):
    upload_filter = "AND d.created_at >= %s AND d.created_at < %s" if upload_period else ""
    status_filter = "AND COALESCE(d.status, 'approved') = 'approved'" if require_published else ""
    cursor.execute(
        f"""
        SELECT c.level, COUNT(d.id) AS total, COALESCE(SUM(d.download_count), 0)
        FROM categories c
        JOIN documents d ON c.id = d.category_id AND d.approved = 1
            AND COALESCE(d.resource_type, 'pdf') = 'pdf' {status_filter}
        WHERE (%s = '' OR LOCATE(LOWER(%s), LOWER(c.level)) > 0)
        {upload_filter}
        GROUP BY c.id, c.level
        ORDER BY total DESC, c.level ASC
        """,
        (query, query, *upload_period),
    )
    return [{"level": name, "count": count, "slug": category_to_slug(name),
             "download_count": int(downloads)}
            for name, count, downloads in cursor.fetchall()]


@app.template_filter("search_segments")
def search_segments(value, query):
    return re.split(f"({re.escape(query)})", value, flags=re.IGNORECASE) if query else [value]


@app.get("/search")
@limiter.limit(PUBLIC_RATELIMIT)
def public_search():
    query = request.args.get("q", "").strip()
    if len(query) > 200:
        abort(400)
    query = " ".join(query.split())
    domain = request.args.get("type", "all")
    if domain not in ("all", "books", "learning", "community"):
        domain = "all"
    book_category = request.args.get("category", "").strip()
    book_language = request.args.get("language", "").strip()
    if len(book_category) > 100 or len(book_language) > 50:
        abort(400)
    book_sort, books_order = _public_book_sort(request.args.get("sort", "latest"))
    categories, languages, result_counts = [], [], {}
    books, subjects, suggestions = [], [], []
    limit = 5 if domain == "all" else 15
    requested_page = 1 if domain == "all" else max(1, request.args.get("page", 1, type=int))
    page = total_pages = 1
    if query and domain in ("all", "learning"):
        from database_resilience import SUBJECTS

        matched_subjects = [(slug, label) for slug, label in SUBJECTS.items()
                            if query.casefold() in label.casefold()]
        total = len(matched_subjects)
        page = min(requested_page, max(1, (total + limit - 1) // limit))
        subjects = matched_subjects[(page - 1) * limit:page * limit]
        result_counts["learning"] = total
    if query and domain != "learning":
        cursor = mysql.connection.cursor()
        try:
            if domain in ("all", "books"):
                categories = _catalog_categories(cursor, require_published=True)
                selected = next((item for item in categories if item["slug"] == book_category), None)
                book_category = selected["slug"] if selected else ""
                eligible = "d.approved = 1 AND COALESCE(d.status, 'approved') = 'approved' AND COALESCE(d.resource_type, 'pdf') = 'pdf'"
                cursor.execute(f"""
                    SELECT DISTINCT d.language FROM documents d JOIN categories c ON d.category_id = c.id
                    WHERE {eligible} AND NULLIF(TRIM(d.language), '') IS NOT NULL ORDER BY d.language
                """)
                languages = [label for (label,) in cursor.fetchall()]
                match = "%" + query.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
                where = f"{eligible} AND (d.title LIKE %s ESCAPE '!' OR d.author LIKE %s ESCAPE '!' OR d.description LIKE %s ESCAPE '!')"
                params = (match, match, match)
                if selected:
                    where += " AND c.level = %s"
                    params = (*params, selected["level"])
                if book_language:
                    where += " AND d.language = %s"
                    params = (*params, book_language)
                if requested_page > 1:
                    cursor.execute(f"SELECT COUNT(*) FROM documents d JOIN categories c ON d.category_id = c.id WHERE {where}", params)
                    total = cursor.fetchone()[0]
                    page = min(requested_page, max(1, (total + limit - 1) // limit))
                cursor.execute(
                    f"""
                    SELECT d.id, d.title, d.author, d.slug, c.level, d.image_url, d.description,
                           COALESCE(avg_r.avg_rating, 0), COALESCE(avg_r.rating_count, 0),
                           COALESCE(d.download_count, 0), COUNT(*) OVER ()
                    FROM documents d JOIN categories c ON d.category_id = c.id
                    LEFT JOIN (SELECT book_id, AVG(rating) AS avg_rating, COUNT(rating) AS rating_count
                               FROM reviews GROUP BY book_id) avg_r ON d.id = avg_r.book_id
                    WHERE {where}
                    ORDER BY {books_order} LIMIT %s OFFSET %s
                    """,
                    (*params, limit, (page - 1) * limit),
                )
                rows = cursor.fetchall()
                result_counts["books"] = rows[0][-1] if rows else 0
                books = [(*row[:7], round(float(row[7]), 1), *row[8:10]) for row in rows]
            if domain in ("all", "community"):
                community_match = "(LOCATE(LOWER(%s), LOWER(subject)) > 0 OR LOCATE(LOWER(%s), LOWER(message)) > 0)"
                if requested_page > 1:
                    cursor.execute(f"SELECT COUNT(*) FROM user_feedback WHERE {community_match}", (query, query))
                    total = cursor.fetchone()[0]
                    page = min(requested_page, max(1, (total + limit - 1) // limit))
                cursor.execute(
                    f"""
                    SELECT id, subject, COALESCE(like_count, 0), message, COUNT(*) OVER ()
                    FROM user_feedback
                    WHERE {community_match}
                    ORDER BY created_at DESC, id DESC LIMIT %s OFFSET %s
                    """,
                    (query, query, limit, (page - 1) * limit),
                )
                rows = cursor.fetchall()
                result_counts["community"] = rows[0][-1] if rows else 0
                suggestions = [row[:-1] for row in rows]
        finally:
            cursor.close()
    if domain != "all":
        total_pages = max(1, (result_counts.get(domain, 0) + limit - 1) // limit)
    return render_template("user/search.html", q=query, domain=domain, books=books,
                           subjects=subjects, suggestions=suggestions, result_counts=result_counts,
                           categories=categories, languages=languages, book_language=book_language,
                           book_category=book_category, book_sort=book_sort, page=page,
                           total_pages=total_pages, result_offset=(page - 1) * limit)


@app.get("/books/categories")
@limiter.limit(PUBLIC_RATELIMIT)
def book_categories():
    query = request.args.get("q", "").strip()
    if len(query) > 200:
        abort(400)
    cursor = mysql.connection.cursor()
    try:
        categories = _catalog_categories(cursor, query)
        browse_categories = _catalog_categories(cursor) if query else categories
    finally:
        cursor.close()
    return render_template("user/book_categories.html", categories=categories,
                           browse_categories=browse_categories, q=query)


@app.route("/books")
@limiter.limit(PUBLIC_RATELIMIT)
def all_books():
    ensure_default_categories()

    q = request.args.get("q", "").strip()
    category_slug = request.args.get("category", "").strip()
    sort = request.args.get("sort", "latest").strip()
    language = request.args.get("language", "").strip()
    min_rating = request.args.get("min_rating", 0, type=int)
    if not 1 <= min_rating <= 5:
        min_rating = 0
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 24
    is_recent_collection = request.args.get("collection") == "new"
    upload_period = ()
    if is_recent_collection:
        today = datetime.now(timezone.utc).date()
        upload_period = ((today - timedelta(days=29)).isoformat(),
                         (today + timedelta(days=1)).isoformat())

    # Input validation
    if len(q) > 200:
        abort(400)
    if len(category_slug) > 100:
        abort(400)
    if len(language) > 50:
        abort(400)

    cur = mysql.connection.cursor()
    try:
        # Resolve category slug -> level (invalid slug = sab books, 404 nahi)
        category_name = (
            slug_to_category_name(category_slug, cur) if category_slug else None
        )
        if category_name:
            category_slug = category_to_slug(category_name)
        else:
            category_slug = ""

        # --- Dynamic WHERE (parameterized, koi user input interpolation nahi) ---
        where_parts = ["d.approved = 1", "COALESCE(d.resource_type, 'pdf') = 'pdf'"]
        params = []
        if upload_period:
            where_parts.append("d.created_at >= %s AND d.created_at < %s")
            params.extend(upload_period)

        if q:
            match_clause, match_params = _catalog_text_filter(q)
            where_parts.append(match_clause)
            params.extend(match_params)

        if category_name:
            where_parts.append("c.level = %s")
            params.append(category_name)
        if language:
            where_parts.append("d.language = %s")
            params.append(language)
        if min_rating:
            where_parts.append("d.id IN (SELECT book_id FROM reviews GROUP BY book_id HAVING AVG(rating) >= %s)")
            params.append(min_rating)

        where_clause = " AND ".join(where_parts)

        sort, order_clause = _public_book_sort(sort)

        # --- Total count ---
        cur.execute(
            f"""
            SELECT COUNT(*)
            FROM documents d
            JOIN categories c ON d.category_id = c.id
            WHERE {where_clause}
            """,
            tuple(params),
        )
        total_books = cur.fetchone()[0]

        total_pages = max(1, (total_books + per_page - 1) // per_page)
        if page > total_pages:
            page = total_pages
        offset = (page - 1) * per_page

        # --- Books fetch ---
        cur.execute(
            f"""
            SELECT d.id, d.title, d.author, d.image_url, d.telegram_link,
                   COALESCE(d.download_count, 0) AS download_count,
                   COALESCE(d.view_count, 0) AS view_count,
                   c.level,
                   COALESCE(avg_r.avg_rating, 0) AS avg_rating,
                   d.slug, COALESCE(avg_r.rating_count, 0), d.language
            FROM documents d
            JOIN categories c ON d.category_id = c.id
            LEFT JOIN (
                SELECT book_id, AVG(rating) AS avg_rating, COUNT(rating) AS rating_count
                FROM reviews
                GROUP BY book_id
            ) avg_r ON d.id = avg_r.book_id
            WHERE {where_clause}
            ORDER BY {order_clause}
            LIMIT %s OFFSET %s
            """,
            tuple(params) + (per_page, offset),
        )
        rows = cur.fetchall()

        saved_ids = set()
        reader_id = session.get("user_id")
        if reader_id and rows:
            ids = tuple(row[0] for row in rows)
            placeholders = ", ".join(["%s"] * len(ids))
            cur.execute(f"SELECT book_id FROM favorites WHERE user_id = %s AND book_id IN ({placeholders})",
                        (reader_id, *ids))
            saved_ids = {book_id for (book_id,) in cur.fetchall()}

        all_categories = _catalog_categories(cur, upload_period=upload_period)
        registered_accounts = None
        if not is_recent_collection:
            cur.execute("SELECT COUNT(*) FROM users")
            registered_accounts = cur.fetchone()[0]
        cur.execute(f"""
            SELECT DISTINCT d.language FROM documents d
            WHERE d.approved = 1 AND COALESCE(d.resource_type, 'pdf') = 'pdf'
                AND d.language IS NOT NULL AND TRIM(d.language) <> ''
                {"AND d.created_at >= %s AND d.created_at < %s" if upload_period else ""}
            ORDER BY d.language
        """, upload_period)
        languages = [label for (label,) in cur.fetchall()]
    finally:
        cur.close()

    books = [
        {
            "id": r[0],
            "title": r[1],
            "author": r[2],
            "image_url": r[3],
            "link": r[4],
            "download_count": r[5] or 0,
            "view_count": r[6] or 0,
            "level": r[7],
            "avg_rating": round(float(r[8]), 1) if r[8] else 0,
            "slug": r[9],
            "rating_count": r[10],
            "language": r[11],
            "is_favorite": r[0] in saved_ids,
        }
        for r in rows
    ]

    books_jsonld = [
        {
            "@type": "ListItem",
            "position": i,
            "url": f"{request.host_url}book/{b.get('slug') or b['id']}/{b['id']}",
            "name": b["title"].replace("_", " "),
        }
        for i, b in enumerate(books, 1)
    ]

    return render_template(
        "user/books.html",
        books=books,
        total_books=total_books,
        first_result=offset + 1 if books else 0,
        last_result=offset + len(books) if books else 0,
        registered_accounts=registered_accounts,
        recorded_downloads=sum(category["download_count"] for category in all_categories),
        page=page,
        total_pages=total_pages,
        q=q,
        category_slug=category_slug,
        category_name=category_name or "",
        sort=sort,
        language=language,
        min_rating=min_rating,
        languages=languages,
        is_recent_collection=is_recent_collection,
        all_categories=all_categories,
        books_jsonld={
            "@context": "https://schema.org",
            "@type": "ItemList",
            "itemListElement": books_jsonld,
        },
    )


# ================== LEARNING HUB MODULES PYTHON (Category + Module Pages) ==================
@app.route("/learn/<slug>/<module>")
def category_module(slug, module):
    from database_resilience import SUBJECTS

    category = SUBJECTS.get(slug)
    if category is None:
        cur = mysql.connection.cursor()
        try:
            category = slug_to_category_name(slug, cur)
        finally:
            cur.close()

    if not category:
        abort(404)

    module_info = next(
        (m for m in GENERIC_MODULES + IELTS_MODULES if m["slug"] == module),
        None,
    )
    if not module_info:
        abort(404)
    folder = category_to_slug(category)
    lessons = None
    writing_practice = None
    task2_practice = None
    practice_items = None
    practice_projects = None
    task1_visuals = None
    task1_structures = None
    band_guide = None
    mistakes = None
    tips = None
    practice = None
    practice_quizzes = None
    debugging_challenges = None
    capstone = None

    if slug == "python" and module == "beginner":
        lessons = PYTHON_BEGINNER_LESSONS
    if slug == "python" and module == "intermediate":
        lessons = PYTHON_INTERMEDIATE_LESSONS
    if slug == "python" and module == "advanced":
        lessons = PYTHON_ADVANCED_LESSONS
    if slug == "python" and module == "practice":
        practice_items = PYTHON_PRACTICE
        practice_projects = PYTHON_PROJECTS
    if slug == "javascript" and module == "beginner":
        lessons = JAVASCRIPT_BEGINNER_LESSONS
    if slug == "javascript" and module == "intermediate":
        lessons = JAVASCRIPT_INTERMEDIATE_LESSONS
    if slug == "javascript" and module == "advanced":
        lessons = JAVASCRIPT_ADVANCED_LESSONS
    if slug == "javascript" and module == "practice":
        practice_items = JAVASCRIPT_PRACTICE
        practice_projects = None
    if slug == "java" and module == "beginner":
        lessons = JAVA_BEGINNER_LESSONS
    if slug == "java" and module == "intermediate":
        lessons = JAVA_INTERMEDIATE_LESSONS
    if slug == "java" and module == "advanced":
        lessons = JAVA_ADVANCED_LESSONS
    if slug == "java" and module == "practice":
        practice_items = JAVA_PRACTICE
        practice_projects = None
    if slug == "c-c" and module == "beginner":
        lessons = C_BEGINNER_LESSONS + CPP_BEGINNER_LESSONS
    if slug == "c-c" and module == "intermediate":
        lessons = C_INTERMEDIATE_LESSONS + CPP_INTERMEDIATE_LESSONS
    if slug == "c-c" and module == "advanced":
        lessons = C_CPP_ADVANCED_LESSONS
    if slug == "c-c" and module == "practice":
        practice_items = C_CPP_PRACTICE
        practice_projects = None
    if slug == "web-development" and module == "beginner":
        lessons = WEB_DEV_BEGINNER_LESSONS
    if slug == "web-development" and module == "intermediate":
        lessons = WEB_DEV_INTERMEDIATE_LESSONS
    if slug == "web-development" and module == "advanced":
        lessons = WEB_DEV_ADVANCED_LESSONS
    if slug == "web-development" and module == "practice":
        practice_items = WEB_DEV_PRACTICE
        practice_projects = None
    if slug == "data-science" and module == "beginner":
        lessons = DATA_SCIENCE_BEGINNER_LESSONS
    if slug == "data-science" and module == "intermediate":
        lessons = DATA_SCIENCE_INTERMEDIATE_LESSONS
    if slug == "data-science" and module == "advanced":
        lessons = DATA_SCIENCE_ADVANCED_LESSONS
    if slug == "data-science" and module == "practice":
        practice_items = DATA_SCIENCE_PRACTICE
        practice_projects = None
    if slug == "machine-learning" and module == "beginner":
        lessons = ML_BEGINNER_LESSONS
    if slug == "machine-learning" and module == "intermediate":
        lessons = ML_INTERMEDIATE_LESSONS
    if slug == "machine-learning" and module == "advanced":
        lessons = ML_ADVANCED_LESSONS
    if slug == "machine-learning" and module == "practice":
        practice_items = ML_PRACTICE
        practice_projects = None
    if slug == "algorithms" and module == "beginner":
        lessons = ALGORITHMS_BEGINNER_LESSONS
    if slug == "algorithms" and module == "intermediate":
        lessons = ALGORITHMS_INTERMEDIATE_LESSONS
    if slug == "algorithms" and module == "advanced":
        lessons = ALGORITHMS_ADVANCED_LESSONS
    if slug == "algorithms" and module == "practice":
        practice_items = ALGORITHMS_PRACTICE
        practice_projects = None
    if slug == "databases" and module == "beginner":
        lessons = DATABASES_BEGINNER_LESSONS
    if slug == "databases" and module == "intermediate":
        lessons = DATABASES_INTERMEDIATE_LESSONS
    if slug == "databases" and module == "advanced":
        lessons = DATABASES_ADVANCED_LESSONS
    if slug == "databases" and module == "practice":
        practice_items = DATABASES_PRACTICE
        practice_projects = None
    if slug == "cyber-security" and module == "beginner":
        lessons = CYBERSECURITY_BEGINNER_LESSONS
    if slug == "cyber-security" and module == "intermediate":
        lessons = CYBERSECURITY_INTERMEDIATE_LESSONS
    if slug == "cyber-security" and module == "advanced":
        lessons = CYBERSECURITY_ADVANCED_LESSONS
    if slug == "cyber-security" and module == "practice":
        practice_items = CYBERSECURITY_PRACTICE
        practice_projects = None
    if slug == "ielts" and module == "listening":
        lessons = IELTS_LISTENING_LESSONS
    if slug == "ielts" and module == "reading":
        lessons = IELTS_READING_LESSONS
    if slug == "ielts" and module == "writing":
        lessons = IELTS_WRITING_LESSONS
        writing_practice = IELTS_WRITING_PRACTICE
        task2_practice = IELTS_TASK2_PRACTICE
    if slug == "ielts" and module == "speaking":
        lessons = IELTS_SPEAKING_LESSONS
        band_guide = IELTS_SPEAKING_BAND_GUIDE
        mistakes = IELTS_SPEAKING_MISTAKES
        tips = IELTS_SPEAKING_TIPS
        practice = IELTS_SPEAKING_PRACTICE
    if slug == "mobile-apps" and module == "beginner":
        lessons = MOBILE_APPS_BEGINNER_LESSONS
    if slug == "mobile-apps" and module == "intermediate":
        lessons = MOBILE_APPS_INTERMEDIATE_LESSONS
    if slug == "mobile-apps" and module == "advanced":
        lessons = MOBILE_APPS_ADVANCED_LESSONS
    if slug == "mobile-apps" and module == "practice":
        practice_items = MOBILE_APPS_PRACTICE_CHALLENGES
        practice_projects = MOBILE_APPS_PRACTICE_PROJECTS
        capstone = MOBILE_APPS_CAPSTONE
    from learning_tracks import TRACKS, build_track

    track = build_track(slug, module, category) if slug in TRACKS else None
    if track and module != "practice":
        lessons = track["lessons"]
    if track and module == "practice":
        practice_items = track["practice_items"]
    try:
        return render_template(
            f"user/{folder}/{module}.html",
            category=category,
            category_slug=slug,
            lessons=lessons,
            writing_practice=writing_practice,
            practice_items=practice_items,
            practice_projects=practice_projects,
            task1_structures=task1_structures,
            task2_practice=task2_practice,
            band_guide=band_guide,
            mistakes=mistakes,
            tips=tips,
            practice=practice,
            info=module_info,
            practice_quizzes=practice_quizzes,
            debugging_challenges=debugging_challenges,
            capstone=capstone,
            track=track,
        )
    except TemplateNotFound:
        UNIVERSAL = {"beginner", "intermediate", "advanced", "practice"}
        if module in UNIVERSAL:
            fallback_track = track or build_track(slug, module, category)
            return render_template(
                f"user/learn_universal/{module}.html",
                category=category,
                category_slug=slug,
                info=module_info,
                track=fallback_track,
                lessons=fallback_track["lessons"],
                practice_items=fallback_track["practice_items"] if module == "practice" else None,
            )
        raise


# ================== PRACTICE CHALLENGE API ==================
@app.route("/api/practice/challenges")
def practice_challenges_api():
    level = request.args.get("level", "beginner")
    topic = request.args.get("topic", "")
    challenge_type = request.args.get("type", "")

    filtered = [
        item
        for item in PYTHON_PRACTICE
        if item["level"] == level
        and (not topic or item["topic"].lower() == topic.lower())
        and (not challenge_type or item["type"] == challenge_type)
    ]

    # Return safe data only — answer/solution included for client-side checking
    return jsonify(
        {
            "count": len(filtered),
            "challenges": filtered,
        }
    )


@app.route("/api/practice/next")
def practice_next_challenge():
    level = request.args.get("level", "beginner")
    topic = request.args.get("topic", "")
    exclude_id = request.args.get("exclude", "")

    candidates = [
        item
        for item in PYTHON_PRACTICE
        if item["level"] == level
        and (not topic or item["topic"].lower() == topic.lower())
        and item["id"] != exclude_id
    ]

    if not candidates:
        return jsonify({"challenge": None})

    next_item = random.choice(candidates)
    return jsonify({"challenge": next_item})


# ------IELTS PAGE ROUTE------
@app.route("/ielts")
def ielts_page():
    return redirect(url_for("learning_hub", category_slug="ielts"), code=301)


# -----IELTS MODULE ROUTE-----
@app.route("/ielts/<module>")
def ielts_module(module):
    return redirect(url_for("category_module", slug="ielts", module=module), code=301)


# ================== BOOK DETAIL ==================
def supported_book_pdf(reference):
    key = extract_r2_key(reference)
    return bool(key and key.lower().endswith(".pdf")
                and key.startswith(("docodive/private/uploads/", "docodive/uploads/", "uploads/"))
                and book_asset_bucket(key))


@app.route("/book/<int:book_id>")
@app.route("/book/<slug>/<int:book_id>")
def book_detail(book_id, slug=None):
    from book_pdf_metadata import CONFIG as metadata_config, read_metadata
    from flask import current_app

    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT d.id, d.title, c.level, d.telegram_link, d.author, d.description,
               d.image_url, d.language, d.category_id,
               d.resource_type, d.external_url, d.slug, d.icon_name, d.created_at, d.approved_at,
               COALESCE(d.view_count,0)
        FROM documents d JOIN categories c ON d.category_id = c.id
        WHERE d.id = %s AND d.approved = 1 AND COALESCE(d.status,'approved')='approved'
        """,
        (book_id,),
    )
    book = cur.fetchone()

    if not book:
        cur.close()
        abort(404)

    # ========== SLUG + PREFIX REDIRECT LOGIC ==========
    _db_slug_raw = book[11] or ""
    # Corrupt-slug guard: reject control chars, spaces, or absurd length.
    if (
        not _db_slug_raw
        or re.search(r"[\x00-\x1f\x7f]", _db_slug_raw)
        or " " in _db_slug_raw
        or len(_db_slug_raw) > 200
    ):
        db_slug = str(book_id)
    else:
        db_slug = _db_slug_raw
    rtype = book[9] or "pdf"
    expected_prefix = "book"
    current_prefix = request.path.split("/")[1]

    if slug != db_slug or current_prefix != expected_prefix:
        cur.close()
        return redirect(f"/{expected_prefix}/{db_slug}/{book_id}", code=301)
    # ==================================================

    # Increment view count
    cur.execute(
        "UPDATE documents SET view_count = view_count + 1 WHERE id = %s", (book_id,)
    )
    mysql.connection.commit()

    # Fetch reviews
    cur.execute(
        """
        SELECT u.username, r.rating, r.comment, r.created_at, u.id, r.id,
               u.avatar_url, u.first_name, u.last_name
        FROM reviews r JOIN users u ON r.user_id = u.id
        WHERE r.book_id = %s ORDER BY r.created_at DESC
        """,
        (book_id,),
    )
    reviews_raw = cur.fetchall()

    # Is this resource favorited by current user?
    is_favorite = False
    if session.get("user_id"):
        cur.execute(
            "SELECT id FROM favorites WHERE user_id = %s AND book_id = %s",
            (session["user_id"], book_id),
        )
        is_favorite = cur.fetchone() is not None

    cur.close()

    reviews = []
    for r in reviews_raw:
        display_name = ((r[7] or "") + " " + (r[8] or "")).strip() or r[0]
        reviews.append(
            {
                "id": r[5],
                "username": r[0],
                "rating": r[1],
                "comment": r[2],
                "created_at": r[3],
                "user_id": r[4],
                "is_official": is_official_user(r[4]),
                "avatar": r[6],
                "display_name": display_name,
            }
        )

    lazy_trickle(book_id)

    cur = mysql.connection.cursor()
    try:
        related_books = related_pdf_books(cur, book[8], book_id, book[4], book[7], supported_book_pdf)
        metadata = read_metadata(cur, book_id, book[3], public=True) if current_app.config.get(metadata_config) else {}
    finally:
        cur.close()

    # PDF-only flow (resource branch removed)
    book_data = {
        **metadata,
        "id": book[0],
        "title": book[1],
        "level": book[2],
        "author": book[4],
        "description": book[5],
        "image_url": book[6],
        "language": book[7],
        "slug": book[11],
        "added_date": str(book[13])[:10] if book[13] else None,
        "approved_date": str(book[14])[:10] if book[14] else None,
        "file_format": "PDF" if rtype == "pdf" and supported_book_pdf(book[3]) else None,
        "view_count": book[15] + 1,
    }
    return render_template(
        "user/book_detail.html",
        book=book_data,
        reviews=reviews,
        related_books=related_books,
        is_favorite=is_favorite,
    )


@app.route("/book/<slug>/<int:book_id>/qr")
@app.route("/book/<int:book_id>/qr")
def book_qr(book_id, slug=None):
    """Generate QR code PNG for a book/resource URL."""
    import qrcode
    from io import BytesIO

    # Resolve slug (fallback to id)
    cur = mysql.connection.cursor()
    cur.execute("SELECT slug FROM documents WHERE id = %s AND approved = 1", (book_id,))
    row = cur.fetchone()
    cur.close()
    if not row:
        abort(404)
    db_slug = row[0] or str(book_id)
    qr_url = f"{request.host_url.rstrip(chr(47))}/book/{db_slug}/{book_id}"

    img = qrcode.make(qr_url)
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


@app.route("/api/book/<int:book_id>/counts")
def book_counts(book_id):
    """Live download/view counts for a book."""
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "SELECT COALESCE(download_count, 0), COALESCE(view_count, 0) "
            "FROM documents WHERE id = %s AND approved = 1",
            (book_id,),
        )
        row = cur.fetchone()
    finally:
        cur.close()
    if not row:
        return jsonify({"download_count": 0, "view_count": 0}), 404
    return jsonify({"download_count": row[0], "view_count": row[1]})


# ================== SEARCH AUTOCOMPLETE ==================
@app.route("/api/search/suggest")
def search_suggest():
    q = request.args.get("q", "").strip()
    if len(q) < 1:
        return jsonify([])
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT d.id, d.title, d.author, c.level, d.image_url,
               d.description,
               COALESCE(d.download_count, 0) as download_count,
               COALESCE(d.view_count, 0) as view_count
        FROM documents d
        JOIN categories c ON d.category_id = c.id
        WHERE (d.title LIKE %s OR d.author LIKE %s) AND d.approved = 1
          AND COALESCE(d.status, 'approved') = 'approved'
        ORDER BY d.title
        LIMIT 12
    """,
        (f"%{q}%", f"%{q}%"),
    )
    results = cur.fetchall()
    cur.close()
    return jsonify(
        [
            {
                "id": r[0],
                "title": r[1],
                "author": r[2],
                "level": r[3],
                "image_url": r[4],
                "description": r[5] or "",
                "download_count": r[6] or 0,
                "view_count": r[7] or 0,
            }
            for r in results
        ]
    )


# ================== API: BOOK DETAIL FOR MODAL ==================
def _preview_reviews(cur, book_id):
    from team_workspace import public_badge_kinds

    cur.execute(
        "SELECT u.username,r.rating,r.comment,r.created_at,u.id FROM reviews r "
        "JOIN users u ON r.user_id=u.id WHERE r.book_id=%s "
        "ORDER BY r.created_at DESC,r.id DESC LIMIT 3", (book_id,),
    )
    rows = cur.fetchall()
    badges = public_badge_kinds(row[4] for row in rows)
    return [dict(username=name, rating=rating, comment=comment, created_at=str(created),
                 staff_badge=badges.get(str(uid))) for name, rating, comment, created, uid in rows]


@app.route("/api/book/<int:book_id>/reviews")
def api_book_preview_reviews(book_id):
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT id FROM documents WHERE id=%s AND approved=1", (book_id,))
        if not cur.fetchone():
            return jsonify(error="Book not found"), 404
        return jsonify(reviews=_preview_reviews(cur, book_id))
    finally:
        cur.close()


@app.route("/api/book/<int:book_id>")
def api_book_detail(book_id):
    from book_pdf_metadata import CONFIG as metadata_config, read_metadata
    from flask import current_app

    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT d.id, d.title, c.level, d.telegram_link, d.author, d.description, d.image_url, d.language, d.slug,
               d.created_at, d.approved_at, d.resource_type
        FROM documents d JOIN categories c ON d.category_id = c.id
        WHERE d.id = %s AND d.approved = 1 AND COALESCE(d.status,'approved')='approved'
    """,
        (book_id,),
    )
    book = cur.fetchone()

    if not book:
        cur.close()
        return jsonify({"error": "Book not found"}), 404

    cur.execute(
        "UPDATE documents SET view_count = view_count + 1 WHERE id = %s", (book_id,)
    )
    mysql.connection.commit()

    cur.execute("SELECT COUNT(*),AVG(rating) FROM reviews WHERE book_id=%s", (book_id,))
    review_count, average_rating = cur.fetchone() or (0, None)
    reviews = _preview_reviews(cur, book_id)

    is_fav = False
    if "user_id" in session:
        cur.execute(
            "SELECT id FROM favorites WHERE user_id = %s AND book_id = %s",
            (session["user_id"], book_id),
        )
        is_fav = cur.fetchone() is not None
    try:
        metadata = read_metadata(cur, book_id, book[3], public=True) if current_app.config.get(metadata_config) else {}
    finally:
        cur.close()

    lazy_trickle(book_id)

    book_data = {
        **metadata,
        "id": book[0],
        "title": book[1],
        "level": book[2],
        "link": url_for("download_book", book_id=book[0], slug=book[8]),
        "author": book[4],
        "description": book[5],
        "image_url": book[6],
        "language": book[7],
        "slug": book[8],
        "added_date": str(book[9])[:10] if book[9] else None,
        "approved_date": str(book[10])[:10] if book[10] else None,
        "file_format": "PDF" if (book[11] or "pdf") == "pdf" and supported_book_pdf(book[3]) else None,
        "review_count": review_count,
        "average_rating": round(float(average_rating), 1) if average_rating is not None else None,
        "reviews": reviews,
        "is_favorite": is_fav,
        "is_logged_in": "user_id" in session,
    }
    return jsonify(book_data)


# ================== USER ACCOUNTS ==================
def _signup_username_allowed(username):
    return (bool(re.fullmatch(r"[a-z][a-z0-9]{2,19}", username))
            and not _contains_reserved_word(username)
            and not _username_quality_issue(username))


def _signup_welcome_message(first_name, username):
    from email_design import build_reader_welcome_email
    from newsletter_presentation import newsletter_site_base

    origin = newsletter_site_base(app.config.get("PUBLIC_SITE_URL"))
    return build_reader_welcome_email(
        first_name, username, origin + url_for("all_books"),
        origin + url_for("learning_directory"),
        origin + url_for("user_profile", username=username),
    )


def _signup_response(step, *, result=None, error=None, status=200, redirect_to=None):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        payload = {"success": error is None, "step": step, **(result or {})}
        if error:
            payload["error"] = error
        if redirect_to:
            payload["redirect"] = redirect_to
        response = jsonify(payload)
        response.status_code = status
    elif redirect_to:
        if error:
            flash(error, "danger")
        response = redirect(redirect_to, code=303)
    else:
        response = app.make_response((render_template(
            "user/auth.html", mode=step, error=error, signup=result or {}
        ), status))
    response.headers["Cache-Control"] = "no-store"
    return response


def _signup_recover(service, binding, error):
    if error.status == 410:
        session.pop("pending_signup", None)
        return _signup_response("signup", error=str(error), status=410,
                                redirect_to=url_for("user_signup"))
    pending = service.status(binding)
    if not pending:
        session.pop("pending_signup", None)
        return _signup_response("signup", error=str(error), status=error.status)
    return _signup_response("verify", result=pending, error=str(error), status=error.status)


def _signup_delivered(result):
    if result["sent"]:
        return _signup_response("verify", result=result, redirect_to=url_for("user_signup_verify"))
    return _signup_response(
        "verify", result=result, error="We could not send your code. Use Resend code to try again.",
        status=503,
    )


def _begin_reader_session(uid, username, email, password_hash, *, avatar=None,
                          display_name=None):
    version = app.extensions["account_lifecycle"].on_login(uid, password_hash=password_hash)
    session.pop("reader_is_official", None)
    session.pop("pending_signup", None)
    session["_csrf_token"] = secrets.token_hex(32)
    session.permanent = True
    session.update(user_id=uid, user_name=username,
                   user_display_name=display_name or username, email=email,
                   avatar_url=avatar, account_version=version)


@app.route("/user/signup", methods=["GET", "POST"])
@limiter.limit(USER_ACTION_RATELIMIT)
def user_signup():
    if session.get("user_id"):
        return _signup_response("complete", redirect_to=url_for("home"))
    service = app.extensions["reader_signup"]
    binding = session.get("pending_signup")
    if request.method == "GET":
        if binding and service.status(binding):
            return _signup_response("verify", redirect_to=url_for("user_signup_verify"))
        session.pop("pending_signup", None)
        return _signup_response("signup")

    email = request.form.get("email", "").strip().lower()
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    if not 1 <= len(first_name) <= 50 or not 1 <= len(last_name) <= 50:
        return _signup_response("signup", error="Enter a first and last name up to 50 characters.", status=400)
    if len(email) > 254 or not is_valid_email(email):
        return _signup_response("signup", error="Enter a valid email address.", status=400)
    if not binding:
        binding = session["pending_signup"] = secrets.token_urlsafe(32)
    from studio_auth import AuthError
    try:
        result = service.start(binding, email, first_name, last_name,
                               request.form.get("password", ""), request.remote_addr or "unknown")
    except AuthError as error:
        return _signup_recover(service, binding, error)
    return _signup_delivered(result)


@app.route("/user/signup/verify", methods=["GET", "POST"])
@limiter.limit(USER_ACTION_RATELIMIT)
def user_signup_verify():
    if session.get("user_id"):
        return _signup_response("complete", redirect_to=url_for("home"))
    service = app.extensions["reader_signup"]
    binding = session.get("pending_signup")
    from studio_auth import AuthError
    if request.method == "GET":
        result = service.status(binding)
        if result:
            return _signup_response("verify", result=result)
        return _signup_recover(service, binding, AuthError(
            "Your signup session expired. Please start again.", 410))
    try:
        account = service.verify(binding, request.form.get("code", "").strip(),
                                 request.remote_addr or "unknown")
    except AuthError as error:
        if error.status == 409 and not service.status(binding):
            session.pop("pending_signup", None)
            return _signup_response("login", error=str(error), status=409,
                                    redirect_to=url_for("user_login"))
        return _signup_recover(service, binding, error)
    try:
        _begin_reader_session(account["id"], account["username"], account["email"],
                              account["password_hash"],
                              display_name=f'{account["first_name"]} {account["last_name"]}')
    except AuthError:
        session.pop("pending_signup", None)
        return _signup_response("login", error="Your account is ready. Sign in to open your profile.",
                                status=409, redirect_to=url_for("user_login"))
    flash("Email verified. Welcome to DocoDive!", "success")
    return _signup_response("complete", redirect_to=url_for("user_profile", username=account["username"]))


@app.post("/user/signup/resend")
@limiter.limit(USER_ACTION_RATELIMIT)
def user_signup_resend():
    if session.get("user_id"):
        return _signup_response("complete", redirect_to=url_for("home"))
    service = app.extensions["reader_signup"]
    binding = session.get("pending_signup")
    from studio_auth import AuthError
    try:
        result = service.resend(binding, request.remote_addr or "unknown")
    except AuthError as error:
        return _signup_recover(service, binding, error)
    return _signup_delivered(result)


@app.post("/user/signup/change-email")
@limiter.limit(USER_ACTION_RATELIMIT)
def user_signup_change_email():
    service = app.extensions["reader_signup"]
    service.cancel(session.get("pending_signup"))
    session.pop("pending_signup", None)
    return _signup_response("signup", redirect_to=url_for("user_signup"))


@app.route("/user/login", methods=["GET", "POST"])
@limiter.limit(USER_ACTION_RATELIMIT)
def user_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        # ==== Exponential backoff check ====
        client_ip = (
            request.headers.get("X-Forwarded-For", request.remote_addr or "unknown")
            .split(",")[0]
            .strip()
        )
        blocked, wait_sec = check_login_backoff(client_ip, email)
        if blocked:
            msg = f"Too many failed attempts. Try again in {wait_sec} seconds."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 429
            flash(msg, "danger")
            return redirect(url_for("user_login"))
        # ==== End backoff check ====

        is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT id, username, password, verified, verification_token, first_name, last_name, avatar_url FROM users WHERE email = %s",
            (email,),
        )
        user = cur.fetchone()
        cur.close()

        if not user or not check_password_hash(user[2], password):
            record_login_failure(client_ip, email)
            app.logger.info("Reader sign-in rejected.")
            msg = "The email or password is incorrect. Check your details and try again."
            if is_ajax:
                return jsonify({"error": msg}), 401
            return render_template("user/auth.html", mode="login", error=msg), 401

        if not user[3]:
            new_token = secrets.token_urlsafe(32)
            cur = mysql.connection.cursor()
            cur.execute(
                "UPDATE users SET verification_token = %s WHERE id = %s",
                (new_token, user[0]),
            )
            mysql.connection.commit()
            cur.close()
            verify_link = url_for("verify_email", token=new_token, _external=True)
            html_body = make_verification_email(user[1], verify_link)
            try:
                send_email_notification(
                    "Verify your email - DocoDive",
                    email,
                    f"Hi {user[1]}, confirm your DocoDive email address: {verify_link}",
                    html_body=html_body,
                )
            except Exception:
                pass
            msg = "A new verification email has been sent. Please check your inbox."
            if is_ajax:
                return jsonify({"error": msg}), 403
            return render_template("user/auth.html", mode="login", error=msg)

        # ==== Success: clear backoff + set session ====
        clear_login_backoff(client_ip, email)
        _begin_reader_session(user[0], user[1], email, user[2], avatar=user[7])

        # Streak updates DB-dependent hain — DB down ho tab bhi login success rahe.
        try:
            if not is_official_user(user[0]):
                today = datetime.utcnow().date()
                cur = mysql.connection.cursor()
                cur.execute(
                    "SELECT last_login_date, streak_count, longest_streak FROM user_streaks WHERE user_id = %s",
                    (user[0],),
                )
                streak_row = cur.fetchone()
                if streak_row:
                    last_date, streak_cnt, long_streak = streak_row
                    if last_date == today - timedelta(days=1):
                        streak_cnt += 1
                        award_points(user[0], 1, action="daily_login")
                    else:
                        streak_cnt = 1
                    long_streak = max(long_streak, streak_cnt)
                    cur.execute(
                        "UPDATE user_streaks SET last_login_date=%s, streak_count=%s, longest_streak=%s WHERE user_id=%s",
                        (today, streak_cnt, long_streak, user[0]),
                    )
                else:
                    cur.execute(
                        "INSERT INTO user_streaks (user_id, last_login_date, streak_count, longest_streak) VALUES (%s, %s, 1, 1)",
                        (user[0], today),
                    )
                    award_points(user[0], 1, action="daily_login")
                mysql.connection.commit()
                cur.close()
        except Exception:
            app.logger.warning("Streak update skipped due to DB error during login.")

        if is_ajax:
            return jsonify({"success": True, "redirect": url_for("home")})
        return redirect(url_for("home"))

    return render_template("user/auth.html", mode="login")


@app.route("/verify/<token>")
def verify_email(token):
    with app.extensions["account_store"].transaction() as cur:
        cur.execute(
            "SELECT id,email,username,first_name FROM users WHERE verification_token=%s "
            "AND verified=0 FOR UPDATE", (token,),
        )
        user = cur.fetchone()
        if user:
            uid, email, username, first_name = user
            cur.execute("UPDATE users SET verified=1,verification_token=NULL WHERE id=%s", (uid,))
            message = _signup_welcome_message(first_name or username, username)
            app.extensions["account_lifecycle"].enqueue_message(
                cur, f"welcome:{uid}", uid, email, message["subject"], message["text"], message["html"]
            )
            cur.execute(
                "UPDATE lifecycle_mail SET subject=%s,body=%s,html=%s "
                "WHERE event_key=%s AND sent_at IS NULL",
                (message["subject"], message["text"], message["html"], f"welcome:{uid}"),
            )
    if user:
        flash("Email verified!", "success")
    else:
        flash("Invalid or expired verification link.", "danger")
    return redirect(url_for("home"))


@app.route("/user/logout")
def user_logout():
    for key in ("user_id", "user_name", "user_display_name", "avatar_url", "email", "reader_is_official"):
        session.pop(key, None)
    return redirect(url_for("home"))


# ================== FAVORITES & HISTORY ==================
def reader_library_records(history=False):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("user_login"))

    query = request.args.get("q", "").strip()
    if len(query) > 200:
        abort(400)
    sort = request.args.get("sort", "original")
    if sort not in ("original", "az", "za"):
        sort = "original"
    page = max(1, request.args.get("page", 1, type=int))
    page_size = 24
    table = "download_history" if history else "favorites"
    timestamp = "s.downloaded_at" if history else "NULL"
    newest = "s.downloaded_at DESC, d.id DESC" if history else "d.id DESC"
    order = {"original": newest, "az": f"d.title ASC, {newest}", "za": f"d.title DESC, {newest}"}[sort]
    published = f"""
        FROM {table} s JOIN documents d ON s.book_id = d.id JOIN categories c ON d.category_id = c.id
        WHERE s.user_id = %s AND d.approved = 1 AND COALESCE(d.status, 'approved') = 'approved'
          AND COALESCE(d.resource_type, 'pdf') = 'pdf'
          AND (%s = '' OR LOCATE(LOWER(%s), LOWER(d.title)) > 0
                        OR LOCATE(LOWER(%s), LOWER(d.author)) > 0)
    """
    bindings = (user_id, query, query, query)
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT COUNT(*) " + published, bindings)
        total = cur.fetchone()[0]
        pages = max(1, (total + page_size - 1) // page_size)
        page = min(page, pages)
        cur.execute(
            f"""SELECT d.id, d.title, c.level, d.author, d.image_url, d.language, d.slug, {timestamp}
                {published} ORDER BY {order} LIMIT %s OFFSET %s""",
            (*bindings, page_size, (page - 1) * page_size),
        )
        books = [
            dict(id=book_id, title=title, level=level, author=author, image_url=cover, language=language,
                 slug=slug, downloaded_at=str(when or ''))
            for book_id, title, level, author, cover, language, slug, when in cur.fetchall()
        ]
    finally:
        cur.close()
    template = "user/user_history.html" if history else "user/user_favorites.html"
    return render_template(template, pdfs=books, library_query=query, library_sort=sort,
                           library_total=total, library_page=page, library_pages=pages)


@app.route("/user/favorites")
def user_favorites():
    return reader_library_records()


@app.route("/user/favorite/<int:book_id>", methods=["POST"])
def toggle_favorite(book_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    user_id = session["user_id"]
    desired = request.form.get("favorite")
    if desired not in (None, "true", "false"):
        return jsonify(error="Invalid favorite state"), 400

    connection = mysql.connection
    cur = connection.cursor()
    try:
        connection.start_transaction()
        # Serialize changes for this reader even when no favorite row exists yet.
        cur.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (user_id,))
        if not cur.fetchone():
            connection.rollback()
            return jsonify(error="Login required"), 401
        cur.execute(
            "SELECT 1 FROM favorites WHERE user_id = %s AND book_id = %s LIMIT 1",
            (user_id, book_id),
        )
        saved = bool(cur.fetchone())
        target = not saved if desired is None else desired == "true"
        if target and not saved:
            cur.execute("SELECT id FROM documents WHERE id = %s AND approved = 1", (book_id,))
            if not cur.fetchone():
                connection.rollback()
                return jsonify(error="Book unavailable"), 404
            cur.execute("INSERT INTO favorites (user_id, book_id) VALUES (%s, %s)", (user_id, book_id))
            award_points(user_id, 1, book_id, action="favorite")
        elif saved and not target:
            cur.execute("DELETE FROM favorites WHERE user_id = %s AND book_id = %s", (user_id, book_id))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cur.close()
    return jsonify(success=True, favorite=target)


@app.route("/user/history")
def user_history():
    return reader_library_records(history=True)


# ================== DOWNLOAD TRACKING ==================
@app.route("/api/download/<int:book_id>", methods=["POST"])
def track_download_route(book_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401

    # Older clients can still call this endpoint. Only PDF delivery can record
    # a download initiation after the storage request succeeds.
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT id FROM documents WHERE id = %s AND approved = 1", (book_id,))
        if not cur.fetchone():
            return jsonify({"error": "Book not found"}), 404
    finally:
        cur.close()
    return jsonify({"success": True, "recorded": False})


# ================== REVIEWS ==================
@app.route("/api/reviews", methods=["POST"])
@app.route("/book/<int:book_id>/review", methods=["POST"])
@app.route("/book/<slug>/<int:book_id>/review", methods=["POST"])
@limiter.limit(AUTH_RATELIMIT)
def add_review(book_id=None, slug=None):
    from public_presentation import PUBLIC_REVIEW_BOOK

    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    rating = request.form.get("rating", type=int)
    comment = request.form.get("comment", "").strip()
    if not comment and book_id is None:
        return jsonify({"error": "Write a review before posting"}), 400
    if len(comment) > 5000:
        return jsonify({"error": "Review must be at most 5,000 characters"}), 400
    if not rating or rating < 1 or rating > 5:
        return jsonify({"error": "Invalid rating"}), 400
    if book_id is None:
        selected_book = request.form.get("book_id", "").strip()
        if selected_book:
            if (not re.fullmatch(r"[0-9]{1,20}", selected_book)
                    or not 0 < int(selected_book) <= 18446744073709551615):
                return jsonify({"error": "Invalid book selection"}), 400
            book_id = int(selected_book)
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    book_title = None
    if book_id is not None:
        cur.execute(f"SELECT d.id, d.title FROM documents d WHERE d.id=%s AND {PUBLIC_REVIEW_BOOK}",
                    (book_id,))
        book = cur.fetchone()
        if not book:
            cur.close()
            return jsonify({"error": "Book not found"}), 404
        book_title = book[1]
    cur.execute(
        "INSERT INTO reviews (user_id, book_id, rating, comment) VALUES (%s, %s, %s, %s)",
        (user_id, book_id, rating, comment),
    )
    mysql.connection.commit()
    cur.close()
    award_points(user_id, 5, book_id, action="review")
    return jsonify({"success": True, "book_title": book_title})


# -------------------- PROTECTED DOWNLOAD & READ ONLINE --------------------
def _pdf_error_response(status_code=503):
    if status_code == 416:
        return Response(status=416, headers={"Cache-Control": "private, no-store"})
    return render_template("user/pdf_unavailable.html", pdf_error_code=str(status_code)), status_code


def _pdf_filename(title, book_id):
    name = re.sub(r"[\x00-\x1f\x7f/\\]+", "_", str(title or "")).strip(" .")[:150]
    name = name or f"book-{book_id}"
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    return name, secure_filename(name) or f"book-{book_id}.pdf"


@app.get("/book-cover/<int:book_id>/<filename>")
def book_cover(book_id, filename):
    from admin.security import identity
    from botocore.exceptions import BotoCoreError, ClientError

    reference = url_for("book_cover", book_id=book_id, filename=filename)
    key = extract_r2_key(reference)
    extensions = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                  ".gif": "image/gif", ".webp": "image/webp"}
    mime = extensions.get(os.path.splitext(filename)[1].lower())
    if not key or not mime:
        abort(404)
    row = app.extensions["account_store"].query(
        "SELECT approved,status FROM documents WHERE id=%s AND image_url=%s", (book_id, reference), one=True)
    if not row or (not row[0] and (row[1] != "pending" or not identity())):
        abort(404)
    bucket = book_asset_bucket(key)
    if not bucket:
        abort(503)
    try:
        stored = r2_client.get_object(Bucket=bucket, Key=key)
        body = stored["Body"]
        try:
            limit = 5 * 1024 * 1024
            data = body.read(limit + 1)
        finally:
            body.close()
    except ClientError as error:
        abort(404 if error.response.get("Error", {}).get("Code") in {"NoSuchKey", "404"} else 503)
    except (BotoCoreError, OSError):
        abort(503)
    if len(data) > limit or not is_valid_image(data):
        abort(404)
    headers = {"Content-Type": mime, "X-Content-Type-Options": "nosniff",
               "Cache-Control": "public, max-age=300" if row[0] else "private, no-store"}
    return Response(data, headers=headers)


def _serve_book_pdf(book_id, slug=None, attachment=False, *, studio_preview=False):
    if not studio_preview and "user_id" not in session:
        if not attachment or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"error": "Login required"}), 401
        flash("Please login to download books.", "danger")
        return redirect(url_for("user_login"))
    cur = mysql.connection.cursor()
    try:
        status = "approved=0 AND status='pending'" if studio_preview else "approved=1"
        cur.execute(f"SELECT telegram_link, title, slug FROM documents WHERE id=%s AND {status}", (book_id,))
        book = cur.fetchone()
    finally:
        cur.close()
    if not book:
        abort(404)
    key = extract_r2_key(book[0])
    if not key or not key.lower().endswith(".pdf") or not key.startswith(("docodive/private/uploads/", "docodive/uploads/", "uploads/")):
        app.logger.warning("PDF reference unavailable for book %s (unsupported reference)", book_id)
        return _pdf_error_response(404)
    bucket = book_asset_bucket(key)
    if not bucket:
        return _pdf_error_response(503)
    try:
        resource = open_pdf_object(
            r2_client, bucket, key,
            # Serve a full object for If-Range, rather than joining different versions.
            range_header=None if "If-Range" in request.headers else request.headers.get("Range"),
            head=request.method == "HEAD",
            public_url=trusted_public_pdf_url(book[0], R2_PUBLIC_BASE, key) if bucket == R2_BUCKET and not studio_preview else None,
        )
    except PDFDeliveryError as error:
        app.logger.warning("PDF delivery unavailable for book %s (%s)", book_id, error.category)
        response = app.make_response(_pdf_error_response(error.status_code))
        if error.status_code == 416:
            response.headers.update(error.headers)
        return response

    # Record full download initiations after storage accepts the request.
    # Reader ranges, HEAD checks and failed storage access are not downloads.
    if attachment and request.method == "GET" and not request.headers.get("Range"):
        cur = None
        try:
            cur = mysql.connection.cursor()
            cur.execute("UPDATE documents SET download_count = download_count + 1 WHERE id = %s", (book_id,))
            if not is_official_user(session["user_id"]):
                cur.execute("INSERT INTO download_history (user_id, book_id) VALUES (%s, %s)", (session["user_id"], book_id))
            mysql.connection.commit()
            g.download_recorded = True
        except Exception:
            app.logger.warning("Download activity recording unavailable for book %s", book_id)
        finally:
            if cur is not None:
                try:
                    cur.close()
                except Exception:
                    app.logger.warning("Download activity cursor cleanup unavailable for book %s", book_id)

    name, ascii_name = _pdf_filename(book[1], book_id)
    headers = dict(resource.headers)
    mode = "attachment" if attachment else "inline"
    headers.update({
        "Content-Type": "application/pdf",
        "Content-Disposition": "{}; filename=\"{}\"; filename*=UTF-8''{}".format(mode, ascii_name, quote(name, safe="")),
        "Cache-Control": "private, no-store",
        "Accept-Ranges": "bytes",
        "X-Content-Type-Options": "nosniff",
    })
    if request.method == "HEAD":
        resource.close()
        response = Response(status=resource.status_code, headers=headers)
    else:
        response = Response(resource.iter_chunks(), status=resource.status_code, headers=headers)
    response.call_on_close(resource.close)
    return response


@app.route("/book/<int:book_id>/download")
@app.route("/book/<slug>/<int:book_id>/download")
def download_book(book_id, slug=None):
    return _serve_book_pdf(book_id, slug, attachment=True)


@app.route("/book/<int:book_id>/pdf", methods=["GET", "HEAD"])
@app.route("/book/<slug>/<int:book_id>/pdf", methods=["GET", "HEAD"])
def book_pdf(book_id, slug=None):
    return _serve_book_pdf(book_id, slug)


@app.route("/book/<int:book_id>/read")
@app.route("/book/<slug>/<int:book_id>/read")
def read_book(book_id, slug=None):
    if "user_id" not in session:
        flash("Please login to read books online.", "danger")
        return redirect(url_for("user_login"))
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT telegram_link, title, slug FROM documents WHERE id = %s AND approved = 1", (book_id,))
        book = cur.fetchone()
        if book and request.method == "GET":
            cur.execute("UPDATE documents SET view_count = view_count + 1 WHERE id = %s", (book_id,))
            mysql.connection.commit()
    finally:
        cur.close()
    if not book:
        abort(404)
    return render_template(
        "user/read_online.html", pdf_url=url_for("book_pdf", book_id=book_id),
        book_title=book[1], book_id=book_id, book_slug=book[2],
    )


# ================== OFFICIAL ADMIN ROUTES ==================


@app.route("/api/categories/live-counts")
@cache.cached(timeout=60)
def live_category_counts():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT c.id, c.level, COUNT(d.id) AS total
        FROM categories c LEFT JOIN documents d ON c.id = d.category_id AND d.approved = 1
          AND COALESCE(d.status, 'approved') = 'approved' AND COALESCE(d.resource_type, 'pdf') = 'pdf'
        GROUP BY c.id ORDER BY c.id
    """)
    data = cur.fetchall()
    cur.close()
    return jsonify([{"id": r[0], "level": r[1], "count": r[2]} for r in data])


# ================== MODERATION API ==================


# ================== MODERATION PANEL ==================


# ================== FEEDBACK COMMUNITY ==================
@app.route("/feedback", methods=["GET", "POST"])
def user_feedback():
    if request.method == "POST":
        if "user_id" not in session:
            flash("Please login to submit feedback.", "danger")
            return redirect(url_for("user_login"))

        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if not subject or not message or len(subject) > 200 or len(message) > 5000:
            flash(
                "Enter a subject (up to 200 characters) and message (up to 5,000 characters).",
                "danger",
            )
            return redirect(url_for("user_feedback"))

        user_id = session["user_id"]
        try:
            cur = mysql.connection.cursor()
            cur.execute(
                "INSERT INTO user_feedback (user_id, subject, message) VALUES (%s, %s, %s)",
                (user_id, subject, message),
            )
            mysql.connection.commit()
            cur.execute("SELECT username FROM users WHERE id = %s", (user_id,))
            user_row = cur.fetchone()
            username = user_row[0] if user_row else "User"
            cur.close()

            if app.config.get("ADMIN_NOTIFICATION_EMAIL"):
                html_body = make_feedback_notification_email(username, subject, message)
                send_email_notification(
                    f"New Feedback - {subject}",
                    app.config["ADMIN_NOTIFICATION_EMAIL"],
                    f"New suggestion from {username}: {subject}",
                    html_body=html_body,
                )
            flash("Your suggestion has been posted!", "success")
        except Exception as e:
            app.logger.error(f"Feedback insert failed: {e}")
            flash("Something went wrong. Please try again.", "danger")
        return redirect(url_for("user_feedback"))

    query = request.args.get("q", "").strip()
    if len(query) > 200:
        abort(400)
    supported_first = request.args.get("sort") == "supported"
    suggestion_sort = "supported" if supported_first else "recent"
    status_clauses = {
        "all": "",
        "answered": " AND NULLIF(f.official_reply, '') IS NOT NULL",
        "open": " AND NULLIF(f.official_reply, '') IS NULL",
    }
    suggestion_status = request.args.get("status", "all")
    if suggestion_status not in status_clauses:
        suggestion_status = "all"
    order = ("COALESCE(f.like_count, 0) DESC, f.created_at DESC, f.id DESC"
             if supported_first else "f.created_at DESC, f.id DESC")
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 30
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT COUNT(*), COUNT(NULLIF(official_reply, '')) FROM user_feedback")
        suggestion_total, suggestion_answered = cur.fetchone()
        status_total = {"all": suggestion_total, "answered": suggestion_answered,
                        "open": suggestion_total - suggestion_answered}[suggestion_status]
        page = min(page, max(1, (status_total + per_page - 1) // per_page))
        cur.execute(
            f"""
            SELECT f.id, f.subject, f.message, f.created_at, f.like_count, f.official_reply, f.official_replied_at,
                   u.username, u.avatar_url, u.id as user_id
            FROM user_feedback f
            LEFT JOIN users u ON f.user_id = u.id
            WHERE (%s = '' OR LOCATE(LOWER(%s), LOWER(f.subject)) > 0 OR LOCATE(LOWER(%s), LOWER(f.message)) > 0)
                  {status_clauses[suggestion_status]}
            ORDER BY {order}
            LIMIT %s OFFSET %s
            """,
            (query, query, query, per_page + 1, (page - 1) * per_page),
        )
        feedbacks = cur.fetchall()
    finally:
        cur.close()
    has_next = len(feedbacks) > per_page
    feedbacks = feedbacks[:per_page]

    feedback_list = []
    from community_staff import public_reply_ownership
    owned_replies = public_reply_ownership('feedback', [row[0] for row in feedbacks if row[5] is not None])
    current_user_id = session.get("user_id")
    liked = set()
    if current_user_id and feedbacks:
        cur = mysql.connection.cursor()
        ids = [row[0] for row in feedbacks]
        cur.execute(
            "SELECT feedback_id FROM feedback_likes WHERE user_id=%s AND feedback_id IN ("
            + ",".join(["%s"] * len(ids))
            + ")",
            (current_user_id, *ids),
        )
        liked = {row[0] for row in cur.fetchall()}
        cur.close()
    for row in feedbacks:
        fid = row[0]
        is_liked = fid in liked
        feedback_list.append(
            {
                "id": fid,
                "subject": row[1],
                "message": row[2],
                "created_at": row[3],
                "like_count": row[4] if row[4] else 0,
                "official_reply": row[5],
                "own_official_reply": fid in owned_replies,
                "official_replied_at": row[6],
                "username": row[7] or "Deleted User",
                "avatar_url": row[8] or "",
                "user_id": row[9],
                "is_liked": is_liked,
            }
        )

    return render_template(
        "user/feedback.html", feedbacks=feedback_list, page=page, has_next=has_next,
        suggestion_total=suggestion_total, suggestion_answered=suggestion_answered,
        suggestion_query=query, suggestion_sort=suggestion_sort, suggestion_status=suggestion_status,
    )


@app.route("/feedback/<int:feedback_id>/like", methods=["POST"])
def toggle_feedback_like(feedback_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT user_id, feedback_id FROM feedback_likes WHERE user_id=%s AND feedback_id=%s",
        (user_id, feedback_id),
    )
    existing = cur.fetchone()
    if existing:
        cur.execute(
            "DELETE FROM feedback_likes WHERE user_id=%s AND feedback_id=%s",
            (user_id, feedback_id),
        )
        cur.execute(
            "UPDATE user_feedback SET like_count = like_count - 1 WHERE id=%s",
            (feedback_id,),
        )
        mysql.connection.commit()
        cur.close()
        return jsonify({"liked": False, "count": get_like_count(feedback_id)})
    else:
        cur.execute(
            "INSERT INTO feedback_likes (user_id, feedback_id) VALUES (%s, %s)",
            (user_id, feedback_id),
        )
        cur.execute(
            "UPDATE user_feedback SET like_count = like_count + 1 WHERE id=%s",
            (feedback_id,),
        )
        mysql.connection.commit()
        cur.close()
        return jsonify({"liked": True, "count": get_like_count(feedback_id)})


def get_like_count(feedback_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT like_count FROM user_feedback WHERE id=%s", (feedback_id,))
    row = cur.fetchone()
    cur.close()
    return row[0] if row else 0


@app.route("/feedback/<int:feedback_id>/reply", methods=["POST"])
def add_feedback_reply(feedback_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    message = request.form.get("message", "").strip()
    if not message or len(message) > 5000:
        return jsonify({"error": "Reply must contain 1–5,000 characters"}), 400
    user_id = session["user_id"]
    try:
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO feedback_replies (feedback_id, user_id, message) VALUES (%s, %s, %s)",
            (feedback_id, user_id, message),
        )
        mysql.connection.commit()
        reply_id = cur.lastrowid
        cur.close()
        return jsonify({"success": True, "reply_id": reply_id})
    except Exception as e:
        app.logger.error(f"Reply insert failed: {e}")
        return jsonify({"error": "Something went wrong"}), 500


@app.route("/feedback/reply/<int:reply_id>/like", methods=["POST"])
def toggle_reply_like(reply_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT user_id, reply_id FROM reply_likes WHERE user_id=%s AND reply_id=%s",
        (user_id, reply_id),
    )
    existing = cur.fetchone()
    if existing:
        cur.execute(
            "DELETE FROM reply_likes WHERE user_id=%s AND reply_id=%s",
            (user_id, reply_id),
        )
        mysql.connection.commit()
        liked = False
    else:
        cur.execute(
            "INSERT INTO reply_likes (user_id, reply_id) VALUES (%s, %s)",
            (user_id, reply_id),
        )
        mysql.connection.commit()
        liked = True
    cur.execute("SELECT COUNT(*) FROM reply_likes WHERE reply_id=%s", (reply_id,))
    count = cur.fetchone()[0]
    cur.close()
    return jsonify({"liked": liked, "count": count})


@app.route("/feedback/<int:feedback_id>/edit", methods=["POST"])
def edit_feedback(feedback_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    new_message = request.form.get("message", "").strip()
    if not new_message or len(new_message) > 5000:
        return jsonify({"error": "Message cannot be empty"}), 400
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute("SELECT user_id FROM user_feedback WHERE id=%s", (feedback_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        return jsonify({"error": "Feedback not found"}), 404
    if str(row[0]) != str(user_id) and not is_moderator():
        cur.close()
        return jsonify({"error": "Unauthorized"}), 403
    cur.execute(
        "UPDATE user_feedback SET message=%s WHERE id=%s", (new_message, feedback_id)
    )
    mysql.connection.commit()
    cur.close()
    return jsonify({"success": True})


@app.route("/feedback/<int:feedback_id>/delete", methods=["POST"])
def delete_feedback(feedback_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute("SELECT user_id FROM user_feedback WHERE id=%s", (feedback_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        return jsonify({"error": "Feedback not found"}), 404
    if str(row[0]) != str(user_id) and not is_moderator():
        cur.close()
        return jsonify({"error": "Unauthorized"}), 403
    cur.execute(
        "DELETE FROM reply_likes WHERE reply_id IN (SELECT id FROM feedback_replies WHERE feedback_id=%s)",
        (feedback_id,),
    )
    cur.execute("DELETE FROM feedback_replies WHERE feedback_id=%s", (feedback_id,))
    cur.execute("DELETE FROM feedback_likes WHERE feedback_id=%s", (feedback_id,))
    cur.execute("DELETE FROM user_feedback WHERE id=%s", (feedback_id,))
    mysql.connection.commit()
    cur.close()
    return jsonify({"success": True})


@app.route("/feedback/reply/<int:reply_id>/edit", methods=["POST"])
def edit_reply(reply_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    new_message = request.form.get("message", "").strip()
    if not new_message or len(new_message) > 5000:
        return jsonify({"error": "Message cannot be empty"}), 400
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute("SELECT user_id FROM feedback_replies WHERE id=%s", (reply_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        return jsonify({"error": "Reply not found"}), 404
    if str(row[0]) != str(user_id) and not is_moderator():
        cur.close()
        return jsonify({"error": "Unauthorized"}), 403
    cur.execute(
        "UPDATE feedback_replies SET message=%s WHERE id=%s", (new_message, reply_id)
    )
    mysql.connection.commit()
    cur.close()
    return jsonify({"success": True})


@app.route("/feedback/reply/<int:reply_id>/delete", methods=["POST"])
def delete_reply(reply_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    user_id = session["user_id"]
    cur = mysql.connection.cursor()
    cur.execute("SELECT user_id FROM feedback_replies WHERE id=%s", (reply_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        return jsonify({"error": "Reply not found"}), 404
    if str(row[0]) != str(user_id) and not is_moderator():
        cur.close()
        return jsonify({"error": "Unauthorized"}), 403
    cur.execute("DELETE FROM reply_likes WHERE reply_id=%s", (reply_id,))
    cur.execute("DELETE FROM feedback_replies WHERE id=%s", (reply_id,))
    mysql.connection.commit()
    cur.close()
    return jsonify({"success": True})


@app.route("/api/feedback/<int:feedback_id>/replies")
def get_feedback_replies(feedback_id):
    from community_staff import public_reply_ownership
    from team_workspace import public_badge_kinds
    after = request.args.get("after", 0, type=int)
    if not 0 <= after <= 2**63 - 1:
        abort(400)
    page_size = 20
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT r.id, r.message, r.created_at, u.username, u.avatar_url, u.id as user_id,
                   (SELECT COUNT(*) FROM reply_likes WHERE reply_id = r.id) as like_count
            FROM user_feedback f
            JOIN feedback_replies r ON r.feedback_id = f.id
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN feedback_replies anchor ON anchor.id = %s AND anchor.feedback_id = f.id
            WHERE f.id = %s
              AND (%s = 0 OR r.created_at > anchor.created_at
                          OR (r.created_at = anchor.created_at AND r.id > anchor.id))
            ORDER BY r.created_at ASC, r.id ASC
            LIMIT %s
            """,
            (after, feedback_id, after, page_size + 1),
        )
        rows = cur.fetchall()
    finally:
        cur.close()
    has_more = len(rows) > page_size
    rows = rows[:page_size]

    current_user_id = session.get("user_id")
    liked = set()
    if current_user_id and rows:
        cur = mysql.connection.cursor()
        ids = [row[0] for row in rows]
        cur.execute(
            "SELECT reply_id FROM reply_likes WHERE user_id=%s AND reply_id IN ("
            + ",".join(["%s"] * len(ids))
            + ")",
            (current_user_id, *ids),
        )
        liked = {row[0] for row in cur.fetchall()}
        cur.close()
    replies = []
    badges = public_badge_kinds(row[5] for row in rows)
    owned_replies = public_reply_ownership('suggestion-thread', [row[0] for row in rows])
    for row in rows:
        rid = row[0]
        is_liked = rid in liked
        replies.append(
            {
                "id": rid,
                "message": row[1],
                "created_at": str(row[2]),
                "username": row[3],
                "avatar_url": row[4],
                "user_id": row[5],
                "like_count": row[6] if row[6] else 0,
                "is_liked": is_liked,
                "is_official": is_official_user(row[5]),
                "staff_badge": badges.get(str(row[5])),
                "own_official_reply": rid in owned_replies,
            }
        )
    response = jsonify(replies)
    if has_more:
        response.headers["X-Next-Reply"] = str(rows[-1][0])
    return response


# ================== FEEDBACK EMAIL TEMPLATES ==================
def make_feedback_notification_email(username, subject, message):
    feedback_url = url_for("user_feedback", _external=True)
    content = f"""
        <p style="margin:0;">Hi Admin,</p>
        <p style="margin:16px 0 0;">A new suggestion has been submitted on DocoDive:</p>
        <div style="margin:24px 0; background:#F0F4FF; border-left:4px solid #4338ca; border-radius:8px; padding:16px;">
            <p style="margin:0 0 8px; font-weight:700; color:#1e1b4b;">{_safe(subject)}</p>
            <p style="margin:0 0 4px; color:#374151;">by <strong>{_safe(username)}</strong></p>
            <p style="margin:12px 0 0; color:#1e1b4b;">{_safe(message[:200])}</p>
        </div>
        {_email_button(feedback_url, "View All Suggestions")}
        <p style="margin-top:20px; font-size:13px; color:#6b7280;">Stay ahead with the community's voice!</p>
    """
    return _email_layout(
        f"New suggestion from {username}",
        "Community feedback",
        "New suggestion received",
        content,
    )


def make_feedback_reply_email(username, subject, message, official_reply):
    feedback_url = url_for("user_feedback", _external=True)
    content = f"""
        <p style="margin:0;">Hi {_safe(username)},</p>
        <p style="margin:16px 0 0;">The DocoDive team has responded to your suggestion:</p>
        <div style="margin:24px 0; background:#F0F4FF; border-left:4px solid #4338ca; border-radius:8px; padding:16px;">
            <p style="margin:0 0 8px; font-weight:700; color:#1e1b4b;">{_safe(subject)}</p>
            <p style="margin:0 0 12px; color:#374151;">{_safe(message[:200])}</p>
            <div style="background:#ffffff; border-radius:8px; padding:12px; margin-top:12px;">
                <p style="margin:0; color:#4338ca; font-weight:700;">📢 Official Response</p>
                <p style="margin:8px 0 0; color:#1e1b4b;">{_safe(official_reply)}</p>
            </div>
        </div>
        {_email_button(feedback_url, "View Suggestions")}
        <p style="margin-top:20px; font-size:13px; color:#6b7280;">Thank you for helping us improve DocoDive!</p>
    """
    return _email_layout(
        "DocoDive team replied to your suggestion.",
        "Feedback response",
        "We've replied to your idea",
        content,
    )


# ================== NEWSLETTER SUBSCRIBE ==================
def normalize_newsletter_email(raw):
    """Validate the newsletter address and deduplicate its case variants."""
    if not isinstance(raw, str) or any(ord(character) < 32 for character in raw):
        return None
    email = raw.strip().lower()
    if not email or len(email) > 254 or not is_valid_email(email):
        return None
    local, domain = email.rsplit("@", 1)
    if len(local) > 64 or local.startswith(".") or local.endswith(".") or ".." in local:
        return None
    if any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
           for label in domain.split(".")):
        return None
    return email


def make_newsletter_welcome_email():
    from newsletter_presentation import build_newsletter_welcome, newsletter_site_base

    base = newsletter_site_base(app.config.get("PUBLIC_SITE_URL"))
    return build_newsletter_welcome(
        base + url_for("all_books"),
        base + url_for("learning_hub", category_slug="python"),
        base + url_for("contact_page"),
        base + url_for("privacy_policy"),
        support_email=app.config.get("SUPPORT_EMAIL"),
    )


def claim_newsletter_welcome(email):
    """Persist the unique welcome attempt before contacting the mail provider."""
    email_key = hashlib.sha256(email.encode("utf-8")).hexdigest()
    connection = mysql.connection
    cur = connection.cursor()
    try:
        cur.execute(
            "INSERT IGNORE INTO newsletter_welcomes (email_key, welcome_status, claimed_at) "
            "VALUES (%s, 'claimed', UTC_TIMESTAMP(6))",
            (email_key,),
        )
        claimed = cur.rowcount == 1
        connection.commit()
        return claimed
    finally:
        cur.close()


def record_newsletter_welcome_result(email, accepted):
    email_key = hashlib.sha256(email.encode("utf-8")).hexdigest()
    connection = mysql.connection
    cur = connection.cursor()
    try:
        cur.execute(
            "UPDATE newsletter_welcomes SET welcome_status=%s, completed_at=UTC_TIMESTAMP(6) "
            "WHERE email_key=%s AND welcome_status='claimed'",
            ("accepted" if accepted else "unconfirmed", email_key),
        )
        connection.commit()
    finally:
        cur.close()


@app.route("/newsletter/subscribe", methods=["POST"])
@limiter.limit(AUTH_RATELIMIT)
def newsletter_subscribe():
    def respond(message, success=False, status=200, welcome=None):
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            payload = {"success": True, "message": message, "welcome_email": welcome} if success else {"error": message}
            return jsonify(payload), status
        flash(message, "success" if success else "danger")
        return redirect(url_for("home"))

    raw = request.form.get("email", "")
    if not raw.strip():
        return respond("Please enter your email.", status=400)
    email = normalize_newsletter_email(raw)
    if email is None:
        return respond("Please enter a valid email address.", status=400)

    try:
        # Validate configuration and real route links before provider side effects.
        welcome = make_newsletter_welcome_email()
        # Keep provider suppression settings intact; this upsert does not clear them.
        if sync_brevo_contact(email, "DocoDive", "Subscriber") is not True:
            return respond("Subscription could not be confirmed. Please try again.", status=500)
        claimed = claim_newsletter_welcome(email)
    except Exception:
        app.logger.exception("Newsletter subscription could not be confirmed")
        return respond("Subscription could not be confirmed. Please try again.", status=500)

    if not claimed:
        return respond("You're already subscribed. No additional welcome email was sent.",
                       success=True, welcome="already_requested")

    # An ambiguous timeout can still mean the provider accepted the email. Never
    # automatically repeat a persisted attempt, even if this process stops here.
    accepted = False
    try:
        accepted = send_email_notification(welcome["subject"], email, welcome["text"],
                                           html_body=welcome["html"]) is True
    except Exception:
        app.logger.exception("Newsletter welcome acceptance could not be confirmed")
    try:
        record_newsletter_welcome_result(email, accepted)
    except Exception:
        app.logger.exception("Newsletter welcome result could not be recorded")

    if accepted:
        return respond("You're subscribed! Your welcome email is on its way.",
                       success=True, welcome="accepted")
    return respond("You're subscribed. We couldn't confirm that your welcome email was sent.",
                   success=True, welcome="unconfirmed")


# ================== USER NOTIFICATION PREFERENCES ==================
@app.route("/user/preferences", methods=["GET", "POST"])
def user_preferences():
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    user_id = session["user_id"]

    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT level FROM categories ORDER BY level")
        categories = [row[0] for row in cur.fetchall()]
        if request.method == "POST":
            selected = list(dict.fromkeys(request.form.getlist("favorite_categories")))
            frequency = request.form.get("email_frequency")
            notify = bool(request.form.get("notify_new_books"))
            valid_choices = set(categories)
            if frequency not in ("daily", "weekly", "off") or any(value not in valid_choices for value in selected):
                return render_template("user/preferences.html", categories=categories,
                                       pref=dict(notify_new_books=notify,
                                                 favorite_categories=[value for value in selected if value in valid_choices],
                                                 email_frequency=frequency),
                                       preference_error="Choose an available frequency and categories from the list."), 400
            try:
                cur.execute(
                    """
                    INSERT INTO user_preferences (user_id, notify_new_books, favorite_categories, email_frequency)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE notify_new_books = VALUES(notify_new_books),
                        favorite_categories = VALUES(favorite_categories), email_frequency = VALUES(email_frequency)
                    """,
                    (user_id, int(notify), json.dumps(selected), frequency),
                )
                mysql.connection.commit()
            except Exception:
                mysql.connection.rollback()
                raise
            flash("Notification settings saved.", "success")
            return redirect(url_for("user_preferences"))
        cur.execute(
            "SELECT notify_new_books, favorite_categories, email_frequency FROM user_preferences WHERE user_id = %s",
            (user_id,),
        )
        row = cur.fetchone()
    finally:
        cur.close()

    topics = []
    if row and row[1]:
        try:
            stored = json.loads(row[1])
            if isinstance(stored, list):
                topics = [topic for topic in stored if topic in categories]
        except (TypeError, ValueError):
            pass
    pref = dict(notify_new_books=bool(row and row[0] in (1, "1")),
                favorite_categories=topics, email_frequency=(row[2] or "weekly") if row else "weekly")
    return render_template("user/preferences.html", pref=pref, categories=categories)


# ================== USER PROFILE ==================
@app.route("/user/profile/<username>")
def user_profile(username):
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT id, username, email, verified, created_at, avatar_url, bio, social_links, first_name, last_name, custom_badge
            FROM users WHERE username = %s
        """,
            (username,),
        )
        user = cur.fetchone()
        if not user:
            abort(404)
        uid = user[0]

        activity = {}
        for field, query in (
            ("total_uploads", "SELECT COUNT(*) FROM documents WHERE uploaded_by = %s"),
            ("total_reviews", "SELECT COUNT(*) FROM reviews WHERE user_id = %s"),
            ("total_favorites", "SELECT COUNT(*) FROM favorites WHERE user_id = %s"),
            ("total_points", "SELECT SUM(points) FROM user_points WHERE user_id = %s"),
            ("total_downloads", "SELECT COUNT(*) FROM download_history WHERE user_id = %s"),
        ):
            cur.execute(query, (uid,))
            row = cur.fetchone()
            # An aggregate should return a row even for an empty account. Missing
            # results are unavailable data, not a measured zero or a profile crash.
            if not row:
                activity[field] = None
                app.logger.warning("Profile aggregate returned no row: %s", field)
            else:
                activity[field] = int(row[0] or 0)

        streak = longest = 0
        cur.execute(
            "SELECT streak_count, longest_streak FROM user_streaks WHERE user_id = %s",
            (uid,),
        )
        row = cur.fetchone()
        if row:
            streak, longest = row[0] or 0, row[1] or 0
    finally:
        cur.close()

    # The helper opens another cursor; finish the profile's results first.
    official_user_id = get_site_setting("official_user_id")
    is_official = bool(official_user_id and str(uid) == str(official_user_id))

    social_links_dict = {}
    if user[7]:
        try:
            social_links_dict = json.loads(user[7])
        except Exception:
            pass

    from community_presentation import achievement_summary
    achievement_inputs = (activity["total_downloads"], activity["total_favorites"], activity["total_reviews"], longest)
    profile_achievements = achievement_summary(*achievement_inputs) if all(value is not None for value in achievement_inputs) else None
    stored_badge = user[10] if len(user) > 10 else None
    badge_key = next((b['key'] for b in BADGE_DEFS if b['icon'] == stored_badge), None)
    display_badge = next((b for b in profile_achievements['items'] if b['key'] == badge_key), None) if profile_achievements else None
    return render_template(
        "user/user_profile.html",
        achievements=profile_achievements,
        display_badge=display_badge,
        user=user,
        **activity,
        profile_stats_unavailable=any(value is None for value in activity.values()),
        social_links=social_links_dict,
        is_official=is_official,
        streak=streak,
        longest=longest,
        custom_badge=user[10] if len(user) > 10 else None,
    )


# ================== BADGE DEFINITIONS ==================
BADGE_DEFS = [
    {
        "key": "first_download",
        "name": "First Download",
        "icon": "⬇️",
        "threshold": 1,
        "metric": "downloads",
    },
    {
        "key": "book_collector",
        "name": "Book Collector",
        "icon": "📥",
        "threshold": 10,
        "metric": "downloads",
    },
    {
        "key": "library_hoarder",
        "name": "Library Hoarder",
        "icon": "🏛️",
        "threshold": 50,
        "metric": "downloads",
    },
    {
        "key": "favoriter",
        "name": "Favoriter",
        "icon": "❤️",
        "threshold": 5,
        "metric": "favorites",
    },
    {
        "key": "reviewer",
        "name": "Reviewer",
        "icon": "⭐",
        "threshold": 3,
        "metric": "reviews",
    },
    {
        "key": "book_lover",
        "name": "Book Lover",
        "icon": "🏅",
        "threshold": 7,
        "metric": "longest",
    },
    {
        "key": "avid_reader",
        "name": "Avid Reader",
        "icon": "📚",
        "threshold": 30,
        "metric": "longest",
    },
    {
        "key": "bookworm",
        "name": "Bookworm",
        "icon": "🐛",
        "threshold": 60,
        "metric": "longest",
    },
    {
        "key": "legend",
        "name": "Legend",
        "icon": "👑",
        "threshold": 100,
        "metric": "longest",
    },
]


# ================== USER STATS ==================
@app.route("/user/stats", methods=["GET", "POST"])
def user_stats():
    if "user_id" not in session:
        return redirect(url_for("user_login"))
    uid = session["user_id"]

    cur = mysql.connection.cursor()
    try:
        # Downloads (download_history se)
        cur.execute("SELECT COUNT(*) FROM download_history WHERE user_id = %s", (uid,))
        downloads = cur.fetchone()[0] or 0

        # Favorites
        cur.execute("SELECT COUNT(*) FROM favorites WHERE user_id = %s", (uid,))
        favorites = cur.fetchone()[0] or 0

        # Reviews
        cur.execute("SELECT COUNT(*) FROM reviews WHERE user_id = %s", (uid,))
        reviews = cur.fetchone()[0] or 0

        # Streak + longest
        streak = 0
        longest = 0
        cur.execute(
            "SELECT streak_count, longest_streak FROM user_streaks WHERE user_id = %s",
            (uid,),
        )
        row = cur.fetchone()
        if row:
            streak, longest = row[0] or 0, row[1] or 0

        # Current custom badge
        cur.execute("SELECT custom_badge FROM users WHERE id = %s", (uid,))
        badge_row = cur.fetchone()
        current_badge = badge_row[0] if badge_row else None

        # Unlocked badges compute karo
        metric_map = {
            "downloads": downloads,
            "favorites": favorites,
            "reviews": reviews,
            "longest": longest,
        }
        unlocked_badges = []
        for b in BADGE_DEFS:
            val = metric_map.get(b["metric"], 0)
            if val >= b["threshold"]:
                unlocked_badges.append(
                    {
                        "name": b["name"],
                        "icon": b["icon"],
                        "threshold": b["threshold"],
                        "key": b["key"],
                    }
                )

        # POST — user apna badge select kar raha hai
        if request.method == "POST":
            selected = request.form.get("custom_badge", "").strip()
            valid = any(b["icon"] == selected for b in unlocked_badges)
            if valid:
                cur.execute(
                    "UPDATE users SET custom_badge = %s WHERE id = %s",
                    (selected, uid),
                )
                mysql.connection.commit()
                current_badge = selected
            elif selected == "":
                # Badge remove karo
                cur.execute(
                    "UPDATE users SET custom_badge = NULL WHERE id = %s",
                    (uid,),
                )
                mysql.connection.commit()
                current_badge = None

    finally:
        cur.close()

    from community_presentation import achievement_summary
    return render_template(
        "user/user_stats.html",
        achievements=achievement_summary(downloads, favorites, reviews, longest),
        downloads=downloads,
        favorites=favorites,
        reviews=reviews,
        streak=streak,
        longest=longest,
        unlocked_badges=unlocked_badges,
        current_badge=current_badge,
        badges_view=request.args.get("view") == "badges",
    )


@app.route("/user/profile/edit", methods=["GET", "POST"])
@limiter.limit(AUTH_RATELIMIT)
def edit_profile():
    if "user_id" not in session:
        return redirect(url_for("user_login"))
    uid = session["user_id"]

    if request.method == "POST":
        from mysql.connector.errors import IntegrityError

        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        new_username = request.form.get("username", "").strip()
        bio = request.form.get("bio", "").strip()
        social_links = request.form.get("social_links", "").strip()
        avatar_file = request.files.get("avatar")
        avatar_url = None

        # ---------- Name length limits ----------
        if len(first_name) > 50 or len(last_name) > 50:
            msg = "Names must be 50 characters or less."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 400
            flash(msg, "danger")
            return redirect(url_for("edit_profile"))

        # ---------- Bio length limit ----------
        if len(bio) > 500:
            msg = "Bio must be 500 characters or less."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 400
            flash(msg, "danger")
            return redirect(url_for("edit_profile"))

        # ---------- Social links length limit ----------
        if len(social_links) > 500:
            msg = "Social links must be 500 characters or less."
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"error": msg}), 400
            flash(msg, "danger")
            return redirect(url_for("edit_profile"))

        def profile_error(message, status=400):
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify(error=message), status
            flash(message, "danger")
            return redirect(url_for("edit_profile"), code=303)

        username_valid = not new_username or re.fullmatch(r"[A-Za-z0-9]{3,20}", new_username)
        username_error = "New usernames must be 3–20 letters or numbers."
        if not username_valid and new_username != session.get("user_name"):
            return profile_error(username_error)

        if avatar_file and avatar_file.filename:
            max_avatar_size = 10 * 1024 * 1024
            if not allowed_image_file(avatar_file.filename):
                return profile_error("Choose a JPEG, PNG, GIF or WebP avatar.")
            avatar_data = avatar_file.read(max_avatar_size + 1)
            if len(avatar_data) > max_avatar_size:
                return profile_error("Avatar files must be 10 MB or smaller.")
            if not is_valid_image(avatar_data):
                return profile_error("Choose a valid JPEG, PNG, GIF or WebP avatar.")
            try:
                avatar_data = compress_image(avatar_data, max_size=(200, 200), quality=80)
            except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
                return profile_error("The avatar could not be read. Choose a different image.")
            if len(avatar_data) > 2 * 1024 * 1024:
                return profile_error("The avatar is too large after compression.")
            avatar_key = generate_r2_key("avatars", f"user_{uid}", ".jpg")
            try:
                avatar_url = upload_to_r2(avatar_data, avatar_key, content_type="image/jpeg")
            except Exception:
                app.logger.warning("Profile avatar upload failed.")
                return profile_error("Avatar upload failed. Please try again.", 503)
            if not avatar_url:
                return profile_error("Avatar upload could not be confirmed. Please try again.", 503)

        try:
            with app.extensions["account_store"].transaction() as cur:
                cur.execute("SELECT username, username_changed_at FROM users WHERE id=%s FOR UPDATE", (uid,))
                current = cur.fetchone()
                if not current:
                    raise AuthError("Account not found.", 404)
                stored_name, last_changed = current
                if new_username and new_username != stored_name:
                    if not username_valid:
                        raise AuthError(username_error)
                    if last_changed and (datetime.utcnow() - last_changed).days < 30:
                        raise AuthError("You can change your username only once every 30 days.", 409)
                    cur.execute("SELECT id FROM users WHERE username=%s AND id!=%s", (new_username, uid))
                    if cur.fetchone():
                        raise AuthError("Username already taken. Please choose another.", 409)
                    cur.execute("UPDATE users SET username=%s, username_changed_at=NOW() WHERE id=%s",
                                (new_username, uid))
                    stored_name = new_username

                cur.execute(
                    """
                    UPDATE users
                    SET first_name=%s, last_name=%s, bio=%s, social_links=%s,
                        avatar_url=COALESCE(%s, avatar_url)
                    WHERE id=%s
                    """,
                    (first_name, last_name, bio, social_links, avatar_url, uid),
                )
        except AuthError as error:
            return profile_error(str(error), error.status)
        except IntegrityError:
            return profile_error("We could not save that username. Check its availability and retry.", 409)

        session["user_name"] = stored_name
        # ---------- Session update (ek hi baar) ----------
        full_name = (first_name + " " + last_name).strip()
        session["user_display_name"] = full_name or session.get("user_name")
        if avatar_url:
            session["avatar_url"] = avatar_url

        msg = "Profile updated successfully!"
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify(
                {
                    "success": True,
                    "message": msg,
                    "avatar_url": avatar_url or session.get("avatar_url"),
                }
            )
        flash(msg, "success")
        return redirect(url_for("user_profile", username=session.get("user_name")))

    # ---------- GET: load profile ----------
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT first_name, last_name, bio, social_links, avatar_url, username FROM users WHERE id = %s",
        (uid,),
    )
    row = cur.fetchone()
    cur.close()
    if not row:
        abort(404)
    profile = {
        "first_name": row[0] or "",
        "last_name": row[1] or "",
        "bio": row[2] or "",
        "social_links": row[3] or "",
        "avatar_url": row[4] or "",
        "username": row[5] or "",
    }
    return render_template("user/edit_profile.html", profile=profile)


# ================== NOTIFICATIONS PAGE ==================
@app.route("/user/notifications")
def user_notifications():
    from notification_text import notification_rows
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("user_login"))

    library_types = "'approval', 'rejection', 'new_book'"
    community_types = "'general_comment', 'reply'"
    filters = {
        "all": "",
        "unread": " AND is_read = 0",
        "library": f" AND type IN ({library_types})",
        "community": f" AND type IN ({community_types})",
        "system": f" AND COALESCE(type, '') NOT IN ({library_types}, {community_types})",
    }
    selected = request.args.get("filter", "all")
    if selected not in filters:
        selected = "all"
    per_page = 20
    page = max(1, request.args.get("page", 1, type=int))
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            f"""
            SELECT COUNT(*),
                COALESCE(SUM(CASE WHEN is_read = 0 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN type IN ({library_types}) THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN type IN ({community_types}) THEN 1 ELSE 0 END), 0)
            FROM notifications WHERE user_id = %s
            """,
            (user_id,),
        )
        total, unread, library, community = map(int, cur.fetchone())
        counts = dict(all=total, unread=unread, library=library, community=community, system=total-library-community)
        filtered_total = counts[selected]
        page = min(page, max(1, (filtered_total + per_page - 1) // per_page))
        cur.execute(
            f"""
            SELECT id, message, link, is_read, created_at, type, metadata
            FROM notifications
            WHERE user_id = %s{filters[selected]}
            ORDER BY created_at DESC, id DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, per_page + 1, (page - 1) * per_page),
        )
        rows = cur.fetchall()
        notifications = notification_rows(cur, rows[:per_page])
    finally:
        cur.close()

    return render_template("user/notifications.html", notifications=notifications,
                           inbox_page=page, inbox_filter=selected, inbox_has_next=len(rows) > per_page,
                           inbox_total=total, inbox_unread=unread, inbox_counts=counts,
                           inbox_pages=max(1, (filtered_total + per_page - 1) // per_page))


@app.get("/user/notifications/<int:notification_id>")
def user_notification_detail(notification_id):
    from notification_text import notification_rows

    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("user_login"))
    cursor = mysql.connection.cursor()
    try:
        cursor.execute(
            """
            SELECT id, message, link, is_read, created_at, type, metadata
            FROM notifications WHERE id = %s AND user_id = %s
            """,
            (notification_id, user_id),
        )
        row = cursor.fetchone()
        if row is None:
            abort(404)
        notice = notification_rows(cursor, (row,))[0]
    finally:
        cursor.close()
    return render_template("user/notification_detail.html", notice=notice, **notice)


# ================== NOTIFICATIONS API ==================
@app.route("/api/notifications/unread-count")
def unread_notification_count():
    if "user_id" not in session:
        return jsonify({"count": 0})
    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM notifications WHERE user_id=%s AND is_read=0", (session["user_id"],))
        count = cur.fetchone()[0]
    finally:
        cur.close()
    return jsonify({"count": count})


@app.route("/api/notifications")
def get_notifications():
    from notification_text import notification_rows
    if "user_id" not in session:
        return jsonify(error="Login required"), 401
    user_id = session["user_id"]
    compact = request.args.get("view") == "preview"
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "SELECT id, message, link, is_read, created_at, type, metadata FROM notifications "
            "WHERE user_id = %s ORDER BY created_at DESC, id DESC LIMIT %s",
            (user_id, 6 if compact else 20),
        )
        rows = cur.fetchall()
        if compact:
            cur.execute("SELECT COUNT(*) FROM notifications WHERE user_id=%s AND is_read=0", (user_id,))
            unread = int(cur.fetchone()[0])
            fields = ("id", "message", "is_read", "created_at", "time_label", "type", "display_kind",
                      "title", "label", "tone", "glyph")
            items = [{key: item[key] for key in fields} for item in notification_rows(cur, rows, resolve_links=False)]
            return jsonify(items=items, unread=unread)
        return jsonify(notification_rows(cur, rows, official_actor=is_official_user))
    finally:
        cur.close()


def _apply_notification_action(connection, user_id, sql, params, notice_id=None):
    cursor = connection.cursor()
    try:
        cursor.execute(sql, params)
        if notice_id is not None and cursor.rowcount == 0:
            cursor.execute("SELECT id FROM notifications WHERE id=%s AND user_id=%s", (notice_id, user_id))
            if not cursor.fetchone():
                connection.rollback()
                return jsonify(error="Notification not found."), 404
        cursor.execute("SELECT COUNT(*) FROM notifications WHERE user_id=%s AND is_read=0", (user_id,))
        unread = int(cursor.fetchone()[0])
        connection.commit()
        return jsonify(success=True, unread=unread)
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


@app.route("/api/notifications/<int:notif_id>/read", methods=["POST"])
def mark_notification_read(notif_id):
    if "user_id" not in session:
        return jsonify(error="Unauthorized"), 401
    owner = session["user_id"]
    return _apply_notification_action(mysql.connection, owner,
                                      "UPDATE notifications SET is_read=1 WHERE id=%s AND user_id=%s AND is_read=0",
                                      (notif_id, owner), notice_id=notif_id)


@app.route("/api/notifications/<int:notif_id>/delete", methods=["POST"])
def delete_notification(notif_id):
    if "user_id" not in session:
        return jsonify(error="Unauthorized"), 401
    owner = session["user_id"]
    return _apply_notification_action(mysql.connection, owner, "DELETE FROM notifications WHERE id=%s AND user_id=%s",
                                      (notif_id, owner), notice_id=notif_id)


@app.route("/api/notifications/read-all", methods=["POST"])
def mark_all_notifications_read():
    if "user_id" not in session:
        return jsonify(error="Unauthorized"), 401
    owner = session["user_id"]
    return _apply_notification_action(mysql.connection, owner, "UPDATE notifications SET is_read=1 WHERE user_id=%s AND is_read=0",
                                      (owner,))


# ================== LEADERBOARD ==================
@app.route("/leaderboard")
def leaderboard():
    from community_presentation import achievement_summary, rank_leaders
    official_user_id = get_site_setting("official_user_id")
    try:
        official_user_id = int(official_user_id) if official_user_id else None
    except (TypeError, ValueError):
        official_user_id = None

    cur = mysql.connection.cursor()
    query = """
        SELECT u.id, u.username, u.first_name, u.last_name, u.avatar_url,
               SUM(up.points) AS total_points,
               (SELECT COUNT(*) FROM download_history dh WHERE dh.user_id = u.id) AS downloads,
               (SELECT COUNT(*) FROM favorites f WHERE f.user_id = u.id) AS favorites,
               (SELECT COUNT(*) FROM reviews r WHERE r.user_id = u.id) AS reviews,
               COALESCE((SELECT longest_streak FROM user_streaks us WHERE us.user_id = u.id), 0) AS longest
        FROM user_points up
        JOIN users u ON up.user_id = u.id
        {exclude}
        GROUP BY u.id, u.username, u.first_name, u.last_name, u.avatar_url
        ORDER BY total_points DESC, u.id ASC
        LIMIT 50
    """
    if official_user_id:
        cur.execute(query.replace("{exclude}", "WHERE u.id != %s"), (official_user_id,))
    else:
        cur.execute(query.replace("{exclude}", ""))
    rows = cur.fetchall()
    cur.close()

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT h.user_id,h.points FROM leaderboard_snapshots h JOIN (SELECT user_id,MAX(snapshot_day) AS latest FROM leaderboard_snapshots WHERE snapshot_day<=DATE_SUB(UTC_DATE(),INTERVAL 7 DAY) GROUP BY user_id) chosen ON chosen.user_id=h.user_id AND chosen.latest=h.snapshot_day"
    )
    previous_scores = dict(cur.fetchall())
    cur.close()
    leaderboard = []
    for row in rows:
        full_name = ((row[2] or "") + " " + (row[3] or "")).strip()
        if not full_name:
            full_name = row[1]

        downloads = row[6] or 0
        favorites = row[7] or 0
        reviews = row[8] or 0
        longest = row[9] or 0

        # Badge emojis compute karo
        badges = []
        if downloads >= 1:
            badges.append("⬇️")
        if downloads >= 10:
            badges.append("📥")
        if favorites >= 5:
            badges.append("❤️")
        if reviews >= 3:
            badges.append("⭐")
        if longest >= 7:
            badges.append("🏅")
        if longest >= 30:
            badges.append("📚")
        if longest >= 100:
            badges.append("👑")

        leaderboard.append(
            {
                "user_id": row[0],
                "username": row[1],
                "name": full_name,
                "avatar_url": row[4],
                "points": row[5],
                "weekly_change": (
                    (row[5] or 0) - previous_scores[row[0]]
                    if row[0] in previous_scores
                    else None
                ),
                "is_official": is_official_user(row[0]),
                "badges": "".join(badges),
                "badge_icon": badges[0] if badges else None,
                "badge_count": achievement_summary(downloads, favorites, reviews, longest)['unlocked_count'],
                "downloads": downloads,
                "favorites": favorites,
                "reviews": reviews,
                "longest": longest,
            }
        )

    current_user_rank = None
    current_user_points = 0
    if "user_id" in session:
        uid = session["user_id"]
        cur = mysql.connection.cursor()
        cur.execute("SELECT SUM(points) FROM user_points WHERE user_id = %s", (uid,))
        total = cur.fetchone()[0] or 0
        current_user_points = total

        if official_user_id and uid != official_user_id:
            cur.execute(
                """
                SELECT COUNT(*) + 1 FROM (
                    SELECT up.user_id, SUM(up.points) AS total
                    FROM user_points up JOIN users u ON u.id = up.user_id
                    WHERE up.user_id != %s
                    GROUP BY up.user_id
                    HAVING SUM(up.points) > %s
                ) AS higher
            """,
                (official_user_id, total),
            )
        else:
            cur.execute(
                """
                SELECT COUNT(*) + 1 FROM (
                    SELECT up.user_id, SUM(up.points) AS total
                    FROM user_points up JOIN users u ON u.id = up.user_id
                    GROUP BY up.user_id
                    HAVING SUM(up.points) > %s
                ) AS higher
            """,
                (total,),
            )
        rank = cur.fetchone()[0]
        current_user_rank = None if uid == official_user_id else rank
        cur.close()

    from community_presentation import rank_leaders
    return render_template(
        "user/leaderboard.html",
        leaderboard=rank_leaders(leaderboard),
        current_user_rank=current_user_rank,
        current_user_points=current_user_points,
    )


# ================== BOOK COMMENTS ==================
@app.route("/book/<int:book_id>/comments", methods=["GET"])
@app.route("/book/<slug>/<int:book_id>/comments", methods=["GET"])
@limiter.limit(USER_ACTION_RATELIMIT)
def get_comments(book_id, slug=None):
    from community_presentation import official_review_reply_body
    from community_staff import public_reply_ownership
    from team_workspace import public_badge_kinds

    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT c.id, c.comment, c.parent_id, c.created_at, u.username, u.avatar_url, u.id
        FROM book_comments c JOIN users u ON c.user_id = u.id
        WHERE c.book_id = %s ORDER BY c.created_at ASC
    """,
        (book_id,),
    )
    comments = cur.fetchall()
    cur.close()
    comment_list = []
    badges = public_badge_kinds(row[6] for row in comments)
    owned = public_reply_ownership('review', [row[0] for row in comments if row[2] is not None and row[2]<0])
    owned.update(public_reply_ownership('comment', [row[0] for row in comments if row[2] and row[2]>0]))
    for comment_id, text, parent_id, date, username, avatar, user_id in comments:
        official = is_official_user(user_id)
        if official and parent_id is not None and parent_id < 0:
            text = official_review_reply_body(text)
        comment_list.append({
            "id": comment_id,
            "comment": text,
            "parent_id": parent_id,
            "created_at": str(date),
            "username": username,
            "avatar_url": avatar,
            "user_id": user_id,
            "is_official": official,
            "staff_badge": badges.get(str(user_id)),
            "own_official_reply": comment_id in owned,
        })
    return jsonify(comment_list)


@app.route("/book/<int:book_id>/comments", methods=["POST"])
@app.route("/book/<slug>/<int:book_id>/comments", methods=["POST"])
@limiter.limit(USER_ACTION_RATELIMIT)
def add_comment(book_id, slug=None):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("comment"), str):
        return jsonify({"error": "A comment is required"}), 400
    comment = data["comment"].strip()
    parent_id = data.get("parent_id")
    if not 1 <= len(comment) <= 5000:
        return jsonify({"error": "Comment must contain 1–5,000 characters"}), 400
    if parent_id is not None and (type(parent_id) is not int or parent_id < 1):
        return jsonify({"error": "Invalid parent comment"}), 400

    from account_store import Store

    with Store(mysql).transaction() as cur:
        cur.execute("SELECT id FROM documents WHERE id=%s AND approved=1", (book_id,))
        if not cur.fetchone():
            return jsonify({"error": "Book not found"}), 404
        if parent_id is not None:
            cur.execute(
                "SELECT id FROM book_comments WHERE id=%s AND book_id=%s AND parent_id IS NULL FOR UPDATE",
                (parent_id, book_id),
            )
            if not cur.fetchone():
                return jsonify({"error": "Parent comment not found for this book"}), 400
        cur.execute(
            "INSERT INTO book_comments (book_id, user_id, parent_id, comment) VALUES (%s, %s, %s, %s)",
            (book_id, session["user_id"], parent_id, comment),
        )
        new_comment_id = cur.lastrowid

    award_points(session["user_id"], 2, book_id)

    if not parent_id:
        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT uploaded_by, title, slug FROM documents WHERE id = %s", (book_id,)
        )
        book_info = cur.fetchone()
        cur.close()
        if book_info and book_info[0] and book_info[0] != session["user_id"]:
            uploader_id = book_info[0]
            book_title = book_info[1]
            book_slug = book_info[2] or str(book_id)
            snippet = comment[:60] + ("..." if len(comment) > 60 else "")
            msg = f'💬 New comment on <em>{book_title}</em><br><small class="text-muted">&ldquo;{snippet}&rdquo;</small>'
            metadata = {
                "book_id": book_id,
                "comment_id": new_comment_id,
                "actor_user_id": session["user_id"],
            }
            create_notification(
                uploader_id,
                "general_comment",
                msg,
                f"/book/{book_slug}/{book_id}#discussion",
                metadata,
            )
    else:
        cur = mysql.connection.cursor()
        cur.execute(
            """
            SELECT c.user_id, d.title, d.slug
            FROM book_comments c
            JOIN documents d ON c.book_id = d.id
            WHERE c.id = %s
        """,
            (parent_id,),
        )
        parent_info = cur.fetchone()
        cur.close()
        if parent_info and parent_info[0] != session["user_id"]:
            parent_author_id = parent_info[0]
            book_title = parent_info[1]
            book_slug = parent_info[2] or str(book_id)
            reply_username = session.get("user_name")
            snippet = comment[:60] + ("..." if len(comment) > 60 else "")
            msg = f'<strong>{reply_username}</strong> replied to your comment on <em>{book_title}</em><br><small class="text-muted">&ldquo;{snippet}&rdquo;</small>'
            metadata = {
                "book_id": book_id,
                "comment_id": new_comment_id,
                "parent_comment_id": parent_id,
                "actor_user_id": session["user_id"],
            }
            create_notification(
                parent_author_id,
                "reply",
                msg,
                url_for(
                    "book_detail", slug=book_slug, book_id=book_id, _anchor="discussion"
                ),
                metadata,
            )

    return jsonify({"success": True})


# ================== NOTIFICATION DIGEST ==================
def _book_matches_categories(book_category, selected_categories):
    if not selected_categories:
        return True
    return book_category in selected_categories


def _send_book_digest_to_user(user, books, digest_type, period_key):
    uid, email = user[0], user[2]
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT favorite_categories FROM user_preferences WHERE user_id = %s", (uid,)
    )
    row = cur.fetchone()
    cur.close()

    selected = []
    if row and row[0]:
        try:
            selected = json.loads(row[0])
            if not isinstance(selected, list):
                selected = []
        except Exception:
            selected = []

    matching = [b for b in books if _book_matches_categories(b[3], selected)]
    if not matching:
        return False

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT id FROM notification_digest_log WHERE user_id=%s AND digest_type=%s AND period_key=%s",
        (uid, digest_type, period_key),
    )
    if cur.fetchone():
        cur.close()
        return False

    book_list = [
        {
            "id": b[0],
            "title": b[1],
            "author": b[2],
            "category": b[3],
            "description": b[4],
            "image_url": b[5] if len(b) > 5 else None,
        }
        for b in matching
    ]

    html = make_digest_email(book_list)

    body = "\n".join(f"{b[1]} by {b[2]} ({b[3]})" for b in matching)
    sent = send_email_notification(
        "New books digest - DocoDive", email, body, html_body=html
    )
    if sent:
        cur.execute(
            "INSERT INTO notification_digest_log (user_id, digest_type, period_key) VALUES (%s, %s, %s)",
            (uid, digest_type, period_key),
        )
        mysql.connection.commit()
    cur.close()
    return sent


def send_daily_book_digest():
    now = datetime.utcnow()
    since = now - timedelta(hours=24)
    period_key = now.strftime("%Y-%m-%d")

    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT u.id, u.username, u.email
        FROM user_preferences up
        JOIN users u ON u.id = up.user_id
        WHERE up.notify_new_books = '1' AND up.email_frequency = 'daily'
    """)
    users = cur.fetchall()
    cur.execute(
        """
        SELECT d.id, d.title, d.author, c.level, d.description
        FROM documents d JOIN categories c ON d.category_id = c.id
        WHERE d.approved_at >= %s
    """,
        (since,),
    )
    books = cur.fetchall()
    cur.close()

    sent_count = 0
    for user in users:
        if _send_book_digest_to_user(user, books, "daily", period_key):
            sent_count += 1
    return {"success": True, "digest": "daily", "emails_sent": sent_count}


def send_weekly_book_digest():
    now = datetime.utcnow()
    since = now - timedelta(days=7)
    period_key = now.strftime("%Y-%W")

    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT u.id, u.username, u.email
        FROM user_preferences up
        JOIN users u ON u.id = up.user_id
        WHERE up.notify_new_books = '1' AND up.email_frequency = 'weekly'
    """)
    users = cur.fetchall()
    cur.execute(
        """
        SELECT d.id, d.title, d.author, c.level, d.description
        FROM documents d JOIN categories c ON d.category_id = c.id
        WHERE d.approved_at >= %s
    """,
        (since,),
    )
    books = cur.fetchall()
    cur.close()

    sent_count = 0
    for user in users:
        if _send_book_digest_to_user(user, books, "weekly", period_key):
            sent_count += 1
    return {"success": True, "digest": "weekly", "emails_sent": sent_count}


@app.route("/internal/notification-digest/<digest_type>", methods=["POST"])
def notification_digest(digest_type):
    provided = request.headers.get("X-Cron-Secret", "")
    if (
        not CRON_SECRET
        or not provided
        or not hmac.compare_digest(str(CRON_SECRET), str(provided))
    ):
        return jsonify({"error": "Unauthorized"}), 401

    if digest_type == "daily":
        return jsonify(send_daily_book_digest())
    if digest_type == "weekly":
        return jsonify(send_weekly_book_digest())
    return jsonify({"error": "Invalid digest type"}), 400


def make_digest_email(books):
    """Use the shared transactional identity for genuine catalogue additions."""
    cards=[]
    for book in books:
        title=_safe(book.get("title") or "Untitled book")
        author=_safe(book.get("author") or "Unknown author")
        category=_safe(book.get("category") or "Library")
        description=_safe((book.get("description") or "")[:400])
        link=url_for("book_detail",slug=book.get("slug") or str(book.get("id")),book_id=book.get("id"),_external=True)
        cards.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:20px 0;border:1px solid #D9E0EF;border-radius:12px;"><tr><td style="padding:20px;"><p style="margin:0;color:#7056AD;font-size:12px;">&#128214; {category}</p><h2 style="margin:10px 0;color:#17223D;font-size:20px;line-height:28px;">{title}</h2><p style="color:#52617A;">By {author}</p><p style="color:#52617A;line-height:24px;">{description}</p>{_email_button(link,"View book")}</td></tr></table>')
    content='<p>New additions for your reading list. Open a title to explore the book and reader feedback.</p>'+''.join(cards)
    content+=_email_button(url_for("home",_external=True),"Explore the library")
    content+=f'<p style="font-size:14px;line-height:22px;">Manage book emails in your <a href="{_safe(url_for("user_preferences",_external=True))}">notification preferences</a>.</p>'
    return _email_layout("New books on DocoDive", "Your reading update", "Find your next read", content)


def _digest_scheduler_loop():
    """Background scheduler: daily 8 PM PKT, weekly Sunday 8 PM PKT."""
    while True:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if now.hour == 15 and now.minute == 0:
            try:
                with app.app_context():
                    send_daily_book_digest()
                    if now.weekday() == 6:
                        send_weekly_book_digest()
            except Exception as e:
                app.logger.exception("Scheduled digest failed: %s", e)
            time.sleep(60)
        time.sleep(20)


def start_digest_scheduler():
    thread = threading.Thread(target=_digest_scheduler_loop, daemon=True)
    thread.start()
    app.logger.info("Digest scheduler started")


# ================== LEGAL PAGES ==================
@app.route("/cookies")
def cookies_policy():
    return render_template("user/cookies.html")


@app.route("/contact")
def contact_page():
    return render_template("user/contact.html")


@app.route("/community-guidelines")
def community_guidelines():
    return render_template("user/community_guidelines.html")


@app.route("/accessibility")
def accessibility_page():
    return render_template("user/accessibility.html")


@app.route("/privacy")
def privacy_policy():
    return render_template("user/privacy.html")


@app.route("/terms")
def terms_of_service():
    return render_template("user/terms.html")


@app.route("/data-deletion")
def data_deletion():
    return render_template("user/data_deletion.html")


# ================== RUN ==================
@app.before_request
def redirect_legacy_resources():
    """301: legacy /resources/* URLs -> /book/* (SEO canonical)."""
    p = request.path
    if p != "/resources" and not p.startswith("/resources/"):
        return
    tail = p[len("/resources") :]
    if tail.startswith("/"):
        segs = tail.lstrip("/").split("/", 2)
        if len(segs) >= 2 and segs[1].isdigit():
            rest = ("/" + segs[2]) if len(segs) == 3 else ""
            new_url = f"/book/{segs[0]}/{segs[1]}{rest}"
            if request.query_string:
                new_url += "?" + request.query_string.decode()
            return redirect(new_url, code=301)
    return redirect("/books", code=301)


# Register after public routes; new services perform no startup database writes.
from account_routes import register_accounts, start_account_scheduler
from reader_signup import ReaderSignup

register_accounts(app, globals())
from assessment_routes import register_assessment

register_assessment(app, limiter, schema_check=require_assessment)
app.extensions["reader_recovery"] = ReaderRecovery(
    app.extensions["account_store"], app.extensions["studio_auth"], send_email_notification
)
app.extensions["reader_signup"] = ReaderSignup(
    app.extensions["account_store"], app.config["SECRET_KEY"], send_email_notification,
    app.extensions["account_lifecycle"], app.extensions["studio_auth"].throttle,
    _signup_username_allowed, _signup_welcome_message,
)
from team_workspace import register_team_workspace
register_team_workspace(app, globals())

# Register after user routes so legacy endpoint names remain available.
from admin.admin_routes import register_admin

register_admin(app, globals())

from seo import register_seo

app.config["PUBLIC_SITE_URL"] = os.getenv("PUBLIC_SITE_URL", "")
register_seo(app, globals())


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    if not debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        start_digest_scheduler()
        start_account_scheduler(app)

    app.run(host="0.0.0.0", port=port, debug=debug)
