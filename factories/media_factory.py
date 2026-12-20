
from models.media import Movie, WebShow, Song


class MediaFactory:

    @staticmethod
    def create_media(media_id, title, media_type, genre):

        media_type = media_type.lower()

        if media_type == "movie":
            return Movie(media_id, title, genre)

        elif media_type in ("web_show", "webshow"):
            return WebShow(media_id, title, genre)

        elif media_type == "song":
            return Song(media_id, title, genre)

        else:
            raise ValueError(f"Unknown media type: {media_type}")
