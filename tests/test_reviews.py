# import pytest
# from services import review_service
# def test_bulk_reviews_multithreading(monkeypatch, tmp_path):

#     import threading

#     csv_file = tmp_path / "reviews.csv"

#     csv_file.write_text(
#         "media_id,rating,comment\n"
#         "1,5,Excellent\n"
#         "2,4,Very good\n"
#         "3,5,Great\n"
#         "4,3,Average\n",
#         encoding="utf-8"
#     )

#     submitted_reviews = []
#     thread_names = []
#     lock = threading.Lock()

#     # Ensure all four workers reach this point together.
#     barrier = threading.Barrier(4, timeout=5)

#     class FakeReview:
#         def __init__(self, review_id):
#             self.review_id = review_id

#     def fake_submit_review(media_id, user_id, rating, comment):

#         thread_name = threading.current_thread().name

#         barrier.wait()

#         with lock:
#             submitted_reviews.append(
#                 (media_id, user_id, rating, comment)
#             )
#             thread_names.append(thread_name)

#         return FakeReview(media_id + 100)

#     monkeypatch.setattr(
#         review_service,
#         "submit_review",
#         fake_submit_review
#     )

#     review_service.submit_bulk_reviews(
#         str(csv_file),
#         user_id=1,
#         max_workers=4
#     )

#     assert len(submitted_reviews) == 4
#     assert len(set(thread_names)) == 4

#     expected_reviews = {
#         (1, 1, 5, "Excellent"),
#         (2, 1, 4, "Very good"),
#         (3, 1, 5, "Great"),
#         (4, 1, 3, "Average")
#     }

#     assert set(submitted_reviews) == expected_reviews

import pytest

from services import review_service
from repositories import review_repository


# Helper: create a review directly in the test database
def create_test_review():
    return review_repository.add_review(
        media_id=1,
        user_id=1,
        rating=4,
        comment="Original review"
    )


# ==========================================
# SUBMIT REVIEW TESTS
# ==========================================

def test_submit_review_success(test_db, monkeypatch):

    monkeypatch.setattr(
        review_service,
        "invalidate_cached_reviews",
        lambda media_id: None
    )

    monkeypatch.setattr(
        review_service.review_subject,
        "notify",
        lambda review: None
    )

    review = review_service.submit_review(
        1, 1, 5, "Excellent movie"
    )

    assert review.review_id is not None
    assert review.media_id == 1
    assert review.user_id == 1
    assert review.rating == 5
    assert review.comment == "Excellent movie"


def test_submit_review_strips_comment(test_db, monkeypatch):

    monkeypatch.setattr(
        review_service,
        "invalidate_cached_reviews",
        lambda media_id: None
    )

    monkeypatch.setattr(
        review_service.review_subject,
        "notify",
        lambda review: None
    )

    review = review_service.submit_review(
        1, 1, 5, "  Excellent movie  "
    )

    assert review.comment == "Excellent movie"


@pytest.mark.parametrize("media_id,user_id", [
    (0, 1),
    (-1, 1),
    (1, 0),
    (1, -1)
])
def test_submit_review_invalid_ids(test_db, media_id, user_id):

    with pytest.raises(ValueError, match="must be positive"):
        review_service.submit_review(
            media_id, user_id, 5, "Good movie"
        )


@pytest.mark.parametrize("rating", [0, -1, 6, 10])
def test_submit_review_invalid_rating(test_db, rating):

    with pytest.raises(ValueError, match="between 1 and 5"):
        review_service.submit_review(
            1, 1, rating, "Good movie"
        )


@pytest.mark.parametrize("comment", ["", "   ", "\t"])
def test_submit_review_empty_comment(test_db, comment):

    with pytest.raises(ValueError, match="Comment cannot be empty"):
        review_service.submit_review(
            1, 1, 5, comment
        )


def test_submit_review_nonexistent_media(test_db):

    with pytest.raises(ValueError, match="Media ID does not exist"):
        review_service.submit_review(
            999, 1, 5, "Good movie"
        )


def test_submit_review_nonexistent_user(test_db):

    with pytest.raises(ValueError, match="User ID does not exist"):
        review_service.submit_review(
            1, 999, 5, "Good movie"
        )


def test_submit_duplicate_review(test_db):

    create_test_review()

    with pytest.raises(ValueError, match="already reviewed"):
        review_service.submit_review(
            1, 1, 5, "Another review"
        )


def test_submit_review_database_integrity_error(test_db, monkeypatch):

    import sqlite3

    monkeypatch.setattr(
        review_service,
        "add_review",
        lambda *args: (_ for _ in ()).throw(
            sqlite3.IntegrityError("Duplicate review")
        )
    )

    with pytest.raises(ValueError, match="already reviewed"):
        review_service.submit_review(
            1, 1, 5, "Good movie"
        )


# ==========================================
# GET MEDIA REVIEWS / REDIS TESTS
# ==========================================

def test_get_media_reviews_cache_hit(monkeypatch):

    cached_data = [
        {
            "review_id": 10,
            "media_id": 1,
            "user_id": 2,
            "rating": 5,
            "comment": "Excellent"
        }
    ]

    monkeypatch.setattr(
        review_service,
        "get_cached_reviews",
        lambda media_id: cached_data
    )

    monkeypatch.setattr(
        review_service,
        "get_reviews_by_media",
        lambda media_id: (_ for _ in ()).throw(
            AssertionError("SQLite should not be called on cache hit")
        )
    )

    result = review_service.get_media_reviews(1)

    assert len(result) == 1
    assert result[0].review_id == 10
    assert result[0].comment == "Excellent"


def test_get_media_reviews_cache_miss(monkeypatch):

    database_rows = [
        (10, 1, 2, 5, "Excellent")
    ]

    saved_data = []

    monkeypatch.setattr(
        review_service,
        "get_cached_reviews",
        lambda media_id: None
    )

    monkeypatch.setattr(
        review_service,
        "get_reviews_by_media",
        lambda media_id: database_rows
    )

    monkeypatch.setattr(
        review_service,
        "set_cached_reviews",
        lambda media_id, data: saved_data.extend(data)
    )

    result = review_service.get_media_reviews(1)

    assert len(result) == 1
    assert result[0].review_id == 10
    assert saved_data[0]["comment"] == "Excellent"


@pytest.mark.parametrize("media_id", [0, -1, "1"])
def test_get_media_reviews_invalid_id(media_id):

    with pytest.raises(ValueError, match="Media ID must be positive"):
        review_service.get_media_reviews(media_id)


# ==========================================
# EDIT REVIEW TESTS
# ==========================================

def test_edit_review_success(test_db, monkeypatch):

    review_id = create_test_review()

    invalidated_media = []
    notifications = []

    monkeypatch.setattr(
        review_service,
        "invalidate_cached_reviews",
        lambda media_id: invalidated_media.append(media_id)
    )

    monkeypatch.setattr(
        review_service.review_subject,
        "notify",
        lambda review, action="added": notifications.append(
            (review, action)
        )
    )

    result = review_service.edit_user_review(
        review_id, 1, 5, "Updated review"
    )

    assert result is True
    assert invalidated_media == [1]
    assert notifications[0][1] == "updated"

    rows = review_repository.get_reviews_by_media(1)

    assert rows[0][3] == 5
    assert rows[0][4] == "Updated review"


def test_edit_review_strips_comment(test_db, monkeypatch):

    review_id = create_test_review()

    monkeypatch.setattr(
        review_service,
        "invalidate_cached_reviews",
        lambda media_id: None
    )

    monkeypatch.setattr(
        review_service.review_subject,
        "notify",
        lambda review, action="added": None
    )

    review_service.edit_user_review(
        review_id, 1, 5, "  Updated comment  "
    )

    rows = review_repository.get_reviews_by_media(1)

    assert rows[0][4] == "Updated comment"


@pytest.mark.parametrize("review_id,user_id", [
    (0, 1),
    (-1, 1),
    (1, 0),
    (1, -1)
])
def test_edit_review_invalid_ids(test_db, review_id, user_id):

    with pytest.raises(ValueError, match="Invalid review ID"):
        review_service.edit_user_review(
            review_id, user_id, 5, "Updated"
        )


@pytest.mark.parametrize("rating", [0, -1, 6, 10])
def test_edit_review_invalid_rating(test_db, rating):

    with pytest.raises(ValueError, match="between 1 and 5"):
        review_service.edit_user_review(
            1, 1, rating, "Updated"
        )


@pytest.mark.parametrize("comment", ["", "   "])
def test_edit_review_empty_comment(test_db, comment):

    with pytest.raises(ValueError, match="Comment cannot be empty"):
        review_service.edit_user_review(
            1, 1, 5, comment
        )


def test_edit_review_unauthorized_user(test_db):

    review_id = create_test_review()

    with pytest.raises(ValueError, match="not authorized"):
        review_service.edit_user_review(
            review_id, 2, 5, "Unauthorized edit"
        )


def test_edit_nonexistent_review(test_db):

    with pytest.raises(ValueError, match="not authorized"):
        review_service.edit_user_review(
            999, 1, 5, "Updated"
        )


# ==========================================
# DELETE REVIEW TESTS
# ==========================================

def test_delete_review_success(test_db, monkeypatch):

    review_id = create_test_review()

    invalidated_media = []

    monkeypatch.setattr(
        review_service,
        "invalidate_cached_reviews",
        lambda media_id: invalidated_media.append(media_id)
    )

    result = review_service.delete_user_review(
        review_id, 1
    )

    assert result is True
    assert invalidated_media == [1]

    rows = review_repository.get_reviews_by_media(1)

    assert all(row[0] != review_id for row in rows)


@pytest.mark.parametrize("review_id,user_id", [
    (0, 1),
    (-1, 1),
    (1, 0),
    (1, -1)
])
def test_delete_review_invalid_ids(test_db, review_id, user_id):

    with pytest.raises(ValueError, match="Invalid review ID"):
        review_service.delete_user_review(
            review_id, user_id
        )


def test_delete_review_unauthorized_user(test_db):

    review_id = create_test_review()

    with pytest.raises(ValueError, match="not authorized"):
        review_service.delete_user_review(
            review_id, 2
        )

    rows = review_repository.get_reviews_by_media(1)

    assert any(row[0] == review_id for row in rows)


def test_delete_nonexistent_review(test_db):

    with pytest.raises(ValueError, match="not authorized"):
        review_service.delete_user_review(
            999, 1
        )
