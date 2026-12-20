
import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database will be created inside data folder
DB_NAME = BASE_DIR / "data" / "media_review.db"

# SQL schema file
SCHEMA_FILE = BASE_DIR / "database" / "schema.sql"


def get_connection():
    conn = sqlite3.connect(DB_NAME)

    # Enable foreign key checking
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
    # Ensure data folder exists
    DB_NAME.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()

    try:
        with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
            schema = file.read()

        conn.executescript(schema)

        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM media")

        if cursor.fetchone()[0] == 0:
            seed_data(cursor)
            print("[INFO] Sample data inserted.")

        conn.commit()

    finally:
        conn.close()

    print("[INFO] Database initialized successfully.")
