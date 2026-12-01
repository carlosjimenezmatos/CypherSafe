
import unittest
import tempfile
import sqlite3

from pathlib import Path
from database import initialize_database, get_connection
from security import hash_password, generate_salt


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        initialize_database(self.db_path)
        self.connection = get_connection(self.db_path)

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def create_test_user(self):
        cursor = self.connection.execute(
            """
            INSERT INTO users
            (username, password_hash, salt)
            VALUES (?, ?, ?)
            """,
            (
                "testuser",
                hash_password("TestPassword123!"),
                generate_salt()
            )
        )

        self.connection.commit()
        return cursor.lastrowid

    def test_database_created(self):
        self.assertTrue(self.db_path.exists())

    def test_users_table_exists(self):
        result = self.connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = 'users'
            """
        ).fetchone()

        self.assertIsNotNone(result)

    def test_passwords_table_exists(self):
        result = self.connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = 'passwords'
            """
        ).fetchone()

        self.assertIsNotNone(result)

    def test_create_user(self):
        user_id = self.create_test_user()

        user = self.connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        self.assertEqual(user["username"], "testuser")

    def test_duplicate_username(self):
        self.create_test_user()

        with self.assertRaises(sqlite3.IntegrityError):
            self.create_test_user()

    def test_invalid_user_password_entry(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """
                INSERT INTO passwords
                (user_id, website, username,
                 encrypted_password, category)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    999,
                    "example.com",
                    "testuser",
                    b"dummy",
                    "Other"
                )
            )

    def test_database_reinitialization(self):
        self.create_test_user()
        initialize_database(self.db_path)

        result = self.connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

        self.assertEqual(result[0], 1)


if __name__ == "__main__":
    unittest.main()
