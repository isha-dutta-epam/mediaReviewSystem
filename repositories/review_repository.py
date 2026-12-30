
import sqlite3

from database.connection import get_connection
from utils.logger import logger


def add_review(media_id, user_id, rating, comment):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO reviews (media_id, user_id, rating, comment)
            VALUES (?, ?, ?, ?)
            """,
            (media_id, user_id, rating, comment)
        )

        review_id = cursor.lastrowid
        conn.commit()

        logger.info(
            "Review added | review_id=%s | user_id=%s | media_id=%s",
            review_id, user_id, media_id
        )

        return review_id

    except Exception:
        conn.rollback()
        logger.exception("Failed to add review")
        raise

    finally:
        conn.close()


def get_reviews_by_user(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, media_id, user_id, rating, comment
            FROM reviews
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    except Exception:
        logger.exception("Failed to fetch user reviews")
        raise

    finally:
        conn.close()


def get_reviews_by_media(media_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, media_id, user_id, rating, comment
            FROM reviews
            WHERE media_id = ?
            ORDER BY id DESC
            """,
            (media_id,)
        )

        return cursor.fetchall()

    except Exception:
        logger.exception("Failed to fetch media reviews")
        raise

    finally:
        conn.close()


def add_bulk_reviews(user_id, reviews):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        inserted = 0
        failed = 0

        for review in reviews:

            media_id = review["media_id"]
            rating = review["rating"]
            comment = review["comment"]

            cursor.execute(
                "SELECT id FROM media WHERE id = ?",
                (media_id,)
            )

            if cursor.fetchone() is None:
                failed += 1
                continue

            try:
                cursor.execute(
                    """
                    INSERT INTO reviews
                    (media_id, user_id, rating, comment)
                    VALUES (?, ?, ?, ?)
                    """,
                    (media_id, user_id, rating, comment)
                )

                inserted += 1

            except sqlite3.IntegrityError:
                failed += 1

        conn.commit()

        logger.info(
            "Bulk reviews processed | user_id=%s | inserted=%s | failed=%s",
            user_id, inserted, failed
        )

        return inserted, failed

    except Exception:
        conn.rollback()
        logger.exception("Failed to add bulk reviews")
        raise

    finally:
        conn.close()


def edit_review(review_id, user_id, rating, comment):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE reviews
            SET rating = ?, comment = ?
            WHERE id = ? AND user_id = ?
            """,
            (rating, comment, review_id, user_id)
        )

        updated = cursor.rowcount == 1
        conn.commit()

        if updated:
            logger.info(
                "Review edited | review_id=%s | user_id=%s",
                review_id, user_id
            )
        else:
            logger.warning(
                "Review edit rejected | review_id=%s | user_id=%s",
                review_id, user_id
            )

        return updated

    except Exception:
        conn.rollback()
        logger.exception("Failed to edit review")
        raise

    finally:
        conn.close()

def delete_review(review_id, user_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Delete notifications linked to this review first
        cursor.execute(
            """
            DELETE FROM notifications
            WHERE review_id = ?
            """,
            (review_id,)
        )

        # Delete only the review owned by the logged-in user
        cursor.execute(
            """
            DELETE FROM reviews
            WHERE id = ? AND user_id = ?
            """,
            (review_id, user_id)
        )

        deleted = cursor.rowcount == 1

        if deleted:
            conn.commit()

            logger.info(
                "Review and related notifications deleted | "
                "review_id=%s | user_id=%s",
                review_id, user_id
            )

        else:
            conn.rollback()

            logger.warning(
                "Review deletion rejected | review_id=%s | user_id=%s",
                review_id, user_id
            )

        return deleted

    except Exception:
        conn.rollback()
        logger.exception("Failed to delete review")
        raise

    finally:
        conn.close()