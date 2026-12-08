#!/usr/bin/env python3
"""Preview and verify the release batch. Hosted changes use release_pipeline.py."""

import argparse
import hashlib
import os
import sys
from pathlib import Path

import mysql.connector
from dotenv import dotenv_values

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database_schema import SchemaMismatch, require_assessment
from scripts.release_migrations import (
    ROOT, ReleaseError, Session, apply, connect, packages, split_statements, state, verify_baseline,
)


def print_state(plan):
    for name, status in plan.items():
        print(f"{name}: {status}")


def load_settings(filename):
    if filename is None:
        return os.environ
    if not filename.is_file():
        raise ReleaseError("The selected environment file does not exist.")
    return dotenv_values(filename, interpolate=False)


def verify_assessment(session):
    require_assessment(session)
    sql = (ROOT / "migrations" / "20261203_assessment_pilot.sql").read_text(encoding="utf-8")
    markers = tuple(hashlib.sha256(text.encode()).hexdigest()[:32]
                    for text in (sql, sql.replace("\n", "\r\n")))
    if not session.query("SELECT 1 FROM statement_log WHERE hash IN (%s,%s) LIMIT 1", markers, one=True):
        raise ReleaseError("The assessment schema has no matching legacy fingerprint.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", action="store_true")
    action.add_argument("--status", action="store_true")
    action.add_argument("--verify", action="store_true")
    action.add_argument("--apply-fixture", action="store_true")
    action.add_argument("--check", choices=("review-likes", "assessment"),
                        help="Read-only verification of a previously authorized package.")
    parser.add_argument("--migration", choices=("review-likes", "assessment"),
                        help="Limit offline preview to a historical package.")
    parser.add_argument("--target", choices=("local", "staging", "production"))
    parser.add_argument("--env", type=Path)
    parser.add_argument("--approve", action="append", default=[])
    args = parser.parse_args()
    try:
        batch = packages()
        if args.dry_run:
            if args.migration == "assessment":
                name = "20261203_assessment_pilot.sql"
                sql = (ROOT / "migrations" / name).read_text(encoding="utf-8")
                print(f"{name}: {len(split_statements(sql))} statements. Preview only.")
                return
            for item in batch:
                if args.migration is None or item.name == args.migration:
                    print(f"{item.filename}: {len(item.statements)} statements. SHA256 {item.checksum}")
            return
        if not args.target or args.migration or (args.apply_fixture and args.target != "local"):
            raise ReleaseError("Select an explicit target. Direct application is fixture-only.")
        with connect(args.target, load_settings(args.env)) as connection:
            session = Session(connection)
            if args.check == "assessment":
                verify_assessment(session)
                print("Assessment schema and legacy fingerprint verified.")
                return
            verify_baseline(session)
            plan = apply(connection, batch, args.approve) if args.apply_fixture else state(session, batch)
            print_state(plan)
            if args.verify and any(status != "applied" for status in plan.values()):
                raise ReleaseError("The full release batch is not verified.")
            if args.check == "review-likes" and plan["review-likes"] not in {"applied", "reconcile"}:
                raise ReleaseError("The review-likes package is not compatible.")
    except (ReleaseError, SchemaMismatch, ValueError, OSError, mysql.connector.Error) as error:
        message = str(error) if type(error) is ReleaseError else type(error).__name__
        errno = getattr(error, "errno", None)
        parser.exit(1, f"Migration stopped: {message}" + (f" (errno={errno})" if errno else "") + "\n")


if __name__ == "__main__":
    main()
