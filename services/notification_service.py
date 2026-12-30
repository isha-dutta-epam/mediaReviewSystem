
from repositories.notification_repository import (
    get_unread_notifications_by_user,
    mark_notifications_as_read
)
from utils.logger import logger


class NotificationService:

    def get_notifications(self, user_id):

        if user_id <= 0:
            raise ValueError("Invalid user ID.")

        notifications = get_unread_notifications_by_user(user_id)

        print("\n--- Your Unread Notifications ---")

        if not notifications:
            print("[INFO] No new notifications.")
            return []

        notification_ids = []

        for notification in notifications:

            (
                notification_id,
                notification_user_id,
                media_id,
                media_title,
                review_id,
                comment,
                rating,
                message,
                is_read,
                created_at
            ) = notification

            notification_ids.append(notification_id)

            print("\n--------------------------------")
            print(f"Notification ID : {notification_id}")
            print(f"Media Name      : {media_title}")
            print(f"Review ID       : {review_id}")
            print(f"Review          : {comment}")
            print(f"Rating          : {rating}/5")
            print(f"Message         : {message}")
            print(f"Status          : Unread")
            print(f"Created At      : {created_at}")

        print("\n--------------------------------")
        print(f"Total new notifications: {len(notifications)}")

        # Mark notifications as read after displaying them.
        mark_notifications_as_read(
            user_id,
            notification_ids
        )

        print("\n[SUCCESS] All notifications marked as READ.")

        logger.info(
            "Unread notifications viewed and marked as read | user_id=%s | count=%s",
            user_id,
            len(notifications)
        )

        return notifications
