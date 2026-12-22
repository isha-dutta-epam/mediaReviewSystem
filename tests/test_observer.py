
from observers.subject import Subject
from observers.notification_observer import NotificationObserver
from observers.logging_observer import LoggingObserver


subject = Subject()

notification = NotificationObserver()
logger = LoggingObserver()

# Register observers
subject.attach(notification)
subject.attach(logger)

# Sample review event
review_data = {
    "media_id": 101,
    "user_id": 1,
    "rating": 9,
    "comment": "Amazing movie!"
}

# Notify observers
subject.notify("review_submitted", review_data)

# Remove observer
subject.detach(notification)

print("Observer test completed!")
