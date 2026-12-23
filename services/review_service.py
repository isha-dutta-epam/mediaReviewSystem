
# import sqlite3
# import csv
# from database.review_repository import add_bulk_reviews
# from database.review_repository import (
#     add_review,
#     get_reviews_by_media
# )

# from database.connection import get_connection
# from models.review import Review


# def submit_review(media_id, user_id, rating, comment):

#     # Validate IDs
#     if media_id <= 0 or user_id <= 0:
#         raise ValueError("Media ID and User ID must be positive.")

#     # Validate rating
#     if not 1 <= rating <= 5:
#         raise ValueError("Rating must be between 1 and 5.")

#     # Validate comment
#     if not comment or not comment.strip():
#         raise ValueError("Comment cannot be empty.")

#     # Check whether media and user exist
#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute(
#             "SELECT id FROM media WHERE id = ?",
#             (media_id,)
#         )

#         if cursor.fetchone() is None:
#             raise ValueError("Media ID does not exist.")

#         cursor.execute(
#             "SELECT id FROM users WHERE id = ?",
#             (user_id,)
#         )

#         if cursor.fetchone() is None:
#             raise ValueError("User ID does not exist.")

#     finally:
#         conn.close()

#     # Save review
#     try:
#         review_id = add_review(
#             media_id,
#             user_id,
#             rating,
#             comment.strip()
#         )

#     except sqlite3.IntegrityError as error:
#         raise ValueError(f"Could not save review: {error}") from error

#     return Review(
#         review_id,
#         media_id,
#         user_id,
#         rating,
#         comment.strip()
#     )


# def get_media_reviews(media_id):

#     if media_id <= 0:
#         raise ValueError("Media ID must be positive.")

#     rows = get_reviews_by_media(media_id)

#     reviews = []

#     for row in rows:

#         review = Review(
#             row[0],
#             row[1],
#             row[2],
#             row[3],
#             row[4]
#         )

#         reviews.append(review)

#     return reviews
# def submit_bulk_reviews(file_name, user_id):

#     if user_id <= 0:
#         raise ValueError("User ID must be positive.")

#     reviews = []

#     with open(file_name, "r", newline="", encoding="utf-8-sig") as file:

#         reader = csv.DictReader(file)

#         required_columns = {
#             "media_id",
#             "rating",
#             "comment"
#         }

#         if not required_columns.issubset(set(reader.fieldnames or [])):
#             raise ValueError(
#                 "CSV must contain media_id, rating, comment"
#             )

#         for row_number, row in enumerate(reader, start=2):

#             try:
#                 media_id = int(row["media_id"])
#                 rating = int(row["rating"])
#                 comment = row["comment"].strip()

#                 if media_id <= 0:
#                     raise ValueError("Invalid media ID")

#                 if not 1 <= rating <= 5:
#                     raise ValueError("Rating must be between 1 and 5")

#                 if not comment:
#                     raise ValueError("Comment cannot be empty")

#                 reviews.append({
#                     "media_id": media_id,
#                     "rating": rating,
#                     "comment": comment
#                 })

#             except (ValueError, TypeError, AttributeError) as error:
#                 print(f"[ERROR] Row {row_number}: {error}")

#     if not reviews:
#         print("No valid reviews found.")
#         return

#     inserted, failed = add_bulk_reviews(user_id, reviews)

#     print("\n--- Bulk Review Summary ---")
#     print(f"Successful reviews: {inserted}")
#     print(f"Failed reviews: {failed}")
#     print("---------------------------")

import sqlite3
import csv
import csv
import threading

from concurrent.futures import ThreadPoolExecutor, as_completed
from database.review_repository import (
    add_review,
    get_reviews_by_media,
    add_bulk_reviews
)

from database.connection import get_connection
from models.review import Review

from observers.subject import ReviewSubject
from observers.notification_observer import NotificationObserver


# Initialize Observer Pattern
review_subject = ReviewSubject()

notification_observer = NotificationObserver()

review_subject.attach(notification_observer)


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

    # Create Review object
    review = Review(
        review_id,
        media_id,
        user_id,
        rating,
        comment.strip()
    )

    # Notify observers after successful review insertion
    review_subject.notify(review)

    return review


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


def submit_bulk_reviews(file_name, user_id, max_workers=4):

    if user_id <= 0:
        raise ValueError("User ID must be positive.")

    if max_workers <= 0:
        raise ValueError("max_workers must be positive.")

    reviews = []

    # Step 1: Read and validate CSV
    with open(file_name, "r", newline="", encoding="utf-8-sig") as file:

        reader = csv.DictReader(file)

        required_columns = {
            "media_id",
            "rating",
            "comment"
        }

        if not required_columns.issubset(set(reader.fieldnames or [])):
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
                print(f"[ERROR] Row {row_number}: {error}")

    if not reviews:
        print("No valid reviews found.")
        return

    # Step 2: Process each review using a separate worker thread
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

    # Step 3: Execute reviews concurrently
    with ThreadPoolExecutor(max_workers=max_workers) as executor:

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

    # Step 4: Final summary
    print("\n--- Bulk Review Summary ---")
    print(f"Successful reviews: {inserted}")
    print(f"Failed reviews: {failed}")
    print("---------------------------")
