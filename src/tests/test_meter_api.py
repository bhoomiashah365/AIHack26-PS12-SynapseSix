"""Tests for separated FastAPI Smart-Meter Data API, .env secrets, and connector fallback."""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import dotenv_values
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.api.meter_server import app
from src.config.secrets import get_meter_api_settings
from src.pipeline.fetch_store import load_uploaded_judge_dataframe
from src.pipeline.live_connector import fetch_meter_history

client = TestClient(app)


def test_secret_loader_reads_env_and_redacts_repr() -> None:
    """Verify .env loads METER_API_URL and METER_API_KEY without exposing key in repr."""
    env_vals = dotenv_values(PROJECT_ROOT / ".env")
    settings = get_meter_api_settings(reload_env=True)
    assert settings.api_url == (env_vals.get("METER_API_URL") or "http://127.0.0.1:8001")
    assert settings.api_key == (env_vals.get("METER_API_KEY") or "")
    assert len(settings.api_key) > 0
    assert settings.api_key not in repr(settings)


def test_health_public_endpoint() -> None:
    """GET /health should succeed publicly with status ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["port"] == 8001
    assert body["total_readings"] > 0


def test_missing_and_wrong_api_key_return_401() -> None:
    """Protected endpoints must reject missing or invalid X-API-Key with HTTP 401."""
    assert client.get("/api/v1/meter/history").status_code == 401
    assert client.get("/api/v1/meter/live").status_code == 401
    assert client.post("/api/v1/meter/inject-spike").status_code == 401

    bad_headers = {"X-API-Key": "wrong-key-999"}
    assert client.get("/api/v1/meter/history", headers=bad_headers).status_code == 401
    assert client.get("/api/v1/meter/live", headers=bad_headers).status_code == 401
    assert client.post("/api/v1/meter/inject-spike", headers=bad_headers).status_code == 401


def test_valid_key_history_live_and_spike_injection() -> None:
    """Valid .env X-API-Key grants access to history, sequential live stream, and spike injection."""
    settings = get_meter_api_settings(reload_env=True)
    headers = {"X-API-Key": settings.api_key}

    hist_resp = client.get("/api/v1/meter/history", params={"limit": 50}, headers=headers)
    assert hist_resp.status_code == 200
    hist_data = hist_resp.json()
    assert hist_data["count"] == 50
    assert "Usage_kWh" in hist_data["records"][0]

    live_1 = client.get("/api/v1/meter/live", headers=headers)
    live_2 = client.get("/api/v1/meter/live", headers=headers)
    assert live_1.status_code == 200
    assert live_2.status_code == 200
    assert live_1.json()["reading"]["date"] != live_2.json()["reading"]["date"]

    spike_resp = client.post(
        "/api/v1/meter/inject-spike",
        json={"mode": "spike", "multiplier": 2.8},
        headers=headers,
    )
    assert spike_resp.status_code == 200
    spike_data = spike_resp.json()
    assert spike_data["status"] == "injected"
    injected_date = spike_data["reading"]["date"]
    assert float(spike_data["reading"]["Usage_kWh"]) >= 135.0

    hist_after = client.get("/api/v1/meter/history", params={"limit": 5}, headers=headers)
    assert hist_after.status_code == 200
    dates_after = [r["date"] for r in hist_after.json()["records"]]
    assert injected_date in dates_after


def test_judge_upload_column_automap_and_offline_fallback(monkeypatch) -> None:
    """Verify minimal Judge CSV column auto-mapping and offline API fallback."""
    csv_bytes = b"timestamp,kwh\n01/06/2026 00:00,24.5\n01/06/2026 00:15,26.0\n"
    df, meta = load_uploaded_judge_dataframe(csv_bytes, "judge_sample.csv")
    assert len(df) == 2
    assert "date" in df.columns
    assert "Usage_kWh" in df.columns
    assert "CO2(tCO2)" in df.columns
    assert "judge_upload" in meta["source"]

    monkeypatch.setenv("METER_API_URL", "http://127.0.0.1:59999")
    fb_df, fb_meta = fetch_meter_history(limit=500, timeout=0.3)
    assert len(fb_df) > 0
    assert fb_meta["fallback_used"] is True
