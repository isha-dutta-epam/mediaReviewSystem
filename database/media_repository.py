
from database.connection import get_connection


def get_all_media():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, title, media_type, genre
            FROM media
        """)

        return cursor.fetchall()

    finally:
        conn.close()


def search_media_by_title(title_query):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, title, media_type, genre
            FROM media
            WHERE title LIKE ?
        """, (f"%{title_query}%",))

        return cursor.fetchall()

    finally:
        conn.close()


def get_media_with_average_ratings():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                m.id,
                m.title,
                m.media_type,
                m.genre,
                COALESCE(AVG(r.rating), 0) AS avg_rating
            FROM media m
            LEFT JOIN reviews r ON m.id = r.media_id
            GROUP BY m.id, m.title, m.media_type, m.genre
            ORDER BY avg_rating DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()
