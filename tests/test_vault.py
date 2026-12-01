
import unittest
import tempfile

from pathlib import Path
from auth import AuthManager
from vault import VaultManager
from database import get_connection


class TestVault(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        self.master_password = "TestMasterPassword123!"

        self.auth = AuthManager(self.db_path)

        self.auth.register(
            "testuser",
            self.master_password,
            self.master_password
        )

        self.auth.login(
            "testuser",
            self.master_password
        )

        self.vault = VaultManager(self.auth)

    def tearDown(self):

        self.auth.logout()
        self.temp_dir.cleanup()

    def create_entry(self):

        return self.vault.add_password(
            "instagram.com",
            "testuser",
            "SavedPassword123!"
        )

    def test_add_password(self):

        entry_id = self.create_entry()
        self.assertIsNotNone(entry_id)

    def test_list_passwords(self):

        self.create_entry()

        entries = self.vault.get_passwords()

        self.assertEqual(len(entries), 1)
        self.assertEqual(
            entries[0]["website"],
            "instagram.com"
        )

    def test_automatic_category(self):

        self.create_entry()

        entries = self.vault.get_passwords()

        self.assertEqual(
            entries[0]["category"],
            "Social Media"
        )

    def test_reveal_password(self):

        entry_id = self.create_entry()

        password = self.vault.reveal_password(
            entry_id,
            self.master_password
        )

        self.assertEqual(
            password,
            "SavedPassword123!"
        )

    def test_wrong_master_password(self):

        entry_id = self.create_entry()

        with self.assertRaises(PermissionError):

            self.vault.reveal_password(
                entry_id,
                "WrongPassword"
            )

    def test_update_password(self):

        entry_id = self.create_entry()

        result = self.vault.update_password(
            entry_id,
            "facebook.com",
            "newusername",
            "NewPassword123!"
        )

        self.assertTrue(result)

        entries = self.vault.get_passwords()

        self.assertEqual(
            entries[0]["website"],
            "facebook.com"
        )

        self.assertEqual(
            self.vault.reveal_password(
                entry_id,
                self.master_password
            ),
            "NewPassword123!"
        )

    def test_delete_password(self):

        entry_id = self.create_entry()

        self.assertTrue(
            self.vault.delete_password(entry_id)
        )

        self.assertEqual(
            len(self.vault.get_passwords()),
            0
        )

    def test_search(self):

        self.create_entry()

        self.vault.add_password(
            "amazon.co.uk",
            "shoppinguser",
            "ShoppingPassword123!"
        )

        results = self.vault.get_passwords(
            search="amazon"
        )

        self.assertEqual(len(results), 1)

    def test_category_filter(self):

        self.create_entry()

        self.vault.add_password(
            "netflix.com",
            "movieuser",
            "MoviePassword123!"
        )

        results = self.vault.get_passwords(
            category="Entertainment"
        )

        self.assertEqual(len(results), 1)

    def test_statistics(self):

        self.create_entry()

        stats = self.vault.get_statistics()

        self.assertEqual(stats["total_passwords"], 1)
        self.assertEqual(stats["total_categories"], 1)

    def test_unauthenticated_access(self):

        self.auth.logout()

        with self.assertRaises(PermissionError):
            self.vault.get_passwords()

    def test_password_stored_encrypted(self):

        entry_id = self.create_entry()

        connection = get_connection(self.db_path)

        try:
            result = connection.execute(
                """
                SELECT encrypted_password
                FROM passwords
                WHERE id = ?
                """,
                (entry_id,)
            ).fetchone()

            self.assertNotEqual(
                result["encrypted_password"],
                b"SavedPassword123!"
            )

        finally:
            connection.close()

    def test_data_persistence(self):

        self.create_entry()

        self.auth.logout()

        new_auth = AuthManager(self.db_path)

        new_auth.login(
            "testuser",
            self.master_password
        )

        new_vault = VaultManager(new_auth)

        self.assertEqual(
            len(new_vault.get_passwords()),
            1
        )

        new_auth.logout()

    def test_user_isolation(self):

        entry_id = self.create_entry()

        self.auth.logout()

        self.auth.register(
            "seconduser",
            self.master_password,
            self.master_password
        )

        self.auth.login(
            "seconduser",
            self.master_password
        )

        self.assertEqual(
            len(self.vault.get_passwords()),
            0
        )

        self.assertFalse(
            self.vault.delete_password(entry_id)
        )

        self.assertFalse(
            self.vault.update_password(
                entry_id,
                "example.com",
                "otheruser"
            )
        )

        with self.assertRaises(ValueError):
            self.vault.reveal_password(
                entry_id,
                self.master_password
            )


if __name__ == "__main__":
    unittest.main()
