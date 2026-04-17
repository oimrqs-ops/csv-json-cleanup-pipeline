import unittest

from cleanup_pipeline import cleanup_rows, normalize_email, normalize_name, normalize_status


class CleanupPipelineTest(unittest.TestCase):
    def test_normalizers(self):
        self.assertEqual(normalize_email(" ANA@Example.COM "), "ana@example.com")
        self.assertEqual(normalize_name(" ana   silva "), "Ana Silva")
        self.assertEqual(normalize_status("Done"), "completed")
        self.assertEqual(normalize_status("Needs Review"), "needs-review")

    def test_cleanup_rejects_duplicates_and_invalid_rows(self):
        rows = [
            {"name": "Ana", "email": "ANA@example.com", "status": "Done", "amount": "$10", "submitted_at": "2026-04-01"},
            {"name": "Ana again", "email": "ana@example.com", "status": "Done", "amount": "$10", "submitted_at": "2026-04-01"},
            {"name": "Missing", "email": "", "status": "new", "amount": "5", "submitted_at": "2026-04-01"},
            {"name": "Bad", "email": "bad@example.com", "status": "new", "amount": "oops", "submitted_at": "2026-04-01"},
        ]

        result = cleanup_rows(rows)

        self.assertEqual(len(result.clean_rows), 1)
        self.assertEqual(len(result.rejected_rows), 3)
        self.assertEqual(result.duplicate_count, 1)
        self.assertEqual(result.clean_rows[0]["email"], "ana@example.com")
        self.assertEqual(result.clean_rows[0]["amount"], "10.00")


if __name__ == "__main__":
    unittest.main()
