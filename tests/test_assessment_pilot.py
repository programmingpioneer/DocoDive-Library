"""E3 contracts against disposable SQLite, without importing the live Flask app."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import threading
from types import SimpleNamespace
import unittest

from account_store import Store
from assessment_pilot import AssessmentError, AssessmentPilot, PYTHON_VARIABLES, ReaderSession


class Cursor:
    def __init__(self, connection):
        self.cursor = connection.cursor()

    def execute(self, sql, params=()):
        self.cursor.execute(sql.replace("%s", "?").replace(" FOR UPDATE", ""), tuple(
            value.isoformat(" ") if isinstance(value, datetime) else value for value in params
        ))

    def fetchone(self):
        return self.cursor.fetchone()

    def close(self):
        self.cursor.close()


class FixtureConnection:
    def __init__(self, database):
        self.db = sqlite3.connect(database, timeout=5, isolation_level=None)

    def cursor(self):
        return Cursor(self.db)

    def start_transaction(self):
        # Serializes SQLite writers. This does not emulate TiDB row locks.
        self.db.execute("BEGIN IMMEDIATE")

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()


class AssessmentPilotTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database = str(Path(folder.name) / "assessment.sqlite")
        self.connection = FixtureConnection(self.database)
        self.addCleanup(self.connection.db.close)
        self.db = self.connection.db
        self.db.executescript("""
            CREATE TABLE users (id INTEGER PRIMARY KEY, verified INTEGER NOT NULL);
            CREATE TABLE account_deletions (user_id INTEGER PRIMARY KEY, status TEXT NOT NULL);
            CREATE TABLE account_security (user_id INTEGER PRIMARY KEY, session_version INTEGER NOT NULL);
            INSERT INTO users VALUES (1, 1), (2, 1), (3, 0);
            INSERT INTO account_security VALUES (1, 4);
            CREATE TABLE assessment_attempts (
                id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, start_key TEXT NOT NULL,
                blueprint_key TEXT NOT NULL, blueprint_revision INTEGER NOT NULL, snapshot TEXT NOT NULL,
                answers TEXT NOT NULL, edit_version INTEGER NOT NULL, result TEXT, submitted_at TEXT,
                created_at TEXT NOT NULL, UNIQUE (user_id, start_key)
            );
            CREATE TABLE verified_activity (
                user_id INTEGER NOT NULL, source_kind TEXT NOT NULL, source_id TEXT NOT NULL,
                source_revision INTEGER NOT NULL, occurred_at TEXT NOT NULL,
                UNIQUE (user_id, source_kind, source_id)
            );
        """)
        self.reader = ReaderSession(1, 4)
        self.other = ReaderSession(2, 0)
        self.now = datetime(2026, 12, 3, 10, 30, tzinfo=timezone.utc)
        self.pilot = AssessmentPilot(Store(self), clock=lambda: self.now)

    def start(self):
        return self.pilot.start(self.reader, "1" * 32)

    def assert_error(self, status, call, *args):
        with self.assertRaises(AssessmentError) as caught:
            call(*args)
        self.assertEqual(caught.exception.status, status)

    def test_start_is_idempotent_private_and_has_one_open_attempt(self):
        draft = self.start()
        self.assertEqual(draft, self.start())
        self.assertEqual(draft["version"], 0)
        self.assertEqual(draft["answers"], {})
        self.assertEqual(len(draft["questions"]), 4)
        self.assertEqual(set(draft["questions"][0]), {"id", "revision", "prompt", "options"})
        self.assertIsNone(draft["result"])
        self.assert_error(409, self.pilot.start, self.reader, "2" * 32)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM verified_activity").fetchone(), (0,))

    def test_resume_validates_owner_and_live_reader_state(self):
        attempt = self.start()["id"]
        self.assert_error(404, self.pilot.resume, self.other, attempt)
        self.assert_error(404, self.pilot.submit, self.other, attempt, 0)
        self.assert_error(403, self.pilot.resume, ReaderSession(3, 0), attempt)
        self.assert_error(401, self.pilot.resume, ReaderSession(1, 3), attempt)
        self.db.execute("INSERT INTO account_deletions VALUES (1, 'requested')")
        self.assert_error(401, self.pilot.resume, self.reader, attempt)
        self.assert_error(401, self.pilot.submit, self.reader, attempt, 0)

    def test_find_open_attempt_from_a_new_reader_session_without_id(self):
        draft = self.start()
        self.assertEqual(self.pilot.resume_open(ReaderSession(1, 4)), draft)
        self.assertIsNone(self.pilot.resume_open(self.other))
        self.pilot.submit(self.reader, draft["id"], 0)
        self.assertIsNone(self.pilot.resume_open(self.reader))

    def test_new_question_revision_never_changes_frozen_grading(self):
        draft = self.start()
        changed = replace(PYTHON_VARIABLES.questions[0], revision=2, correct_index=1)
        revised = replace(PYTHON_VARIABLES, revision=2, questions=(changed, *PYTHON_VARIABLES.questions[1:]))
        next_pilot = AssessmentPilot(Store(self), clock=lambda: self.now, blueprint=revised)
        question = draft["questions"][0]
        next_pilot.save(self.reader, draft["id"], 0, question["id"], question["options"][0]["id"])
        result = next_pilot.submit(self.reader, draft["id"], 1)
        self.assertEqual(result["result"]["correct"], 1)
        self.assertEqual(result["questions"][0]["revision"], 1)
        self.assertEqual(next_pilot.start(self.reader, "2" * 32)["questions"][0]["revision"], 2)

    def test_scoring_policy_is_frozen_and_unavailable_policy_fails_closed(self):
        draft = self.start()
        snapshot = json.loads(self.db.execute(
            "SELECT snapshot FROM assessment_attempts WHERE id=?", (draft["id"],)
        ).fetchone()[0])
        self.assertEqual(snapshot["scoring_version"], 1)
        snapshot["scoring_version"] = 2
        self.db.execute("UPDATE assessment_attempts SET snapshot=? WHERE id=?",
                        (json.dumps(snapshot), draft["id"]))
        self.assert_error(503, self.pilot.submit, self.reader, draft["id"], 0)
        self.assertIsNone(self.pilot.resume(self.reader, draft["id"])["result"])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM verified_activity").fetchone(), (0,))

    def test_snapshot_limits_and_unique_question_keys_before_insert(self):
        first, *others = PYTHON_VARIABLES.questions
        for questions in ((first, first, *others[1:]), (replace(first, prompt="x" * 9000), *others)):
            with self.subTest():
                blueprint = replace(PYTHON_VARIABLES, questions=tuple(questions))
                pilot = AssessmentPilot(Store(self), clock=lambda: self.now, blueprint=blueprint)
                self.assert_error(503, pilot.start, self.reader, "1" * 32)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM assessment_attempts").fetchone(), (0,))

    def test_save_resume_clear_and_stale_tab(self):
        draft = self.start()
        question = draft["questions"][0]
        answer = question["options"][0]["id"]
        changed = self.pilot.save(self.reader, draft["id"], 0, question["id"], answer)
        self.assertEqual(changed["version"], 1)
        self.assertEqual(self.pilot.resume(self.reader, draft["id"])["answers"], {question["id"]: answer})
        self.assert_error(409, self.pilot.save, self.reader, draft["id"], 0, question["id"], None)
        self.assert_error(409, self.pilot.submit, self.reader, draft["id"], 0)
        self.assertEqual(self.pilot.save(self.reader, draft["id"], 1, question["id"], None)["answers"], {})

    def test_invalid_identifiers_and_foreign_option_do_not_mutate(self):
        draft = self.start()
        first, second = draft["questions"][:2]
        self.assert_error(400, self.pilot.start, self.reader, "x" * 33)
        self.assert_error(404, self.pilot.resume, self.reader, "x")
        self.assert_error(400, self.pilot.save, self.reader, draft["id"], True, first["id"], None)
        self.assert_error(400, self.pilot.save, self.reader, draft["id"], 0, first["id"], second["options"][0]["id"])
        self.assertEqual(self.pilot.resume(self.reader, draft["id"]), draft)

    def test_submit_scores_committed_answers_once_and_keeps_outcomes_distinct(self):
        draft = self.start()
        first, second = draft["questions"][:2]
        self.pilot.save(self.reader, draft["id"], 0, first["id"], first["options"][0]["id"])
        self.pilot.save(self.reader, draft["id"], 1, second["id"], second["options"][0]["id"])
        submitted = self.pilot.submit(self.reader, draft["id"], 2)
        result = submitted["result"]
        self.assertEqual((result["correct"], result["incorrect"], result["skipped"]), (1, 1, 2))
        self.assertEqual(result["score"], {"earned": 1, "available": 4})
        self.assertEqual(result["answered_accuracy"], {"correct": 1, "answered": 2})
        self.assertEqual(self.pilot.submit(self.reader, draft["id"], 2), submitted)
        self.assertEqual(self.start(), submitted)
        event = self.db.execute("SELECT source_kind,source_id,source_revision FROM verified_activity").fetchall()
        self.assertEqual(event, [("assessment_submitted", draft["id"], 1)])
        self.assert_error(409, self.pilot.save, self.reader, draft["id"], submitted["version"], first["id"], None)
        self.assertNotEqual(self.pilot.start(self.reader, "2" * 32)["id"], draft["id"])

    def test_all_skipped_preserves_denominator_and_no_answered_accuracy(self):
        draft = self.start()
        result = self.pilot.submit(self.reader, draft["id"], 0)["result"]
        self.assertEqual(result["score"], {"earned": 0, "available": 4})
        self.assertIsNone(result["answered_accuracy"])
        self.assertEqual(result["skipped"], 4)

    def test_activity_failure_rolls_back_result_and_can_retry(self):
        draft = self.start()
        self.db.execute("""
            CREATE TRIGGER fail_activity BEFORE INSERT ON verified_activity
            BEGIN SELECT RAISE(ABORT, 'fixture activity write failure'); END
        """)
        with self.assertRaises(sqlite3.IntegrityError):
            self.pilot.submit(self.reader, draft["id"], 0)
        self.assertIsNone(self.pilot.resume(self.reader, draft["id"])["result"])
        self.db.execute("DROP TRIGGER fail_activity")
        self.assertIsNotNone(self.pilot.submit(self.reader, draft["id"], 0)["result"])

    def run_two_requests(self, operation):
        barrier = threading.Barrier(2, timeout=5)

        def run(index):
            connection = FixtureConnection(self.database)
            try:
                barrier.wait()
                pilot = AssessmentPilot(Store(SimpleNamespace(connection=connection)), clock=lambda: self.now)
                try:
                    return operation(pilot, index)
                except AssessmentError as error:
                    return error.status
            finally:
                connection.db.close()

        with ThreadPoolExecutor(max_workers=2) as threads:
            return list(threads.map(run, (1, 2)))

    def test_two_independent_starts_admit_one_open_attempt(self):
        results = self.run_two_requests(lambda pilot, index: pilot.start(self.reader, str(index) * 32))
        self.assertEqual(sum(isinstance(result, dict) for result in results), 1)
        self.assertIn(409, results)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM assessment_attempts").fetchone(), (1,))

    def test_two_connections_submit_one_result_and_one_event(self):
        draft = self.start()
        first, second = self.run_two_requests(lambda pilot, _: pilot.submit(self.reader, draft["id"], 0))
        self.assertEqual(first, second)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM verified_activity").fetchone(), (1,))

    def test_lost_commit_response_can_be_read_back_without_duplicate_activity(self):
        draft = self.start()
        original_commit = self.connection.commit

        def lost_response():
            original_commit()
            raise sqlite3.OperationalError("fixture lost commit response")

        self.connection.commit = lost_response
        try:
            with self.assertRaises(sqlite3.OperationalError):
                self.pilot.submit(self.reader, draft["id"], 0)
        finally:
            self.connection.commit = original_commit
        self.assertIsNotNone(self.pilot.submit(self.reader, draft["id"], 0)["result"])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM verified_activity").fetchone(), (1,))
