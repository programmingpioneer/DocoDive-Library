"""Security and schema checks use metadata fixtures without a configured database."""

import tempfile
import unittest
from pathlib import Path

from database_config import database_tls
from database_schema import SchemaMismatch, require_assessment, require_review_likes
from assessment_pilot import AssessmentError, _read_payload, _bounded_json


class DatabaseTLSChecks(unittest.TestCase):
    def test_remote_cannot_disable_either_verification(self):
        for option in ("MYSQL_SSL_VERIFY_CERT", "MYSQL_SSL_VERIFY_IDENTITY"):
            with self.subTest(option=option), self.assertRaises(ValueError):
                database_tls("remote.example.test", {option: "false"})

    def test_remote_uses_verified_tls_and_requires_readable_ca(self):
        options = database_tls("remote.example.test", {})
        self.assertTrue(options["ssl_verify_cert"])
        self.assertTrue(options["ssl_verify_identity"])
        self.assertFalse(options["ssl_disabled"])
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(ValueError):
            database_tls("remote.example.test", {"MYSQL_SSL_CA": str(Path(folder) / "missing.pem")})

    def test_plaintext_opt_in_only_applies_to_explicit_loopback(self):
        options = {"DB_ALLOW_INSECURE_LOOPBACK": "true"}
        for host in ("127.0.0.1", "::1", "localhost"):
            with self.subTest(host=host):
                self.assertTrue(database_tls(host, options)["ssl_disabled"])
        for host in ("remote.example.test", "localhost.example.test", "10.0.0.1"):
            with self.subTest(host=host), self.assertRaises(ValueError):
                database_tls(host, options)
        self.assertFalse(database_tls("127.0.0.1", {})["ssl_disabled"])


class AssessmentPayloadBounds(unittest.TestCase):
    def test_snapshot_and_result_exact_limit_and_malformed_values(self):
        for limit in (1024, 8192):
            payload = {"value": "x" * (limit - len('{"value": ""}'))}
            encoded = _bounded_json(payload, limit)
            self.assertEqual(len(encoded), limit)
            self.assertEqual(_read_payload(encoded, limit), payload)
            for value in (encoded + " ", "", "null", "[]", "{"):
                with self.subTest(limit=limit, shape=value[:8]), self.assertRaises(AssessmentError):
                    _read_payload(value, limit)
            with self.assertRaises(AssessmentError):
                _bounded_json({"value": payload["value"] + "x"}, limit)


class MetadataStore:
    def __init__(self):
        self.columns = [
            ("users", "id", "int", "NO", "auto_increment"),
            ("reviews", "id", "bigint unsigned", "NO", "auto_increment"),
            ("review_likes", "id", "bigint unsigned", "NO", "auto_increment"),
            ("review_likes", "user_id", "int", "NO", ""),
            ("review_likes", "review_id", "bigint unsigned", "NO", ""),
        ]
        self.indexes = [
            ("review_likes", "PRIMARY", 0, 1, "id", None),
            ("review_likes", "voter_review", 0, 1, "user_id", None),
            ("review_likes", "voter_review", 0, 2, "review_id", None),
            ("review_likes", "review_users", 1, 1, "review_id", None),
            ("review_likes", "review_users", 1, 2, "user_id", None),
        ]
        self.foreign_keys = [
            ("review_likes", "user_id", "users", "id", "CASCADE"),
            ("review_likes", "review_id", "reviews", "id", "CASCADE"),
        ]

    def query(self, sql, args=(), one=False):
        if "information_schema.COLUMNS" in sql:
            return self.columns
        if "information_schema.STATISTICS" in sql:
            return self.indexes
        if "information_schema.KEY_COLUMN_USAGE" in sql:
            return self.foreign_keys
        if "foreign_key_checks" in sql:
            return (1, 1)
        raise AssertionError(sql)


class SchemaCompatibilityChecks(unittest.TestCase):
    def test_assessment_checks_off_blocks_before_table_access(self):
        class NoChecks:
            def query(self, sql, **kwargs):
                if sql.startswith("SHOW GLOBAL VARIABLES"):
                    return [("tidb_enable_check_constraint", "OFF")]
                raise AssertionError(sql)

        with self.assertRaises(SchemaMismatch):
            require_assessment(NoChecks())

    def test_review_dependencies_must_match_exact_id_types_and_keys(self):
        store = MetadataStore()
        require_review_likes(store)
        store.columns[4] = ("review_likes", "review_id", "bigint", "NO", "")
        with self.assertRaises(SchemaMismatch):
            require_review_likes(store)
        store.columns.pop()
        with self.assertRaises(SchemaMismatch):
            require_review_likes(store)

    def test_missing_unique_or_cascade_blocks_review_mutations(self):
        store = MetadataStore()
        store.indexes.pop(2)
        with self.assertRaises(SchemaMismatch):
            require_review_likes(store)
        store = MetadataStore()
        store.foreign_keys.pop()
        with self.assertRaises(SchemaMismatch):
            require_review_likes(store)
