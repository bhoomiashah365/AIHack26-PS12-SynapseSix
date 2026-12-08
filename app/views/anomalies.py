"""Page 3: Waste & Alerts (Where Electricity Is Being Wasted)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.app_layer.service import PipelineResult

from .theme import LIGHT_PALETTE, apply_light_plotly, render_explainer_banner, render_kpi_card, t


def _friendly_reason_and_check(anomaly_type: str, top_driver: str, is_idle: bool) -> tuple[str, str]:
    """Convert detector outputs into translated plain-English reason and check tip."""
    if anomaly_type == "Idle-Time Waste" or is_idle:
        return t("anm_reason_idle"), t("anm_check_idle")

    driver_lower = top_driver.lower()
    if "reactive" in driver_lower or "power factor" in driver_lower:
        return t("anm_reason_motor"), t("anm_check_motor")
    return t("anm_reason_surge"), t("anm_check_surge")


def render_anomalies_page(result: PipelineResult) -> None:
    """Render Page 3: Plain-English waste warnings, top 5 recent problems, and optional chart."""
    anm = result.anomaly_result

    st.markdown(t("anm_title"))

    render_explainer_banner(t("anm_banner_title"), t("anm_banner_body"))

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_kpi_card(
            t("anm_kpi_spikes_lbl"),
            t("ov_kpi_waste_val", count=anm.spike_count),
            t("anm_kpi_spikes_sub"),
            accent="red",
        )
    with c2:
        render_kpi_card(
            t("anm_kpi_idle_lbl"),
            t("ov_kpi_waste_val", count=anm.idle_waste_count),
            t("anm_kpi_idle_sub"),
            accent="amber",
        )
    with c3:
        render_kpi_card(
            t("anm_kpi_rel_lbl"),
            f"{anm.precision_pct:.1f}%",
            t("anm_kpi_rel_sub"),
            accent="green",
        )

    st.markdown("")
    st.markdown(t("anm_recent_hdr"))

    anomalies_df = anm.anomalies_df.copy()
    if len(anomalies_df) == 0:
        st.success(t("anm_no_alerts"))
    else:
        filter_codes = ["all", "spikes", "idle"]
        filter_labels = {
            "all": t("anm_f_all"),
            "spikes": t("anm_f_spikes"),
            "idle": t("anm_f_idle"),
        }
        filter_choice = st.radio(
            t("anm_filter_lbl"),
            options=filter_codes,
            format_func=lambda c: filter_labels[c],
            horizontal=True,
        )
        if filter_choice == "spikes":
            anomalies_df = anomalies_df[anomalies_df["anomaly_type"] == "Consumption Spike"]
        elif filter_choice == "idle":
            anomalies_df = anomalies_df[anomalies_df["anomaly_type"] == "Idle-Time Waste"]

        recent_top5 = anomalies_df.sort_values("timestamp", ascending=False).head(5)

        if len(recent_top5) == 0:
            st.info(t("anm_no_match"))
        else:
            for _, row in recent_top5.iterrows():
                ts = pd.Timestamp(row["timestamp"])
                day_str = ts.strftime("%A, %b %d at %I:%M %p").replace(" 0", " ")
                shift_note = t("anm_shift_off") if bool(row["is_idle_window"]) else t("anm_shift_on")

                actual_u = float(row["Usage_kWh"])
                base_u = max(float(row["baseline_kWh"]), 1.0)
                mult = actual_u / base_u

                is_idle = row["anomaly_type"] == "Idle-Time Waste"
                badge_color = "#D97706" if is_idle else "#DC2626"
                badge_bg = "#FFFBEB" if is_idle else "#FEF2F2"
                badge_label = t("anm_badge_idle") if is_idle else t("anm_badge_spike")

                what_wrong = t(
                    "anm_what_idle" if is_idle else "anm_what_spike",
                    actual=actual_u,
                    mult=mult,
                    base=base_u,
                )

                likely_reason, what_to_check = _friendly_reason_and_check(
                    str(row["anomaly_type"]),
                    str(row["top_driver"]),
                    bool(row["is_idle_window"]),
                )

                st.markdown(
                    f"""
                    <div class="section-banner" style="border-left: 5px solid {badge_color}; margin-bottom:12px;">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:8px;">
                            <span style="font-weight:700; font-size:0.98rem; color:#0F172A;">
                                {t("anm_when")} {day_str} — {shift_note}
                            </span>
                            <span style="background:{badge_bg}; color:{badge_color}; border:1px solid {badge_color}44;
                                         padding:3px 10px; border-radius:999px; font-size:0.78rem; font-weight:700;">
                                {badge_label}
                            </span>
                        </div>
                        <div style="font-size:0.92rem; line-height:1.65; color:#334155;">
                            <div><b>{t("anm_what")}</b> {what_wrong}</div>
                            <div><b>{t("anm_reason")}</b> {likely_reason}</div>
                            <div style="margin-top:6px; background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:8px 12px;">
                                <b>{t("anm_check")}</b> {what_to_check}
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with st.expander(t("anm_expander"), expanded=False):
        st.write(t("anm_chart_desc"))
        scored = anm.scored_df.tail(24 * 45)
        fig_anm = go.Figure()
        fig_anm.add_trace(
            go.Scatter(
                x=scored["timestamp"],
                y=scored["Usage_kWh"],
                name=t("anm_leg_normal"),
                mode="lines",
                line=dict(color=LIGHT_PALETTE["blue"], width=1.6),
            )
        )
        spikes_plot = scored[scored["anomaly_type"] == "Consumption Spike"]
        idle_plot = scored[scored["anomaly_type"] == "Idle-Time Waste"]

        if len(spikes_plot) > 0:
            fig_anm.add_trace(
                go.Scatter(
                    x=spikes_plot["timestamp"],
                    y=spikes_plot["Usage_kWh"],
                    name=t("anm_leg_spike"),
                    mode="markers",
                    marker=dict(color=LIGHT_PALETTE["red"], size=9, symbol="diamond"),
                )
            )
        if len(idle_plot) > 0:
            fig_anm.add_trace(
                go.Scatter(
                    x=idle_plot["timestamp"],
                    y=idle_plot["Usage_kWh"],
                    name=t("anm_leg_idle"),
                    mode="markers",
                    marker=dict(color=LIGHT_PALETTE["amber"], size=9, symbol="triangle-up"),
                )
            )

        apply_light_plotly(fig_anm, title=t("anm_chart_title"), height=370)
        fig_anm.update_xaxes(title_text=t("fc_x_time"))
        fig_anm.update_yaxes(title_text=t("fc_y_units"))
        st.plotly_chart(fig_anm)
