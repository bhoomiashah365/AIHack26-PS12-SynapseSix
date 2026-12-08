"""Step 3: Backend connector for the separated FastAPI Smart-Meter API."""

from __future__ import annotations

from typing import Any

import pandas as pd
import requests

from src.config.secrets import get_meter_api_settings
from src.pipeline.fetch_store import fetch_or_generate_raw_data


def check_meter_api_health(timeout: float = 1.5) -> dict[str, Any]:
    """Check whether the separated Smart-Meter FastAPI server is reachable."""
    settings = get_meter_api_settings()
    try:
        resp = requests.get(f"{settings.api_url}/health", timeout=timeout)
        if resp.status_code == 200:
            data = resp.json()
            return {"online": True, "api_url": settings.api_url, **data}
        return {"online": False, "api_url": settings.api_url, "error": f"HTTP {resp.status_code}"}
    except Exception as exc:
        return {"online": False, "api_url": settings.api_url, "error": str(exc)}


def fetch_meter_history(
    limit: int = 15000,
    timeout: float = 4.0,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fetch historical readings from Smart-Meter API with X-API-Key, falling back to local CSV."""
    settings = get_meter_api_settings()
    headers = {"X-API-Key": settings.api_key}
    try:
        resp = requests.get(
            f"{settings.api_url}/api/v1/meter/history",
            params={"limit": int(limit)},
            headers=headers,
            timeout=timeout,
        )
        resp.raise_for_status()
        payload = resp.json()
        records = payload.get("records", [])
        if not records:
            raise ValueError("Smart-Meter API returned empty records.")
        df = pd.DataFrame(records)
        return df, {
            "source": "live_meter_api",
            "api_url": settings.api_url,
            "path": f"{settings.api_url}/api/v1/meter/history",
            "rows": len(df),
            "is_synthetic": False,
            "fallback_used": False,
        }
    except Exception as exc:
        df, meta = fetch_or_generate_raw_data(try_download=False)
        meta["fallback_used"] = True
        meta["fallback_reason"] = str(exc)
        meta["source"] = f"{meta['source']} (API offline fallback)"
        return df, meta


def pull_live_meter_reading(timeout: float = 3.0) -> dict[str, Any]:
    """Stream the next sequential reading from the Smart-Meter API."""
    settings = get_meter_api_settings()
    resp = requests.get(
        f"{settings.api_url}/api/v1/meter/live",
        headers={"X-API-Key": settings.api_key},
        timeout=timeout,
    )
    resp.raise_for_status()
    return dict(resp.json())


def trigger_simulated_spike(
    mode: str = "spike",
    multiplier: float = 2.6,
    timeout: float = 3.0,
) -> dict[str, Any]:
    """Inject an abnormal power spike or idle-waste event into the Smart-Meter API."""
    settings = get_meter_api_settings()
    resp = requests.post(
        f"{settings.api_url}/api/v1/meter/inject-spike",
        json={"mode": mode, "multiplier": float(multiplier)},
        headers={"X-API-Key": settings.api_key},
        timeout=timeout,
    )
    resp.raise_for_status()
    return dict(resp.json())
