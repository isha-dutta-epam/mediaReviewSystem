
import pytest
from database import connection


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_media_review.db"

    monkeypatch.setattr(connection, "DB_NAME", db_path)

    connection.init_db()

    return db_path


@pytest.fixture
def sample_review():
    return {
        "media_id": 1,
        "user_id": 1,
        "rating": 5,
        "comment": "Excellent movie!"
    }