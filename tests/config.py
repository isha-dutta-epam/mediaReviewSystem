
import pytest


@pytest.fixture
def sample_review():
    return {
        "media_id": 1,
        "user_id": 1,
        "rating": 5,
        "comment": "Excellent movie!"
    }
