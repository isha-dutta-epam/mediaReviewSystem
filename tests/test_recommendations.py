
import pytest

from services import recommendation_service


def setup_recommendation_data(monkeypatch, user_reviews, media_list):
    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_user",
        lambda user_id: user_reviews
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_media_with_average_ratings",
        lambda: media_list
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_media",
        lambda media_id: [(1, media_id, "Good", 5)]
    )


# 1. No matching genre
def test_no_matching_genre(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Comedy Show", "WebShow", "Comedy", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert result == []


# 2. User gave a low rating
def test_low_rating_history(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Bad movie", 1)],
        [
            (1, "Inception", "Movie", "Action", 3.5),
            (2, "Movie B", "Movie", "Action", 4.5)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert isinstance(result, list)


# 3. No media available
def test_no_media_available(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        []
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert result == []


# 4. Only already reviewed media available
def test_all_media_already_reviewed(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5), (2, 2, "Great", 4)],
        [
            (1, "Movie A", "Movie", "Action", 4.5),
            (2, "Movie B", "Movie", "Action", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert result == []


# 5. Only one candidate
def test_single_candidate_recommendation(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Movie B", "Movie", "Action", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert len(result) <= 1


# 6. Limit set to one
def test_recommendation_limit_one(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Movie B", "Movie", "Action", 4.8),
            (3, "Movie C", "Movie", "Action", 4.2)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1, limit=1)

    assert len(result) <= 1


# 7. Minimum reviews greater than available reviews
def test_min_reviews_above_available_count(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Movie B", "Movie", "Action", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()

    result = service.get_recommendations_for_user(
        1,
        min_reviews=100
    )

    assert result == []


# 8. Verify recommendation belongs to another media ID
def test_recommendation_media_id(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Interstellar", "Movie", "Action", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert all(item["media_id"] != 1 for item in result)


# 9. Different genre is excluded
def test_different_genre_excluded(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Comedy", "Movie", "Comedy", 4.9),
            (3, "Interstellar", "Movie", "Action", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    genres = [item["genre"] for item in result]

    assert "Comedy" not in genres


# 10. Verify recommended item structure
def test_recommendation_item_structure(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Interstellar", "Movie", "Action", 4.8)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    for item in result:
        assert "media_id" in item
        assert "title" in item
        assert "genre" in item


# 11. User with multiple genres
def test_user_with_multiple_genres(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [
            (1, 1, "Good", 5),
            (2, 2, "Great", 5)
        ],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Comedy", "Movie", "Comedy", 4.8),
            (3, "Interstellar", "Movie", "Action", 4.9)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    assert isinstance(result, list)


# 12. Verify no duplicate recommendations
def test_no_duplicate_recommendations(monkeypatch):

    setup_recommendation_data(
        monkeypatch,
        [(1, 1, "Good", 5)],
        [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Interstellar", "Movie", "Action", 4.8),
            (3, "Movie C", "Movie", "Action", 4.2)
        ]
    )

    service = recommendation_service.RecommendationService()
    result = service.get_recommendations_for_user(1)

    ids = [item["media_id"] for item in result]

    assert len(ids) == len(set(ids))
