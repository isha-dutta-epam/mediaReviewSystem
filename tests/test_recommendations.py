
from services import recommendation_service


def test_recommendations_returned(monkeypatch):

    # User previously reviewed Action genre with rating 5
    user_reviews = [
        (1, 1, "Good movie", 5)
    ]

    media_list = [
        (1, "Inception", "Movie", "Action", 4.5),
        (2, "Interstellar", "Movie", "Action", 4.8),
        (3, "Comedy Show", "WebShow", "Comedy", 4.2)
    ]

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
        lambda media_id: [(1, media_id, "Nice", 5)]
    )

    service = recommendation_service.RecommendationService()

    result = service.get_recommendations_for_user(user_id=1)

    assert len(result) == 1
    assert result[0]["title"] == "Interstellar"
    assert result[0]["genre"] == "Action"


def test_already_reviewed_media_not_recommended(monkeypatch):

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_user",
        lambda user_id: [(1, 1, "Good", 5)]
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_media_with_average_ratings",
        lambda: [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Interstellar", "Movie", "Action", 4.8)
        ]
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_media",
        lambda media_id: [(1, media_id, "Nice", 5)]
    )

    service = recommendation_service.RecommendationService()

    result = service.get_recommendations_for_user(1)

    recommended_ids = [item["media_id"] for item in result]

    assert 1 not in recommended_ids
    assert 2 in recommended_ids


def test_recommendation_limit(monkeypatch):

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_user",
        lambda user_id: [(1, 1, "Good", 5)]
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_media_with_average_ratings",
        lambda: [
            (1, "Movie 1", "Movie", "Action", 4.5),
            (2, "Movie 2", "Movie", "Action", 4.8),
            (3, "Movie 3", "Movie", "Action", 4.2),
            (4, "Movie 4", "Movie", "Action", 4.1)
        ]
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_media",
        lambda media_id: [(1, media_id, "Nice", 5)]
    )

    service = recommendation_service.RecommendationService()

    result = service.get_recommendations_for_user(
        user_id=1,
        limit=2
    )

    assert len(result) == 2


def test_no_recommendations_without_user_history(monkeypatch):

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_user",
        lambda user_id: []
    )

    service = recommendation_service.RecommendationService()

    result = service.get_recommendations_for_user(user_id=1)

    assert result == []


def test_minimum_review_condition(monkeypatch):

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_user",
        lambda user_id: [(1, 1, "Good", 5)]
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_media_with_average_ratings",
        lambda: [
            (1, "Inception", "Movie", "Action", 4.5),
            (2, "Movie A", "Movie", "Action", 4.8),
            (3, "Movie B", "Movie", "Action", 4.2)
        ]
    )

    def fake_reviews(media_id):

        if media_id == 2:
            return [(1, 2, "Good", 5)]

        if media_id == 3:
            return [
                (1, 3, "Good", 5),
                (2, 3, "Great", 4)
            ]

        return []

    monkeypatch.setattr(
        recommendation_service,
        "get_reviews_by_media",
        fake_reviews
    )

    service = recommendation_service.RecommendationService()

    result = service.get_recommendations_for_user(
        user_id=1,
        min_reviews=2
    )

    recommended_ids = [item["media_id"] for item in result]

    assert 2 not in recommended_ids
    assert 3 in recommended_ids