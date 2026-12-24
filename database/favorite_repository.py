# from database.connection import get_connection


# def add_favorite(user_id, media_id):

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute("""
#             INSERT OR IGNORE INTO favorites (user_id, media_id)
#             VALUES (?, ?)
#         """, (user_id, media_id))

#         conn.commit()

#     finally:
#         conn.close()


# def get_favorite_users(media_id):

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute("""
#             SELECT user_id
#             FROM favorites
#             WHERE media_id = ?
#         """, (media_id,))

#         return cursor.fetchall()

#     finally:
#         conn.close()

from database.connection import get_connection
from utils.logger import logger


def add_favorite(user_id, media_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT OR IGNORE INTO favorites (user_id, media_id)
            VALUES (?, ?)
            """,
            (user_id, media_id)
        )

        conn.commit()

        if cursor.rowcount == 1:
            logger.info(
                "Favorite added | user_id=%s | media_id=%s",
                user_id, media_id
            )
            return True

        return False

    except Exception:
        conn.rollback()
        logger.exception("Failed to add favorite")
        raise

    finally:
        conn.close()


def remove_favorite(user_id, media_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE FROM favorites
            WHERE user_id = ? AND media_id = ?
            """,
            (user_id, media_id)
        )

        conn.commit()

        removed = cursor.rowcount > 0

        if removed:
            logger.info(
                "Favorite removed | user_id=%s | media_id=%s",
                user_id, media_id
            )

        return removed

    except Exception:
        conn.rollback()
        logger.exception("Failed to remove favorite")
        raise

    finally:
        conn.close()


def get_favorites_by_user(user_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT m.id, m.title, m.media_type, m.genre
            FROM favorites f
            JOIN media m ON f.media_id = m.id
            WHERE f.user_id = ?
            ORDER BY m.title
            """,
            (user_id,)
        )

        return cursor.fetchall()

    except Exception:
        logger.exception(
            "Failed to fetch favorites | user_id=%s",
            user_id
        )
        raise

    finally:
        conn.close()


def get_favorite_users(media_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT user_id
            FROM favorites
            WHERE media_id = ?
            """,
            (media_id,)
        )

        return cursor.fetchall()

    finally:
        conn.close()
