"""Application environment: loads server/.env and exposes typed settings (JWT, Twilio, etc.)."""

import os
from pathlib import Path

from dotenv import load_dotenv

_SERVER_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_SERVER_ROOT / ".env")


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is not set.")
    return value


def _optional_stripped(name: str) -> str:
    raw = os.getenv(name)
    return raw.strip() if raw else ""


JWT_SECRET = _require_env("JWT_SECRET")
JWT_ALGORITHM = _require_env("JWT_ALGORITHM")

TWILIO_ACCOUNT_SID = _optional_stripped("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = _optional_stripped("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_FROM = _optional_stripped("TWILIO_WHATSAPP_FROM")
