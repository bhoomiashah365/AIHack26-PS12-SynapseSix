"""Step 1: Backend-only secret loader for Smart-Meter API credentials."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"


@dataclass(frozen=True)
class MeterAPISettings:
    """Backend settings for the separated Smart-Meter REST API."""

    api_url: str
    api_key: str = field(repr=False)


def get_meter_api_settings(reload_env: bool = False) -> MeterAPISettings:
    """Load METER_API_URL and METER_API_KEY from .env / environment variables."""
    if ENV_PATH.exists():
        load_dotenv(dotenv_path=ENV_PATH, override=reload_env)

    api_url = (os.getenv("METER_API_URL") or "http://127.0.0.1:8001").strip().rstrip("/")
    api_key = (os.getenv("METER_API_KEY") or "").strip()
    return MeterAPISettings(api_url=api_url, api_key=api_key)
