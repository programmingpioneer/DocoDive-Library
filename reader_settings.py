"""Reader credential changes with the same session revocation as account deletion."""

import hmac

from password_security import generate_password_hash, check_password_hash, validate_reader_password
from reader_recovery import LINK_PURPOSE, reset_address_digest, reset_digest
from studio_auth import AuthError


class ReaderSettings:
    def __init__(self, store, auth, lifecycle, clock=None):
        self.store, self.auth, self.lifecycle = store, auth, lifecycle
        self.clock = clock or auth.clock

    @staticmethod
    def validate_new(password, confirmation):
        try:
            validate_reader_password(password)
        except ValueError as error:
            raise AuthError(str(error)) from error
        if password != confirmation:
            raise AuthError("The new passwords do not match.")

    def invalidate(self, cur, uid, email):
        self.lifecycle.revoke_all(cur, uid)
        cur.execute("DELETE FROM password_resets WHERE email=%s", (email,))
        cur.execute(
            "UPDATE security_otp SET consumed_at=%s WHERE user_id=%s AND consumed_at IS NULL",
            (self.auth.clock(), uid),
        )

    def change_password(self, uid, current, password, confirmation, ip):
        self.auth.throttle("password-change-ip:" + str(ip), 20, 900)
        self.auth.throttle("password-change-account:" + str(uid), 5, 900)
        self.validate_new(password, confirmation)
        if not isinstance(current, str) or not current or len(current) > 1024:
            raise AuthError("Enter your current password.")
        with self.store.transaction() as cur:
            cur.execute("SELECT password,email FROM users WHERE id=%s FOR UPDATE", (uid,))
            user = cur.fetchone()
            if not user or not check_password_hash(user[0], current):
                raise AuthError("Your current password is incorrect.")
            if check_password_hash(user[0], password):
                raise AuthError("Choose a new password different from your current password.")
            cur.execute("UPDATE users SET password=%s WHERE id=%s", (generate_password_hash(password), uid))
            self.invalidate(cur, uid, user[1])
        self.auth.audit("reader_password_changed", uid)

    def reset_password(self, token, password, confirmation):
        self.validate_new(password, confirmation)
        invalid = "This reset link is invalid or has expired. Start password recovery again."
        key = reset_digest(self.auth, token)
        if not key:
            raise AuthError(invalid)
        row = self.store.query("SELECT user_id FROM security_otp WHERE challenge_id=%s AND purpose=%s "
                               "AND sent=1 AND consumed_at IS NULL AND expires_at>%s",
                               (key, LINK_PURPOSE, self.clock()), one=True)
        if not row:
            raise AuthError(invalid)
        uid = row[0]
        with self.store.transaction() as cur:
            # Lock the user first, as in change_password, then recheck the token.
            cur.execute("SELECT email FROM users WHERE id=%s FOR UPDATE", (uid,))
            user = cur.fetchone()
            cur.execute("SELECT expires_at,binding_hash FROM security_otp WHERE challenge_id=%s AND purpose=%s "
                        "AND user_id=%s AND sent=1 AND consumed_at IS NULL FOR UPDATE", (key, LINK_PURPOSE, uid))
            reset = cur.fetchone()
            if (not user or not reset or reset[0] <= self.clock()
                    or not hmac.compare_digest(reset[1], reset_address_digest(self.auth, user[0]))):
                raise AuthError(invalid)
            cur.execute("UPDATE users SET password=%s WHERE id=%s", (generate_password_hash(password), uid))
            self.invalidate(cur, uid, user[0])
        self.auth.audit("reader_password_reset")
