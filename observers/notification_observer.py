
from repositories.favorite_repository import get_favorite_users
from repositories.notification_repository import create_notification
from utils.logger import logger


class NotificationObserver:

    def update(self, review, action="added"):

        media_id = review.media_id
        review_id = review.review_id

        try:
            favorite_users = get_favorite_users(media_id)

            if not favorite_users:
                logger.info(
                    "No favorite users found | media_id=%s",
                    media_id
                )
                return

            if action == "updated":
                message = (
                    f"A review was updated for your favorite media "
                    f"(Media ID: {media_id})"
                )
            else:
                message = (
                    f"New review added for your favorite media "
                    f"(Media ID: {media_id})"
                )

            for user in favorite_users:

                user_id = user[0]

                # Do not notify the reviewer.
                if user_id == review.user_id:
                    continue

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
