"""Tests for local email/password account registration and authentication."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from auth import local_auth


class LocalAuthTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "users.db"
        self.patch_db = patch.object(local_auth, "_DB_PATH", self.db_path)
        self.patch_db.start()

    def tearDown(self):
        self.patch_db.stop()
        self.temp_dir.cleanup()

    def test_register_and_sign_in(self):
        ok, message = local_auth.create_account("Sravan Kumar", "sravan@example.com", "StrongPass123")
        self.assertTrue(ok, message)
        user, error = local_auth.authenticate("SRAVAN@example.com", "StrongPass123")
        self.assertEqual(error, "")
        self.assertEqual(user["name"], "Sravan Kumar")
        self.assertEqual(user["email"], "sravan@example.com")

    def test_duplicate_email_is_rejected_case_insensitively(self):
        self.assertTrue(local_auth.create_account("Test User", "test@example.com", "StrongPass123")[0])
        ok, _ = local_auth.create_account("Another User", "TEST@example.com", "OtherPass1234")
        self.assertFalse(ok)

    def test_wrong_password_does_not_authenticate(self):
        self.assertTrue(local_auth.create_account("Test User", "test@example.com", "StrongPass123")[0])
        user, message = local_auth.authenticate("test@example.com", "WrongPassword123")
        self.assertIsNone(user)
        self.assertEqual(message, "Email or password is incorrect.")

    def test_short_password_is_rejected(self):
        ok, _ = local_auth.create_account("Test User", "test@example.com", "short")
        self.assertFalse(ok)

    def test_password_hash_is_not_plaintext(self):
        self.assertTrue(local_auth.create_account("Test User", "test@example.com", "StrongPass123")[0])
        with local_auth._database() as conn:
            row = conn.execute("SELECT password_hash, password_salt FROM users").fetchone()
        self.assertNotEqual(row["password_hash"], "StrongPass123")
        self.assertNotEqual(row["password_hash"], row["password_salt"])


if __name__ == "__main__":
    unittest.main()
