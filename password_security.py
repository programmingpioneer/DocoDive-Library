"""Argon2id for new passwords, with compatibility for existing Werkzeug hashes."""

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from werkzeug.security import check_password_hash as check_legacy_hash

_hasher = PasswordHasher()

_COMMON_READER_PASSWORDS = frozenset({
    "password12345678", "password123456789", "123456789012345",
    "1234567890123456", "12345678901234567890", "qwertyuiopasdfgh",
    "qwertyuiopasdfghjkl", "qwertyuiop123456", "letmeinletmeinletmein",
    "passwordpassword", "correcthorsebatterystaple", "docodivepassword",
    "administrator123", "iloveyouiloveyou", "changemechangeme",
})


def validate_reader_password(password, *, email=""):
    if not isinstance(password, str) or not 15 <= len(password) <= 128:
        raise ValueError("Choose a password with 15–128 characters.")
    normalized = password.strip().casefold()
    if (not normalized or normalized in _COMMON_READER_PASSWORDS
            or (email and normalized == email.casefold())
            or any(normalized == normalized[:width] * (len(normalized) // width)
                   for width in range(1, 5))):
        raise ValueError("That password is easy to guess. Choose a different one.")


def generate_password_hash(password):
    return _hasher.hash(password)


def check_password_hash(encoded, password):
    if not encoded or not isinstance(password, str) or len(password) > 1024:
        return False
    if encoded.startswith("$argon2"):
        try:
            return _hasher.verify(encoded, password)
        except (VerificationError, InvalidHashError):
            return False
    try:
        return check_legacy_hash(encoded, password)
    except (ValueError, TypeError):
        return False


def needs_rehash(encoded):
    return not encoded.startswith("$argon2") or _hasher.check_needs_rehash(encoded)
