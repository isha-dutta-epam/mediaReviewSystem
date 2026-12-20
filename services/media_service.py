
from database.media_repository import (
    get_all_media,
    search_media_by_title,
    get_media_with_average_ratings
)

from factories.media_factory import MediaFactory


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
