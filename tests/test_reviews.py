import pytest
from services import review_service
def test_bulk_reviews_multithreading(monkeypatch, tmp_path):

    import threading

    csv_file = tmp_path / "reviews.csv"

    csv_file.write_text(
        "media_id,rating,comment\n"
        "1,5,Excellent\n"
        "2,4,Very good\n"
        "3,5,Great\n"
        "4,3,Average\n",
        encoding="utf-8"
    )

    submitted_reviews = []
    thread_names = []
    lock = threading.Lock()

    # Ensure all four workers reach this point together.
    barrier = threading.Barrier(4, timeout=5)

    class FakeReview:
        def __init__(self, review_id):
            self.review_id = review_id

    def fake_submit_review(media_id, user_id, rating, comment):

        thread_name = threading.current_thread().name

        barrier.wait()

        with lock:
            submitted_reviews.append(
                (media_id, user_id, rating, comment)
            )
            thread_names.append(thread_name)

        return FakeReview(media_id + 100)

    monkeypatch.setattr(
        review_service,
        "submit_review",
        fake_submit_review
    )

    review_service.submit_bulk_reviews(
        str(csv_file),
        user_id=1,
        max_workers=4
    )

    assert len(submitted_reviews) == 4
    assert len(set(thread_names)) == 4

    expected_reviews = {
        (1, 1, 5, "Excellent"),
        (2, 1, 4, "Very good"),
        (3, 1, 5, "Great"),
        (4, 1, 3, "Average")
    }

    assert set(submitted_reviews) == expected_reviews
