
import sqlite3

from database import get_connection, initialize_database

from security import (
    hash_password,
    verify_password,
    generate_salt,
    derive_key
)


class AuthManager:

    def __init__(self, db_path=None):
        self.db_path = db_path
        self.current_user = None
        self.encryption_key = None

        initialize_database(self.db_path)

    def register(self, username, password, confirm_password):

        username = username.strip()

        if not username:
            return False, "Username is required."

        if len(password) < 12:
            return False, (
                "Master password must contain "
                "at least 12 characters."
            )

        if password != confirm_password:
            return False, "Passwords do not match."

        connection = get_connection(self.db_path)

        try:
            password_hash = hash_password(password)
            salt = generate_salt()

            connection.execute(
                """
                INSERT INTO users
                (username, password_hash, salt)
                VALUES (?, ?, ?)
                """,
                (username, password_hash, salt)
            )

            connection.commit()

            return True, "Account created successfully."

        except sqlite3.IntegrityError:
            return False, "Username already exists."

        finally:
            connection.close()

    def login(self, username, password):

        self.logout()

        username = username.strip()

        if not username or not password:
            return False, "Enter your username and password."

        connection = get_connection(self.db_path)

        try:
            user = connection.execute(
                """
                SELECT * FROM users
                WHERE username = ?
                """,
                (username,)
            ).fetchone()

            if user is None:
                return False, "Invalid username or password."

            if not verify_password(
                password,
                user["password_hash"]
            ):
                return False, "Invalid username or password."

            key = derive_key(password, user["salt"])

            self.current_user = {
                "id": user["id"],
                "username": user["username"]
            }

            self.encryption_key = key

            return True, "Login successful."

        finally:
            connection.close()

    def logout(self):

        self.current_user = None
        self.encryption_key = None

        return True, "Logged out successfully."

    def is_authenticated(self):

        return (
            self.current_user is not None
            and self.encryption_key is not None
        )

    def get_current_user(self):

        if not self.is_authenticated():
            return None

        return self.current_user.copy()

    def get_encryption_key(self):

        if not self.is_authenticated():
            return None

        return self.encryption_key

    def confirm_master_password(self, password):

        if not self.is_authenticated():
            return False

        connection = get_connection(self.db_path)

        try:
            user = connection.execute(
                """
                SELECT password_hash
                FROM users
                WHERE id = ?
                """,
                (self.current_user["id"],)
            ).fetchone()

            if user is None:
                return False

            return verify_password(
                password,
                user["password_hash"]
            )

        finally:
            connection.close()

    def has_users(self):

        connection = get_connection(self.db_path)

        try:
            result = connection.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()

            return result[0] > 0

        finally:
            connection.close()
