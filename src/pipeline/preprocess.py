"""Step 1B: Schema validation, missing timestamp handling, cleaning, and resampling."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.pipeline.fetch_store import REQUIRED_COLUMNS

NUMERIC_SUM_COLS = [
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
]

NUMERIC_MEAN_COLS = [
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
]


def _parse_dates(series: pd.Series) -> pd.Series:
    """Parse UCI date format (DD/MM/YYYY HH:MM) with flexible fallback."""
    parsed = pd.to_datetime(series, format="%d/%m/%Y %H:%M", errors="coerce")
    if parsed.isna().mean() > 0.2:
        parsed = pd.to_datetime(series, dayfirst=True, errors="coerce")
    return parsed


def validate_and_prepare(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Validate UCI schema, parse timestamps, check missing intervals, and clean data.

    Returns:
        Tuple of (cleaned 15-min DataFrame indexed by timestamp, validation_report dict).
    """
    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required UCI columns: {missing_cols}")

    df["timestamp"] = _parse_dates(df["date"])
    invalid_dates = int(df["timestamp"].isna().sum())
    df = df.dropna(subset=["timestamp"]).copy()

    # Coerce numeric columns
    null_counts_before: dict[str, int] = {}
    for col in NUMERIC_SUM_COLS + NUMERIC_MEAN_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        null_counts_before[col] = int(df[col].isna().sum())

    # Deduplicate timestamps
    dup_count = int(df.duplicated(subset=["timestamp"]).sum())
    if dup_count > 0:
        df = df.drop_duplicates(subset=["timestamp"], keep="first")

    df = df.sort_values("timestamp").set_index("timestamp")

    # Check missing 15-min timestamps across full range
    expected_idx = pd.date_range(start=df.index.min(), end=df.index.max(), freq="15min")
    missing_ts_count = int(len(expected_idx.difference(df.index)))

    if missing_ts_count > 0:
        df = df.reindex(expected_idx)
        df.index.name = "timestamp"

    # Impute numeric columns cleanly (time interpolation then ffill/bfill)
    for col in NUMERIC_SUM_COLS + NUMERIC_MEAN_COLS:
        df[col] = df[col].interpolate(method="time", limit_direction="both").ffill().bfill()
        if col != "NSM":
            df[col] = df[col].clip(lower=0.0)

    # Reconstruct/fill categorical columns safely
    df["Day_of_week"] = df.index.day_name()
    df["WeekStatus"] = np.where(df.index.day_of_week >= 5, "Weekend", "Weekday")
    if "Load_Type" in df.columns:
        df["Load_Type"] = df["Load_Type"].ffill().bfill().fillna("Medium_Load")
    else:
        df["Load_Type"] = "Medium_Load"

    df["NSM"] = (df.index.hour * 3600 + df.index.minute * 60).astype(int)

    report: dict[str, Any] = {
        "schema_valid": True,
        "raw_rows": int(len(raw_df)),
        "clean_rows": int(len(df)),
        "invalid_timestamps_dropped": invalid_dates,
        "duplicate_timestamps_removed": dup_count,
        "missing_15min_timestamps_imputed": missing_ts_count,
        "nulls_imputed": sum(null_counts_before.values()),
        "start_time": df.index.min().isoformat(),
        "end_time": df.index.max().isoformat(),
    }
    return df, report


def _mode_or_first(series: pd.Series) -> str:
    mode = series.mode()
    if len(mode) > 0:
        return str(mode.iloc[0])
    return str(series.iloc[0]) if len(series) > 0 else "Medium_Load"


def clean_and_resample(
    clean_15min_df: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Resample cleaned 15-minute telemetry into Hourly (1h) and Daily (1D) frames.

    Returns:
        Dict with keys '15min', '1h', and '1D'.
    """
    agg_rules: dict[str, Any] = {
        "Usage_kWh": "sum",
        "Lagging_Current_Reactive.Power_kVarh": "sum",
        "Leading_Current_Reactive_Power_kVarh": "sum",
        "CO2(tCO2)": "sum",
        "Lagging_Current_Power_Factor": "mean",
        "Leading_Current_Power_Factor": "mean",
        "WeekStatus": "first",
        "Day_of_week": "first",
        "Load_Type": _mode_or_first,
    }

    hourly_df = clean_15min_df.resample("1h").agg(agg_rules).dropna(subset=["Usage_kWh"])
    daily_df = clean_15min_df.resample("1D").agg(agg_rules).dropna(subset=["Usage_kWh"])

    # Ensure crisp derived calendar labels after resampling
    for frame in (hourly_df, daily_df):
        frame["Day_of_week"] = frame.index.day_name()
        frame["WeekStatus"] = np.where(frame.index.day_of_week >= 5, "Weekend", "Weekday")

    return {
        "15min": clean_15min_df,
        "1h": hourly_df,
        "1D": daily_df,
    }
