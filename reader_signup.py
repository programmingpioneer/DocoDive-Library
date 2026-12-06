"""Verify a reader's email before creating an account or queuing its welcome."""

import hashlib
import hmac
import re
import secrets
import unicodedata
from datetime import datetime, timedelta
from math import ceil

from mysql.connector.errors import IntegrityError

from email_design import build_security_email
from password_security import generate_password_hash, validate_reader_password
from studio_auth import AuthError


CODE_TTL = timedelta(minutes=10)
SIGNUP_TTL = timedelta(minutes=30)
RESEND_DELAY = timedelta(seconds=60)
MAX_ATTEMPTS = 5


class SignupError(AuthError):
    pass


def _name_fragment(value):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", value).lower())


def username_candidates(first_name, last_name):
    first, last = _name_fragment(first_name), _name_fragment(last_name)
    names = (first + last, first + last[:1], last + first, first, last)
    yield from dict.fromkeys(name[:20] for name in names if len(name) >= 3)
    for base in dict.fromkeys((*names, "reader", "member", "r")):
        if base:
            yield base[:14] + f"{secrets.randbelow(1000000):06d}"
    for _ in range(8):
        yield "r" + secrets.token_hex(8)


def _email_hint(email):
    name, domain = email.rsplit("@", 1)
    return f"{name[:1]}•••@{domain}"


class ReaderSignup:
    def __init__(self, store, secret, send_mail, lifecycle, throttle,
                 username_allowed, welcome_message, *, clock=None):
        self.store = store
        self.secret = str(secret).encode()
        self.send_mail = send_mail
        self.lifecycle = lifecycle
        self.throttle = throttle
        self.username_allowed = username_allowed
        self.welcome_message = welcome_message
        self.clock = clock or datetime.utcnow

    def _digest(self, value):
        return hmac.new(self.secret, value.encode(), hashlib.sha256).hexdigest()

    def _binding(self, binding):
        if not binding:
            raise SignupError("Your signup session expired. Please start again.", 410)
        return self._digest(f"reader-signup-binding:{binding}")

    def _code_hash(self, key, code):
        return self._digest(f"reader-signup-code:{key}:{code}")

    def _new_code(self, key, previous=None):
        while True:
            code = f"{secrets.randbelow(1000000):06d}"
            digest = self._code_hash(key, code)
            if digest != previous:
                return code, digest

    def _allow_send(self, email, ip):
        self.throttle(f"reader-signup-send-ip:{ip}", 20, 3600)
        self.throttle(f"reader-signup-send-email:{email}", 5, 3600)

    def _read(self, key):
        return self.store.query(
            "SELECT email,resend_at,sent,expires_at FROM pending_signup "
            "WHERE binding_hash=%s AND expires_at>%s", (key, self.clock()), one=True
        )

    def _status(self, row):
        email, resend_at, sent, _ = row
        return dict(email_hint=_email_hint(email),
                    resend_after=max(0, ceil((resend_at - self.clock()).total_seconds())),
                    sent=bool(sent))

    def status(self, binding):
        row = self._read(self._binding(binding)) if binding else None
        return self._status(row) if row else None

    def cancel(self, binding):
        if binding:
            with self.store.transaction() as cur:
                cur.execute("DELETE FROM pending_signup WHERE binding_hash=%s", (self._binding(binding),))

    def prune(self):
        with self.store.transaction() as cur:
            cur.execute("DELETE FROM pending_signup WHERE expires_at<=%s LIMIT 1000", (self.clock(),))

    def start(self, binding, email, first_name, last_name, password, ip):
        try:
            validate_reader_password(password, email=email)
        except ValueError as error:
            raise SignupError(str(error)) from error
        key, now = self._binding(binding), self.clock()
        row = self._read(key)
        if row:
            if row[0] != email:
                raise SignupError("Choose Change email before starting with a different address.", 409)
            return self._status(row)
        self._allow_send(email, ip)
        password_hash = generate_password_hash(password)
        code, digest = self._new_code(key)
        with self.store.transaction() as cur:
            cur.execute("DELETE FROM pending_signup WHERE binding_hash=%s AND expires_at<=%s", (key, now))
            cur.execute(
                "INSERT IGNORE INTO pending_signup (binding_hash,email,first_name,last_name,"
                "password_hash,code_hash,code_expires_at,expires_at,resend_at,attempts,sent) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,0,0)",
                (key, email, first_name, last_name, password_hash, digest, now + CODE_TTL,
                 now + SIGNUP_TTL, now + RESEND_DELAY),
            )
            created = cur.rowcount == 1
        if created:
            return self._send(key, email, code, digest)
        row = self._read(key)
        if not row or row[0] != email:
            raise SignupError("This signup changed. Please start again.", 409)
        return self._status(row)

    def resend(self, binding, ip):
        key, now = self._binding(binding), self.clock()
        row = self._read(key)
        if not row:
            raise SignupError("Your signup session expired. Please start again.", 410)
        if row[1] > now:
            raise SignupError("Please wait before requesting another code.", 429)
        if row[3] - now < CODE_TTL:
            raise SignupError("To request a fresh code, choose Change email and start again.", 400)
        email = row[0]
        self._allow_send(email, ip)
        with self.store.transaction() as cur:
            cur.execute(
                "SELECT code_hash FROM pending_signup WHERE binding_hash=%s "
                "AND expires_at>%s AND resend_at<=%s FOR UPDATE", (key, now, now)
            )
            previous = cur.fetchone()
            if not previous:
                raise SignupError("This code request changed. Please wait and try again.", 429)
            code, digest = self._new_code(key, previous[0])
            cur.execute(
                "UPDATE pending_signup SET code_hash=%s,code_expires_at=%s,resend_at=%s,attempts=0,sent=0 "
                "WHERE binding_hash=%s",
                (digest, now + CODE_TTL, now + RESEND_DELAY, key),
            )
        return self._send(key, email, code, digest)

    def _send(self, key, email, code, digest):
        message = build_security_email("Verify your DocoDive email", code, 10, "Signup verification")
        try:
            accepted = bool(self.send_mail(message["subject"], email, message["text"], html_body=message["html"]))
        except Exception:
            accepted = False
        with self.store.transaction() as cur:
            cur.execute(
                "UPDATE pending_signup SET sent=%s, resend_at=CASE WHEN %s=1 THEN resend_at ELSE %s END "
                "WHERE binding_hash=%s AND code_hash=%s",
                (int(accepted), int(accepted), self.clock(), key, digest),
            )
        row = self._read(key)
        if not row:
            raise SignupError("Your signup session expired. Please start again.", 410)
        return self._status(row)

    def verify(self, binding, code, ip):
        key, now = self._binding(binding), self.clock()
        if not re.fullmatch(r"[0-9]{6}", code or ""):
            raise SignupError("Enter the six digits from your email.")
        self.throttle(f"reader-signup-verify-ip:{ip}", 60, 900)
        error = None
        with self.store.transaction() as cur:
            cur.execute(
                "SELECT email,first_name,last_name,password_hash,code_hash,code_expires_at,"
                "attempts,sent FROM pending_signup WHERE binding_hash=%s AND expires_at>%s FOR UPDATE",
                (key, now),
            )
            row = cur.fetchone()
            if not row:
                raise SignupError("Your signup session expired. Please start again.", 410)
            email, first_name, last_name, password_hash, digest, expires, attempts, sent = row
            if not sent:
                raise SignupError("Request a new code before verifying.")
            if now >= expires:
                raise SignupError("That code expired. Request a new code.")
            if attempts >= MAX_ATTEMPTS:
                raise SignupError("Too many incorrect codes. Request a new code.", 429)
            if not hmac.compare_digest(digest, self._code_hash(key, code)):
                cur.execute("UPDATE pending_signup SET attempts=attempts+1 WHERE binding_hash=%s", (key,))
                error = SignupError("That code is incorrect. Check your email and try again.")
            else:
                account = self._create_user(cur, email, first_name, last_name, password_hash)
                cur.execute("DELETE FROM pending_signup WHERE binding_hash=%s", (key,))
                if account is None:
                    error = SignupError("An account already uses this email. Sign in or reset your password.", 409)
        if error:
            raise error
        return account

    def _create_user(self, cur, email, first_name, last_name, password_hash):
        cur.execute("SELECT id FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            return None
        for username in username_candidates(first_name, last_name):
            if not self.username_allowed(username):
                continue
            cur.execute("SELECT id FROM users WHERE username=%s", (username,))
            if cur.fetchone():
                continue
            try:
                cur.execute(
                    "INSERT INTO users (username,email,password,first_name,last_name,verified) "
                    "VALUES (%s,%s,%s,%s,%s,1)",
                    (username, email, password_hash, first_name, last_name),
                )
            except IntegrityError as error:
                if error.errno != 1062:
                    raise
                cur.execute("SELECT id FROM users WHERE email=%s FOR UPDATE", (email,))
                if cur.fetchone():
                    return None
                continue
            uid = cur.lastrowid
            message = self.welcome_message(first_name, username)
            self.lifecycle.enqueue_message(cur, f"welcome:{uid}", uid, email,
                                           message["subject"], message["text"], message["html"])
            return dict(id=uid, username=username, email=email, first_name=first_name,
                        last_name=last_name, password_hash=password_hash)
        raise SignupError("We could not assign a reader handle. Please try again.", 503)
