"""PS-12: SynapseSix Energy — Friendly Smart Factory Electricity Assistant."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import streamlit as st

# Ensure project root and app directory are on sys.path regardless of launch working directory
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
for _path in (str(PROJECT_ROOT), str(APP_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import src.pipeline.fetch_store as _fetch_store
if not hasattr(_fetch_store, "load_uploaded_judge_dataframe"):
    _fetch_store = importlib.reload(_fetch_store)
load_uploaded_judge_dataframe = _fetch_store.load_uploaded_judge_dataframe

import src.app_layer.service as _service_mod
if "data_source_mode" not in getattr(_service_mod.PipelineConfig, "__dataclass_fields__", {}):
    _service_mod = importlib.reload(_service_mod)
EnergyOptimizationService = _service_mod.EnergyOptimizationService
PipelineConfig = _service_mod.PipelineConfig
PipelineResult = _service_mod.PipelineResult

from src.pipeline.live_connector import (
    check_meter_api_health,
    pull_live_meter_reading,
    trigger_simulated_spike,
)
from i18n.translations import LANGUAGE_OPTIONS, t
from views.anomalies import render_anomalies_page
from views.forecast import render_forecast_page
from views.home import render_home_page
from views.optimization import render_optimization_page
from views.overview import render_overview_page
from views.reports import render_reports_page
from views.theme import inject_light_css

st.set_page_config(
    page_title="SynapseSix Energy | Smart Factory Electricity Helper",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_light_css()

NAV_ITEMS: list[tuple[str, str]] = [
    ("Home", "nav_home"),
    ("Overview", "nav_overview"),
    ("Forecast", "nav_forecast"),
    ("Anomalies", "nav_anomalies"),
    ("Optimisation", "nav_optimisation"),
    ("Reports", "nav_reports"),
]


@st.cache_data(show_spinner=False)
def _execute_cached_pipeline(
    granularity: str,
    use_prophet: bool,
    active_start_hour: int,
    active_end_hour: int,
    off_peak_rate_inr: float,
    normal_rate_inr: float,
    peak_rate_inr: float,
    peak_start: int,
    peak_end: int,
    contamination: float,
    plant_max_demand_kw: float,
    target_multiplier: float,
    data_source_mode: str,
    uploaded_file_bytes: bytes | None,
    uploaded_filename: str | None,
    run_nonce: int,
) -> PipelineResult:
    """Run the full PS-12 pipeline through the application service layer."""
    _ = run_nonce
    uploaded_df = None
    uploaded_meta = None
    if data_source_mode == "uploaded_file" and uploaded_file_bytes and uploaded_filename:
        uploaded_df, uploaded_meta = load_uploaded_judge_dataframe(uploaded_file_bytes, uploaded_filename)

    cfg = PipelineConfig(
        granularity=granularity,
        use_prophet=use_prophet,
        active_start_hour=active_start_hour,
        active_end_hour=active_end_hour,
        off_peak_rate_inr=off_peak_rate_inr,
        normal_rate_inr=normal_rate_inr,
        peak_rate_inr=peak_rate_inr,
        peak_start=peak_start,
        peak_end=peak_end,
        contamination=contamination,
        plant_max_demand_kw=plant_max_demand_kw,
        target_multiplier=target_multiplier,
        data_source_mode=data_source_mode,
    )
    service = EnergyOptimizationService()
    return service.run_pipeline(cfg, uploaded_df=uploaded_df, uploaded_meta=uploaded_meta)


def _render_top_navbar(current_page: str) -> None:
    """Render the clean white top navigation bar with language switcher across all pages."""
    with st.container():
        st.markdown('<div class="nav-shell" style="position:relative; z-index:10;">', unsafe_allow_html=True)
        nav_cols = st.columns([1.25, 0.78, 0.92, 1.08, 1.05, 1.08, 1.12, 1.18], gap="small")

        with nav_cols[0]:
            st.markdown(
                f'<div class="brand-pill" style="padding-top:6px;"><span class="brand-dot"></span>{t("brand_name")}</div>',
                unsafe_allow_html=True,
            )

        for idx, (page_key, label_key) in enumerate(NAV_ITEMS):
            with nav_cols[idx + 1]:
                is_active = current_page == page_key
                btn_type = "primary" if is_active else "secondary"
                if st.button(t(label_key), key=f"nav_{page_key}", type=btn_type, width="stretch"):
                    st.session_state["page"] = page_key
                    st.rerun()

        with nav_cols[7]:
            lang_keys = list(LANGUAGE_OPTIONS.keys())
            cur_lang = st.session_state.get("lang", "en")
            lang_idx = lang_keys.index(cur_lang) if cur_lang in lang_keys else 0
            chosen_lang = st.selectbox(
                "🌐 Language",
                options=lang_keys,
                index=lang_idx,
                format_func=lambda k: LANGUAGE_OPTIONS[k],
                key="lang_selector",
                label_visibility="collapsed",
            )
            if chosen_lang != cur_lang:
                st.session_state["lang"] = chosen_lang
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


def main() -> None:
    st.session_state.setdefault("lang", "en")
    if "page" not in st.session_state:
        st.session_state["page"] = "Home"
    if "run_nonce" not in st.session_state:
        st.session_state["run_nonce"] = 0

    with st.sidebar:
        st.markdown(t("sidebar_data_source_hdr"))
        ds_codes = ["live_api", "uploaded_file", "offline_demo"]
        ds_labels = {
            "live_api": t("ds_live_api"),
            "uploaded_file": t("ds_upload"),
            "offline_demo": t("ds_offline"),
        }
        selected_ds = st.selectbox(
            t("sidebar_data_source"),
            options=ds_codes,
            index=2,
            format_func=lambda c: ds_labels[c],
        )

        uploaded_bytes: bytes | None = None
        uploaded_name: str | None = None
        if selected_ds == "live_api":
            data_source_mode = "live_api"
            health = check_meter_api_health(timeout=0.8)
            if health.get("online"):
                st.success(t("api_online_msg", count=health.get("total_readings", 0)))
            else:
                st.warning(t("api_offline_msg"))

            if st.button(t("btn_pull_live"), key="btn_pull_live", width="stretch"):
                try:
                    live_resp = pull_live_meter_reading()
                    rd = live_resp.get("reading", {})
                    st.session_state["meter_demo_msg"] = (
                        f"Live reading pulled: {rd.get('date')} — {rd.get('Usage_kWh')} units"
                    )
                    st.session_state["run_nonce"] += 1
                except Exception as exc:
                    st.session_state["meter_demo_msg"] = f"Could not reach Smart-Meter API: {exc}"

            if st.button(t("btn_inject_spike"), key="btn_inject_spike", width="stretch"):
                try:
                    spike_resp = trigger_simulated_spike(mode="spike", multiplier=2.8)
                    rd = spike_resp.get("reading", {})
                    st.session_state["meter_demo_msg"] = (
                        f"Power spike injected: {rd.get('date')} — {rd.get('Usage_kWh')} units"
                    )
                    st.session_state["run_nonce"] += 1
                except Exception as exc:
                    st.session_state["meter_demo_msg"] = f"Could not inject spike (API offline): {exc}"

            if st.session_state.get("meter_demo_msg"):
                st.caption(st.session_state["meter_demo_msg"])

        elif selected_ds == "uploaded_file":
            data_source_mode = "uploaded_file"
            up_file = st.file_uploader(
                t("upload_label"),
                type=["csv", "xlsx", "xls"],
                help="Supports standard UCI Steel CSV or any CSV/Excel with timestamp and kWh columns.",
            )
            if up_file is not None:
                uploaded_bytes = up_file.getvalue()
                uploaded_name = up_file.name
            else:
                st.info(t("upload_hint"))
                data_source_mode = "offline_demo"
        else:
            data_source_mode = "offline_demo"

        st.markdown("---")
        st.markdown(t("sidebar_settings_hdr"))
        st.caption(t("sidebar_settings_cap"))

        gran_codes = ["1h", "1D"]
        gran_labels = {"1h": t("gran_hourly"), "1D": t("gran_daily")}
        granularity = st.selectbox(
            t("granularity_label"),
            options=gran_codes,
            index=0,
            format_func=lambda c: gran_labels[c],
        )

        st.markdown(t("rates_hdr"))
        off_peak_rate = float(
            st.number_input(t("rate_night"), min_value=1.0, max_value=25.0, value=5.20, step=0.20)
        )
        normal_rate = float(
            st.number_input(t("rate_day"), min_value=1.0, max_value=25.0, value=7.80, step=0.20)
        )
        peak_rate = float(
            st.number_input(t("rate_evening"), min_value=1.0, max_value=35.0, value=11.40, step=0.20)
        )

        st.markdown(t("hours_hdr"))
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            active_start_hour = int(st.number_input(t("shift_start"), min_value=0, max_value=23, value=6, step=1))
        with col_s2:
            active_end_hour = int(st.number_input(t("shift_end"), min_value=1, max_value=23, value=22, step=1))

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            peak_start = int(st.number_input(t("peak_start"), min_value=0, max_value=23, value=17, step=1))
        with col_p2:
            peak_end = int(st.number_input(t("peak_end"), min_value=1, max_value=23, value=22, step=1))

        st.markdown(t("limits_hdr"))
        plant_max_demand = float(
            st.slider(t("power_limit"), min_value=220, max_value=340, value=285, step=5)
        )
        target_pct = int(
            st.slider(t("prod_goal"), min_value=80, max_value=120, value=100, step=5)
        )
        contamination_pct = float(
            st.slider(t("alert_sens"), min_value=1.0, max_value=8.0, value=3.0, step=0.5)
        )

        if st.button(t("btn_update"), type="primary", width="stretch"):
            st.session_state["run_nonce"] += 1

    with st.spinner(t("spinner_updating")):
        try:
            result = _execute_cached_pipeline(
                granularity=granularity,
                use_prophet=False,
                active_start_hour=active_start_hour,
                active_end_hour=active_end_hour,
                off_peak_rate_inr=off_peak_rate,
                normal_rate_inr=normal_rate,
                peak_rate_inr=peak_rate,
                peak_start=peak_start,
                peak_end=peak_end,
                contamination=contamination_pct / 100.0,
                plant_max_demand_kw=plant_max_demand,
                target_multiplier=target_pct / 100.0,
                data_source_mode=data_source_mode,
                uploaded_file_bytes=uploaded_bytes,
                uploaded_filename=uploaded_name,
                run_nonce=st.session_state["run_nonce"],
            )
        except Exception as exc:
            st.error(f"Could not process the selected data source ({exc}). Falling back to offline demo data.")
            result = _execute_cached_pipeline(
                granularity=granularity,
                use_prophet=False,
                active_start_hour=active_start_hour,
                active_end_hour=active_end_hour,
                off_peak_rate_inr=off_peak_rate,
                normal_rate_inr=normal_rate,
                peak_rate_inr=peak_rate,
                peak_start=peak_start,
                peak_end=peak_end,
                contamination=contamination_pct / 100.0,
                plant_max_demand_kw=plant_max_demand,
                target_multiplier=target_pct / 100.0,
                data_source_mode="offline_demo",
                uploaded_file_bytes=None,
                uploaded_filename=None,
                run_nonce=st.session_state["run_nonce"],
            )

    with st.sidebar:
        st.markdown("---")
        timer_vals = result.stage_timings_s
        st.caption(t("updated_in", sec=timer_vals["total_s"]))

    current_page = st.session_state["page"]
    _render_top_navbar(current_page)

    if current_page == "Home":
        render_home_page(result)
    elif current_page == "Overview":
        render_overview_page(result)
    elif current_page == "Forecast":
        render_forecast_page(result)
    elif current_page == "Anomalies":
        render_anomalies_page(result)
    elif current_page == "Optimisation":
        render_optimization_page(result)
    elif current_page == "Reports":
        render_reports_page(result)


if __name__ == "__main__":
    main()
