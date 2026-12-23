
# from observers.observer import Observer


# class NotificationObserver(Observer):

#     def update(self, event, data):

#         if event == "review_submitted":
#             print(
#                 f"NOTIFICATION: New review submitted "
#                 f"for media ID {data['media_id']}"
#             )

from database.favorite_repository import get_favorite_users
from database.notification_repository import create_notification


class NotificationObserver:

    def update(self, review):

        media_id = review.media_id

        print("[DEBUG] NotificationObserver triggered!")

        favorite_users = get_favorite_users(media_id)

        if not favorite_users:
            print("[INFO] No users have favorited this media.")
            return

        for user in favorite_users:

            user_id = user[0]

            message = (
                f"New review added for your favorite media "
                f"(Media ID: {media_id})"
            )

            create_notification(
                user_id,
                media_id,
                message
            )

            print(
                f"[NOTIFICATION] User {user_id} "
                f"received a notification!"
            )
