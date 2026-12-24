# from database.notification_repository import (
#     get_notifications_by_media
# )


# class NotificationService:

#     def get_notifications(self, media_id):

#         notifications = get_notifications_by_media(media_id)

#         print(f"\n--- Notifications for Media ID: {media_id} ---")

#         if not notifications:
#             print("No notifications found.")
#             return

#         for user_id, message, timestamp in notifications:

#             print(f"\nUser ID: {user_id}")
#             print(f"Notification: {message}")
#             print(f"Time: {timestamp}")

#         print(f"\nTotal notifications: {len(notifications)}")

from database.notification_repository import (
    get_notifications_by_user
)
from utils.logger import logger


class NotificationService:

    def get_notifications(self, user_id):

        if user_id <= 0:
            raise ValueError("Invalid user ID.")

        notifications = get_notifications_by_user(user_id)

        print("\n--- Your Notifications ---")

        if not notifications:
            print("No notifications found.")
            return []

        for notification in notifications:

            (
                notification_id,
                notification_user_id,
                media_id,
                review_id,
                message,
                is_read,
                created_at
            ) = notification

            status = "Read" if is_read else "Unread"

            print(f"\nNotification ID: {notification_id}")
            print(f"Media ID: {media_id}")
            print(f"Review ID: {review_id}")
            print(f"Message: {message}")
            print(f"Status: {status}")
            print(f"Created At: {created_at}")

        print(f"\nTotal notifications: {len(notifications)}")

        logger.info(
            "Notifications viewed | user_id=%s | count=%s",
            user_id,
            len(notifications)
        )

        return notifications
