"""Exercise the exact release runner against a fresh, empty loopback MySQL schema."""

import os
from pathlib import Path
import sys
from unittest.mock import patch

import mysql.connector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.release_migrations import (
    ReleaseError, Session, apply, connect, migration_lock, packages, record, state, verify_baseline,
)


def expect_stop(action, error=ReleaseError):
    try:
        action()
    except error:
        return
    raise AssertionError("The unsafe fixture operation unexpectedly succeeded.")


def rehearse(env, *, interruption=True):
    batch = packages()
    database = env.get("DB_NAME")
    host = env.get("DB_HOST")
    port = int(env.get("DB_PORT", "0"))
    if database != "docodive_release_fixture" or host != "127.0.0.1" or not port:
        raise ReleaseError("Rehearsal requires the dedicated fixture schema and loopback listener.")

    def loopback_only(event, arguments):
        if event == "socket.connect" and arguments[1] != (host, port):
            raise ReleaseError("Non-fixture connection blocked.")

    sys.addaudithook(loopback_only)
    with connect("local", env) as connection, connect("local", env) as other:
        session = Session(connection)
        if session.query("SHOW FULL TABLES"):
            raise ReleaseError("Rehearsal requires an empty schema.")
        for ddl in (
            "CREATE TABLE users (id INT PRIMARY KEY) ENGINE=InnoDB",
            "CREATE TABLE reviews (id INT PRIMARY KEY,book_id INT NULL) ENGINE=InnoDB",
            "CREATE TABLE book_comments (id INT PRIMARY KEY,book_id INT NOT NULL) ENGINE=InnoDB",
            "CREATE TABLE statement_log (hash VARCHAR(32) PRIMARY KEY) ENGINE=InnoDB",
        ):
            session.query(ddl)
        session.query("INSERT INTO users VALUES (1),(2)")
        session.query("INSERT INTO reviews VALUES (1,NULL),(2,10)")
        session.query("INSERT INTO book_comments VALUES (1,10)")
        verify_baseline(session)
        assert set(state(session, batch).values()) == {"pending"}
        assert not session.query("SHOW TABLES LIKE 'release_migration_log'")
        if not interruption:
            final = apply(connection, batch, [f"{item.name}:pending" for item in batch],
                          contender=Session(other))
            assert set(final.values()) == {"applied"}
            assert apply(connection, batch, []) == final
            assert session.query("SELECT id,like_count FROM reviews ORDER BY id") == [(1, 0), (2, 0)]
            assert session.query("SELECT * FROM book_comments") == [(1, 10)]
            print("Fresh five-migration batch and exact rerun passed on disposable MySQL.")
            return
        with migration_lock(session):
            expect_stop(lambda: apply(other, batch, []))
        assert not session.query("SHOW TABLES LIKE 'release_migration_log'")

        # Simulate a valid earlier manual change and its immutable legacy fingerprint.
        session.query(batch[0].statements[0])
        session.query("INSERT INTO statement_log VALUES (%s)", (batch[0].legacy_fingerprints[0],))
        assert state(session, batch)[batch[0].name] == "reconcile"
        # A claimed package without matching schema must block before creating a ledger.
        session.query("INSERT INTO statement_log VALUES (%s)", (batch[1].legacy_fingerprints[0],))
        expect_stop(lambda: apply(connection, batch, []))
        assert not session.query("SHOW TABLES LIKE 'release_migration_log'")
        session.query("DELETE FROM statement_log WHERE hash=%s", (batch[1].legacy_fingerprints[0],))

        # Seed genuine synthetic votes before the counter migration, with the original package intact.
        session.query("SET @docodive_review_target=%s", (database,))
        for statement in batch[2].statements:
            session.query(statement)
        session.query("INSERT INTO review_likes (user_id,review_id) VALUES (1,1),(2,1)")
        votes = session.query("SELECT id,user_id,review_id FROM review_likes ORDER BY id")
        plan = [f"{name}:{status}" for name, status in state(session, batch).items()]
        expect_stop(lambda: apply(connection, batch, list(reversed(plan))))

        real_query = Session.query

        def lose_ack(self, sql, args=(), one=False):
            result = real_query(self, sql, args, one)
            if sql.strip() == "EXECUTE docodive_review_count_statement":
                raise mysql.connector.OperationalError(errno=2013)
            return result

        with patch.object(Session, "query", lose_ack):
            expect_stop(lambda: apply(connection, batch, plan), mysql.connector.OperationalError)
        assert state(session, batch)["review-like-count"] == "partial"
        expect_stop(lambda: apply(connection, batch, plan))
        expect_stop(lambda: apply(connection, batch, ["review-like-count:partial"],
                                 resolve="review-like-count"))
        assert session.query("SELECT like_count FROM reviews ORDER BY id") == [(0,), (0,)]
        assert session.query("SELECT id,user_id,review_id FROM review_likes ORDER BY id") == votes

        # Fixture-only simulation of separately approved repair after reconciling real votes.
        session.query("UPDATE reviews SET like_count=(SELECT COUNT(*) FROM review_likes WHERE review_id=reviews.id)")
        apply(connection, batch, ["review-like-count:partial"], resolve="review-like-count")
        final = apply(connection, batch, ["optional-review-books:pending"])
        assert set(final.values()) == {"applied"}
        assert apply(connection, batch, []) == final
        assert session.query("SELECT id,user_id,review_id FROM review_likes ORDER BY id") == votes
        assert session.query("SELECT id,like_count FROM reviews ORDER BY id") == [(1, 2), (2, 0)]
        assert session.query("SELECT * FROM book_comments") == [(1, 10)]
        session.query("INSERT INTO book_comments VALUES (2,NULL)")
        expect_stop(lambda: session.query("INSERT INTO review_likes (user_id,review_id) VALUES (1,1)"),
                    mysql.connector.IntegrityError)
        record(session, batch[0], "applied", "fixture")
        session.query("UPDATE release_migration_log SET checksum=%s WHERE migration_id=%s",
                      ("0" * 64, batch[0].name))
        expect_stop(lambda: state(session, batch))
    print("Disposable MySQL rehearsal passed: exact files, legacy reconciliation, lock, partial DDL,"
          " reviewed recovery, idempotency, existing votes, nullable replies and checksum drift.")


if __name__ == "__main__":
    try:
        rehearse(os.environ, interruption=os.environ.get("RELEASE_FIXTURE_SCENARIO") != "fresh")
    except (ReleaseError, mysql.connector.Error) as error:
        print(f"Fixture stopped: {type(error).__name__}, errno={getattr(error, 'errno', None)}", file=sys.stderr)
        raise SystemExit(1)
