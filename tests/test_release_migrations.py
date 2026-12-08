import unittest
from unittest.mock import patch

from scripts import release_migrations as migrations


class MigrationTests(unittest.TestCase):
    def test_original_files_are_pinned_in_execution_order(self):
        self.assertEqual(
            [item.name for item in migrations.packages()],
            ["reader-signup", "newsletter-welcomes", "review-likes",
             "review-like-count", "optional-review-books"],
        )

    def test_splitter_preserves_sql_strings_and_discards_comments(self):
        self.assertEqual(
            migrations.split_statements("/* note; */ SELECT 'x;--y', 'it''s'; -- note\nSELECT 1;"),
            ["SELECT 'x;--y', 'it''s'", "SELECT 1"],
        )
        with self.assertRaises(migrations.ReleaseError):
            migrations.split_statements("/*!40100 SET GLOBAL foreign_key_checks=0 */")

    def test_target_mismatch_and_downgrade_stop_before_connection(self):
        base = {"DB_HOST": "stage.example.test", "DB_PORT": "4000",
                "DB_NAME": "docodive_staging", "DB_USER": "staging.release",
                "DB_PASSWORD": "fixture", "MIGRATION_EXPECTED_HOST": "stage.example.test",
                "MIGRATION_EXPECTED_PORT": "4000", "MIGRATION_EXPECTED_DATABASE": "docodive_staging",
                "MIGRATION_EXPECTED_USER": "staging.release",
                "MIGRATION_EXPECTED_ACCOUNT": "staging.release@%"}
        with patch.object(migrations.mysql.connector, "connect") as connect:
            for change in ({"DB_USER": "production.release"},
                           {"MYSQL_SSL_VERIFY_IDENTITY": "false"}):
                with self.subTest(change=change), self.assertRaises((migrations.ReleaseError, ValueError)):
                    migrations.connect("staging", base | change)
            connect.assert_not_called()

    def test_legacy_history_is_validated_and_never_blindly_adopted(self):
        self.assertEqual(migrations.classify(None, "complete", "complete"), "reconcile")
        self.assertEqual(migrations.classify(None, "absent", "complete"), "partial")
        self.assertEqual(migrations.classify(None, "complete", "partial"), "partial")
        self.assertEqual(migrations.classify(None, "complete", "none"), "reconcile")

    def test_interrupted_ddl_is_partial_even_when_schema_looks_complete(self):
        for state in ("running", "partial"):
            self.assertEqual(migrations.classify(state, "complete", "none"), "partial")
        self.assertEqual(migrations.classify("applied", "invalid", "none"), "drift")
        self.assertEqual(migrations.classify("failed", "absent", "none"), "failed")

    def test_approval_must_bind_the_exact_order_and_state(self):
        plan = {"reader-signup": "pending", "newsletter-welcomes": "reconcile"}
        with self.assertRaises(migrations.ReleaseError):
            migrations.check_plan(plan, ["newsletter-welcomes:reconcile", "reader-signup:pending"])
        migrations.check_plan(plan, ["reader-signup:pending", "newsletter-welcomes:reconcile"])


if __name__ == "__main__":
    unittest.main()
