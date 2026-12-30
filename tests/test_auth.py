
import json
import pytest
import jwt

from services import user_service
from repositories import user_repository
from auth import password_utils
from auth import jwt_handler
from auth import session


# ==========================================
# USER REGISTRATION TESTS
# ==========================================

def test_register_user_success(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hashedpassword"
    )

    user_id = user_service.register_user(
        "testuser",
        "password123"
    )

    assert user_id is not None

    user = user_repository.get_user_by_username("testuser")

    assert user is not None
    assert user[1] == "testuser"
    assert user[2] == "salt:hashedpassword"


def test_register_user_trims_username(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hash"
    )

    user_service.register_user(
        "  testuser  ",
        "password123"
    )

    user = user_repository.get_user_by_username("testuser")

    assert user is not None


def test_register_empty_username(test_db):
    with pytest.raises(ValueError, match="Username cannot be empty"):
        user_service.register_user("", "password123")


def test_register_whitespace_username(test_db):
    with pytest.raises(ValueError, match="Username cannot be empty"):
        user_service.register_user("   ", "password123")


def test_register_short_username(test_db):
    with pytest.raises(ValueError, match="at least 3 characters"):
        user_service.register_user("ab", "password123")


def test_register_empty_password(test_db):
    with pytest.raises(ValueError, match="at least 8 characters"):
        user_service.register_user("testuser", "")


def test_register_short_password(test_db):
    with pytest.raises(ValueError, match="at least 8 characters"):
        user_service.register_user("testuser", "abc123")


def test_register_duplicate_username(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hash"
    )

    user_service.register_user("testuser", "password123")

    with pytest.raises(ValueError, match="Username already exists"):
        user_service.register_user("testuser", "password456")


def test_register_seeded_user_first_time(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:newhash"
    )

    user = user_repository.get_user_by_username("alice")

    assert user is not None
    assert user[2] is None

    user_id = user_service.register_user(
        "alice",
        "password123"
    )

    updated_user = user_repository.get_user_by_username("alice")

    assert user_id == user[0]
    assert updated_user[2] == "salt:newhash"


def test_register_seeded_user_already_setup(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hash"
    )

    user_service.register_user("alice", "password123")

    with pytest.raises(ValueError, match="Username already exists"):
        user_service.register_user("alice", "password456")


def test_register_password_setup_failure(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hash"
    )

    monkeypatch.setattr(
        user_service,
        "set_password_for_existing_user",
        lambda user_id, password_hash: False
    )

    with pytest.raises(ValueError, match="Account setup failed"):
        user_service.register_user("alice", "password123")


# ==========================================
# PASSWORD HASHING TESTS
# ==========================================

def test_hash_password_returns_string():
    result = password_utils.hash_password("password123")

    assert isinstance(result, str)
    assert ":" in result


def test_hash_password_contains_salt_and_hash():
    result = password_utils.hash_password("password123")

    salt, hashed = result.split(":")

    assert len(salt) == 32
    assert len(hashed) == 64


def test_hash_password_generates_different_salts():
    hash1 = password_utils.hash_password("password123")
    hash2 = password_utils.hash_password("password123")

    assert hash1 != hash2


def test_hash_password_rejects_short_password():
    with pytest.raises(ValueError):
        password_utils.hash_password("abc")


def test_verify_correct_password():
    stored_hash = password_utils.hash_password("password123")

    assert password_utils.verify_password(
        "password123",
        stored_hash
    ) is True


def test_verify_wrong_password():
    stored_hash = password_utils.hash_password("password123")

    assert password_utils.verify_password(
        "wrongpassword",
        stored_hash
    ) is False


def test_verify_invalid_hash():
    assert password_utils.verify_password(
        "password123",
        "invalid-hash"
    ) is False


def test_verify_none_hash():
    assert password_utils.verify_password(
        "password123",
        None
    ) is False


# ==========================================
# LOGIN TESTS
# ==========================================

def test_login_success(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hash"
    )

    monkeypatch.setattr(
        user_service,
        "verify_password",
        lambda password, stored_hash: True
    )

    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "this-is-a-test-secret-key-with-32-characters"
    )

    user_service.register_user("testuser", "password123")

    token = user_service.login_user(
        "testuser",
        "password123"
    )

    assert isinstance(token, str)
    assert len(token) > 0


def test_login_unknown_username(test_db):
    with pytest.raises(ValueError, match="Invalid username or password"):
        user_service.login_user("unknownuser", "password123")


def test_login_wrong_password(test_db, monkeypatch):
    monkeypatch.setattr(
        user_service,
        "hash_password",
        lambda password: "salt:hash"
    )

    monkeypatch.setattr(
        user_service,
        "verify_password",
        lambda password, stored_hash: False
    )

    user_service.register_user("testuser", "password123")

    with pytest.raises(ValueError, match="Invalid username or password"):
        user_service.login_user("testuser", "wrongpassword")


def test_login_seeded_user_without_password(test_db):
    with pytest.raises(ValueError, match="Please register your account first"):
        user_service.login_user("alice", "password123")


# ==========================================
# JWT TOKEN TESTS
# ==========================================

def test_generate_token_success(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "this-is-a-test-secret-key-with-32-characters"
    )

    token = jwt_handler.generate_token(1, "testuser")

    assert isinstance(token, str)


def test_verify_valid_token(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "this-is-a-test-secret-key-with-32-characters"
    )

    token = jwt_handler.generate_token(1, "testuser")

    payload = jwt_handler.verify_token(token)

    assert payload["user_id"] == 1
    assert payload["username"] == "testuser"


def test_verify_invalid_token(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "this-is-a-test-secret-key-with-32-characters"
    )

    with pytest.raises(ValueError, match="Invalid JWT token"):
        jwt_handler.verify_token("invalid.token.value")


def test_expired_token(monkeypatch):
    secret = "this-is-a-test-secret-key-with-32-characters"

    monkeypatch.setenv("JWT_SECRET_KEY", secret)

    expired_token = jwt.encode(
        {
            "user_id": 1,
            "username": "testuser",
            "exp": 1
        },
        secret,
        algorithm="HS256"
    )

    with pytest.raises(ValueError, match="Token expired"):
        jwt_handler.verify_token(expired_token)


def test_jwt_missing_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        jwt_handler.generate_token(1, "testuser")


def test_jwt_short_secret(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "short")

    with pytest.raises(RuntimeError, match="at least 32 characters"):
        jwt_handler.generate_token(1, "testuser")


# ==========================================
# SESSION TESTS
# ==========================================

def test_save_token(tmp_path, monkeypatch):
    session_file = tmp_path / ".session.json"

    monkeypatch.setattr(session, "SESSION_FILE", session_file)

    session.save_token("test-token")

    assert session_file.exists()

    data = json.loads(session_file.read_text(encoding="utf-8"))

    assert data["token"] == "test-token"


def test_get_token_success(tmp_path, monkeypatch):
    session_file = tmp_path / ".session.json"

    monkeypatch.setattr(session, "SESSION_FILE", session_file)

    session.save_token("test-token")

    assert session.get_token() == "test-token"


def test_get_token_file_missing(tmp_path, monkeypatch):
    session_file = tmp_path / ".session.json"

    monkeypatch.setattr(session, "SESSION_FILE", session_file)

    assert session.get_token() is None


def test_get_token_corrupted_json(tmp_path, monkeypatch):
    session_file = tmp_path / ".session.json"

    monkeypatch.setattr(session, "SESSION_FILE", session_file)

    session_file.write_text("{invalid json", encoding="utf-8")

    assert session.get_token() is None


def test_clear_token(tmp_path, monkeypatch):
    session_file = tmp_path / ".session.json"

    monkeypatch.setattr(session, "SESSION_FILE", session_file)

    session.save_token("test-token")

    session.clear_token()

    assert not session_file.exists()


def test_clear_token_when_file_missing(tmp_path, monkeypatch):
    session_file = tmp_path / ".session.json"

    monkeypatch.setattr(session, "SESSION_FILE", session_file)

    session.clear_token()

    assert not session_file.exists()
