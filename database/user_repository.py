from database.connection import get_connection


def create_user(username, password_hash):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
            """,
            (username, password_hash)
        )

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


def get_user_by_username(username):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, username, password_hash
            FROM users
            WHERE username = ?
            """,
            (username,)
        )

        return cursor.fetchone()

    finally:
        conn.close()


def set_password_for_existing_user(user_id, password_hash):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE id = ?
            AND password_hash IS NULL
            """,
            (password_hash, user_id)
        )

        conn.commit()

        return cursor.rowcount == 1

    finally:
        conn.close()