"""Page 1: Today's Factory Power Summary (Plain-English & Multilingual Overview)."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.app_layer.service import PipelineResult

from .theme import LIGHT_PALETTE, apply_light_plotly, render_explainer_banner, render_kpi_card, t


def _fmt_hour(hour: int) -> str:
    """Format 0-23 hour into friendly 12-hour clock like '6:00 AM'."""
    h = hour % 24
    suffix = "AM" if h < 12 else "PM"
    disp = h % 12
    if disp == 0:
        disp = 12
    return f"{disp}:00 {suffix}"


def render_overview_page(result: PipelineResult) -> None:
    """Render Page 1: Simple factory electricity summary and daily action checklist."""
    kpis = result.kpis
    opt = result.optimization_result
    anm = result.anomaly_result
    cfg = result.config

    st.markdown(t("ov_title"))

    render_explainer_banner(t("ov_banner_title"), t("ov_banner_body"))

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_kpi_card(
            t("ov_kpi_savings_lbl"),
            f"₹{kpis['monthly_savings_inr']:,.0f}",
            t("ov_kpi_savings_sub"),
            accent="green",
        )
    with c2:
        render_kpi_card(
            t("ov_kpi_waste_lbl"),
            t("ov_kpi_waste_val", count=anm.total_anomalies),
            t("ov_kpi_waste_sub"),
            accent="red",
        )
    with c3:
        render_kpi_card(
            t("ov_kpi_co2_lbl"),
            f"{kpis['monthly_co2_saved_kg']:,.0f} kg",
            t("ov_kpi_co2_sub"),
            accent="green",
        )

    st.markdown("")

    ms_df = opt.machine_summary_df.sort_values("Daily_Savings_INR", ascending=False)
    best_machine = str(ms_df.iloc[0]["Machine"]) if len(ms_df) > 0 else "Furnace"
    best_daily_save = float(ms_df.iloc[0]["Daily_Savings_INR"]) if len(ms_df) > 0 else opt.daily_savings_inr
    best_monthly_save = best_daily_save * 30.0

    peak_window = f"{_fmt_hour(cfg.peak_start)} – {_fmt_hour(cfg.peak_end)}"
    night_window = f"{_fmt_hour(cfg.off_peak_start)} – {_fmt_hour(cfg.off_peak_end)}"

    if anm.total_anomalies > 0:
        maint_line = t("ov_action_3_alerts", spikes=anm.spike_count, idle=anm.idle_waste_count)
    else:
        maint_line = t("ov_action_3_ok")

    action_1 = t(
        "ov_action_1",
        peak_win=peak_window,
        peak_rate=cfg.peak_rate_inr,
        night_rate=cfg.off_peak_rate_inr,
        night_win=night_window,
    )
    action_2 = t(
        "ov_action_2",
        machine=best_machine,
        daily=best_daily_save,
        monthly=best_monthly_save,
    )

    st.markdown(
        f"""
        <div class="section-banner" style="border-left: 5px solid #059669; line-height: 1.75;">
            <h4 style="margin-top:0; margin-bottom:10px; color:#065F46 !important;">{t("ov_action_hdr")}</h4>
            <ul style="margin-bottom:0; padding-left:20px; color:#1E293B; font-size:0.96rem;">
                <li style="margin-bottom:8px;">{action_1}</li>
                <li style="margin-bottom:8px;">{action_2}</li>
                <li>{maint_line}</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(t("ov_expander"), expanded=False):
        st.write(t("ov_chart_desc", daily=opt.daily_savings_inr))
        sched = opt.schedule_df
        fig_load = go.Figure()

        for _, row in sched.iterrows():
            h = int(row["hour"])
            period = row["period"]
            if period == "Peak":
                fig_load.add_vrect(
                    x0=h - 0.5,
                    x1=h + 0.5,
                    fillcolor="rgba(220, 38, 38, 0.08)",
                    line_width=0,
                )
            elif period == "Off-Peak":
                fig_load.add_vrect(
                    x0=h - 0.5,
                    x1=h + 0.5,
                    fillcolor="rgba(5, 150, 105, 0.07)",
                    line_width=0,
                )

        fig_load.add_trace(
            go.Scatter(
                x=sched["hour"],
                y=sched["baseline_total_kW"],
                name=t("ov_leg_old"),
                mode="lines+markers",
                line=dict(color=LIGHT_PALETTE["red"], width=2.5, dash="dash"),
                marker=dict(size=6),
            )
        )
        fig_load.add_trace(
            go.Scatter(
                x=sched["hour"],
                y=sched["optimized_total_kW"],
                name=t("ov_leg_new"),
                mode="lines+markers",
                fill="tozeroy",
                fillcolor="rgba(5, 150, 105, 0.14)",
                line=dict(color=LIGHT_PALETTE["green"], width=3),
                marker=dict(size=7),
            )
        )

        apply_light_plotly(fig_load, title=t("ov_chart_title"), height=380)
        fig_load.update_xaxes(
            title_text=t("ov_x_axis"),
            tickmode="array",
            tickvals=list(range(0, 24, 2)),
            ticktext=[_fmt_hour(h) for h in range(0, 24, 2)],
        )
        fig_load.update_yaxes(title_text=t("ov_y_axis"))
        st.plotly_chart(fig_load)
