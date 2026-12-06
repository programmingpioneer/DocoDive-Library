"""Browser-bound recovery codes and one-time reset links using existing security rows."""

import hmac
import re
import secrets
from datetime import timedelta
from urllib.parse import urlsplit

from email_design import build_security_email
from newsletter_presentation import newsletter_site_base
from studio_auth import AuthError


CODE_TTL = timedelta(minutes=10)
LINK_TTL = timedelta(minutes=30)
RESEND_DELAY = timedelta(minutes=1)
CODE_ATTEMPTS = 5
CODE_PURPOSE = "reader_recovery"
LINK_PURPOSE = "reader_reset_link"
TOKEN_PATTERN = r"[A-Za-z0-9_-]{43}"
INVALID_CODE = "This code is invalid or has expired. Request a new code if needed."


def recovery_origin(configured, *, production):
    if not isinstance(configured, str) or not configured or "?" in configured or "#" in configured:
        raise ValueError("A valid public origin is required for password recovery.")
    origin = newsletter_site_base(configured)
    parsed = urlsplit(origin)
    if production and (parsed.scheme != "https" or parsed.hostname in {"localhost", "127.0.0.1", "::1"}):
        raise ValueError("Password recovery requires a public HTTPS origin in production.")
    return origin


def recovery_telemetry(event, hint):
    """Keep credentials and recovery identifiers out of Sentry events and traces."""
    url = (event.get("request") or {}).get("url") or ""
    if re.search(r"/(forgot-password|verify-code|reset-password|api/brevo/webhook)(?:[/?#]|$)", url):
        return None
    return event


def reset_digest(auth, token):
    if isinstance(token, str) and re.fullmatch(TOKEN_PATTERN, token):
        return auth.digest("reader-reset-link:" + token)
    return None


def reset_address_digest(auth, address):
    return auth.digest("reader-reset-address:" + address)


class ReaderRecovery:
    def __init__(self, store, auth, send_mail, *, clock=None):
        self.store, self.auth, self.send_mail = store, auth, send_mail
        self.clock = clock or auth.clock

    def _binding(self, browser, address):
        return self.auth.digest(f"reader-recovery-browser:{browser}:{address}")

    def _code_hash(self, challenge, code):
        return self.auth.digest(f"reader-recovery-code:{challenge}:{code}")

    def _send(self, subject, address, text, html):
        try:
            return bool(self.send_mail(subject, address, text, html_body=html))
        except Exception:
            return False

    def start(self, email, browser, ip):
        self.auth.throttle("reader-recovery-send-ip:" + ip, 20, 3600)
        try:
            # Scope the address quota to the client so other clients can still start recovery.
            self.auth.throttle(f"reader-recovery-address-client:{ip}:{email.casefold()}", 5, 3600)
        except AuthError:
            return
        with self.store.transaction() as cur:
            cur.execute("SELECT id,email FROM users WHERE email=%s FOR UPDATE", (email,))
            user = cur.fetchone()
            if not user:
                return
            uid, address = user
            binding = self._binding(browser, address)
            now = self.clock()
            cur.execute(
                "SELECT challenge_id FROM security_otp WHERE user_id=%s AND purpose=%s "
                "AND binding_hash=%s AND created_at>%s LIMIT 1 FOR UPDATE",
                (uid, CODE_PURPOSE, binding, now - RESEND_DELAY),
            )
            if cur.fetchone():
                return
            challenge = secrets.token_hex(32)
            code = f"{secrets.randbelow(1_000_000):06d}"
            # A successful resend must never reissue the previous code.
            cur.execute(
                "SELECT challenge_id,code_hash FROM security_otp WHERE user_id=%s AND purpose=%s "
                "AND binding_hash=%s AND expires_at>%s AND consumed_at IS NULL AND sent=1 FOR UPDATE",
                (uid, CODE_PURPOSE, binding, now),
            )
            previous = cur.fetchall()
            while any(hmac.compare_digest(self._code_hash(key, code), digest) for key, digest in previous):
                code = f"{secrets.randbelow(1_000_000):06d}"
            self._insert(cur, challenge, CODE_PURPOSE, uid, binding, self._code_hash(challenge, code), now, CODE_TTL)

        message = build_security_email("Your DocoDive password recovery code", code, 10, "Password recovery")
        delivered = self._send(message["subject"], address, message["text"], message["html"])
        self._finish_delivery(challenge, CODE_PURPOSE, uid, address, delivered, replace_binding=binding)

    def _insert(self, cur, challenge, purpose, uid, binding, code_hash, now, ttl):
        cur.execute(
            "INSERT INTO security_otp (challenge_id,purpose,user_id,binding_hash,code_hash,created_at,expires_at,attempts,sent) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,0,0)",
            (challenge, purpose, uid, binding, code_hash, now, now + ttl),
        )

    def _finish_delivery(self, key, purpose, uid, address, delivered, *, replace_binding=None):
        with self.store.transaction() as cur:
            # Always lock the account before its credentials, as in ReaderSettings.
            cur.execute("SELECT email FROM users WHERE id=%s FOR UPDATE", (uid,))
            user = cur.fetchone()
            if delivered and replace_binding is not None:
                cur.execute(
                    "SELECT challenge_id FROM security_otp WHERE user_id=%s AND purpose=%s "
                    "AND binding_hash=%s ORDER BY created_at DESC,challenge_id DESC LIMIT 1 FOR UPDATE",
                    (uid, purpose, replace_binding),
                )
                delivered = cur.fetchone() == (key,)
            if delivered and user == (address,):
                cur.execute(
                    "UPDATE security_otp SET sent=1 WHERE challenge_id=%s AND purpose=%s "
                    "AND sent=0 AND consumed_at IS NULL AND expires_at>%s",
                    (key, purpose, self.clock()),
                )
                if cur.rowcount == 1:
                    if replace_binding is not None:
                        cur.execute(
                            "UPDATE security_otp SET consumed_at=%s WHERE user_id=%s AND purpose=%s "
                            "AND binding_hash=%s AND challenge_id<>%s AND sent=1 AND consumed_at IS NULL",
                            (self.clock(), uid, purpose, replace_binding, key),
                        )
                    return True
            cur.execute(
                "UPDATE security_otp SET consumed_at=%s WHERE challenge_id=%s AND purpose=%s AND consumed_at IS NULL",
                (self.clock(), key, purpose),
            )
        return False

    def verify(self, email, browser, code, ip, *, link_for, render_mail):
        self.auth.throttle("reader-recovery-verify-ip:" + ip, 30, 900)
        issued = None
        with self.store.transaction() as cur:
            cur.execute("SELECT id,email FROM users WHERE email=%s FOR UPDATE", (email,))
            user = cur.fetchone()
            if user:
                uid, address = user
                binding = self._binding(browser, address)
                now = self.clock()
                cur.execute(
                    "SELECT challenge_id,code_hash,attempts FROM security_otp WHERE user_id=%s AND purpose=%s "
                    "AND binding_hash=%s AND sent=1 AND consumed_at IS NULL AND expires_at>%s "
                    "ORDER BY created_at DESC,challenge_id DESC LIMIT 1 FOR UPDATE",
                    (uid, CODE_PURPOSE, binding, now),
                )
                row = cur.fetchone()
                if row and row[2] < CODE_ATTEMPTS:
                    challenge, digest, attempts = row
                    if re.fullmatch(r"[0-9]{6}", code) and hmac.compare_digest(digest, self._code_hash(challenge, code)):
                        raw_token = secrets.token_urlsafe(32)
                        key = reset_digest(self.auth, raw_token)
                        self._insert(cur, key, LINK_PURPOSE, uid, reset_address_digest(self.auth, address), key, now, LINK_TTL)
                        cur.execute("UPDATE security_otp SET consumed_at=%s WHERE challenge_id=%s", (now, challenge))
                        issued = (uid, address, raw_token, key)
                    else:
                        attempts += 1
                        cur.execute(
                            "UPDATE security_otp SET attempts=%s,consumed_at=%s WHERE challenge_id=%s",
                            (attempts, now if attempts == CODE_ATTEMPTS else None, challenge),
                        )
        if issued is None:
            raise AuthError(INVALID_CODE)
        uid, address, raw_token, key = issued
        link = link_for(raw_token)
        delivered = self._send(
            "Reset Your DocoDive Password", address,
            f"Open this link to reset your password. It expires in 30 minutes. {link}",
            render_mail(link),
        )
        if not self._finish_delivery(key, LINK_PURPOSE, uid, address, delivered):
            raise AuthError("The reset link could not be sent. Request a new recovery code and try again.", 503)
