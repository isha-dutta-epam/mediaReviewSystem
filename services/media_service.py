
from database.media_repository import (
    add_media as save_media,
    get_all_media,
    search_media_by_title,
    get_media_with_average_ratings
)

from factories.media_factory import MediaFactory
from utils.logger import logger


VALID_MEDIA_TYPES = {"movie", "web_show", "song"}


def add_media(title, media_type, genre=None):

    title = title.strip()
    media_type = media_type.strip().lower()

    if not title:
        raise ValueError("Media title cannot be empty.")

    if media_type not in VALID_MEDIA_TYPES:
        raise ValueError(
            "Invalid media type. Choose movie, web_show, or song."
        )

    if genre is not None:
        genre = genre.strip() or None

    try:
        media_id = save_media(title, media_type, genre)

        logger.info(
            "Media added successfully | ID=%s | Title=%s | Type=%s",
            media_id,
            title,
            media_type
        )

        return MediaFactory.create_media(
            media_id,
            title,
            media_type,
            genre
        )

    except Exception:
        logger.exception("Failed to add media: %s", title)
        raise


def list_media():

    rows = get_all_media()

    if not rows:
        return []

    media_objects = []

    for row in rows:
        media_obj = MediaFactory.create_media(
            row[0], row[1], row[2], row[3]
        )

        media_objects.append(media_obj)

    return media_objects


def search_media(title_query):

    rows = search_media_by_title(title_query)

    media_objects = []

    for row in rows:
        media_obj = MediaFactory.create_media(
            row[0], row[1], row[2], row[3]
        )

        media_objects.append(media_obj)

    return media_objects


def get_top_rated():

    rows = get_media_with_average_ratings()

    results = []

    for row in rows:
        media_obj = MediaFactory.create_media(
            row[0], row[1], row[2], row[3]
        )

        results.append((media_obj, row[4]))

    return results
