from database.connection import get_connection
from utils.logger import logger


def create_notification(user_id, media_id, review_id, message):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT OR IGNORE INTO notifications
            (user_id, media_id, review_id, message)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, media_id, review_id, message)
        )

        conn.commit()

        if cursor.rowcount == 1:
            logger.info(
                "Notification created | user_id=%s | media_id=%s | review_id=%s",
                user_id, media_id, review_id
            )
            return True

        return False

    except Exception:
        conn.rollback()
        logger.exception("Failed to create notification")
        raise

    finally:
        conn.close()


def get_notifications_by_user(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                id,
                user_id,
                media_id,
                review_id,
                message,
                is_read,
                created_at
            FROM notifications
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    except Exception:
        logger.exception(
            "Failed to fetch notifications | user_id=%s",
            user_id
        )
        raise

    finally:
        conn.close()