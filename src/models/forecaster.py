"""Step 2: CPU-efficient LightGBM (and optional Prophet) energy forecaster."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.pipeline.features import _assign_shift_id, chronological_split, get_feature_columns

try:
    from prophet import Prophet  # type: ignore

    PROPHET_AVAILABLE = True
except Exception:
    Prophet = None
    PROPHET_AVAILABLE = False


@dataclass
class ForecastResult:
    """Structured output of energy forecasting model training & inference."""

    granularity: str
    model_used: str
    mape_pct: float
    rmse: float
    mae: float
    r2: float
    train_rows: int
    test_rows: int
    execution_time_s: float
    test_predictions: pd.DataFrame
    future_forecast: pd.DataFrame
    feature_importance: pd.DataFrame
    prophet_requested_but_missing: bool = False


def compute_mape(y_true: np.ndarray, y_pred: np.ndarray, min_denom: float = 1.0) -> float:
    """Compute Mean Absolute Percentage Error (%) safely."""
    y_true_arr = np.asarray(y_true, dtype=float)
    y_pred_arr = np.asarray(y_pred, dtype=float)
    denom = np.maximum(np.abs(y_true_arr), min_denom)
    return float(np.mean(np.abs(y_true_arr - y_pred_arr) / denom) * 100.0)


class EnergyForecaster:
    """Fast CPU LightGBM forecaster (with optional Prophet blend) for Usage_kWh."""

    def __init__(
        self,
        granularity: str = "1h",
        use_prophet: bool = False,
        active_start_hour: int = 6,
        active_end_hour: int = 22,
        random_state: int = 42,
    ) -> None:
        if granularity not in {"1h", "1D"}:
            raise ValueError("granularity must be '1h' or '1D'")
        self.granularity = granularity
        self.use_prophet = use_prophet
        self.active_start_hour = active_start_hour
        self.active_end_hour = active_end_hour
        self.random_state = random_state

        n_estimators = 220 if granularity == "1h" else 140
        max_depth = 6 if granularity == "1h" else 4
        num_leaves = 31 if granularity == "1h" else 15

        self.model = LGBMRegressor(
            n_estimators=n_estimators,
            learning_rate=0.05,
            max_depth=max_depth,
            num_leaves=num_leaves,
            min_child_samples=10 if granularity == "1h" else 5,
            subsample=0.9,
            colsample_bytree=0.9,
            n_jobs=-1,
            random_state=random_state,
            verbose=-1,
        )
        self.feature_cols: list[str] = []

    def fit_predict(
        self,
        featured_df: pd.DataFrame,
        train_ratio: float = 0.8,
        horizon_steps: int | None = None,
    ) -> ForecastResult:
        """Train on chronological 80% split, evaluate on 20% test, and forecast future steps."""
        t0 = time.perf_counter()

        self.feature_cols = get_feature_columns(featured_df, freq=self.granularity)
        train_df, test_df = chronological_split(featured_df, train_ratio=train_ratio)

        x_train = train_df[self.feature_cols]
        y_train = train_df["Usage_kWh"].to_numpy(dtype=float)
        x_test = test_df[self.feature_cols]
        y_test = test_df["Usage_kWh"].to_numpy(dtype=float)

        self.model.fit(x_train, y_train)
        y_pred = np.clip(self.model.predict(x_test), 0.0, None)

        model_used = "LightGBM"
        prophet_missing = False

        if self.use_prophet:
            if PROPHET_AVAILABLE and Prophet is not None:
                prophet_pred = self._fit_predict_prophet(train_df, test_df)
                if prophet_pred is not None:
                    y_pred = np.clip(0.75 * y_pred + 0.25 * prophet_pred, 0.0, None)
                    model_used = "LightGBM + Prophet"
            else:
                prophet_missing = True

        mape = compute_mape(y_test, y_pred)
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
        mae = float(mean_absolute_error(y_test, y_pred))
        r2 = float(r2_score(y_test, y_pred)) if len(y_test) > 1 else 0.0

        test_predictions = pd.DataFrame(
            {
                "timestamp": test_df.index,
                "actual_kWh": np.round(y_test, 2),
                "predicted_kWh": np.round(y_pred, 2),
                "residual_kWh": np.round(y_test - y_pred, 2),
                "abs_pct_error": np.round(
                    np.abs(y_test - y_pred) / np.maximum(np.abs(y_test), 1.0) * 100.0, 2
                ),
            }
        )

        # Feature importance
        raw_imp = np.asarray(self.model.feature_importances_, dtype=float)
        total_imp = raw_imp.sum() if raw_imp.sum() > 0 else 1.0
        feat_imp = (
            pd.DataFrame(
                {
                    "feature": self.feature_cols,
                    "importance": raw_imp,
                    "importance_pct": np.round(raw_imp / total_imp * 100.0, 2),
                }
            )
            .sort_values("importance", ascending=False)
            .reset_index(drop=True)
        )

        # Multi-step recursive future forecast
        if horizon_steps is None:
            horizon_steps = 24 if self.granularity == "1h" else 7
        future_df = self._recursive_forecast(featured_df, steps=horizon_steps)

        elapsed = time.perf_counter() - t0

        return ForecastResult(
            granularity=self.granularity,
            model_used=model_used,
            mape_pct=round(mape, 2),
            rmse=round(rmse, 2),
            mae=round(mae, 2),
            r2=round(r2, 4),
            train_rows=len(train_df),
            test_rows=len(test_df),
            execution_time_s=round(elapsed, 4),
            test_predictions=test_predictions,
            future_forecast=future_df,
            feature_importance=feat_imp,
            prophet_requested_but_missing=prophet_missing,
        )

    def _fit_predict_prophet(
        self, train_df: pd.DataFrame, test_df: pd.DataFrame
    ) -> np.ndarray | None:
        """Optional Prophet baseline forecast on CPU."""
        try:
            p_train = pd.DataFrame({"ds": train_df.index, "y": train_df["Usage_kWh"].values})
            m = Prophet(daily_seasonality=(self.granularity == "1h"), weekly_seasonality=True)
            m.fit(p_train)
            future = pd.DataFrame({"ds": test_df.index})
            fc = m.predict(future)
            return np.asarray(fc["yhat"].values, dtype=float)
        except Exception:
            return None

    def _recursive_forecast(self, history_df: pd.DataFrame, steps: int) -> pd.DataFrame:
        """Generate recursive multi-step future Usage_kWh predictions."""
        hist_usage = list(history_df["Usage_kWh"].astype(float).iloc[-48:].values)
        last_ts = history_df.index[-1]
        step_delta = pd.Timedelta(hours=1) if self.granularity == "1h" else pd.Timedelta(days=1)

        last_reactive = float(history_df["Lagging_Current_Reactive.Power_kVarh"].iloc[-1])
        last_pf = float(history_df["Lagging_Current_Power_Factor"].iloc[-1])
        last_load_code = int(history_df["load_type_code"].iloc[-1])

        rows: list[dict[str, Any]] = []
        for step in range(1, steps + 1):
            ts = last_ts + step * step_delta
            dow = ts.day_of_week
            month = ts.month
            doy = ts.day_of_year
            is_weekend = int(dow >= 5)

            if self.granularity == "1h":
                hour = ts.hour
                shift_id = int(
                    _assign_shift_id(pd.Series([hour]), self.active_start_hour, self.active_end_hour)[0]
                )
                is_active_shift = int(shift_id > 0)
                is_idle_window = int((is_active_shift == 0) or (is_weekend == 1))
                lags_map = {
                    "lag_1": hist_usage[-1],
                    "lag_2": hist_usage[-2] if len(hist_usage) >= 2 else hist_usage[-1],
                    "lag_3": hist_usage[-3] if len(hist_usage) >= 3 else hist_usage[-1],
                    "lag_24": hist_usage[-24] if len(hist_usage) >= 24 else hist_usage[-1],
                }
                w_long = 24
            else:
                hour = 12
                shift_id = 0 if is_weekend else 1
                is_active_shift = int(is_weekend == 0)
                is_idle_window = is_weekend
                lags_map = {
                    "lag_1": hist_usage[-1],
                    "lag_2": hist_usage[-2] if len(hist_usage) >= 2 else hist_usage[-1],
                    "lag_3": hist_usage[-3] if len(hist_usage) >= 3 else hist_usage[-1],
                    "lag_7": hist_usage[-7] if len(hist_usage) >= 7 else hist_usage[-1],
                }
                w_long = 7

            w3 = hist_usage[-3:]
            w_l = hist_usage[-w_long:]

            feat_row: dict[str, Any] = {
                "dow_sin": np.sin(2 * np.pi * dow / 7.0),
                "dow_cos": np.cos(2 * np.pi * dow / 7.0),
                "month_sin": np.sin(2 * np.pi * (month - 1) / 12.0),
                "month_cos": np.cos(2 * np.pi * (month - 1) / 12.0),
                "doy_sin": np.sin(2 * np.pi * doy / 365.25),
                "doy_cos": np.cos(2 * np.pi * doy / 365.25),
                "is_weekend": is_weekend,
                "hour": hour,
                "hour_sin": np.sin(2 * np.pi * hour / 24.0),
                "hour_cos": np.cos(2 * np.pi * hour / 24.0),
                "shift_id": shift_id,
                "is_active_shift": is_active_shift,
                "is_idle_window": is_idle_window,
                **lags_map,
                "rolling_mean_3": float(np.mean(w3)),
                "rolling_std_3": float(np.std(w3, ddof=1)) if len(w3) > 1 else 0.0,
                "rolling_max_3": float(np.max(w3)),
                f"rolling_mean_{w_long}": float(np.mean(w_l)),
                f"rolling_std_{w_long}": float(np.std(w_l, ddof=1)) if len(w_l) > 1 else 0.0,
                f"rolling_max_{w_long}": float(np.max(w_l)),
                "lag_reactive_power_1": last_reactive,
                "lag_power_factor_1": last_pf,
                "lag_load_type_1": last_load_code,
            }

            x_step = pd.DataFrame([[feat_row[c] for c in self.feature_cols]], columns=self.feature_cols)
            pred_val = float(np.clip(self.model.predict(x_step)[0], 0.0, None))
            hist_usage.append(pred_val)

            rows.append(
                {
                    "timestamp": ts,
                    "forecast_kWh": round(pred_val, 2),
                    "is_active_shift": bool(is_active_shift),
                    "is_weekend": bool(is_weekend),
                }
            )

        return pd.DataFrame(rows)
