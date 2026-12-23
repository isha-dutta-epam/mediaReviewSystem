from database.connection import get_connection


def add_favorite(user_id, media_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR IGNORE INTO favorites (user_id, media_id)
            VALUES (?, ?)
        """, (user_id, media_id))

        conn.commit()

    finally:
        conn.close()


def get_favorite_users(media_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id
            FROM favorites
            WHERE media_id = ?
        """, (media_id,))

        return cursor.fetchall()

    finally:
        conn.close()