
from database.connection import get_connection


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

        return review_id

    finally:
        conn.close()

def get_reviews_by_user(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, media_id, user_id, rating, comment
            FROM reviews
            WHERE user_id = ?
        """, (user_id,))

        return cursor.fetchall()

    finally:
        conn.close()
def get_reviews_by_media(media_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                r.id,
                r.media_id,
                r.user_id,
                r.rating,
                r.comment
            FROM reviews r
            WHERE r.media_id = ?
            ORDER BY r.id DESC
            """,
            (media_id,)
        )

        return cursor.fetchall()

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

            # Check whether media exists
            cursor.execute(
                "SELECT id FROM media WHERE id = ?",
                (media_id,)
            )

            if cursor.fetchone() is None:
                failed += 1
                continue

            try:
                cursor.execute("""
                    INSERT INTO reviews
                    (media_id, user_id, rating, comment)
                    VALUES (?, ?, ?, ?)
                """, (media_id, user_id, rating, comment))

                inserted += 1

            except Exception:
                failed += 1

        conn.commit()

        return inserted, failed

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()