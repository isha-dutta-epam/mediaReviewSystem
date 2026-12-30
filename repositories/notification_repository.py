
from database.connection import get_connection
from utils.logger import logger


def create_notification(user_id, media_id, review_id, message):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO notifications
                (user_id, media_id, review_id, message, is_read, created_at)
            VALUES (?, ?, ?, ?, 0, CURRENT_TIMESTAMP)

            ON CONFLICT(user_id, review_id)
            DO UPDATE SET
                message = excluded.message,
                is_read = 0,
                created_at = CURRENT_TIMESTAMP
            """,
            (user_id, media_id, review_id, message)
        )

        conn.commit()

        logger.info(
            "Notification created or refreshed | user_id=%s | review_id=%s",
            user_id, review_id
        )

        return True

    except Exception:
        conn.rollback()
        logger.exception("Failed to create notification")
        raise

    finally:
        conn.close()


def get_unread_notifications_by_user(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Fix older notifications with missing timestamps.
        cursor.execute(
            """
            UPDATE notifications
            SET created_at = CURRENT_TIMESTAMP
            WHERE user_id = ? AND created_at IS NULL
            """,
            (user_id,)
        )

        conn.commit()

        cursor.execute(
            """
            SELECT
                n.id,
                n.user_id,
                n.media_id,
                m.title,
                n.review_id,
                r.comment,
                r.rating,
                n.message,
                n.is_read,
                COALESCE(n.created_at, CURRENT_TIMESTAMP)

            FROM notifications n

            JOIN media m
                ON n.media_id = m.id

            JOIN reviews r
                ON n.review_id = r.id

            WHERE n.user_id = ?
              AND n.is_read = 0

            ORDER BY n.id DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    except Exception:
        logger.exception(
            "Failed to fetch unread notifications | user_id=%s",
            user_id
        )
        raise

    finally:
        conn.close()


def mark_notifications_as_read(user_id, notification_ids):

    if not notification_ids:
        return

    conn = get_connection()

    try:
        cursor = conn.cursor()

        placeholders = ",".join(
            "?" for _ in notification_ids
        )

        query = f"""
            UPDATE notifications
            SET is_read = 1
            WHERE user_id = ?
              AND id IN ({placeholders})
        """

        cursor.execute(
            query,
            [user_id] + list(notification_ids)
        )

        conn.commit()

        logger.info(
            "Notifications marked as read | user_id=%s | count=%s",
            user_id,
            cursor.rowcount
        )

    except Exception:
        conn.rollback()
        logger.exception(
            "Failed to mark notifications as read | user_id=%s",
            user_id
        )
        raise

    finally:
        conn.close()
