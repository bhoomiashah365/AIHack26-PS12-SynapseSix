"""Step 1A: Fetch or generate UCI Steel Industry Energy Consumption raw CSV."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
DEFAULT_CSV_FILENAME = "Steel_industry_data.csv"

UCI_ARCHIVE_URLS = [
    "https://archive.ics.uci.edu/static/public/851/steel+industry+energy+consumption.zip",
]

REQUIRED_COLUMNS = [
    "date",
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
    "WeekStatus",
    "Day_of_week",
    "Load_Type",
]


def generate_synthetic_steel_data(
    days: int = 180,
    seed: int = 42,
    output_path: Path | None = None,
) -> pd.DataFrame:
    """Generate realistic 15-minute interval steel-plant telemetry matching UCI schema.

    Includes diurnal shift cycles, weekday/weekend dynamics, reactive power,
    power factor, CO2 emissions, and realistic operational spikes and idle-time
    energy waste episodes for out-of-the-box anomaly detection.
    """
    rng = np.random.default_rng(seed)
    periods = days * 96  # 96 intervals of 15 min per day
    timestamps = pd.date_range(start="2025-01-01 00:00:00", periods=periods, freq="15min")

    hours = (timestamps.hour + timestamps.minute / 60.0).to_numpy(dtype=float)
    dow = timestamps.day_of_week.to_numpy(dtype=int)  # 0=Mon .. 6=Sun
    day_of_year = timestamps.day_of_year.to_numpy(dtype=float)
    is_weekend = dow >= 5
    day_names = timestamps.day_name().to_numpy()
    week_status = np.where(is_weekend, "Weekend", "Weekday")

    # Diurnal industrial steel-plant profile (15-min kWh; ~40-150 kWh/15min on shifts)
    # Shift A (06-14) peak rolling/furnace, Shift B (14-22) medium-high, Night (22-06) low/idle
    shift_factor = np.where(
        (hours >= 6) & (hours < 14),
        1.05,
        np.where((hours >= 14) & (hours < 22), 0.92, 0.28),
    )
    # Smooth intraday harmonic + weekly seasonality
    diurnal_wave = 1.0 + 0.14 * np.sin(2 * np.pi * (hours - 6.0) / 24.0)
    seasonal_wave = 1.0 + 0.08 * np.sin(2 * np.pi * day_of_year / 365.0)
    weekend_scale = np.where(is_weekend, 0.35, 1.0)

    base_usage = 58.0 * shift_factor * diurnal_wave * seasonal_wave * weekend_scale
    noise = rng.normal(0.0, 4.2, size=periods)
    usage_kwh = np.clip(base_usage + noise, 2.5, None).astype(float)

    # Inject realistic spike anomalies (~1.2% of intervals)
    spike_mask = rng.random(periods) < 0.012
    usage_kwh[spike_mask] *= rng.uniform(1.85, 2.65, size=spike_mask.sum())

    # Inject realistic idle-time waste episodes (high draw during 00:00-05:00 or weekends)
    idle_candidates = np.where(((hours >= 0) & (hours < 5)) | is_weekend)[0]
    waste_count = max(12, int(len(idle_candidates) * 0.018))
    waste_indices = rng.choice(idle_candidates, size=waste_count, replace=False)
    usage_kwh[waste_indices] = rng.uniform(42.0, 78.0, size=waste_count)

    # Correlated electrical & emissions telemetry
    lagging_kvarh = np.clip(
        usage_kwh * rng.uniform(0.32, 0.55, size=periods) + rng.normal(0, 1.5, periods),
        0.0,
        None,
    )
    # During spikes, reactive power surges disproportionately
    lagging_kvarh[spike_mask] *= 1.35

    leading_kvarh = np.clip(
        np.where(usage_kwh < 20.0, rng.uniform(4.0, 16.0, periods), rng.uniform(0.0, 4.5, periods)),
        0.0,
        None,
    )

    # Power factor degrades slightly during spikes and idle waste
    lagging_pf = np.clip(
        89.0 - 0.18 * (lagging_kvarh / (usage_kwh + 1e-3)) * 10.0 + rng.normal(0, 2.5, periods),
        45.0,
        100.0,
    )
    lagging_pf[spike_mask] = np.clip(lagging_pf[spike_mask] - rng.uniform(10, 22, spike_mask.sum()), 35.0, 95.0)
    leading_pf = np.clip(99.5 - 0.8 * leading_kvarh + rng.normal(0, 0.8, periods), 50.0, 100.0)

    co2_tco2 = np.round(np.clip(usage_kwh * 0.00046 + rng.normal(0, 0.001, periods), 0.0, None), 5)
    nsm = (timestamps.hour * 3600 + timestamps.minute * 60).astype(int)

    # Load_Type follows UCI categorical convention
    load_type = np.where(
        usage_kwh < 22.0,
        "Light_Load",
        np.where(usage_kwh < 52.0, "Medium_Load", "Maximum_Load"),
    )

    df = pd.DataFrame(
        {
            "date": timestamps.strftime("%d/%m/%Y %H:%M"),
            "Usage_kWh": np.round(usage_kwh, 2),
            "Lagging_Current_Reactive.Power_kVarh": np.round(lagging_kvarh, 2),
            "Leading_Current_Reactive_Power_kVarh": np.round(leading_kvarh, 2),
            "CO2(tCO2)": co2_tco2,
            "Lagging_Current_Power_Factor": np.round(lagging_pf, 2),
            "Leading_Current_Power_Factor": np.round(leading_pf, 2),
            "NSM": nsm,
            "WeekStatus": week_status,
            "Day_of_week": day_names,
            "Load_Type": load_type,
        }
    )

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

    return df


def _try_download_uci_csv(dest_path: Path, timeout: int = 6) -> bool:
    """Attempt downloading the UCI Steel Industry dataset into dest_path."""
    try:
        import requests

        for url in UCI_ARCHIVE_URLS:
            resp = requests.get(url, timeout=timeout)
            if resp.status_code == 200 and resp.content:
                with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
                    csv_members = [m for m in zf.namelist() if m.lower().endswith(".csv")]
                    if csv_members:
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        dest_path.write_bytes(zf.read(csv_members[0]))
                        return True
    except Exception:
        return False
    return False


def _find_existing_csv(raw_dir: Path) -> Path | None:
    """Locate an existing CSV file in data/raw/."""
    preferred = raw_dir / DEFAULT_CSV_FILENAME
    if preferred.exists() and preferred.stat().st_size > 0:
        return preferred
    csvs = sorted(raw_dir.glob("*.csv"))
    for path in csvs:
        if path.stat().st_size > 0:
            return path
    return None


def fetch_or_generate_raw_data(
    raw_dir: Path = RAW_DATA_DIR,
    try_download: bool = False,
    force_regenerate: bool = False,
    synthetic_days: int = 180,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load UCI Steel Industry CSV from data/raw/, or generate synthetic fallback.

    Args:
        raw_dir: Directory where raw CSV files are stored.
        try_download: If True and no local CSV exists, attempt UCI download first.
        force_regenerate: If True, regenerate synthetic fallback CSV.
        synthetic_days: Number of days for synthetic dataset if fallback is used.

    Returns:
        Tuple of (raw DataFrame, metadata dict describing source and path).
    """
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    default_path = raw_dir / DEFAULT_CSV_FILENAME

    if not force_regenerate:
        existing = _find_existing_csv(raw_dir)
        if existing is not None:
            df = pd.read_csv(existing)
            return df, {
                "source": "local_csv",
                "path": str(existing),
                "rows": len(df),
                "is_synthetic": False,
            }

    if try_download and not force_regenerate:
        if _try_download_uci_csv(default_path):
            df = pd.read_csv(default_path)
            return df, {
                "source": "uci_downloaded",
                "path": str(default_path),
                "rows": len(df),
                "is_synthetic": False,
            }

    df = generate_synthetic_steel_data(days=synthetic_days, output_path=default_path)
    return df, {
        "source": "synthetic_fallback",
        "path": str(default_path),
        "rows": len(df),
        "is_synthetic": True,
    }


_COLUMN_ALIASES: dict[str, str] = {
    "date": "date",
    "timestamp": "date",
    "datetime": "date",
    "date_time": "date",
    "time": "date",
    "usage_kwh": "Usage_kWh",
    "usage": "Usage_kWh",
    "kwh": "Usage_kWh",
    "energy_kwh": "Usage_kWh",
    "power_kwh": "Usage_kWh",
    "consumption_kwh": "Usage_kWh",
    "consumption": "Usage_kWh",
    "lagging_current_reactive.power_kvarh": "Lagging_Current_Reactive.Power_kVarh",
    "lagging_current_reactive_power_kvarh": "Lagging_Current_Reactive.Power_kVarh",
    "lagging_reactive_power": "Lagging_Current_Reactive.Power_kVarh",
    "reactive_power": "Lagging_Current_Reactive.Power_kVarh",
    "leading_current_reactive_power_kvarh": "Leading_Current_Reactive_Power_kVarh",
    "leading_reactive_power": "Leading_Current_Reactive_Power_kVarh",
    "co2(tco2)": "CO2(tCO2)",
    "co2": "CO2(tCO2)",
    "co2_tco2": "CO2(tCO2)",
    "emissions": "CO2(tCO2)",
    "lagging_current_power_factor": "Lagging_Current_Power_Factor",
    "power_factor": "Lagging_Current_Power_Factor",
    "pf": "Lagging_Current_Power_Factor",
    "leading_current_power_factor": "Leading_Current_Power_Factor",
    "leading_pf": "Leading_Current_Power_Factor",
    "nsm": "NSM",
    "weekstatus": "WeekStatus",
    "week_status": "WeekStatus",
    "day_of_week": "Day_of_week",
    "load_type": "Load_Type",
}


def load_uploaded_judge_dataframe(
    file_bytes: bytes,
    filename: str,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Parse an uploaded Judge CSV or Excel file and auto-map columns to UCI schema."""
    lower_name = filename.lower()
    buf = io.BytesIO(file_bytes)
    if lower_name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(buf)
    else:
        df = pd.read_csv(buf)

    if df.empty:
        raise ValueError("Uploaded file contains no rows.")

    rename_map: dict[str, str] = {}
    used_targets: set[str] = set()
    for col in df.columns:
        norm = str(col).strip().lower().replace(" ", "_")
        target = _COLUMN_ALIASES.get(norm)
        if target and target not in used_targets:
            rename_map[col] = target
            used_targets.add(target)

    df = df.rename(columns=rename_map).copy()

    # Fallback heuristic if timestamp or usage wasn't explicitly matched
    if "date" not in df.columns:
        df = df.rename(columns={df.columns[0]: "date"})
    if "Usage_kWh" not in df.columns:
        numeric_candidates = [c for c in df.columns if c != "date" and pd.api.types.is_numeric_dtype(df[c])]
        if not numeric_candidates:
            raise ValueError("Could not detect an energy usage column (e.g., Usage_kWh or kWh).")
        df = df.rename(columns={numeric_candidates[0]: "Usage_kWh"})

    parsed_ts = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    if parsed_ts.isna().mean() > 0.5:
        parsed_ts = pd.to_datetime(df["date"], errors="coerce")

    usage = pd.to_numeric(df["Usage_kWh"], errors="coerce").fillna(0.0).clip(lower=0.0)
    df["Usage_kWh"] = usage

    if "Lagging_Current_Reactive.Power_kVarh" not in df.columns:
        df["Lagging_Current_Reactive.Power_kVarh"] = np.round(usage * 0.42, 2)
    if "Leading_Current_Reactive_Power_kVarh" not in df.columns:
        df["Leading_Current_Reactive_Power_kVarh"] = np.where(usage < 20.0, 6.5, 1.5)
    if "CO2(tCO2)" not in df.columns:
        df["CO2(tCO2)"] = np.round(usage * 0.00046, 5)
    if "Lagging_Current_Power_Factor" not in df.columns:
        df["Lagging_Current_Power_Factor"] = 88.0
    if "Leading_Current_Power_Factor" not in df.columns:
        df["Leading_Current_Power_Factor"] = 98.5
    if "NSM" not in df.columns:
        df["NSM"] = (parsed_ts.dt.hour.fillna(0) * 3600 + parsed_ts.dt.minute.fillna(0) * 60).astype(int)
    if "Day_of_week" not in df.columns:
        df["Day_of_week"] = parsed_ts.dt.day_name().fillna("Monday")
    if "WeekStatus" not in df.columns:
        df["WeekStatus"] = np.where(parsed_ts.dt.day_of_week.fillna(0) >= 5, "Weekend", "Weekday")
    if "Load_Type" not in df.columns:
        df["Load_Type"] = np.where(
            usage < 22.0,
            "Light_Load",
            np.where(usage < 52.0, "Medium_Load", "Maximum_Load"),
        )

    return df, {
        "source": f"judge_upload ({filename})",
        "path": filename,
        "rows": len(df),
        "is_synthetic": False,
        "mapped_columns": rename_map,
    }
