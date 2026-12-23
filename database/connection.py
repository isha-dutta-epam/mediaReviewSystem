import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DB_NAME = BASE_DIR / "data" / "media_review.db"

SCHEMA_FILE = BASE_DIR / "database" / "schema.sql"


def get_connection():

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
        ("alice",),
        ("bob",),
        ("charlie",)
    ]

    cursor.executemany(
        "INSERT INTO users (username) VALUES (?)",
        sample_users
    )


def init_db():

    DB_NAME.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()

    try:

        with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
            schema = file.read()

        conn.executescript(schema)

        cursor = conn.cursor()

        # Migration for existing databases
        cursor.execute("PRAGMA table_info(users)")

        columns = [
            column[1]
            for column in cursor.fetchall()
        ]

        if "password_hash" not in columns:

            cursor.execute(
                "ALTER TABLE users ADD COLUMN password_hash TEXT"
            )

        cursor.execute("SELECT COUNT(*) FROM media")

        if cursor.fetchone()[0] == 0:
            seed_data(cursor)
            print("[INFO] Sample data inserted.")

        conn.commit()

    finally:
        conn.close()

    print("[INFO] Database initialized successfully.")