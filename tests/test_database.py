
import sqlite3
import pytest

from database import connection
from repositories import review_repository


# --------------------------------------------------
# 1. Database Connection
# --------------------------------------------------

def test_database_connection(test_db):

    conn = connection.get_connection()

    assert conn is not None
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1

    conn.close()


def test_database_file_created(test_db):

    assert test_db.exists()


# --------------------------------------------------
# 2. Database Initialization
# --------------------------------------------------

def test_database_initialization(test_db):

    conn = connection.get_connection()

    assert conn.execute(
        "SELECT COUNT(*) FROM media"
    ).fetchone()[0] == 5

    assert conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0] == 3

    conn.close()


def test_database_initialization_multiple_times(test_db):

    connection.init_db()
    connection.init_db()

    conn = connection.get_connection()

    # Media should not be duplicated
    assert conn.execute(
        "SELECT COUNT(*) FROM media"
    ).fetchone()[0] == 5

    assert conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0] == 3

    conn.close()


def test_required_tables_exist(test_db):

    conn = connection.get_connection()

    tables = {
        row[0]
        for row in conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()
    }

    assert {
        "users",
        "media",
        "reviews",
        "notifications",
        "favorites"
    }.issubset(tables)

    conn.close()


# --------------------------------------------------
# 3. Review Creation
# --------------------------------------------------

def test_add_review(test_db, sample_review):

    review_id = review_repository.add_review(
        sample_review["media_id"],
        sample_review["user_id"],
        sample_review["rating"],
        sample_review["comment"]
    )

    assert review_id > 0


def test_add_review_invalid_media(test_db):

    with pytest.raises(sqlite3.IntegrityError):

        review_repository.add_review(
            999, 1, 5, "Invalid media"
        )


def test_add_review_invalid_user(test_db):

    with pytest.raises(sqlite3.IntegrityError):

        review_repository.add_review(
            1, 999, 5, "Invalid user"
        )


@pytest.mark.parametrize(
    "rating",
    [0, -1, 6, 10]
)
def test_add_review_invalid_rating(test_db, rating):

    with pytest.raises(sqlite3.IntegrityError):

        review_repository.add_review(
            1, 1, rating, "Invalid rating"
        )


def test_add_review_duplicate(test_db):

    review_repository.add_review(
        1, 1, 5, "First review"
    )

    with pytest.raises(sqlite3.IntegrityError):

        review_repository.add_review(
            1, 1, 4, "Duplicate review"
        )


def test_add_review_empty_comment(test_db):

    review_id = review_repository.add_review(
        1, 1, 5, ""
    )

    assert review_id > 0


# --------------------------------------------------
# 4. Fetch Reviews
# --------------------------------------------------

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


def test_get_reviews_unknown_user(test_db):

    reviews = review_repository.get_reviews_by_user(999)

    assert reviews == []


def test_get_reviews_unknown_media(test_db):

    reviews = review_repository.get_reviews_by_media(999)

    assert reviews == []


def test_reviews_ordered_latest_first(test_db):

    review_repository.add_review(
        1, 1, 3, "First review"
    )

    review_repository.add_review(
        2, 1, 5, "Second review"
    )

    reviews = review_repository.get_reviews_by_user(1)

    assert len(reviews) == 2
    assert reviews[0][4] == "Second review"
    assert reviews[1][4] == "First review"


# --------------------------------------------------
# 5. Bulk Review Operations
# --------------------------------------------------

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
        1, reviews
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
        1, reviews
    )

    assert inserted == 0
    assert failed == 1


def test_bulk_reviews_empty_list(test_db):

    inserted, failed = review_repository.add_bulk_reviews(
        1, []
    )

    assert inserted == 0
    assert failed == 0


def test_bulk_reviews_invalid_user(test_db):

    reviews = [
        {
            "media_id": 1,
            "rating": 5,
            "comment": "Test review"
        }
    ]

    inserted, failed = review_repository.add_bulk_reviews(
        999, reviews
    )

    assert inserted == 0
    assert failed == 1


# --------------------------------------------------
# 6. Review Edit and Delete
# --------------------------------------------------

def test_edit_review(test_db):

    review_id = review_repository.add_review(
        1, 1, 3, "Old comment"
    )

    updated = review_repository.edit_review(
        review_id,
        1,
        5,
        "Updated comment"
    )

    assert updated is True

    reviews = review_repository.get_reviews_by_user(1)

    assert reviews[0][3] == 5
    assert reviews[0][4] == "Updated comment"


def test_delete_review(test_db):

    review_id = review_repository.add_review(
        1, 1, 5, "Delete me"
    )

    deleted = review_repository.delete_review(
        review_id, 1
    )

    assert deleted is True

    reviews = review_repository.get_reviews_by_user(1)

    assert reviews == []
