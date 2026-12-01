import sqlite3
import tempfile
import unittest
from pathlib import Path

from services.history import HistoryManager


class HistoryOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp_dir.name) / "history.db")
        self.history = HistoryManager(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_review_is_visible_only_to_owner(self):
        review_id = self.history.add_review(
            user_id="user-a",
            filename="main.py",
            language="python",
            original_code="print('hello')",
            intent_analysis={"purpose": "Print a greeting"},
        )
        saved = self.history.get_review_by_id(review_id, "user-a")
        self.assertIsNotNone(saved)
        self.assertEqual(saved["intent_analysis"]["purpose"], "Print a greeting")
        self.assertIsNone(self.history.get_review_by_id(review_id, "user-b"))

    def test_history_is_scoped_to_user(self):
        self.history.add_review("user-a", "a.py", "python", "print(1)")
        self.history.add_review("user-b", "b.py", "python", "print(2)")
        self.assertEqual(len(self.history.get_user_history("user-a")), 1)
        self.assertEqual(len(self.history.get_user_history("user-b")), 1)

    def test_delete_cannot_remove_another_users_review(self):
        review_id = self.history.add_review("user-a", "a.py", "python", "print(1)")
        self.assertFalse(self.history.delete_review(review_id, "user-b"))
        self.assertIsNotNone(self.history.get_review_by_id(review_id, "user-a"))

    def test_empty_user_is_rejected_for_writes(self):
        with self.assertRaises(ValueError):
            self.history.add_review("", "a.py", "python", "print(1)")

    def test_history_limit_is_bounded(self):
        for i in range(3):
            self.history.add_review("user-a", f"{i}.py", "python", f"print({i})")
        self.assertEqual(len(self.history.get_user_history("user-a", limit=100000)), 3)

    def test_existing_database_is_migrated_without_losing_rows(self):
        legacy_path = str(Path(self.temp_dir.name) / "legacy.db")
        with sqlite3.connect(legacy_path) as conn:
            conn.execute("""
                CREATE TABLE code_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    filename TEXT,
                    language TEXT NOT NULL,
                    original_code TEXT NOT NULL,
                    review_summary TEXT,
                    errors TEXT,
                    optimized_code TEXT,
                    execution_output TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute(
                "INSERT INTO code_history (user_id, language, original_code) VALUES (?, ?, ?)",
                ("legacy-user", "python", "print('old')"),
            )
        migrated = HistoryManager(legacy_path)
        rows = migrated.get_user_history("legacy-user")
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]["intent_analysis"])


if __name__ == "__main__":
    unittest.main()
