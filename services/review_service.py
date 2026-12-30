
import sqlite3
import csv
import threading

from concurrent.futures import ThreadPoolExecutor, as_completed

from cache.redis_cache import (
    get_cached_reviews,
    set_cached_reviews,
    invalidate_cached_reviews
)

from repositories.review_repository import (
    add_review,
    get_reviews_by_media,
    delete_review as remove_review
)

from utils.logger import logger
from database.connection import get_connection
from models.review import Review

from observers.subject import ReviewSubject
from observers.notification_observer import NotificationObserver


# ---------------- OBSERVER PATTERN ----------------

review_subject = ReviewSubject()

notification_observer = NotificationObserver()

review_subject.attach(notification_observer)


# ---------------- SUBMIT REVIEW ----------------

def submit_review(media_id, user_id, rating, comment):

    # 1. Validate IDs
    if media_id <= 0 or user_id <= 0:
        raise ValueError("Media ID and User ID must be positive.")

    # 2. Validate rating
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    # 3. Validate comment
    if not comment or not comment.strip():
        raise ValueError("Comment cannot be empty.")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # 4. Check whether media exists
        cursor.execute(
            "SELECT id FROM media WHERE id = ?",
            (media_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Media ID does not exist.")

        # 5. Check whether user exists
        cursor.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("User ID does not exist.")

        # 6. Prevent duplicate review by the same user
        cursor.execute(
            """
            SELECT id
            FROM reviews
            WHERE media_id = ? AND user_id = ?
            """,
            (media_id, user_id)
        )

        existing_review = cursor.fetchone()

        if existing_review:
            raise ValueError(
                "You have already reviewed this media. "
                "Please edit your existing review."
            )

    finally:
        conn.close()

    # 7. Insert review into database
    try:
        review_id = add_review(
            media_id,
            user_id,
            rating,
            comment.strip()
        )

        # 8. Invalidate Redis cache
        invalidate_cached_reviews(media_id)

        logger.info(
            "Review submitted | media_id=%s | user_id=%s | review_id=%s",
            media_id,
            user_id,
            review_id
        )

    except sqlite3.IntegrityError as error:
        logger.exception("Review database error")

        raise ValueError(
            "You have already reviewed this media, "
            "or the review could not be saved."
        ) from error

    # 9. Create Review object
    review = Review(
        review_id,
        media_id,
        user_id,
        rating,
        comment.strip()
    )

    # 10. Notify observers
    review_subject.notify(review)

    return review


# ---------------- GET MEDIA REVIEWS ----------------

def get_media_reviews(media_id):

    if not isinstance(media_id, int) or media_id <= 0:
        raise ValueError("Media ID must be positive.")

    # First check Redis
    cached_reviews = get_cached_reviews(media_id)

    if cached_reviews is not None:

        print("[REDIS] Cache HIT - Reviews")

        return [
            Review(
                item["review_id"],
                item["media_id"],
                item["user_id"],
                item["rating"],
                item["comment"]
            )
            for item in cached_reviews
        ]

    # Cache MISS: Fetch from SQLite
    print("[REDIS] Cache MISS - Fetching from SQLite")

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

    # Convert reviews into JSON-compatible dictionaries
    reviews_data = [
        {
            "review_id": review.review_id,
            "media_id": review.media_id,
            "user_id": review.user_id,
            "rating": review.rating,
            "comment": review.comment
        }
        for review in reviews
    ]

    # Store reviews in Redis
    set_cached_reviews(media_id, reviews_data)

    return reviews


# ---------------- EDIT REVIEW ----------------

def edit_user_review(review_id, user_id, rating, comment):

    # 1. Validate review ID and user ID
    if review_id <= 0 or user_id <= 0:
        raise ValueError("Invalid review ID or user ID.")

    # 2. Validate rating
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    # 3. Validate comment
    if not comment or not comment.strip():
        raise ValueError("Comment cannot be empty.")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # 4. Check review ownership
        cursor.execute(
            """
            SELECT media_id
            FROM reviews
            WHERE id = ? AND user_id = ?
            """,
            (review_id, user_id)
        )

        result = cursor.fetchone()

        if result is None:
            raise ValueError(
                "Review not found or you are not authorized to edit it."
            )

        media_id = result[0]

        # 5. Update review
        cursor.execute(
            """
            UPDATE reviews
            SET rating = ?, comment = ?
            WHERE id = ? AND user_id = ?
            """,
            (rating, comment.strip(), review_id, user_id)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        logger.exception(
            "Failed to edit review | review_id=%s | user_id=%s",
            review_id, user_id
        )
        raise

    finally:
        conn.close()

    # 6. Invalidate Redis cache
    invalidate_cached_reviews(media_id)

    # 7. Log successful update
    logger.info(
        "Review updated | review_id=%s | user_id=%s",
        review_id, user_id
    )

    # 8. Create updated Review object
    review = Review(
        review_id,
        media_id,
        user_id,
        rating,
        comment.strip()
    )

    # 9. Notify observers about updated review
    review_subject.notify(review, action="updated")

    # 10. Success message
    print("Review updated successfully!")

    return True
# ---------------- DELETE REVIEW ----------------

def delete_user_review(review_id, user_id):

    if review_id <= 0 or user_id <= 0:
        raise ValueError("Invalid review ID or user ID.")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT media_id
            FROM reviews
            WHERE id = ? AND user_id = ?
            """,
            (review_id, user_id)
        )

        result = cursor.fetchone()

    finally:
        conn.close()

    if result is None:
        raise ValueError(
            "Review not found or you are not authorized to delete it."
        )

    media_id = result[0]

    deleted = remove_review(review_id, user_id)

    if not deleted:
        raise ValueError("Review could not be deleted.")

    # Invalidate old review cache
    invalidate_cached_reviews(media_id)

    logger.info(
        "Review deleted | review_id=%s | user_id=%s",
        review_id, user_id
    )

    print("Review deleted successfully.")

    return True


# ---------------- BULK REVIEW ----------------

def submit_bulk_reviews(file_name, user_id, max_workers=4):

    if user_id <= 0:
        raise ValueError("User ID must be positive.")

    if max_workers <= 0:
        raise ValueError("max_workers must be positive.")

    reviews = []

    with open(
        file_name,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "media_id",
            "rating",
            "comment"
        }

        if not required_columns.issubset(
            set(reader.fieldnames or [])
        ):
            raise ValueError(
                "CSV must contain media_id, rating, comment"
            )

        for row_number, row in enumerate(reader, start=2):

            try:
                media_id = int(row["media_id"])
                rating = int(row["rating"])
                comment = row["comment"].strip()

                if media_id <= 0:
                    raise ValueError("Invalid media ID")

                if not 1 <= rating <= 5:
                    raise ValueError("Rating must be between 1 and 5")

                if not comment:
                    raise ValueError("Comment cannot be empty")

                reviews.append({
                    "row_number": row_number,
                    "media_id": media_id,
                    "rating": rating,
                    "comment": comment
                })

            except (ValueError, TypeError, AttributeError) as error:

                print(
                    f"[ERROR] Row {row_number}: {error}"
                )

    if not reviews:
        print("No valid reviews found.")
        return

    inserted = 0
    failed = 0

    def process_review(review):

        thread_name = threading.current_thread().name

        try:
            result = submit_review(
                review["media_id"],
                user_id,
                review["rating"],
                review["comment"]
            )

            return (
                True,
                review["row_number"],
                result,
                thread_name
            )

        except Exception as error:

            return (
                False,
                review["row_number"],
                str(error),
                thread_name
            )

    with ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:

        futures = [
            executor.submit(process_review, review)
            for review in reviews
        ]

        for future in as_completed(futures):

            success, row_number, result, thread_name = future.result()

            if success:

                inserted += 1

                print(
                    f"[SUCCESS] Row {row_number} | "
                    f"Review ID: {result.review_id} | "
                    f"Thread: {thread_name}"
                )

            else:

                failed += 1

                print(
                    f"[FAILED] Row {row_number} | "
                    f"Error: {result} | "
                    f"Thread: {thread_name}"
                )

    print("\n--- Bulk Review Summary ---")
    print(f"Successful reviews: {inserted}")
    print(f"Failed reviews: {failed}")
    print("---------------------------")

    logger.info(
        "Bulk review completed | Successful: %s | Failed: %s",
        inserted,
        failed
    )
