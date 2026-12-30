
from repositories.favorite_repository import (
    add_favorite as save_favorite,
    remove_favorite as delete_favorite,
    get_favorites_by_user
)

from repositories.media_repository import get_media_by_id
from utils.logger import logger


def add_user_favorite(user_id, media_id):

    if user_id <= 0 or media_id <= 0:
        raise ValueError("Invalid user ID or media ID.")

    media = get_media_by_id(media_id)

    if not media:
        raise ValueError("Media not found.")

    added = save_favorite(user_id, media_id)

    if not added:
        print("This media is already in your favorites.")
        return False

    print("Media added to your favorites successfully.")

    logger.info(
        "User favorite added | user_id=%s | media_id=%s",
        user_id, media_id
    )

    return True


def remove_user_favorite(user_id, media_id):

    if user_id <= 0 or media_id <= 0:
        raise ValueError("Invalid user ID or media ID.")

    removed = delete_favorite(user_id, media_id)

    if not removed:
        print("This media is not in your favorites.")
        return False

    print("Media removed from your favorites successfully.")

    logger.info(
        "User favorite removed | user_id=%s | media_id=%s",
        user_id, media_id
    )

    return True


def show_user_favorites(user_id):

    if user_id <= 0:
        raise ValueError("Invalid user ID.")

    favorites = get_favorites_by_user(user_id)

    print("\n--- Your Favorite Media ---")

    if not favorites:
        print("You have no favorite media yet.")
        return []

    for media in favorites:

        media_id, title, media_type, genre = media

        print(
            f"ID: {media_id} | "
            f"Title: {title} | "
            f"Type: {media_type} | "
            f"Genre: {genre or 'N/A'}"
        )

    print(f"\nTotal favorites: {len(favorites)}")

    logger.info(
        "Favorites viewed | user_id=%s | count=%s",
        user_id, len(favorites)
    )

    return favorites
