"""Step 1C: Lag, rolling, cyclical time, and shift feature engineering + 80/20 split."""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd

SHIFT_DEFAULTS = {
    "active_start_hour": 6,
    "active_end_hour": 22,
}

LOAD_TYPE_MAP = {
    "Light_Load": 0,
    "Medium_Load": 1,
    "Maximum_Load": 2,
}


def _assign_shift_id(hour: pd.Series, active_start: int, active_end: int) -> np.ndarray:
    """Assign industrial shift ID (0=Off/Night, 1=Morning/Shift-A, 2=Afternoon/Shift-B)."""
    midpoint = (active_start + active_end) // 2
    if active_start < active_end:
        is_active = (hour >= active_start) & (hour < active_end)
        is_shift_a = (hour >= active_start) & (hour < midpoint)
    else:
        # Wrap-around shift support
        is_active = (hour >= active_start) | (hour < active_end)
        is_shift_a = hour >= active_start

    return np.where(~is_active, 0, np.where(is_shift_a, 1, 2))


def engineer_features(
    df: pd.DataFrame,
    freq: str = "1h",
    active_start_hour: int = 6,
    active_end_hour: int = 22,
) -> pd.DataFrame:
    """Create lag, rolling, cyclical time, and shift features without target leakage.

    Args:
        df: Resampled telemetry DataFrame indexed by timestamp.
        freq: '1h' (hourly) or '1D' (daily).
        active_start_hour: Hour of day (0-23) when active production shifts start.
        active_end_hour: Hour of day (0-23) when active production shifts end.

    Returns:
        Feature-engineered DataFrame with NaN warm-up rows dropped.
    """
    feat = df.copy()
    idx = feat.index

    # Cyclical calendar features
    dow = idx.day_of_week.to_numpy()
    month = idx.month.to_numpy()
    doy = idx.day_of_year.to_numpy()

    feat["dow_sin"] = np.sin(2 * np.pi * dow / 7.0)
    feat["dow_cos"] = np.cos(2 * np.pi * dow / 7.0)
    feat["month_sin"] = np.sin(2 * np.pi * (month - 1) / 12.0)
    feat["month_cos"] = np.cos(2 * np.pi * (month - 1) / 12.0)
    feat["doy_sin"] = np.sin(2 * np.pi * doy / 365.25)
    feat["doy_cos"] = np.cos(2 * np.pi * doy / 365.25)
    feat["is_weekend"] = (dow >= 5).astype(int)

    if freq == "1h":
        hours = idx.hour.to_numpy()
        feat["hour"] = hours
        feat["hour_sin"] = np.sin(2 * np.pi * hours / 24.0)
        feat["hour_cos"] = np.cos(2 * np.pi * hours / 24.0)
        feat["shift_id"] = _assign_shift_id(pd.Series(hours), active_start_hour, active_end_hour)
        feat["is_active_shift"] = (feat["shift_id"] > 0).astype(int)
        feat["is_idle_window"] = ((feat["is_active_shift"] == 0) | (feat["is_weekend"] == 1)).astype(int)

        lags = [1, 2, 3, 24]
        roll_windows = [3, 24]
    else:
        feat["hour"] = 12
        feat["hour_sin"] = 0.0
        feat["hour_cos"] = 1.0
        feat["shift_id"] = np.where(feat["is_weekend"] == 1, 0, 1)
        feat["is_active_shift"] = (feat["is_weekend"] == 0).astype(int)
        feat["is_idle_window"] = feat["is_weekend"]

        lags = [1, 2, 3, 7]
        roll_windows = [3, 7]

    # Causal lag features of target
    target = feat["Usage_kWh"]
    for lag in lags:
        feat[f"lag_{lag}"] = target.shift(lag)

    # Causal rolling statistics (shifted by 1 step so current target isn't leaked)
    shifted_target = target.shift(1)
    for win in roll_windows:
        feat[f"rolling_mean_{win}"] = shifted_target.rolling(window=win, min_periods=1).mean()
        feat[f"rolling_std_{win}"] = shifted_target.rolling(window=win, min_periods=1).std().fillna(0.0)
        feat[f"rolling_max_{win}"] = shifted_target.rolling(window=win, min_periods=1).max()

    # Causal lagged electrical & load features
    feat["lag_reactive_power_1"] = feat["Lagging_Current_Reactive.Power_kVarh"].shift(1)
    feat["lag_power_factor_1"] = feat["Lagging_Current_Power_Factor"].shift(1)
    feat["load_type_code"] = feat["Load_Type"].map(LOAD_TYPE_MAP).fillna(1).astype(int)
    feat["lag_load_type_1"] = feat["load_type_code"].shift(1)

    feat = feat.dropna().copy()
    return feat


def get_feature_columns(df: pd.DataFrame, freq: str = "1h") -> list[str]:
    """Return ordered list of causal predictor column names for forecasting."""
    excluded = {
        "Usage_kWh",
        "Lagging_Current_Reactive.Power_kVarh",
        "Leading_Current_Reactive_Power_kVarh",
        "CO2(tCO2)",
        "Lagging_Current_Power_Factor",
        "Leading_Current_Power_Factor",
        "WeekStatus",
        "Day_of_week",
        "Load_Type",
        "load_type_code",
    }
    cols = [c for c in df.columns if c not in excluded]
    if freq == "1D":
        cols = [c for c in cols if c not in {"hour", "hour_sin", "hour_cos"}]
    return cols


def chronological_split(
    df: pd.DataFrame,
    train_ratio: float = 0.8,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Perform strict chronological train/test split without shuffling."""
    if not 0.5 <= train_ratio < 0.98:
        raise ValueError("train_ratio must be between 0.5 and 0.98")
    split_idx = int(len(df) * train_ratio)
    split_idx = max(1, min(split_idx, len(df) - 1))
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()
    return train_df, test_df
