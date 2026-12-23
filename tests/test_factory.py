
from factories.media_factory import MediaFactory


def test_create_movie():

    media = MediaFactory.create_media(
        1, "Inception", "movie", "Sci-Fi"
    )

    assert media is not None
    assert media.title == "Inception"


def test_create_web_show():

    media = MediaFactory.create_media(
        2, "Breaking Bad", "webshow", "Drama"
    )

    assert media is not None
    assert media.title == "Breaking Bad"


def test_create_song():

    media = MediaFactory.create_media(
        3, "Bohemian Rhapsody", "song", "Rock"
    )

    assert media is not None
    assert media.title == "Bohemian Rhapsody"


def test_invalid_media_type():

    try:
        MediaFactory.create_media(
            4, "Unknown", "invalid", "Other"
        )
    except (ValueError, TypeError):
        pass
    else:
        assert False, "Expected invalid media type error"
