
from database.connection import get_connection


def create_notification(user_id, media_id, message):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO notifications
            (user_id, media_id, message)
            VALUES (?, ?, ?)
        """, (user_id, media_id, message))

        conn.commit()

    finally:
        conn.close()


def get_notifications_by_media(media_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, message, timestamp
            FROM notifications
            WHERE media_id = ?
            ORDER BY notification_id DESC
        """, (media_id,))

        return cursor.fetchall()

    finally:
        conn.close()
