
from observers.observer import Observer


class NotificationObserver(Observer):

    def update(self, event, data):

        if event == "review_submitted":
            print(
                f"NOTIFICATION: New review submitted "
                f"for media ID {data['media_id']}"
            )
