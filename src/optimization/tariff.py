"""Time-of-Day (ToD) electricity tariff and grid CO2 intensity table."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class TariffConfig:
    """Configurable Time-of-Day (ToD) tariff rates (INR/kWh) and hour windows."""

    off_peak_rate_inr: float = 5.20
    normal_rate_inr: float = 7.80
    peak_rate_inr: float = 11.40

    # Default Indian industrial ToD windows:
    # Off-Peak: 22:00 - 06:00 (hours 22, 23, 0, 1, 2, 3, 4, 5)
    # Peak: 17:00 - 22:00 (hours 17, 18, 19, 20, 21)
    # Normal: 06:00 - 17:00 (hours 6..16)
    off_peak_start: int = 22
    off_peak_end: int = 6
    peak_start: int = 17
    peak_end: int = 22

    # Grid emission factors (kg CO2 / kWh) reflecting marginal peaker intensity
    co2_off_peak_kg_per_kwh: float = 0.72
    co2_normal_kg_per_kwh: float = 0.82
    co2_peak_kg_per_kwh: float = 0.96


def _hour_in_window(hour: int, start: int, end: int) -> bool:
    if start == end:
        return False
    if start < end:
        return start <= hour < end
    return hour >= start or hour < end


def build_24h_tariff_table(config: TariffConfig | None = None) -> pd.DataFrame:
    """Build 24-hour ToD tariff and grid carbon-intensity schedule."""
    cfg = config or TariffConfig()
    rows = []
    for hour in range(24):
        if _hour_in_window(hour, cfg.peak_start, cfg.peak_end):
            period = "Peak"
            rate = cfg.peak_rate_inr
            co2_factor = cfg.co2_peak_kg_per_kwh
        elif _hour_in_window(hour, cfg.off_peak_start, cfg.off_peak_end):
            period = "Off-Peak"
            rate = cfg.off_peak_rate_inr
            co2_factor = cfg.co2_off_peak_kg_per_kwh
        else:
            period = "Normal"
            rate = cfg.normal_rate_inr
            co2_factor = cfg.co2_normal_kg_per_kwh

        rows.append(
            {
                "hour": hour,
                "time_label": f"{hour:02d}:00",
                "period": period,
                "rate_inr_per_kwh": round(float(rate), 2),
                "co2_kg_per_kwh": round(float(co2_factor), 3),
            }
        )
    return pd.DataFrame(rows)
