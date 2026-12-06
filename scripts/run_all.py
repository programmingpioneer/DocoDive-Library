#!/usr/bin/env python3
"""
DocoDive — single-file migration runner.

Usage:
    python scripts/run_all.py --dry-run          # offline preview
    python scripts/run_all.py --env .env.prod    # only prod
    python scripts/run_all.py --env .env         # only staging

How it works:
    1. Reads migrations/all_changes.sql
    2. Splits into individual statements (by semicolon)
    3. For each statement, computes SHA256 hash
    4. Checks 'statement_log' table — if hash already applied, skip
    5. If new, executes it and records hash

Ye safe hai — dobara chalao, purane statements skip ho jayenge.
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path
from types import SimpleNamespace

try:
    import mysql.connector
    from dotenv import dotenv_values
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Install: pip install mysql-connector-python python-dotenv")
    sys.exit(1)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from account_store import Store
from database_config import database_tls
from database_schema import SchemaMismatch, require_assessment, require_review_likes

CHANGES_FILE = PROJECT_ROOT / "migrations" / "all_changes.sql"
VERSIONED = {
    "review-likes": ("20261203_review_likes.sql", "@docodive_review_target", require_review_likes),
    "assessment": ("20261203_assessment_pilot.sql", "@docodive_assessment_target", require_assessment),
}
LOG_DDL = """CREATE TABLE IF NOT EXISTS statement_log (
    hash VARCHAR(32) NOT NULL PRIMARY KEY,
    stmt_preview VARCHAR(200),
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"""

def strip_comments(sql: str) -> str:
    """Remove -- line comments and /* */ block comments."""
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    lines = []
    for line in sql.splitlines():
        idx = line.find("--")
        if idx >= 0:
            line = line[:idx]
        lines.append(line)
    return "\n".join(lines)

def split_statements(sql: str) -> list[str]:
    """Split into individual statements by semicolons."""
    sql = strip_comments(sql)
    parts = [s.strip() for s in sql.split(";")]
    return [s for s in parts if s]

def statement_hash(stmt: str) -> str:
    """Stable hash of a statement (normalized whitespace)."""
    normalized = re.sub(r"\s+", " ", stmt).strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]

def connect(env_file, expected_database=None):
    if not env_file.exists():
        raise ValueError("The specified environment file is missing.")
    environment = dotenv_values(env_file)
    if any(not environment.get(key) for key in ("DB_NAME", "DB_HOST", "DB_USER")):
        raise ValueError("DB_NAME, DB_HOST and DB_USER are required.")
    if expected_database and environment["DB_NAME"] != expected_database:
        raise ValueError("The specified environment file does not match the authorized database.")
    options = {"host": environment["DB_HOST"], "user": environment["DB_USER"],
               "password": environment.get("DB_PASSWORD") or "", "database": environment["DB_NAME"],
               "port": int(environment.get("DB_PORT") or 4000), "use_pure": True,
               "connection_timeout": 10, "read_timeout": 30, "write_timeout": 30}
    options.update(database_tls(options["host"], environment))
    return mysql.connector.connect(**options)


def apply_env(env_file: Path) -> list[tuple[str, str]]:
    """Apply all pending historical statements to the explicitly selected DB."""
    try:
        conn = connect(env_file)
    except (ValueError, mysql.connector.Error) as error:
        return [("(connect)", f"FAILED: {type(error).__name__}, errno={getattr(error, 'errno', None)}")]

    cur = conn.cursor()

    # Ensure the tracking table exists
    cur.execute(LOG_DDL)
    conn.commit()

    cur.execute("SELECT hash FROM statement_log")
    applied = {row[0] for row in cur.fetchall()}

    if not CHANGES_FILE.exists():
        cur.close(); conn.close()
        return [("(file)", f"MISSING: {CHANGES_FILE}")]

    statements = split_statements(CHANGES_FILE.read_text(encoding="utf-8"))

    results: list[tuple[str, str]] = []
    for idx, stmt in enumerate(statements, start=1):
        h = statement_hash(stmt)
        preview = re.sub(r"\s+", " ", stmt)[:60]

        if h in applied:
            results.append((f"#{idx:03d}", f"SKIP (already applied)  | {preview}"))
            continue

        try:
            cur.execute(stmt)
            conn.commit()
            cur.execute(
                "INSERT INTO statement_log (hash, stmt_preview) VALUES (%s, %s)",
                (h, preview),
            )
            conn.commit()
            results.append((f"#{idx:03d}", f"APPLIED                  | {preview}"))
        except mysql.connector.Error as e:
            err = str(e)
            if ("Duplicate column" in err
                    or "Duplicate key name" in err
                    or "already exists" in err
                    or "Duplicate entry" in err):
                conn.rollback()
                cur.execute(
                    "INSERT IGNORE INTO statement_log (hash, stmt_preview) VALUES (%s, %s)",
                    (h, preview),
                )
                conn.commit()
                results.append((f"#{idx:03d}", f"SKIP (guarded: exists)   | {preview}"))
            else:
                conn.rollback()
                results.append((f"#{idx:03d}", f"FAILED: database errno={e.errno}"))

    cur.close()
    conn.close()
    return results

def versioned(env_file, name, expected_database, *, check_only):
    filename, target_variable, validate = VERSIONED[name]
    payload = (CHANGES_FILE.parent / filename).read_bytes()
    fingerprint = hashlib.sha256(payload).hexdigest()[:32]
    with connect(env_file, expected_database) as connection:
        store = Store(SimpleNamespace(connection=connection))
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE()")
            if cursor.fetchone() != (expected_database,):
                raise ValueError("The server returned an unexpected database.")
            if not check_only:
                if name == "assessment":
                    require_review_likes(store)
                cursor.execute(f"SET {target_variable} = %s", (expected_database,))
                for statement in split_statements(payload.decode("utf-8")):
                    cursor.execute(statement)
                    if cursor.with_rows:
                        cursor.fetchall()
            validate(store)
            if not check_only:
                cursor.execute(LOG_DDL)
                cursor.execute("INSERT IGNORE INTO statement_log (hash,stmt_preview) VALUES (%s,%s)",
                               (fingerprint, filename))
                connection.commit()
            else:
                cursor.execute("SELECT hash FROM statement_log WHERE hash=%s", (fingerprint,))
                if not cursor.fetchone():
                    raise SchemaMismatch(f"Versioned migration fingerprint is missing for {filename}")
    print(f"{filename} metadata and recorded version verified.")


def main():
    ap = argparse.ArgumentParser(description="DocoDive single-file migration runner")
    ap.add_argument("--env", action="append", default=None,
                    help="Explicit env file (repeatable for the historical batch only)")
    ap.add_argument("--dry-run", action="store_true")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--migration", choices=VERSIONED)
    group.add_argument("--check", choices=VERSIONED)
    ap.add_argument("--expected-database")
    args = ap.parse_args()
    package = args.migration or args.check
    if args.dry_run:
        migration_file = CHANGES_FILE.parent / VERSIONED[package][0] if package else CHANGES_FILE
        print(f"{migration_file.name}: {len(split_statements(migration_file.read_text(encoding='utf-8')))} statements. Offline preview.")
        return
    if not args.env:
        ap.error("Select an explicit --env. The runner has no default target.")
    if package:
        if len(args.env) != 1 or not args.expected_database:
            ap.error("Versioned migrations and checks require one --env and --expected-database.")
        try:
            versioned((PROJECT_ROOT / args.env[0]).resolve(), package, args.expected_database, check_only=bool(args.check))
        except SchemaMismatch as error:
            ap.exit(1, f"Schema check failed: {error.detail}\n")
        except (ValueError, mysql.connector.Error) as error:
            ap.exit(1, f"Migration stopped: {type(error).__name__}, errno={getattr(error, 'errno', None)}\n")
        return
    env_files = args.env
    env_paths = [(PROJECT_ROOT / e).resolve() for e in env_files]

    print(f"File: {CHANGES_FILE}")
    print(f"Mode: {'DRY RUN' if args.dry_run else 'APPLY'}")
    print(f"Envs: {[p.name for p in env_paths]}\n")

    any_failure = False
    for env_path in env_paths:
        print("=" * 72)
        print(f"ENV: {env_path.name}")
        print("=" * 72)
        results = apply_env(env_path)
        for tag, status in results:
            mark = "!! " if "FAILED" in status else "OK "
            print(f"  {mark}{tag}  {status}")
        if any("FAILED" in s for _, s in results):
            any_failure = True
        print()

    if any_failure:
        print("RESULT: One or more environments FAILED.")
        sys.exit(1)
    print("RESULT: All environments OK.")

if __name__ == "__main__":
    main()
