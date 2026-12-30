from collections import defaultdict

from repositories.media_repository import get_media_with_average_ratings
from repositories.review_repository import (
    get_reviews_by_media,
    get_reviews_by_user
)


class RecommendationService:

    # Keep your existing get_top_rated_media() here.

    def get_recommendations_for_user(
        self,
        user_id,
        limit=5,
        min_reviews=1
    ):

        # Step 1: Get user's review history
        user_reviews = get_reviews_by_user(user_id)

        if not user_reviews:
            return []

        # Step 2: Get all media
        media_list = get_media_with_average_ratings()

        # No media available
        if not media_list:
            return []

        # Step 3: Identify already reviewed media
        reviewed_media_ids = {
            review[1] for review in user_reviews
        }

        # Step 4: Map media ID to genre
        media_genres = {
            media[0]: media[3]
            for media in media_list
        }

        # Step 5: Calculate user's genre preferences
        genre_ratings = defaultdict(list)

        for review in user_reviews:

            media_id = review[1]
            rating = review[3]

            genre = media_genres.get(media_id)

            if genre:
                genre_ratings[genre].append(rating)

        genre_scores = {
            genre: sum(ratings) / len(ratings)
            for genre, ratings in genre_ratings.items()
        }

        # Step 6: Identify preferred genres
        best_genre_score = max(genre_scores.values())

        preferred_genres = {
            genre
            for genre, score in genre_scores.items()
            if score >= 4
        }

        if not preferred_genres:
            preferred_genres = {
                genre
                for genre, score in genre_scores.items()
                if score == best_genre_score
            }

        recommendations = []

        # Step 7: Find matching media
        for media in media_list:

            media_id = media[0]
            title = media[1]
            media_type = media[2]
            genre = media[3]
            average_rating = media[4]

            # Exclude already reviewed media
            if media_id in reviewed_media_ids:
                continue

            # Only recommend preferred genres
            if genre not in preferred_genres:
                continue

            reviews = get_reviews_by_media(media_id)

            if len(reviews) > 0 and len(reviews) < min_reviews:
                continue

            recommendations.append({
                "media_id": media_id,
                "title": title,
                "media_type": media_type,
                "genre": genre,
                "average_rating": round(average_rating, 2),
                "review_count": len(reviews),
                "genre_score": round(genre_scores[genre], 2)
            })

        # Step 8: Sort recommendations
        recommendations.sort(
            key=lambda item: (
                item["genre_score"],
                item["average_rating"],
                item["review_count"]
            ),
            reverse=True
        )

        # Step 9: Return top recommendations
        return recommendations[:limit]