"""End-to-end smoke tests for PS-12 Industrial Energy Optimisation & Anomaly Detection."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def test_imports() -> None:
    """Verify all pipeline, model, optimization, API, service, and dashboard modules import cleanly."""
    import app.views.anomalies  # noqa: F401
    import app.views.forecast  # noqa: F401
    import app.views.home  # noqa: F401
    import app.views.optimization  # noqa: F401
    import app.views.overview  # noqa: F401
    import app.views.reports  # noqa: F401
    import app.views.theme  # noqa: F401
    import src.api.meter_server  # noqa: F401
    from src.app_layer import EnergyOptimizationService, PipelineConfig  # noqa: F401
    from src.models import EnergyAnomalyDetector, EnergyForecaster  # noqa: F401
    from src.optimization import TariffConfig, optimize_production_schedule  # noqa: F401
    from src.pipeline import clean_and_resample, engineer_features, fetch_or_generate_raw_data, validate_and_prepare  # noqa: F401


def test_end_to_end_pipeline_hourly_and_daily() -> None:
    """Run full pipeline for 1h and 1D and validate SLAs, metrics, explanations, and exports."""
    from src.app_layer import EnergyOptimizationService, PipelineConfig

    service = EnergyOptimizationService()

    # Hourly run
    res_1h = service.run_pipeline(PipelineConfig(granularity="1h"))
    assert res_1h.validation_report["schema_valid"] is True
    assert Path(res_1h.data_meta["path"]).exists()
    assert res_1h.forecast_result.execution_time_s < 15.0
    assert res_1h.stage_timings_s["total_s"] < 15.0
    assert res_1h.forecast_result.mape_pct >= 0.0
    assert len(res_1h.forecast_result.future_forecast) == 24
    assert len(res_1h.forecast_result.feature_importance) > 5

    # Anomaly detection checks
    anm = res_1h.anomaly_result
    assert anm.total_anomalies > 0
    assert anm.spike_count > 0
    assert anm.idle_waste_count > 0
    assert 0.0 <= anm.precision_pct <= 100.0
    assert anm.precision_pct >= 70.0
    first_id = anm.anomalies_df["anomaly_id"].iloc[0]
    first_exp = anm.explanations_df[anm.explanations_df["anomaly_id"] == first_id]
    assert len(first_exp) == 6
    assert abs(float(first_exp["contribution_pct"].sum()) - 100.0) < 0.25

    # Optimization checks
    opt = res_1h.optimization_result
    assert opt.solver_status == "Optimal"
    assert opt.targets_met is True
    assert opt.daily_savings_inr > 0.0
    assert opt.monthly_savings_inr > 0.0
    assert opt.monthly_co2_saved_kg > 0.0
    assert len(opt.schedule_df) == 24

    # Export checks
    summary = service.build_summary_report(res_1h)
    parsed = json.loads(service.to_json_bytes(summary).decode("utf-8"))
    assert parsed["kpis"]["mape_pct"] == res_1h.kpis["mape_pct"]
    assert len(service.to_csv_bytes(opt.schedule_df)) > 100

    # Daily run
    res_1d = service.run_pipeline(PipelineConfig(granularity="1D"))
    assert res_1d.forecast_result.granularity == "1D"
    assert res_1d.forecast_result.execution_time_s < 15.0
    assert len(res_1d.forecast_result.future_forecast) == 7
