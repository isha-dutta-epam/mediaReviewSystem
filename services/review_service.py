
import sqlite3

from database.review_repository import (
    add_review,
    get_reviews_by_media
)

from database.connection import get_connection
from models.review import Review


def submit_review(media_id, user_id, rating, comment):

    # Validate IDs
    if media_id <= 0 or user_id <= 0:
        raise ValueError("Media ID and User ID must be positive.")

    # Validate rating
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    # Validate comment
    if not comment or not comment.strip():
        raise ValueError("Comment cannot be empty.")

    # Check whether media and user exist
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM media WHERE id = ?",
            (media_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Media ID does not exist.")

        cursor.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("User ID does not exist.")

    finally:
        conn.close()

    # Save review
    try:
        review_id = add_review(
            media_id,
            user_id,
            rating,
            comment.strip()
        )

    except sqlite3.IntegrityError as error:
        raise ValueError(f"Could not save review: {error}") from error

    return Review(
        review_id,
        media_id,
        user_id,
        rating,
        comment.strip()
    )


def get_media_reviews(media_id):

    if media_id <= 0:
        raise ValueError("Media ID must be positive.")

    rows = get_reviews_by_media(media_id)

    reviews = []

    for row in rows:

        review = Review(
            row[0],
            row[1],
            row[2],
            row[3],
            row[4]
        )

        reviews.append(review)

    return reviews
