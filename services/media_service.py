
# from database.media_repository import (
#     add_media as save_media,
#     get_all_media,
#     search_media_by_title,
#     get_media_with_average_ratings
# )

# from factories.media_factory import MediaFactory
# from utils.logger import logger


# VALID_MEDIA_TYPES = {"movie", "web_show", "song"}


# def add_media(title, media_type, genre=None):

#     title = title.strip()
#     media_type = media_type.strip().lower()

#     if not title:
#         raise ValueError("Media title cannot be empty.")

#     if media_type not in VALID_MEDIA_TYPES:
#         raise ValueError(
#             "Invalid media type. Choose movie, web_show, or song."
#         )

#     if genre is not None:
#         genre = genre.strip() or None

#     try:
#         media_id = save_media(title, media_type, genre)

#         logger.info(
#             "Media added successfully | ID=%s | Title=%s | Type=%s",
#             media_id,
#             title,
#             media_type
#         )

#         return MediaFactory.create_media(
#             media_id,
#             title,
#             media_type,
#             genre
#         )

#     except Exception:
#         logger.exception("Failed to add media: %s", title)
#         raise


# def list_media():

#     rows = get_all_media()

#     if not rows:
#         return []

#     media_objects = []

#     for row in rows:
#         media_obj = MediaFactory.create_media(
#             row[0], row[1], row[2], row[3]
#         )

#         media_objects.append(media_obj)

#     return media_objects


# def search_media(title_query):

#     rows = search_media_by_title(title_query)

#     media_objects = []

#     for row in rows:
#         media_obj = MediaFactory.create_media(
#             row[0], row[1], row[2], row[3]
#         )

#         media_objects.append(media_obj)

#     return media_objects


# def get_top_rated():

#     rows = get_media_with_average_ratings()

#     results = []

#     for row in rows:
#         media_obj = MediaFactory.create_media(
#             row[0], row[1], row[2], row[3]
#         )

#         results.append((media_obj, row[4]))

#     return results

from database.media_repository import (
    add_media as save_media,
    get_all_media,
    search_media_by_title,
    get_media_with_average_ratings
)

from factories.media_factory import MediaFactory
from utils.logger import logger

from cache.redis_cache import (
    get_cached_data,
    set_cached_data
)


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


# 1. VIEW ALL MEDIA

def list_media():

    cache_key = "all_media"

    # First check Redis
    rows = get_cached_data(cache_key)

    if rows is not None:
        print("[REDIS] Cache HIT - All Media")

    else:
        # Cache MISS: Fetch from SQLite
        print("[REDIS] Cache MISS - Fetching All Media from SQLite")

        rows = get_all_media()

        # Store result in Redis
        set_cached_data(cache_key, rows)

    media_objects = []

    for row in rows:

        media_obj = MediaFactory.create_media(
            row[0], row[1], row[2], row[3]
        )

        media_objects.append(media_obj)

    return media_objects


# 2. SEARCH BY TITLE

def search_media(title_query):

    cache_key = f"search_media:{title_query.strip().lower()}"

    # First check Redis
    rows = get_cached_data(cache_key)

    if rows is not None:
        print("[REDIS] Cache HIT - Search Media")

    else:
        # Cache MISS: Fetch from SQLite
        print("[REDIS] Cache MISS - Searching SQLite")

        rows = search_media_by_title(title_query)

        # Store result in Redis
        set_cached_data(cache_key, rows)

    media_objects = []

    for row in rows:

        media_obj = MediaFactory.create_media(
            row[0], row[1], row[2], row[3]
        )

        media_objects.append(media_obj)

    return media_objects


# 3. GET TOP-RATED MEDIA

def get_top_rated():

    cache_key = "top_rated_media"

    # First check Redis
    rows = get_cached_data(cache_key)

    if rows is not None:
        print("[REDIS] Cache HIT - Top Rated Media")

    else:
        # Cache MISS: Fetch from SQLite
        print("[REDIS] Cache MISS - Fetching Top Rated from SQLite")

        rows = get_media_with_average_ratings()

        # Store result in Redis
        set_cached_data(cache_key, rows)

    results = []

    for row in rows:

        media_obj = MediaFactory.create_media(
            row[0], row[1], row[2], row[3]
        )

        results.append((media_obj, row[4]))

    return results
