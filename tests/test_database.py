
import sqlite3
import pytest

from database import connection
from database import review_repository


@pytest.fixture
def test_db(tmp_path, monkeypatch):

    # Create a temporary database
    db_path = tmp_path / "test_media_review.db"
    schema_path = tmp_path / "schema.sql"

    schema = """
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT
    );

    CREATE TABLE media (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        media_type TEXT NOT NULL,
        genre TEXT
    );

    CREATE TABLE reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        media_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
        comment TEXT,
        FOREIGN KEY(media_id) REFERENCES media(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """

    schema_path.write_text(schema, encoding="utf-8")

    monkeypatch.setattr(connection, "DB_NAME", db_path)
    monkeypatch.setattr(connection, "SCHEMA_FILE", schema_path)

    connection.init_db()

    return db_path


def test_database_connection(test_db):

    conn = connection.get_connection()

    assert conn is not None

    # Foreign key must be enabled
    result = conn.execute("PRAGMA foreign_keys").fetchone()

    assert result[0] == 1

    conn.close()


def test_database_initialization(test_db):

    conn = connection.get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM media")
    media_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    assert media_count == 5
    assert user_count == 3

    conn.close()


def test_add_review(test_db):

    review_id = review_repository.add_review(
        media_id=1,
        user_id=1,
        rating=5,
        comment="Excellent movie"
    )

    assert review_id is not None
    assert review_id > 0


def test_get_reviews_by_user(test_db):

    review_repository.add_review(
        1, 1, 5, "Excellent movie"
    )

    reviews = review_repository.get_reviews_by_user(1)

    assert len(reviews) == 1
    assert reviews[0][1] == 1
    assert reviews[0][2] == 1
    assert reviews[0][3] == 5


def test_get_reviews_by_media(test_db):

    review_repository.add_review(
        1, 1, 5, "Excellent movie"
    )

    reviews = review_repository.get_reviews_by_media(1)

    assert len(reviews) == 1
    assert reviews[0][1] == 1
    assert reviews[0][3] == 5


def test_invalid_review_foreign_key(test_db):

    with pytest.raises(sqlite3.IntegrityError):

        review_repository.add_review(
            media_id=999,
            user_id=1,
            rating=5,
            comment="Invalid media"
        )


def test_bulk_reviews(test_db):

    reviews = [
        {
            "media_id": 1,
            "rating": 5,
            "comment": "Great movie"
        },
        {
            "media_id": 2,
            "rating": 4,
            "comment": "Good show"
        }
    ]

    inserted, failed = review_repository.add_bulk_reviews(
        user_id=1,
        reviews=reviews
    )

    assert inserted == 2
    assert failed == 0


def test_bulk_reviews_invalid_media(test_db):

    reviews = [
        {
            "media_id": 999,
            "rating": 5,
            "comment": "Invalid movie"
        }
    ]

    inserted, failed = review_repository.add_bulk_reviews(
        user_id=1,
        reviews=reviews
    )

    assert inserted == 0
    assert failed == 1
