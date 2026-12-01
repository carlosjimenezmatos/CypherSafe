
import unittest
import tempfile

from pathlib import Path
from auth import AuthManager


class TestAuthentication(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        self.auth = AuthManager(self.db_path)

        self.username = "testuser"
        self.password = "TestPassword123!"

    def tearDown(self):

        self.auth.logout()
        self.temp_dir.cleanup()

    def register_user(self):

        return self.auth.register(
            self.username,
            self.password,
            self.password
        )

    def test_registration(self):

        success, message = self.register_user()
        self.assertTrue(success)

    def test_duplicate_username(self):

        self.register_user()

        success, message = self.register_user()
        self.assertFalse(success)

    def test_empty_username(self):

        success, message = self.auth.register(
            "",
            self.password,
            self.password
        )

        self.assertFalse(success)

    def test_short_password(self):

        success, message = self.auth.register(
            self.username,
            "123",
            "123"
        )

        self.assertFalse(success)

    def test_password_mismatch(self):

        success, message = self.auth.register(
            self.username,
            self.password,
            "DifferentPassword123!"
        )

        self.assertFalse(success)

    def test_successful_login(self):

        self.register_user()

        success, message = self.auth.login(
            self.username,
            self.password
        )

        self.assertTrue(success)
        self.assertTrue(self.auth.is_authenticated())

    def test_incorrect_password(self):

        self.register_user()

        success, message = self.auth.login(
            self.username,
            "WrongPassword"
        )

        self.assertFalse(success)
        self.assertFalse(self.auth.is_authenticated())

    def test_unknown_user(self):

        success, message = self.auth.login(
            "unknown",
            self.password
        )

        self.assertFalse(success)

    def test_logout(self):

        self.register_user()

        self.auth.login(
            self.username,
            self.password
        )

        self.auth.logout()

        self.assertFalse(self.auth.is_authenticated())
        self.assertIsNone(self.auth.get_encryption_key())
        self.assertIsNone(self.auth.get_current_user())

    def test_master_password_confirmation(self):

        self.register_user()

        self.auth.login(
            self.username,
            self.password
        )

        self.assertTrue(
            self.auth.confirm_master_password(
                self.password
            )
        )

        self.assertFalse(
            self.auth.confirm_master_password(
                "WrongPassword"
            )
        )

    def test_has_users(self):

        self.assertFalse(self.auth.has_users())

        self.register_user()

        self.assertTrue(self.auth.has_users())

    def test_failed_login_clears_session(self):

        self.register_user()

        self.auth.login(
            self.username,
            self.password
        )

        self.auth.login(
            self.username,
            "WrongPassword"
        )

        self.assertFalse(self.auth.is_authenticated())
        self.assertIsNone(self.auth.get_encryption_key())


if __name__ == "__main__":
    unittest.main()
