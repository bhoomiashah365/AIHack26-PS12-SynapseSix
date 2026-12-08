"""Page 2: Power Forecast (How Much Electricity We Will Need)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.app_layer.service import PipelineResult

from .theme import LIGHT_PALETTE, apply_light_plotly, render_explainer_banner, render_kpi_card, t

FRIENDLY_DRIVER_NAMES = {
    "lag_1": "Power used 1 hour/day ago",
    "lag_2": "Power used 2 steps ago",
    "lag_3": "Power used 3 steps ago",
    "lag_24": "Power used same hour yesterday",
    "lag_7": "Power used same day last week",
    "rolling_mean_3": "Recent average power",
    "rolling_std_3": "Recent power swings",
    "rolling_max_3": "Recent highest power",
    "rolling_mean_24": "Yesterday's average power",
    "rolling_std_24": "Yesterday's power swings",
    "rolling_max_24": "Yesterday's highest power",
    "rolling_mean_7": "Last week's average power",
    "rolling_std_7": "Last week's power swings",
    "rolling_max_7": "Last week's highest power",
    "hour": "Time of day",
    "hour_sin": "Morning / evening cycle",
    "hour_cos": "Day / night cycle",
    "dow_sin": "Day of the week",
    "dow_cos": "Weekday vs. weekend",
    "month_sin": "Month of the year",
    "month_cos": "Season of the year",
    "doy_sin": "Yearly pattern",
    "doy_cos": "Seasonal shift",
    "is_weekend": "Weekend vs. workday",
    "shift_id": "Work shift schedule",
    "is_active_shift": "Factory shift open or closed",
    "is_idle_window": "Break / off-shift hours",
    "lag_reactive_power_1": "Previous motor wasted draw",
    "lag_power_factor_1": "Previous motor efficiency",
    "lag_load_type_1": "Previous workload level",
}


def _fmt_hour(hour: int) -> str:
    h = hour % 24
    suffix = "AM" if h < 12 else "PM"
    disp = h % 12
    if disp == 0:
        disp = 12
    return f"{disp}:00 {suffix}"


def _in_window(hour: int, start: int, end: int) -> bool:
    if start == end:
        return False
    if start < end:
        return start <= hour < end
    return hour >= start or hour < end


def render_forecast_page(result: PipelineResult) -> None:
    """Render Page 2: Simple forecast cards, plain-English daily breakdown, and optional graphs."""
    fc = result.forecast_result
    cfg = result.config
    preds = fc.test_predictions
    future = fc.future_forecast

    acc_pct = max(0.0, 100.0 - float(fc.mape_pct))
    is_hourly = fc.granularity == "1h"
    horizon_label = t("fc_horizon_24h") if is_hourly else t("fc_horizon_7d")

    total_expected = float(future["forecast_kWh"].sum())
    if is_hourly:
        usual_total = float(result.daily_df["Usage_kWh"].mean())
    else:
        usual_total = float(result.daily_df["Usage_kWh"].mean()) * len(future)

    diff_pct = ((total_expected - usual_total) / max(usual_total, 1.0)) * 100.0
    if diff_pct > 4.0:
        compare_text = t("fc_higher", usual=usual_total)
    elif diff_pct < -4.0:
        compare_text = t("fc_lower", usual=usual_total)
    else:
        compare_text = t("fc_same", usual=usual_total)

    peak_window = f"{_fmt_hour(cfg.peak_start)} – {_fmt_hour(cfg.peak_end)}"

    st.markdown(t("fc_title"))

    render_explainer_banner(t("fc_banner_title"), t("fc_banner_body"))

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_kpi_card(
            t("fc_kpi_need_lbl", horizon=horizon_label),
            t("fc_units_val", val=total_expected),
            compare_text,
            accent="blue",
        )
    with c2:
        render_kpi_card(
            t("fc_kpi_busy_lbl"),
            peak_window,
            t("fc_kpi_busy_sub", rate=cfg.peak_rate_inr),
            accent="red",
        )
    with c3:
        render_kpi_card(
            t("fc_kpi_acc_lbl"),
            t("fc_kpi_acc_val", acc=acc_pct),
            t("fc_kpi_acc_sub"),
            accent="green",
        )

    st.markdown("")
    st.markdown(t("fc_tbl_hdr"))
    st.caption(t("fc_tbl_cap"))

    hourly_profile = result.hourly_df.copy()
    hourly_profile["hr"] = hourly_profile.index.hour
    hr_means = hourly_profile.groupby("hr")["Usage_kWh"].mean()

    if is_hourly and len(future) == 24:
        fut_copy = future.copy()
        fut_copy["hr"] = pd.to_datetime(fut_copy["timestamp"]).dt.hour
        hr_map = fut_copy.groupby("hr")["forecast_kWh"].mean()
    else:
        scale = (total_expected / max(usual_total, 1.0)) if is_hourly else (total_expected / max(len(future) * usual_total / 7.0, 1.0))
        hr_map = hr_means * scale

    blocks = [
        (t("fc_blk_night"), [22, 23, 0, 1, 2, 3, 4, 5]),
        (t("fc_blk_morning"), [6, 7, 8, 9, 10, 11]),
        (t("fc_blk_afternoon"), [12, 13, 14, 15, 16]),
        (t("fc_blk_evening"), [17, 18, 19, 20, 21]),
    ]

    col_time = t("fc_col_time")
    col_rate = t("fc_col_rate")
    col_use = t("fc_col_use")
    col_advice = t("fc_col_advice")

    breakdown_rows = []
    for label, hrs in blocks:
        avg_units = float(hr_map.reindex(hrs).fillna(hr_means.reindex(hrs)).mean())
        total_block_units = avg_units * len(hrs)

        peak_overlap = sum(1 for h in hrs if _in_window(h, cfg.peak_start, cfg.peak_end))
        off_overlap = sum(1 for h in hrs if _in_window(h, cfg.off_peak_start, cfg.off_peak_end))

        if peak_overlap >= len(hrs) / 2:
            rate_str = t("fc_rate_peak", rate=cfg.peak_rate_inr)
            advice = t("fc_adv_peak")
        elif off_overlap >= len(hrs) / 2:
            rate_str = t("fc_rate_night", rate=cfg.off_peak_rate_inr)
            advice = t("fc_adv_night")
        else:
            rate_str = t("fc_rate_day", rate=cfg.normal_rate_inr)
            advice = t("fc_adv_day")

        breakdown_rows.append(
            {
                col_time: label,
                col_rate: rate_str,
                col_use: t("fc_exp_val", total=total_block_units, avg=avg_units),
                col_advice: advice,
            }
        )

    st.dataframe(pd.DataFrame(breakdown_rows), hide_index=True)

    with st.expander(t("fc_expander"), expanded=False):
        display_preds = preds.tail(240) if (is_hourly and len(preds) > 240) else preds

        fig_fc = go.Figure()
        fig_fc.add_trace(
            go.Scatter(
                x=display_preds["timestamp"],
                y=display_preds["actual_kWh"],
                name=t("fc_leg_actual"),
                mode="lines",
                line=dict(color=LIGHT_PALETTE["blue"], width=2.2),
            )
        )
        fig_fc.add_trace(
            go.Scatter(
                x=display_preds["timestamp"],
                y=display_preds["predicted_kWh"],
                name=t("fc_leg_est"),
                mode="lines",
                line=dict(color=LIGHT_PALETTE["amber"], width=2.0, dash="dot"),
            )
        )
        fig_fc.add_trace(
            go.Scatter(
                x=future["timestamp"],
                y=future["forecast_kWh"],
                name=t("fc_leg_exp", horizon=horizon_label),
                mode="lines+markers",
                line=dict(color=LIGHT_PALETTE["green"], width=2.6),
                marker=dict(size=6),
            )
        )
        apply_light_plotly(fig_fc, title=t("fc_chart1_title"), height=380)
        fig_fc.update_xaxes(title_text=t("fc_x_time"))
        fig_fc.update_yaxes(title_text=t("fc_y_units"))
        st.plotly_chart(fig_fc)

        imp_df = fc.feature_importance.head(8).copy()
        imp_df["plain_name"] = imp_df["feature"].map(
            lambda f: FRIENDLY_DRIVER_NAMES.get(f, f.replace("_", " ").title())
        )
        imp_plot = imp_df.iloc[::-1]
        fig_imp = go.Figure(
            go.Bar(
                x=imp_plot["importance_pct"],
                y=imp_plot["plain_name"],
                orientation="h",
                marker=dict(color=LIGHT_PALETTE["blue"]),
                text=[f"{v:.0f}%" for v in imp_plot["importance_pct"]],
                textposition="outside",
            )
        )
        apply_light_plotly(fig_imp, title=t("fc_chart2_title"), height=340)
        fig_imp.update_xaxes(
            title_text=t("fc_x_share"),
            range=[0, max(30.0, float(imp_plot["importance_pct"].max()) * 1.25)],
        )
        fig_imp.update_yaxes(title_text="")
        st.plotly_chart(fig_imp)
