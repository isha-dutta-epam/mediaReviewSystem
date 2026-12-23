from database.notification_repository import (
    get_notifications_by_media
)


class NotificationService:

    def get_notifications(self, media_id):

        notifications = get_notifications_by_media(media_id)

        print(f"\n--- Notifications for Media ID: {media_id} ---")

        if not notifications:
            print("No notifications found.")
            return

        for user_id, message, timestamp in notifications:

            print(f"\nUser ID: {user_id}")
            print(f"Notification: {message}")
            print(f"Time: {timestamp}")

        print(f"\nTotal notifications: {len(notifications)}")