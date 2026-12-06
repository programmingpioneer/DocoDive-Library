"""Verify metadata planning without a database, storage access or side effects."""

import unittest

from scripts.book_metadata_dry_run import plan_batch


class MetadataDryRunTests(unittest.TestCase):
    def test_bounded_resume_is_idempotent_and_keeps_manual_values(self):
        baseline = dict(status="approved", approved=True, managed_pdf=True,
                        current_analysis=False, has_manual_values=False)
        records = [dict(baseline, id=5, has_manual_values=True),
                   dict(baseline, id=7, status="pending", approved=False),
                   dict(baseline, id=2, status="rejected"),
                   dict(baseline, id=3, managed_pdf=False),
                   dict(baseline, id=9, current_analysis=True)]
        before = [row.copy() for row in records]
        first = plan_batch(records, batch_size=2)
        self.assertEqual(first, plan_batch(records, batch_size=2))
        self.assertEqual([entry["action"] for entry in first["records"]], ["skip_status", "skip_unconfirmed_pdf"])
        records.append(dict(baseline, id=10))
        second = plan_batch(records, after=first["next_after"], upper=first["upper"], batch_size=3)
        self.assertEqual(second["records"], [dict(id=5, action="would_queue", preserve_manual=True),
                                            dict(id=7, action="would_queue", preserve_manual=False),
                                            dict(id=9, action="skip_current_revision", preserve_manual=False)])
        self.assertTrue(second["done"])
        self.assertEqual(records[:-1], before)

    def test_rejects_duplicate_identifiers_unsanitized_fields_and_unbounded_batch(self):
        row = dict(id=1, status="approved", approved=True, managed_pdf=True,
                   current_analysis=False, has_manual_values=False)
        for invalid in ([row, row], [dict(row, private_path="synthetic.pdf")], [dict(row, id=True)]):
            with self.assertRaises(ValueError):
                plan_batch(invalid)
        with self.assertRaises(ValueError):
            plan_batch([row], batch_size=101)
