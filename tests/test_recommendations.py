
class Media:
    def __init__(self, media_id, title):
        self.id = media_id
        self.title = title


class Review:
    def __init__(self, rating):
        self.rating = rating


class FakeMediaRepository:

    def get_all(self):
        return [
            Media(1, "Inception"),
            Media(2, "Interstellar"),
            Media(3, "Avatar")
        ]


class FakeReviewRepository:

    def get_by_media_id(self, media_id):

        review_data = {
            1: [9, 10, 9],
            2: [8, 9, 10],
            3: [7, 8]
        }

        return [
            Review(rating)
            for rating in review_data.get(media_id, [])
        ]


from services.recommendation_service import RecommendationService


media_repo = FakeMediaRepository()
review_repo = FakeReviewRepository()

service = RecommendationService(media_repo, review_repo)

result = service.get_top_rated_media(limit=2, min_reviews=2)

for item in result:
    print(item)
