
from repositories.user_repository import (
    create_user,
    get_user_by_username,
    set_password_for_existing_user
)

from auth.password_utils import (
    hash_password,
    verify_password
)

from auth.jwt_handler import (
    verify_token,
    generate_token
)

from auth.session import (
    get_token,
    save_token,
    clear_token
)


def register_user(username, password):

    username = username.strip()

    if not username:
        raise ValueError("Username cannot be empty.")

    if len(username) < 3:
        raise ValueError("Username must contain at least 3 characters.")

    if not password or len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    existing_user = get_user_by_username(username)

    if existing_user:
        user_id, stored_username, stored_hash = existing_user

        # Allow first-time password setup for seeded accounts
        if stored_hash is None:
            password_hash = hash_password(password)

            updated = set_password_for_existing_user(
                user_id,
                password_hash
            )

            if not updated:
                raise ValueError("Account setup failed. Please try again.")

            return user_id

        raise ValueError("Username already exists.")

    password_hash = hash_password(password)

    return create_user(username, password_hash)


def login_user(username, password):

    # STEP 1: Check existing session
    existing_token = get_token()

    if existing_token:
        try:
            verify_token(existing_token)

        except ValueError:
            clear_token()

        else:
            raise ValueError(
                "You are already logged in. "
                "Please logout before logging in again."
            )

    # STEP 2: Verify credentials
    user = get_user_by_username(username.strip())

    if not user:
        raise ValueError("Invalid username or password.")

    user_id, stored_username, stored_hash = user

    if not stored_hash:
        raise ValueError("Please register your account first.")

    if not verify_password(password, stored_hash):
        raise ValueError("Invalid username or password.")

    # STEP 3: Generate JWT
    token = generate_token(user_id, stored_username)

    # STEP 4: Save JWT
    save_token(token)

    return token


def logout_user():

    token = get_token()

    if not token:
        raise ValueError("You are not logged in.")

    clear_token()

    return True
