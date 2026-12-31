
import json
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Shared session file
SESSION_FILE = PROJECT_ROOT / ".session.json"


def save_token(token):
    """Save JWT token in the session file."""

    with open(SESSION_FILE, "w", encoding="utf-8") as file:
        json.dump({"token": token}, file)


def get_token():
    """Retrieve JWT token from the session file."""

    if not SESSION_FILE.exists():
        return None

    try:
        with open(SESSION_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get("token")

    except (json.JSONDecodeError, OSError):
        return None


def clear_token():
    """Delete the session file."""

    if SESSION_FILE.exists():
        SESSION_FILE.unlink()
