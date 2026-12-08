"""Page 5: Download Reports (Save & Share Easy Summaries)."""

from __future__ import annotations

import streamlit as st

from src.app_layer.service import EnergyOptimizationService, PipelineResult

from .theme import render_explainer_banner, t


def render_reports_page(result: PipelineResult) -> None:
    """Render Page 5: Four clear, multilingual download cards for plant teams."""
    st.markdown(t("rep_title"))

    render_explainer_banner(t("rep_banner_title"), t("rep_banner_body"))

    summary_dict = EnergyOptimizationService.build_summary_report(result)

    sched_export = result.optimization_result.schedule_df[
        ["time_label", "rate_inr_per_kwh", "baseline_total_kW", "optimized_total_kW", "baseline_cost_inr", "optimized_cost_inr"]
    ].rename(
        columns={
            "time_label": "Hour of Day",
            "rate_inr_per_kwh": "Electricity Price (Rs/unit)",
            "baseline_total_kW": "Old Schedule Power (units/hr)",
            "optimized_total_kW": "New Smart Power (units/hr)",
            "baseline_cost_inr": "Old Bill (Rs/hr)",
            "optimized_cost_inr": "New Smart Bill (Rs/hr)",
        }
    )

    anm_raw = result.anomaly_result.anomalies_df
    if len(anm_raw) > 0:
        anm_export = anm_raw[["timestamp", "anomaly_type", "Usage_kWh", "baseline_kWh", "excess_kWh"]].rename(
            columns={
                "timestamp": "Date & Time",
                "anomaly_type": "Problem Type",
                "Usage_kWh": "Power Measured (units)",
                "baseline_kWh": "Normal Average (units)",
                "excess_kWh": "Extra Wasted (units)",
            }
        )
        anm_export["Problem Type"] = anm_export["Problem Type"].replace(
            {
                "Consumption Spike": "Sudden Power Jump",
                "Idle-Time Waste": "Machine Left Running Idle",
            }
        )
    else:
        anm_export = anm_raw

    fc_export = result.forecast_result.future_forecast[["timestamp", "forecast_kWh", "is_active_shift", "is_weekend"]].rename(
        columns={
            "timestamp": "Date & Time",
            "forecast_kWh": "Expected Electricity Needed (units)",
            "is_active_shift": "Factory Shift Open?",
            "is_weekend": "Weekend?",
        }
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(
            f"""
            <div class="section-banner">
                <h4 style="margin-top:0; margin-bottom:6px; color:#0F172A !important;">{t("rep_1_title")}</h4>
                <p style="margin-bottom:0; color:#475569; font-size:0.90rem;">{t("rep_1_desc")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.download_button(
            t("rep_1_btn"),
            data=EnergyOptimizationService.to_csv_bytes(sched_export),
            file_name="supervisor_daily_machine_timetable.csv",
            mime="text/csv",
            type="primary",
            width="stretch",
        )

        st.markdown("")
        st.markdown(
            f"""
            <div class="section-banner">
                <h4 style="margin-top:0; margin-bottom:6px; color:#0F172A !important;">{t("rep_3_title")}</h4>
                <p style="margin-bottom:0; color:#475569; font-size:0.90rem;">{t("rep_3_desc")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.download_button(
            t("rep_3_btn"),
            data=EnergyOptimizationService.to_csv_bytes(fc_export),
            file_name="upcoming_power_estimate.csv",
            mime="text/csv",
            width="stretch",
        )

    with col2:
        st.markdown(
            f"""
            <div class="section-banner">
                <h4 style="margin-top:0; margin-bottom:6px; color:#0F172A !important;">{t("rep_2_title")}</h4>
                <p style="margin-bottom:0; color:#475569; font-size:0.90rem;">{t("rep_2_desc")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.download_button(
            t("rep_2_btn"),
            data=EnergyOptimizationService.to_csv_bytes(anm_export),
            file_name="electricity_waste_warnings.csv",
            mime="text/csv",
            width="stretch",
        )

        st.markdown("")
        st.markdown(
            f"""
            <div class="section-banner">
                <h4 style="margin-top:0; margin-bottom:6px; color:#0F172A !important;">{t("rep_4_title")}</h4>
                <p style="margin-bottom:0; color:#475569; font-size:0.90rem;">{t("rep_4_desc")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.download_button(
            t("rep_4_btn"),
            data=EnergyOptimizationService.to_json_bytes(summary_dict),
            file_name="complete_monthly_savings_summary.json",
            mime="application/json",
            width="stretch",
        )

    with st.expander(t("rep_preview_exp"), expanded=False):
        t1, t2, t3 = st.tabs([t("rep_tab_1"), t("rep_tab_2"), t("rep_tab_3")])
        with t1:
            st.dataframe(sched_export, hide_index=True)
        with t2:
            st.dataframe(anm_export, hide_index=True)
        with t3:
            st.dataframe(fc_export, hide_index=True)
