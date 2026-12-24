
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SESSION_FILE = PROJECT_ROOT / ".session.json"


def save_token(token):

    with open(SESSION_FILE, "w", encoding="utf-8") as file:
        json.dump({"token": token}, file)


def get_token():

    if not SESSION_FILE.exists():
        return None

    try:
        with open(SESSION_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get("token")

    except (json.JSONDecodeError, OSError):
        return None


def clear_token():

    if SESSION_FILE.exists():
        SESSION_FILE.unlink()
