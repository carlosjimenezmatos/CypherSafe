
import os
import sys
import sqlite3

from pathlib import Path


# Determine the correct database location.

if getattr(sys, "frozen", False):

    BASE_DIR = Path(
        os.environ.get(
            "LOCALAPPDATA",
            str(Path.home() / "AppData" / "Local")
        )
    ) / "CypherSafe"

else:

    BASE_DIR = Path(__file__).resolve().parent


DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "cyphersafe.db"


def get_connection(db_path=None):

    path = Path(db_path) if db_path else DB_PATH

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(path)

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def initialize_database(db_path=None):

    connection = get_connection(db_path)

    try:

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                salt BLOB NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                website TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password BLOB NOT NULL,
                category TEXT NOT NULL DEFAULT 'Other',
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_passwords_user
                ON passwords(user_id);

            CREATE INDEX IF NOT EXISTS idx_passwords_category
                ON passwords(user_id, category);
        """)

        connection.commit()

    finally:

        connection.close()


if __name__ == "__main__":

    initialize_database()

    print(
        "CypherSafe database initialized successfully."
    )

    print(f"Database location: {DB_PATH}")
