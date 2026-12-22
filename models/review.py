
class Review:

    def __init__(self, review_id, media_id, user_id, rating, comment):
        self.review_id = review_id
        self.media_id = media_id
        self.user_id = user_id
        self.rating = rating
        self.comment = comment

    def get_details(self):

        return (
            f"Review ID: {self.review_id} | "
            f"Media ID: {self.media_id} | "
            f"User ID: {self.user_id} | "
            f"Rating: {self.rating}/5 | "
            f"Comment: {self.comment}"
        )
