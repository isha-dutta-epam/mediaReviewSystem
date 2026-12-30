
from observers.subject import ReviewSubject


class DummyObserver:

    def __init__(self):
        self.received_reviews = []
        self.received_actions = []

    def update(self, review, action="added"):
        self.received_reviews.append(review)
        self.received_actions.append(action)


def test_observer_attach_and_notify():

    subject = ReviewSubject()
    observer = DummyObserver()

    subject.attach(observer)

    review = {
        "media_id": 1,
        "user_id": 1,
        "rating": 5
    }

    subject.notify(review)

    assert len(observer.received_reviews) == 1
    assert observer.received_reviews[0] == review
    assert observer.received_actions[0] == "added"


def test_observer_detach():

    subject = ReviewSubject()
    observer = DummyObserver()

    subject.attach(observer)
    subject.detach(observer)

    review = {"media_id": 1}

    subject.notify(review)

    assert len(observer.received_reviews) == 0
