"""Read-only compatibility gates for review voting, account erasure and assessment."""

import re

from database_resilience import DatabaseUnavailable


class SchemaMismatch(DatabaseUnavailable):
    def __init__(self, detail):
        super().__init__()
        self.detail = detail


def _filter(tables):
    return ", ".join(["%s"] * len(tables))


def _columns(store, tables):
    rows = store.query(
        "SELECT TABLE_NAME,COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE,EXTRA "
        "FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() "
        f"AND TABLE_NAME IN ({_filter(tables)})", tables,
    )
    return {(table, name): (kind.lower(), nullable, extra or "")
            for table, name, kind, nullable, extra in rows}


def _require_columns(columns, table, names):
    missing = [name for name in names.split() if (table, name) not in columns]
    if missing:
        raise SchemaMismatch(f"{table} missing required columns: {', '.join(missing)}")


def _indexes(store, tables):
    rows = store.query(
        "SELECT TABLE_NAME,INDEX_NAME,NON_UNIQUE,SEQ_IN_INDEX,COLUMN_NAME,SUB_PART "
        "FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() "
        f"AND TABLE_NAME IN ({_filter(tables)}) ORDER BY TABLE_NAME,INDEX_NAME,SEQ_IN_INDEX", tables,
    )
    keys = {}
    for table, name, non_unique, position, column, prefix in rows:
        keys.setdefault((table, name, int(non_unique)), []).append(column if prefix is None else None)
    return keys


def _index(keys, table, columns, *, unique=False, primary=False):
    for (owner, name, non_unique), parts in keys.items():
        if owner != table or (primary and name != "PRIMARY"):
            continue
        if (unique and non_unique == 0 and parts == columns) or (
            not unique and parts[:len(columns)] == columns
        ):
            return
    raise SchemaMismatch(f"{table} missing required index on {', '.join(columns)}")


def _cascades(store, expected):
    tables = tuple(dict.fromkeys(item[0] for item in expected))
    keys = store.query(
        "SELECT k.TABLE_NAME,k.COLUMN_NAME,k.REFERENCED_TABLE_NAME,k.REFERENCED_COLUMN_NAME,r.DELETE_RULE "
        "FROM information_schema.KEY_COLUMN_USAGE k JOIN information_schema.REFERENTIAL_CONSTRAINTS r "
        "ON r.CONSTRAINT_SCHEMA=k.CONSTRAINT_SCHEMA AND r.TABLE_NAME=k.TABLE_NAME "
        "AND r.CONSTRAINT_NAME=k.CONSTRAINT_NAME WHERE k.TABLE_SCHEMA=DATABASE() "
        f"AND k.REFERENCED_TABLE_SCHEMA=DATABASE() AND k.TABLE_NAME IN ({_filter(tables)})", tables,
    )
    if set(expected) - set(keys):
        raise SchemaMismatch("Required ownership cascades are missing.")
    checks = store.query("SELECT @@SESSION.foreign_key_checks,@@GLOBAL.foreign_key_checks", one=True)
    if not checks or not all(int(value) == 1 for value in checks):
        raise SchemaMismatch("Database foreign-key enforcement is disabled.")


def require_review_likes(store):
    tables = ("users", "reviews", "review_likes")
    columns = _columns(store, tables)
    _require_columns(columns, "users", "id")
    _require_columns(columns, "reviews", "id")
    _require_columns(columns, "review_likes", "id user_id review_id")
    if any(columns["review_likes", field][:2] != (columns[table, "id"][0], "NO")
           for field, table in (("user_id", "users"), ("review_id", "reviews"))):
        raise SchemaMismatch("Review-like ownership types differ from their parents.")
    if "auto_increment" not in columns["review_likes", "id"][2]:
        raise SchemaMismatch("Review-like identifiers need automatic allocation.")
    keys = _indexes(store, ("review_likes",))
    _index(keys, "review_likes", ["id"], unique=True, primary=True)
    _index(keys, "review_likes", ["user_id", "review_id"], unique=True)
    _index(keys, "review_likes", ["review_id"])
    _cascades(store, (("review_likes", "user_id", "users", "id", "CASCADE"),
                      ("review_likes", "review_id", "reviews", "id", "CASCADE")))


_DELETION_COLUMNS = {
    "users": "id", "account_deletions": "request_id user_id status deadline deleted_at retention_until",
    "account_security": "user_id session_version", "documents": "uploaded_by",
    "reviews": "id user_id like_count", "review_likes": "user_id review_id",
    "reply_likes": "user_id reply_id", "feedback_likes": "user_id feedback_id",
    "feedback_replies": "id user_id feedback_id", "user_feedback": "id user_id like_count",
    "book_comments": "parent_id id user_id",
    "lifecycle_mail": "event_key user_id recipient subject body html created_at next_attempt",
}
_DELETION_COLUMNS.update({name: "user_id" for name in (
    "favorites", "download_history", "user_points", "user_streaks", "notifications",
    "user_preferences", "notification_digest_log", "security_otp", "admin_login_sessions",
    "activity_daily", "leaderboard_snapshots",
)})


def require_account_deletion(store):
    columns = _columns(store, tuple(_DELETION_COLUMNS))
    for table, names in _DELETION_COLUMNS.items():
        _require_columns(columns, table, names)
    keys = _indexes(store, ("account_deletions", "account_security"))
    _index(keys, "account_deletions", ["request_id"], unique=True)
    _index(keys, "account_deletions", ["user_id"], unique=True)
    _index(keys, "account_deletions", ["status", "deadline"])
    _index(keys, "account_security", ["user_id"], unique=True)
    require_review_likes(store)


def require_assessment(store):
    settings = store.query("SHOW GLOBAL VARIABLES LIKE 'tidb_enable_check_constraint'")
    if settings and str(settings[0][1]).upper() not in {"ON", "1"}:
        raise SchemaMismatch("TiDB CHECK constraint enforcement is disabled.")
    tables = ("users", "assessment_attempts", "verified_activity")
    columns = _columns(store, tables)
    _require_columns(columns, "users", "id verified")
    _require_columns(columns, "assessment_attempts",
                     "id user_id start_key blueprint_key blueprint_revision snapshot answers "
                     "edit_version result submitted_at created_at")
    _require_columns(columns, "verified_activity",
                     "user_id source_kind source_id source_revision occurred_at")
    if any(columns[table, "user_id"][:2] != (columns["users", "id"][0], "NO")
           for table in tables[1:]):
        raise SchemaMismatch("Assessment ownership types differ from users.id.")
    keys = _indexes(store, tables[1:])
    _index(keys, "assessment_attempts", ["id"], unique=True, primary=True)
    _index(keys, "assessment_attempts", ["user_id", "start_key"], unique=True)
    _index(keys, "assessment_attempts", ["user_id", "submitted_at", "id"])
    _index(keys, "verified_activity", ["user_id", "source_kind", "source_id"], unique=True)
    _index(keys, "verified_activity", ["user_id", "source_kind", "occurred_at", "source_id"])
    # TiDB TABLE_CONSTRAINTS does not expose MySQL's ENFORCED column.
    ddl = store.query("SHOW CREATE TABLE assessment_attempts", one=True)
    checks = {
        "assessment_snapshot_size": "lengthsnapshotbetween1and8192",
        "assessment_answers_size": "lengthanswersbetween1and1024",
        "assessment_result_size": "resultisnullorlengthresultbetween1and8192",
        "assessment_terminal_state": "resultisnull=submitted_atisnull",
    }
    definitions = [re.sub(r"[\s`()]", "", line.lower()).replace("octet_length", "length")
                   for line in ddl[1].splitlines()] if ddl else []
    if any(not any(f"constraint{name}check{expression}" in line and "notenforced" not in line
                   for line in definitions) for name, expression in checks.items()):
        raise SchemaMismatch("Assessment CHECK constraints are missing or unenforced.")
    _cascades(store, tuple((table, "user_id", "users", "id", "CASCADE") for table in tables[1:]))
