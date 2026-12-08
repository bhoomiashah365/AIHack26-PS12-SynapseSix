"""Step 2: Standalone FastAPI Smart-Meter Data API (port 8001)."""

from __future__ import annotations

import hmac
import os
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd
import uvicorn
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query, Security, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

from src.pipeline.fetch_store import DEFAULT_CSV_FILENAME, RAW_DATA_DIR, generate_synthetic_steel_data

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def _verify_api_key(api_key: str | None = Security(API_KEY_HEADER)) -> str:
    """Validate X-API-Key using constant-time hmac.compare_digest."""
    expected_key = (os.getenv("METER_API_KEY") or "").strip()
    if not expected_key or not api_key or not hmac.compare_digest(api_key.strip(), expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key",
        )
    return api_key


class SpikeInjectRequest(BaseModel):
    """Optional payload for simulating a live power spike or idle-time waste event."""

    mode: Literal["spike", "idle_waste"] = Field(default="spike")
    multiplier: float = Field(default=2.5, ge=1.3, le=6.0)


class SmartMeterStore:
    """In-memory smart-meter telemetry buffer backed by raw CSV."""

    def __init__(self, raw_path: Path = RAW_DATA_DIR / DEFAULT_CSV_FILENAME) -> None:
        self.raw_path = raw_path
        self._records: list[dict[str, Any]] = []
        self._cursor: int = 0
        self._injected_queue: list[dict[str, Any]] = []
        self._load_initial_data()

    def _load_initial_data(self) -> None:
        if self.raw_path.exists() and self.raw_path.stat().st_size > 0:
            df = pd.read_csv(self.raw_path)
        else:
            df = generate_synthetic_steel_data(days=180, output_path=self.raw_path)

        records = df.to_dict(orient="records")
        self._records = records
        # Start live cursor near the tail so /history has rich data and /live streams forward
        self._cursor = max(0, len(records) - 96)

    def get_history(self, limit: int = 1500) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 25000))
        available = self._records[: max(self._cursor, min(len(self._records), limit))]
        return available[-limit:]

    def get_next_live_reading(self) -> dict[str, Any]:
        if self._injected_queue:
            reading = self._injected_queue.pop(0)
            self._records.append(reading)
            self._cursor = len(self._records)
            return reading

        if self._cursor < len(self._records):
            reading = dict(self._records[self._cursor])
            self._cursor += 1
            return reading

        # Synthesize next 15-min reading seamlessly if stream reaches end of file
        last = self._records[-1]
        last_dt = pd.to_datetime(last["date"], format="%d/%m/%Y %H:%M", errors="coerce")
        if pd.isna(last_dt):
            last_dt = pd.Timestamp.now().floor("15min")
        next_dt = last_dt + pd.Timedelta(minutes=15)
        hour = next_dt.hour
        is_wknd = next_dt.day_of_week >= 5
        base_kwh = 16.0 if (hour < 6 or hour >= 22 or is_wknd) else 58.0
        usage = round(float(max(4.0, base_kwh + np.random.normal(0.0, 3.5))), 2)

        reading = {
            "date": next_dt.strftime("%d/%m/%Y %H:%M"),
            "Usage_kWh": usage,
            "Lagging_Current_Reactive.Power_kVarh": round(usage * 0.42, 2),
            "Leading_Current_Reactive_Power_kVarh": 1.8 if usage >= 20 else 7.5,
            "CO2(tCO2)": round(usage * 0.00046, 5),
            "Lagging_Current_Power_Factor": 87.5,
            "Leading_Current_Power_Factor": 98.4,
            "NSM": int(next_dt.hour * 3600 + next_dt.minute * 60),
            "WeekStatus": "Weekend" if is_wknd else "Weekday",
            "Day_of_week": next_dt.day_name(),
            "Load_Type": "Light_Load" if usage < 22 else ("Medium_Load" if usage < 52 else "Maximum_Load"),
        }
        self._records.append(reading)
        self._cursor = len(self._records)
        return reading

    def inject_spike(self, mode: str = "spike", multiplier: float = 2.5) -> dict[str, Any]:
        last = self._records[-1]
        last_dt = pd.to_datetime(last["date"], format="%d/%m/%Y %H:%M", errors="coerce")
        if pd.isna(last_dt):
            last_dt = pd.Timestamp.now().floor("15min")
        next_dt = last_dt + pd.Timedelta(minutes=15)

        if mode == "idle_waste":
            # Force an off-shift night timestamp so idle-load rules immediately flag it
            next_dt = next_dt.normalize() + pd.Timedelta(days=1, hours=2, minutes=15)
            usage = round(max(65.0, float(last.get("Usage_kWh", 35.0)) * multiplier), 2)
            load_type = "Maximum_Load"
            pf = 71.5
        else:
            usage = round(max(135.0, float(last.get("Usage_kWh", 55.0)) * multiplier), 2)
            load_type = "Maximum_Load"
            pf = 64.0

        reading = {
            "date": next_dt.strftime("%d/%m/%Y %H:%M"),
            "Usage_kWh": usage,
            "Lagging_Current_Reactive.Power_kVarh": round(usage * 0.68, 2),
            "Leading_Current_Reactive_Power_kVarh": 1.2,
            "CO2(tCO2)": round(usage * 0.00046, 5),
            "Lagging_Current_Power_Factor": pf,
            "Leading_Current_Power_Factor": 96.5,
            "NSM": int(next_dt.hour * 3600 + next_dt.minute * 60),
            "WeekStatus": "Weekend" if next_dt.day_of_week >= 5 else "Weekday",
            "Day_of_week": next_dt.day_name(),
            "Load_Type": load_type,
        }
        # Append directly so /history immediately reflects the injected spike, and queue for /live
        self._records.append(reading)
        self._cursor = len(self._records)
        self._injected_queue.append(dict(reading))
        return reading

    @property
    def total_readings(self) -> int:
        return len(self._records)


meter_store = SmartMeterStore()

app = FastAPI(
    title="SynapseSix Smart-Meter Data API",
    version="1.0.0",
    description="Separated Smart-Meter telemetry server secured with X-API-Key.",
)


@app.get("/health")
def health() -> dict[str, Any]:
    """Public health check endpoint."""
    return {
        "status": "ok",
        "service": "smart-meter-api",
        "port": 8001,
        "total_readings": meter_store.total_readings,
    }


@app.get("/api/v1/meter/history")
def get_meter_history(
    limit: int = Query(default=1500, ge=1, le=25000),
    _: str = Depends(_verify_api_key),
) -> dict[str, Any]:
    """Return historical smart-meter readings as JSON."""
    records = meter_store.get_history(limit=limit)
    return {
        "count": len(records),
        "records": records,
    }


@app.get("/api/v1/meter/live")
def get_live_meter_reading(
    _: str = Depends(_verify_api_key),
) -> dict[str, Any]:
    """Stream the next sequential smart-meter reading."""
    reading = meter_store.get_next_live_reading()
    return {
        "status": "ok",
        "reading": reading,
    }


@app.post("/api/v1/meter/inject-spike")
def inject_meter_spike(
    payload: SpikeInjectRequest | None = None,
    _: str = Depends(_verify_api_key),
) -> dict[str, Any]:
    """Inject an abnormal power spike or idle-time waste reading for live demos."""
    req = payload or SpikeInjectRequest()
    reading = meter_store.inject_spike(mode=req.mode, multiplier=req.multiplier)
    return {
        "status": "injected",
        "mode": req.mode,
        "reading": reading,
    }


if __name__ == "__main__":
    uvicorn.run("src.api.meter_server:app", host="127.0.0.1", port=8001, reload=False)
