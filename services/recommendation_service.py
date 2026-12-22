
class RecommendationService:

    def __init__(self, media_repository, review_repository):
        self.media_repository = media_repository
        self.review_repository = review_repository

    def get_top_rated_media(self, limit=5, min_reviews=1):

        media_list = self.media_repository.get_all()

        recommendations = []

        for media in media_list:

            reviews = self.review_repository.get_by_media_id(
                media.id
            )

            if len(reviews) < min_reviews:
                continue

            average_rating = (
                sum(review.rating for review in reviews)
                / len(reviews)
            )

            recommendations.append({
                "media_id": media.id,
                "title": media.title,
                "average_rating": round(average_rating, 2),
                "review_count": len(reviews)
            })

        recommendations.sort(
            key=lambda item: (
                item["average_rating"],
                item["review_count"]
            ),
            reverse=True
        )

        return recommendations[:limit]
