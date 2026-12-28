import os
import jwt
from dotenv import load_dotenv

load_dotenv()
from datetime import datetime, timedelta, timezone


ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 24


def get_secret_key():

    secret = os.getenv("JWT_SECRET_KEY")

    if not secret or len(secret) < 32:
        raise RuntimeError(
            "Set JWT_SECRET_KEY to a secret of at least 32 characters."
        )

    return secret


def generate_token(user_id, username):

    payload = {
        "user_id": user_id,
        "username": username,
        "exp": datetime.now(timezone.utc)
        + timedelta(hours=TOKEN_EXPIRY_HOURS)
    }

    return jwt.encode(
        payload,
        get_secret_key(),
        algorithm=ALGORITHM
    )


def verify_token(token):

    try:

        payload = jwt.decode(
            token,
            get_secret_key(),
            algorithms=[ALGORITHM]
        )

        return payload

    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired. Please login again.")

    except jwt.InvalidTokenError:
        raise ValueError("Invalid JWT token.")