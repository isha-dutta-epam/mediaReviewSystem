

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DB_NAME = BASE_DIR / "data" / "media_review.db"

SCHEMA_FILE = BASE_DIR / "database" / "schema.sql"


def get_connection():
    DB_NAME.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def seed_data(cursor):

    sample_media = [
        ("Inception", "movie", "Sci-Fi"),
        ("Breaking Bad", "web_show", "Drama"),
        ("Bohemian Rhapsody", "song", "Rock"),
        ("Interstellar", "movie", "Sci-Fi"),
        ("Stranger Things", "web_show", "Sci-Fi")
    ]

    cursor.executemany(
        """
        INSERT INTO media (title, media_type, genre)
        VALUES (?, ?, ?)
        """,
        sample_media
    )

    sample_users = [
        "alice",
        "bob",
        "charlie"
    ]

    for username in sample_users:

        cursor.execute(
            """
            SELECT id FROM users
            WHERE username = ?
            """,
            (username,)
        )

        if cursor.fetchone() is None:

            cursor.execute(
                """
                INSERT INTO users (username)
                VALUES (?)
                """,
                (username,)
            )


def table_exists(cursor, table_name):

    cursor.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name = ?
        """,
        (table_name,)
    )

    return cursor.fetchone() is not None


def get_columns(cursor, table_name):

    cursor.execute(
        f"PRAGMA table_info({table_name})"
    )

    return [
        column[1]
        for column in cursor.fetchall()
    ]


def add_column_if_missing(
    cursor,
    table_name,
    column_name,
    column_definition
):

    if not table_exists(cursor, table_name):
        return

    columns = get_columns(cursor, table_name)

    if column_name not in columns:

        cursor.execute(
            f"""
            ALTER TABLE {table_name}
            ADD COLUMN {column_name} {column_definition}
            """
        )


def migrate_notifications(cursor):

    if not table_exists(cursor, "notifications"):
        return

    columns = get_columns(cursor, "notifications")

    required_columns = {
        "id",
        "user_id",
        "media_id",
        "review_id",
        "message",
        "is_read",
        "created_at"
    }

    if required_columns.issubset(set(columns)):
        return

    print("[INFO] Migrating old notifications table...")

    cursor.execute(
        """
        ALTER TABLE notifications
        RENAME TO notifications_legacy
        """
    )

    cursor.execute(
        """
        CREATE TABLE notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            review_id INTEGER,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT,

            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (media_id) REFERENCES media(id),
            FOREIGN KEY (review_id) REFERENCES reviews(id),

            UNIQUE(user_id, review_id)
        )
        """
    )

    old_columns = get_columns(
        cursor,
        "notifications_legacy"
    )

    old_id = (
        "notification_id"
        if "notification_id" in old_columns
        else "id"
    )

    old_timestamp = (
        "created_at"
        if "created_at" in old_columns
        else "timestamp"
    )

    timestamp_expression = (
        f"COALESCE({old_timestamp}, CURRENT_TIMESTAMP)"
        if old_timestamp in old_columns
        else "CURRENT_TIMESTAMP"
    )

    cursor.execute(
        f"""
        INSERT INTO notifications (
            id,
            user_id,
            media_id,
            review_id,
            message,
            is_read,
            created_at
        )
        SELECT
            {old_id},
            user_id,
            media_id,
            NULL,
            message,
            0,
            {timestamp_expression}
        FROM notifications_legacy
        """
    )

    cursor.execute(
        "DROP TABLE notifications_legacy"
    )

    print("[INFO] Notifications migration completed.")


def init_db():

    DB_NAME.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    conn = get_connection()

    try:

        with open(
            SCHEMA_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            schema = file.read()

        conn.executescript(schema)

        cursor = conn.cursor()

        # Add password_hash if missing
        add_column_if_missing(
            cursor,
            "users",
            "password_hash",
            "TEXT"
        )

        # Migrate old notifications table
        migrate_notifications(cursor)

        # Check whether media data exists
        cursor.execute(
            "SELECT COUNT(*) FROM media"
        )

        media_count = cursor.fetchone()[0]

        if media_count == 0:

            seed_data(cursor)

            print("[INFO] Sample data inserted.")

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()

    print("[INFO] Database initialized successfully.")
