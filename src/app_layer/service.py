"""Step 5: Unified Python application service layer for PS-12 pipeline."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from src.models.anomaly_detector import AnomalyDetectionResult, EnergyAnomalyDetector
from src.models.forecaster import EnergyForecaster, ForecastResult
from src.optimization.scheduler import OptimizationResult, optimize_production_schedule
from src.optimization.tariff import TariffConfig
from src.pipeline.features import engineer_features
from src.pipeline.fetch_store import fetch_or_generate_raw_data
from src.pipeline.live_connector import fetch_meter_history
from src.pipeline.preprocess import clean_and_resample, validate_and_prepare


@dataclass
class PipelineConfig:
    """User-configurable parameters for forecasting, anomaly detection, and MILP scheduling."""

    granularity: str = "1h"  # "1h" or "1D"
    use_prophet: bool = False
    active_start_hour: int = 6
    active_end_hour: int = 22
    off_peak_rate_inr: float = 5.20
    normal_rate_inr: float = 7.80
    peak_rate_inr: float = 11.40
    off_peak_start: int = 22
    off_peak_end: int = 6
    peak_start: int = 17
    peak_end: int = 22
    contamination: float = 0.03
    plant_max_demand_kw: float = 285.0
    target_multiplier: float = 1.0
    try_download_uci: bool = False
    data_source_mode: str = "offline_demo"  # "live_api", "uploaded_file", "offline_demo"
    api_history_limit: int = 15000


@dataclass
class PipelineResult:
    """End-to-end execution result returned to the Streamlit dashboard or CLI."""

    config: PipelineConfig
    data_meta: dict[str, Any]
    validation_report: dict[str, Any]
    hourly_df: pd.DataFrame
    daily_df: pd.DataFrame
    hourly_featured_df: pd.DataFrame
    daily_featured_df: pd.DataFrame
    forecast_result: ForecastResult
    anomaly_result: AnomalyDetectionResult
    optimization_result: OptimizationResult
    stage_timings_s: dict[str, float]
    kpis: dict[str, Any]


class EnergyOptimizationService:
    """Orchestrates data ingestion, LightGBM forecasting, Isolation Forest anomaly detection, and PuLP MILP."""

    def run_pipeline(
        self,
        config: PipelineConfig | None = None,
        uploaded_df: pd.DataFrame | None = None,
        uploaded_meta: dict[str, Any] | None = None,
    ) -> PipelineResult:
        """Execute all PS-12 stages and return unified results with execution timers."""
        cfg = config or PipelineConfig()
        t_total_start = time.perf_counter()

        # Stage 1A: Load from Judge upload, Live Smart-Meter API, or local/synthetic fallback
        t0 = time.perf_counter()
        if cfg.data_source_mode == "uploaded_file" and uploaded_df is not None:
            raw_df = uploaded_df.copy()
            data_meta = dict(uploaded_meta or {"source": "judge_upload", "rows": len(raw_df), "is_synthetic": False})
        elif cfg.data_source_mode == "live_api":
            raw_df, data_meta = fetch_meter_history(limit=cfg.api_history_limit)
        else:
            raw_df, data_meta = fetch_or_generate_raw_data(try_download=cfg.try_download_uci)
        ingest_s = time.perf_counter() - t0

        # Stage 1B & 1C: Validate, clean, resample (1h & 1D), and engineer features
        t1 = time.perf_counter()
        clean_15m, validation_report = validate_and_prepare(raw_df)
        resampled = clean_and_resample(clean_15m)
        hourly_df = resampled["1h"]
        daily_df = resampled["1D"]

        hourly_featured = engineer_features(
            hourly_df,
            freq="1h",
            active_start_hour=cfg.active_start_hour,
            active_end_hour=cfg.active_end_hour,
        )
        daily_featured = engineer_features(
            daily_df,
            freq="1D",
            active_start_hour=cfg.active_start_hour,
            active_end_hour=cfg.active_end_hour,
        )
        preprocess_s = time.perf_counter() - t1

        # Stage 2: LightGBM (and optional Prophet) forecasting
        t2 = time.perf_counter()
        target_featured = hourly_featured if cfg.granularity == "1h" else daily_featured
        forecaster = EnergyForecaster(
            granularity=cfg.granularity,
            use_prophet=cfg.use_prophet,
            active_start_hour=cfg.active_start_hour,
            active_end_hour=cfg.active_end_hour,
        )
        forecast_result = forecaster.fit_predict(target_featured, train_ratio=0.8)
        forecast_s = time.perf_counter() - t2

        # Stage 3: Isolation Forest + Idle-load anomaly detection & Z-score attribution
        t3 = time.perf_counter()
        detector = EnergyAnomalyDetector(contamination=cfg.contamination)
        anomaly_result = detector.fit_detect_and_evaluate(hourly_featured, train_ratio=0.8)
        anomaly_s = time.perf_counter() - t3

        # Stage 4: PuLP MILP 24h production schedule optimization
        t4 = time.perf_counter()
        tariff_cfg = TariffConfig(
            off_peak_rate_inr=cfg.off_peak_rate_inr,
            normal_rate_inr=cfg.normal_rate_inr,
            peak_rate_inr=cfg.peak_rate_inr,
            off_peak_start=cfg.off_peak_start,
            off_peak_end=cfg.off_peak_end,
            peak_start=cfg.peak_start,
            peak_end=cfg.peak_end,
        )
        optimization_result = optimize_production_schedule(
            tariff_config=tariff_cfg,
            plant_max_demand_kw=cfg.plant_max_demand_kw,
            target_multiplier=cfg.target_multiplier,
            active_start_hour=cfg.active_start_hour,
            active_end_hour=cfg.active_end_hour,
        )
        optimization_s = time.perf_counter() - t4

        total_s = time.perf_counter() - t_total_start

        stage_timings = {
            "ingest_s": round(ingest_s, 4),
            "preprocess_features_s": round(preprocess_s, 4),
            "forecast_s": round(forecast_s, 4),
            "anomaly_s": round(anomaly_s, 4),
            "optimization_s": round(optimization_s, 4),
            "total_s": round(total_s, 4),
        }

        kpis = {
            "mape_pct": forecast_result.mape_pct,
            "anomaly_precision_pct": anomaly_result.precision_pct,
            "monthly_savings_inr": optimization_result.monthly_savings_inr,
            "monthly_co2_saved_kg": optimization_result.monthly_co2_saved_kg,
            "cost_reduction_pct": optimization_result.cost_reduction_pct,
            "total_anomalies": anomaly_result.total_anomalies,
            "spike_anomalies": anomaly_result.spike_count,
            "idle_waste_anomalies": anomaly_result.idle_waste_count,
            "total_runtime_s": stage_timings["total_s"],
        }

        return PipelineResult(
            config=cfg,
            data_meta=data_meta,
            validation_report=validation_report,
            hourly_df=hourly_df,
            daily_df=daily_df,
            hourly_featured_df=hourly_featured,
            daily_featured_df=daily_featured,
            forecast_result=forecast_result,
            anomaly_result=anomaly_result,
            optimization_result=optimization_result,
            stage_timings_s=stage_timings,
            kpis=kpis,
        )

    @staticmethod
    def build_summary_report(result: PipelineResult) -> dict[str, Any]:
        """Build an executive JSON-serializable summary report across all pipeline stages."""
        return {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "project": "PS-12: Industrial Energy Optimisation & Anomaly Detection",
            "data_source": result.data_meta,
            "validation_report": result.validation_report,
            "configuration": asdict(result.config),
            "kpis": result.kpis,
            "forecast_metrics": {
                "granularity": result.forecast_result.granularity,
                "model_used": result.forecast_result.model_used,
                "mape_pct": result.forecast_result.mape_pct,
                "rmse": result.forecast_result.rmse,
                "mae": result.forecast_result.mae,
                "r2": result.forecast_result.r2,
                "train_rows": result.forecast_result.train_rows,
                "test_rows": result.forecast_result.test_rows,
            },
            "anomaly_metrics": {
                "total_points_evaluated": result.anomaly_result.total_points,
                "total_anomalies": result.anomaly_result.total_anomalies,
                "consumption_spikes": result.anomaly_result.spike_count,
                "idle_time_waste": result.anomaly_result.idle_waste_count,
                "estimated_excess_kwh": result.anomaly_result.estimated_waste_kwh,
                "validation_metrics": result.anomaly_result.validation_metrics,
            },
            "optimization_metrics": {
                "solver_status": result.optimization_result.solver_status,
                "targets_met": result.optimization_result.targets_met,
                "daily_baseline_cost_inr": result.optimization_result.daily_baseline_cost_inr,
                "daily_optimized_cost_inr": result.optimization_result.daily_optimized_cost_inr,
                "daily_savings_inr": result.optimization_result.daily_savings_inr,
                "monthly_savings_inr": result.optimization_result.monthly_savings_inr,
                "cost_reduction_pct": result.optimization_result.cost_reduction_pct,
                "daily_co2_saved_kg": result.optimization_result.daily_co2_saved_kg,
                "monthly_co2_saved_kg": result.optimization_result.monthly_co2_saved_kg,
                "peak_load_baseline_kw": result.optimization_result.peak_load_baseline_kw,
                "peak_load_optimized_kw": result.optimization_result.peak_load_optimized_kw,
            },
            "stage_timings_s": result.stage_timings_s,
        }

    @staticmethod
    def to_csv_bytes(df: pd.DataFrame) -> bytes:
        """Serialize a DataFrame to UTF-8 CSV bytes for Streamlit download."""
        return df.to_csv(index=False).encode("utf-8")

    @staticmethod
    def to_json_bytes(payload: Any) -> bytes:
        """Serialize a dict or DataFrame to formatted UTF-8 JSON bytes."""
        if isinstance(payload, pd.DataFrame):
            return payload.to_json(orient="records", date_format="iso", indent=2).encode("utf-8")
        return json.dumps(payload, indent=2, default=str).encode("utf-8")
