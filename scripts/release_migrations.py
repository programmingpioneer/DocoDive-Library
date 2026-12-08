"""The ordered release batch and the state machine behind scripts/run_all.py."""

from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from ipaddress import ip_address
from pathlib import Path
import re

import mysql.connector

from database_config import database_tls
from database_schema import SchemaMismatch, _index, _indexes, require_review_likes


ROOT = Path(__file__).resolve().parents[1]
LEDGER = "release_migration_log"
ORDER = (
    ("reader-signup", "20261116_reader_signup.sql", "165f3181aa50b053c150ceac8c8f551eac95a9dc13f998f885cad47de3d1b7d5"),
    ("newsletter-welcomes", "20261106_newsletter_welcomes.sql", "c99ff48406803ddbb1a56497d158531c6874a77fa311956af4873684263d6302"),
    ("review-likes", "20261203_review_likes.sql", "45fabc7709103cd3013c62aef47ddcea0b50ed79cb23bb66b97d13dac640852a"),
    ("review-like-count", "20261206_review_like_count.sql", "5f7c4335b862a41a7cae75606a79083a46bce17399b2a5eaa17384696cd29a3c"),
    ("optional-review-books", "20261106_optional_review_books.sql", "ff59f3a259eec36888c1088718fdc7371367d09f9802e46fe2107b6219656f6d"),
)
TARGET_VARIABLE = {"review-likes": "@docodive_review_target",
                   "review-like-count": "@docodive_review_count_target"}


class ReleaseError(Exception):
    """Safe, static diagnostics for an operation the runner cannot perform."""


@dataclass(frozen=True)
class Package:
    name: str
    filename: str
    checksum: str
    statements: tuple
    legacy_fingerprints: tuple


def split_statements(sql):
    """Split these static SQL files without splitting quoted strings or identifiers."""
    result, tokens = [], []
    pattern = re.compile(r"""(?P<quoted>'(?:''|\\.|[^'\\])*'|"(?:\"\"|\\.|[^"\\])*"|\x60(?:\x60\x60|[^\x60])*\x60)
        |(?P<comment>--(?=\s|$)[^\n]*|\#[^\n]*|/\*[\s\S]*?\*/)
        |(?P<end>;)|(?P<plain>[^'"`;/#-]+|/(?!\*)|-)""", re.X)
    position = 0
    while position < len(sql):
        token = pattern.match(sql, position)
        if not token or (token.lastgroup == "comment" and token[0].startswith(("/*!", "/*+"))):
            raise ReleaseError("Unsupported quoting or executable SQL comment.")
        position = token.end()
        if token.lastgroup == "end":
            statement = "".join(tokens).strip()
            if statement:
                result.append(statement)
            tokens.clear()
        else:
            tokens.append(" " if token.lastgroup == "comment" else token[0])
    if "".join(tokens).strip():
        raise ReleaseError("Unterminated migration statement.")
    return result


def packages():
    result = []
    for name, filename, expected in ORDER:
        # Canonical LF hashes are identical on Windows and on the Linux release runner.
        sql = (ROOT / "migrations" / filename).read_text(encoding="utf-8")
        checksum = sha256(sql.encode()).hexdigest()
        if checksum != expected:
            raise ReleaseError(f"Checksum changed for {name}.")
        fingerprints = (checksum[:32], sha256(sql.replace("\n", "\r\n").encode()).hexdigest()[:32])
        result.append(Package(name, filename, checksum, tuple(split_statements(sql)), fingerprints))
    return result


def connect(target, env):
    fields = ("HOST", "PORT", "DATABASE", "USER", "ACCOUNT")
    expected = [env.get(f"MIGRATION_EXPECTED_{field}") for field in fields]
    actual = [env.get(key) for key in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER")]
    if not all(expected) or actual != expected[:4] or not env.get("DB_PASSWORD"):
        raise ReleaseError("The connection settings do not match the pinned release target.")
    host, port, database, user = actual
    # Starter can share a gateway hostname across instances. Pin the full login as well.
    try:
        loopback = ip_address(host).is_loopback
    except ValueError:
        loopback = host.lower().rstrip(".") == "localhost"
    if target == "local":
        valid = loopback and database == "docodive_release_fixture"
    elif target == "staging":
        valid = not loopback and database == "docodive_staging"
    else:
        valid = (target == "production" and not loopback and
                 database not in {"docodive_staging", "docodive_release_fixture"} and
                 not database.startswith("docodive_staging_"))
    if not valid:
        raise ReleaseError("The database is outside the selected release environment.")
    tls = database_tls(host, env)
    if target != "local" and tls.get("ssl_disabled"):
        raise ReleaseError("Hosted releases require verified TLS.")
    connection = mysql.connector.connect(
        **({"host": host} | tls), port=int(port), database=database, user=user,
        password=env["DB_PASSWORD"], use_pure=True, autocommit=True,
        connection_timeout=10, read_timeout=90, write_timeout=30,
    )
    try:
        session = Session(connection)
        selected, account = session.query("SELECT DATABASE(), CURRENT_USER()", one=True)
        cipher = session.query("SHOW SESSION STATUS LIKE 'Ssl_cipher'", one=True)
        if (selected, account) != (database, expected[4]) or (
            target != "local" and (not cipher or not cipher[1])
        ):
            raise ReleaseError("The authenticated account, schema or TLS session did not match.")
    except BaseException:
        connection.close()
        raise
    return connection


class Session:
    def __init__(self, connection):
        self.connection = connection

    def query(self, sql, args=(), one=False):
        with self.connection.cursor() as cursor:
            cursor.execute(sql, args)
            rows = cursor.fetchall() if cursor.with_rows else []
            return (rows[0] if rows else None) if one else rows


def base_table(session, name):
    row = session.query(
        "SELECT TABLE_TYPE,ENGINE FROM information_schema.TABLES "
        "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s", (name,), one=True,
    )
    if row and row != ("BASE TABLE", "InnoDB"):
        raise ReleaseError("An expected InnoDB base table has an incompatible definition.")
    return bool(row)


def columns(session, table):
    rows = session.query(
        "SELECT COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE,COLUMN_DEFAULT,EXTRA,COLLATION_NAME "
        "FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s",
        (table,),
    )
    return {row[0]: (re.sub(r"^(int|tinyint|bigint)\(\d+\)", r"\1", row[1].lower()), *row[2:])
            for row in rows}


SIGNUP = {
    "binding_hash": ("char(64)", "NO", None), "email": ("varchar(254)", "NO", None),
    "first_name": ("varchar(50)", "NO", None), "last_name": ("varchar(50)", "NO", None),
    "password_hash": ("varchar(255)", "NO", None), "code_hash": ("char(64)", "NO", None),
    "code_expires_at": ("datetime(6)", "NO", None), "expires_at": ("datetime(6)", "NO", None),
    "resend_at": ("datetime(6)", "NO", None), "attempts": ("int", "NO", "0"),
    "sent": ("tinyint", "NO", "0"),
}
NEWSLETTER = {
    "email_key": ("char(64)", "NO", None), "welcome_status": ("varchar(12)", "NO", "claimed"),
    "claimed_at": ("datetime(6)", "NO", None), "completed_at": ("datetime(6)", "YES", None),
}


def book_columns(session):
    result = {}
    for table in ("reviews", "book_comments"):
        column = columns(session, table).get("book_id")
        if (not base_table(session, table) or not column or column[3] or
            not re.fullmatch(r"(?:tinyint|smallint|mediumint|int|bigint)(?:\(\d+\))?(?: unsigned)?",
                             column[0]) or
            (column[2] is not None and not re.fullmatch(r"-?\d+", str(column[2])))):
            raise ReleaseError("Review book references are incompatible.")
        keys = _indexes(session, (table,))
        if any(key[1] == "PRIMARY" and "book_id" in parts for key, parts in keys.items()):
            raise ReleaseError("A review book reference is part of a primary key.")
        result[table] = column
    return result


def verify_baseline(session):
    book_columns(session)
    for table in ("users", "reviews"):
        parent = columns(session, table).get("id")
        if (not base_table(session, table) or not parent or parent[1] != "NO" or
            not re.fullmatch(r"(?:tinyint|smallint|mediumint|int|bigint)(?:\(\d+\))?(?: unsigned)?",
                             parent[0])):
            raise ReleaseError("Review ownership parent keys are incompatible.")
        _index(_indexes(session, (table,)), table, ["id"], unique=True, primary=True)
    checks = session.query("SELECT @@SESSION.foreign_key_checks,@@GLOBAL.foreign_key_checks", one=True)
    if checks != (1, 1):
        raise ReleaseError("Foreign key checks must remain enabled.")


def observe(session, name):
    if name in {"reader-signup", "newsletter-welcomes"}:
        signup = name == "reader-signup"
        table, contract = ("pending_signup", SIGNUP) if signup else ("newsletter_welcomes", NEWSLETTER)
        if not base_table(session, table):
            return "absent"
        actual = columns(session, table)
        if any(actual.get(key, ())[:3] != definition or actual[key][3]
               for key, definition in contract.items()):
            return "invalid"
        if not signup and actual["email_key"][4] != "ascii_bin":
            return "invalid"
        keys = _indexes(session, (table,))
        _index(keys, table, ["binding_hash" if signup else "email_key"], unique=True, primary=True)
        if signup:
            _index(keys, table, ["expires_at"])
    elif name == "review-likes":
        if not base_table(session, "review_likes"):
            return "absent"
        require_review_likes(session)
        keys = _indexes(session, ("review_likes",))
        if keys.get(("review_likes", "review_likes_voter_review", 0)) != ["user_id", "review_id"]:
            return "invalid"
    elif name == "review-like-count":
        counter = columns(session, "reviews").get("like_count")
        if counter and (counter[:3] != ("int", "NO", "0") or counter[3]):
            return "invalid"
        if not counter:
            return "absent"
        if not base_table(session, "review_likes"):
            return "invalid"
        if session.query(
            "SELECT 1 FROM reviews r LEFT JOIN (SELECT review_id,COUNT(*) AS votes "
            "FROM review_likes GROUP BY review_id) l ON l.review_id=r.id "
            "WHERE r.like_count<>COALESCE(l.votes,0) LIMIT 1", one=True,
        ):
            return "invalid"
    elif name == "optional-review-books":
        book_ids = book_columns(session)
        return "complete" if all(col[1] == "YES" for col in book_ids.values()) else "absent"
    return "complete"


def legacy_state(session, package):
    if not base_table(session, "statement_log"):
        return "none"
    fingerprints = package.legacy_fingerprints
    statements = {sha256(re.sub(r"\s+", " ", s).strip().lower().encode()).hexdigest()[:16]
                  for s in package.statements}
    markers = tuple(set(fingerprints) | statements)
    present = {row[0] for row in session.query(
        f"SELECT hash FROM statement_log WHERE hash IN ({','.join(['%s'] * len(markers))})",
        markers,
    )}
    if present.intersection(fingerprints) or statements.issubset(present):
        return "complete"
    return "partial" if present else "none"


def classify(recorded, observed, legacy):
    if recorded == "applied":
        return "applied" if observed == "complete" else "drift"
    if recorded in {"running", "partial"} or legacy == "partial":
        return "partial"
    if observed == "invalid":
        return "drift"
    if recorded == "failed":
        return "failed"
    if observed == "complete":
        return "reconcile"
    return "partial" if legacy == "complete" else "pending"


def state(session, batch):
    old = {}
    if base_table(session, LEDGER):
        contract = columns(session, LEDGER)
        if (contract.get("checksum") != ("char(64)", "NO", None, "", "ascii_bin") or
            contract.get("migration_id") != ("varchar(64)", "NO", None, "", "ascii_bin") or
            not {"state", "source", "updated_at"}.issubset(contract)):
            raise ReleaseError("The release ledger has an incompatible definition.")
        _index(_indexes(session, (LEDGER,)), LEDGER, ["migration_id"], unique=True, primary=True)
        old = {name: (checksum, status) for name, checksum, status in session.query(
            f"SELECT migration_id, checksum, state FROM {LEDGER}"
        )}
    if set(old) - {item.name for item in batch}:
        raise ReleaseError("The target ledger contains versions beyond this release.")
    result = {}
    for item in batch:
        checksum, recorded = old.get(item.name, (item.checksum, None))
        if checksum != item.checksum or recorded not in {None, "running", "partial", "failed", "applied"}:
            raise ReleaseError(f"Ledger mismatch for {item.name}.")
        try:
            observed = observe(session, item.name)
        except SchemaMismatch:
            observed = "invalid"
        legacy = "none" if recorded else legacy_state(session, item)
        result[item.name] = classify(recorded, observed, legacy)
    return result


def check_plan(plan, approved):
    if any(status not in {"pending", "applied", "reconcile"} for status in plan.values()):
        raise ReleaseError("A drifted, failed or partial migration needs reviewed reconciliation.")
    if [f"{name}:{status}" for name, status in plan.items() if status != "applied"] != approved:
        raise ReleaseError("The pending migration plan changed since approval.")


@contextmanager
def migration_lock(session, contender=None):
    database = session.query("SELECT DATABASE()", one=True)[0]
    name = "docodive-release-" + sha256(database.encode()).hexdigest()[:40]
    if session.query("SELECT GET_LOCK(%s,0)", (name,), one=True) != (1,):
        raise ReleaseError("The release lock is unavailable.")
    try:
        if session.query("SELECT IS_USED_LOCK(%s)=CONNECTION_ID()", (name,), one=True) != (1,):
            raise ReleaseError("This session does not own the release lock.")
        if contender and contender.query("SELECT GET_LOCK(%s,0)", (name,), one=True) != (0,):
            raise ReleaseError("A second session did not respect the release lock.")
        yield database
    finally:
        # Closing the same connection also releases the advisory lock after a disconnect.
        try:
            session.query("SELECT RELEASE_LOCK(%s)", (name,), one=True)
        except mysql.connector.Error:
            session.connection.close()


def record(session, item, status, source):
    session.query(
        f"INSERT INTO {LEDGER} (migration_id,checksum,state,source) VALUES (%s,%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE state=%s,source=%s,updated_at=CURRENT_TIMESTAMP",
        (item.name, item.checksum, status, source, status, source),
    )


def apply(connection, batch, approved, *, resolve=None, contender=None):
    session = Session(connection)
    with migration_lock(session, contender) as database:
        verify_baseline(session)
        plan = state(session, batch)
        if resolve:
            # A separate reviewed action can record a genuinely complete interrupted file.
            # Incomplete DDL or counters need exact forward repair before reconciliation.
            item = next((item for item in batch if item.name == resolve), None)
            if (not item or plan[resolve] not in {"partial", "failed"} or
                approved != [f"{resolve}:{plan[resolve]}"] or observe(session, resolve) != "complete" or
                any(plan[p.name] != "applied" for p in batch[:batch.index(item)])):
                raise ReleaseError("The selected migration cannot be reconciled as complete.")
        else:
            check_plan(plan, approved)
            if all(status == "applied" for status in plan.values()):
                return plan
        session.query(f"""CREATE TABLE IF NOT EXISTS {LEDGER} (
            migration_id VARCHAR(64) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
            checksum CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
            state VARCHAR(12) NOT NULL,
            source VARCHAR(24) NOT NULL,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB""")
        if resolve:
            record(session, item, "applied", "reviewed-repair")
            return state(session, batch)
        for item in batch:
            previous = plan[item.name]
            if previous == "applied":
                continue
            if previous == "reconcile":
                source = "legacy-verified" if legacy_state(session, item) == "complete" else "schema-verified"
                record(session, item, "applied", source)
                continue
            # Persist intent before any non-transactional DDL can reach the server.
            record(session, item, "running", "executed")
            dispatched = False
            try:
                if item.name == "review-like-count":
                    require_review_likes(session)
                if item.name in TARGET_VARIABLE:
                    session.query(f"SET {TARGET_VARIABLE[item.name]}=%s", (database,))
                for statement in item.statements:
                    dispatched = True
                    session.query(statement)
                if observe(session, item.name) != "complete":
                    raise ReleaseError(f"Post-migration schema check failed for {item.name}.")
                record(session, item, "applied", "executed")
            except (mysql.connector.Error, SchemaMismatch, ReleaseError):
                try:
                    record(session, item, "partial" if dispatched else "failed", "executed")
                except mysql.connector.Error:
                    # A lost connection leaves the durable 'running' marker for inspection.
                    pass
                raise
        result = state(session, batch)
        if any(status != "applied" for status in result.values()):
            raise ReleaseError("Post-release migration state did not converge.")
        return result
