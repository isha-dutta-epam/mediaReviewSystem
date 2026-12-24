
# # from observers.observer import Observer


# # class NotificationObserver(Observer):

# #     def update(self, event, data):

# #         if event == "review_submitted":
# #             print(
# #                 f"NOTIFICATION: New review submitted "
# #                 f"for media ID {data['media_id']}"
# #             )

# from database.favorite_repository import get_favorite_users
# from database.notification_repository import create_notification


# class NotificationObserver:

#     def update(self, review):

#         media_id = review.media_id

#         print("[DEBUG] NotificationObserver triggered!")

#         favorite_users = get_favorite_users(media_id)

#         if not favorite_users:
#             print("[INFO] No users have favorited this media.")
#             return

#         for user in favorite_users:

#             user_id = user[0]

#             message = (
#                 f"New review added for your favorite media "
#                 f"(Media ID: {media_id})"
#             )

#             create_notification(
#                 user_id,
#                 media_id,
#                 message
#             )

#             print(
#                 f"[NOTIFICATION] User {user_id} "
#                 f"received a notification!"
#             )

from database.favorite_repository import get_favorite_users
from database.notification_repository import create_notification
from utils.logger import logger


class NotificationObserver:

    def update(self, review):

        media_id = review.media_id
        review_id = review.review_id

        print("[DEBUG] NotificationObserver triggered!")

        try:
            favorite_users = get_favorite_users(media_id)

            if not favorite_users:
                print("[INFO] No users have favorited this media.")
                logger.info(
                    "No favorite users found | media_id=%s",
                    media_id
                )
                return

            for user in favorite_users:

                user_id = user[0]

                # Do not notify the person who submitted the review.
                if user_id == review.user_id:
                    continue

                message = (
                    f"New review added for your favorite media "
                    f"(Media ID: {media_id})"
                )

                created = create_notification(
                    user_id,
                    media_id,
                    review_id,
                    message
                )

                if created:
                    print(
                        f"[NOTIFICATION] User {user_id} "
                        f"received a notification!"
                    )

        except Exception:
            logger.exception(
                "Notification observer failed | media_id=%s | review_id=%s",
                media_id,
                review_id
            )
            raise
