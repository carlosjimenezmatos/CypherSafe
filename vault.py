
from database import get_connection
from security import encrypt_password, decrypt_password
from categories import categorise_website


class VaultManager:

    def __init__(self, auth_manager):

        self.auth = auth_manager
        self.db_path = auth_manager.db_path

    def _require_authentication(self):

        if not self.auth.is_authenticated():
            raise PermissionError("Please log in first.")

        return self.auth.get_current_user()["id"]

    def add_password(self, website, username, password):

        user_id = self._require_authentication()

        website = website.strip()
        username = username.strip()

        if not website or not username or not password:
            raise ValueError("All fields are required.")

        category = categorise_website(website)

        encrypted = encrypt_password(
            password,
            self.auth.get_encryption_key()
        )

        connection = get_connection(self.db_path)

        try:
            cursor = connection.execute(
                """
                INSERT INTO passwords
                (
                    user_id,
                    website,
                    username,
                    encrypted_password,
                    category
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    website,
                    username,
                    encrypted,
                    category
                )
            )

            connection.commit()

            return cursor.lastrowid

        finally:
            connection.close()

    def get_passwords(self, search="", category=None):

        user_id = self._require_authentication()

        query = """
            SELECT id, website, username, category,
                   created_at, updated_at
            FROM passwords
            WHERE user_id = ?
        """

        parameters = [user_id]

        if search.strip():

            search_value = "%" + search.strip() + "%"

            query += """
                AND (
                    website LIKE ?
                    OR username LIKE ?
                    OR category LIKE ?
                )
            """

            parameters.extend([
                search_value,
                search_value,
                search_value
            ])

        if category and category != "All":

            query += " AND category = ?"
            parameters.append(category)

        query += " ORDER BY website COLLATE NOCASE"

        connection = get_connection(self.db_path)

        try:
            rows = connection.execute(
                query,
                parameters
            ).fetchall()

            return [dict(row) for row in rows]

        finally:
            connection.close()

    def reveal_password(self, entry_id, master_password):

        user_id = self._require_authentication()

        if not self.auth.confirm_master_password(
            master_password
        ):
            raise PermissionError(
                "Incorrect master password."
            )

        connection = get_connection(self.db_path)

        try:
            entry = connection.execute(
                """
                SELECT encrypted_password
                FROM passwords
                WHERE id = ? AND user_id = ?
                """,
                (entry_id, user_id)
            ).fetchone()

            if entry is None:
                raise ValueError("Password entry not found.")

            return decrypt_password(
                entry["encrypted_password"],
                self.auth.get_encryption_key()
            )

        finally:
            connection.close()

    def update_password(
        self,
        entry_id,
        website,
        username,
        password=None
    ):

        user_id = self._require_authentication()

        website = website.strip()
        username = username.strip()

        if not website or not username:
            raise ValueError(
                "Website and username are required."
            )

        category = categorise_website(website)

        connection = get_connection(self.db_path)

        try:

            if password is not None and password != "":

                encrypted = encrypt_password(
                    password,
                    self.auth.get_encryption_key()
                )

                cursor = connection.execute(
                    """
                    UPDATE passwords
                    SET website = ?,
                        username = ?,
                        encrypted_password = ?,
                        category = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        website,
                        username,
                        encrypted,
                        category,
                        entry_id,
                        user_id
                    )
                )

            else:

                cursor = connection.execute(
                    """
                    UPDATE passwords
                    SET website = ?,
                        username = ?,
                        category = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        website,
                        username,
                        category,
                        entry_id,
                        user_id
                    )
                )

            connection.commit()

            return cursor.rowcount > 0

        finally:
            connection.close()

    def delete_password(self, entry_id):

        user_id = self._require_authentication()

        connection = get_connection(self.db_path)

        try:
            cursor = connection.execute(
                """
                DELETE FROM passwords
                WHERE id = ? AND user_id = ?
                """,
                (entry_id, user_id)
            )

            connection.commit()

            return cursor.rowcount > 0

        finally:
            connection.close()

    def get_statistics(self):

        user_id = self._require_authentication()

        connection = get_connection(self.db_path)

        try:
            result = connection.execute(
                """
                SELECT
                    COUNT(*) AS total_passwords,
                    COUNT(DISTINCT category)
                        AS total_categories
                FROM passwords
                WHERE user_id = ?
                """,
                (user_id,)
            ).fetchone()

            return dict(result)

        finally:
            connection.close()
