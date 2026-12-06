"""Shared certificate and hostname policy for every MySQL connector."""

import ipaddress
import ssl
from pathlib import Path

_DEFAULT_CA = Path(__file__).with_name("ssl") / "isrgrootx.pem"
_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


def _flag(environment, name, default):
    raw = environment.get(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value in _TRUE:
        return True
    if value in _FALSE:
        return False
    raise ValueError(f"Invalid boolean in {name}.")


def database_tls(host, environment, *, default_ca=_DEFAULT_CA):
    if not isinstance(host, str) or not host or host != host.strip():
        raise ValueError("A valid database host is required.")
    try:
        loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = host.lower() == "localhost"
    unsafe = _flag(environment, "DB_ALLOW_INSECURE_LOOPBACK", False)
    verify_cert = _flag(environment, "MYSQL_SSL_VERIFY_CERT", True)
    verify_identity = _flag(environment, "MYSQL_SSL_VERIFY_IDENTITY", True)
    if unsafe and loopback:
        # Resolve localhost without using the machine's DNS or hosts override.
        return {"ssl_disabled": True, "host": "127.0.0.1" if host.lower() == "localhost" else host}
    if unsafe or not (verify_cert and verify_identity):
        raise ValueError("Database TLS requires certificate and hostname verification.")
    ca = environment.get("MYSQL_SSL_CA") or default_ca
    try:
        ca_path = str(Path(ca).resolve(strict=True))
        ssl.create_default_context(cafile=ca_path)
    except (OSError, ValueError, RuntimeError):
        raise ValueError("The configured database CA cannot be loaded.") from None
    return {"ssl_ca": ca_path, "ssl_disabled": False,
            "ssl_verify_cert": True, "ssl_verify_identity": True}
