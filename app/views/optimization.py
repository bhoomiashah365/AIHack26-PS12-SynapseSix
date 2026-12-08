"""Page 4: Smart Schedule (Run Machines at Cheaper Hours)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.app_layer.service import PipelineResult

from .theme import LIGHT_PALETTE, apply_light_plotly, render_explainer_banner, render_kpi_card, t


def _fmt_hour_short(hour: int) -> str:
    h = hour % 24
    suffix = "AM" if h < 12 else "PM"
    disp = h % 12
    if disp == 0:
        disp = 12
    return f"{disp} {suffix}"


def _hours_to_ranges(hours: list[int]) -> str:
    if not hours:
        return "Off"
    hrs = sorted(set(hours))
    ranges: list[tuple[int, int]] = []
    start = hrs[0]
    prev = hrs[0]
    for h in hrs[1:]:
        if h == prev + 1:
            prev = h
        else:
            ranges.append((start, prev + 1))
            start = h
            prev = h
    ranges.append((start, prev + 1))
    return ", ".join(f"{_fmt_hour_short(s)} – {_fmt_hour_short(e)}" for s, e in ranges)


def render_optimization_page(result: PipelineResult) -> None:
    """Render Page 4: Plain-English before-vs-after money box and machine move instructions."""
    opt = result.optimization_result
    sched = opt.schedule_df
    gantt = opt.gantt_df
    cfg = result.config

    st.markdown(t("opt_title"))

    render_explainer_banner(t("opt_banner_title"), t("opt_banner_body"))

    m1, m2, m3 = st.columns(3, gap="medium")
    with m1:
        render_kpi_card(
            t("opt_old_bill"),
            t("opt_old_val", val=opt.daily_baseline_cost_inr),
            t("opt_old_sub"),
            accent="red",
        )
    with m2:
        render_kpi_card(
            t("opt_new_bill"),
            t("opt_old_val", val=opt.daily_optimized_cost_inr),
            t("opt_new_sub"),
            accent="green",
        )
    with m3:
        render_kpi_card(
            t("opt_save_lbl"),
            t("opt_save_val", daily=opt.daily_savings_inr, monthly=opt.monthly_savings_inr),
            t("opt_save_sub"),
            accent="green",
        )

    st.markdown("")
    st.markdown(t("opt_moves_hdr"))
    st.caption(t("opt_moves_cap"))

    peak_window = f"{_fmt_hour_short(cfg.peak_start)} – {_fmt_hour_short(cfg.peak_end)}"
    night_window = f"{_fmt_hour_short(cfg.off_peak_start)} – {_fmt_hour_short(cfg.off_peak_end)}"
    peak_set = set(sched.loc[sched["period"] == "Peak", "hour"].tolist())
    night_set = set(sched.loc[sched["period"] == "Off-Peak", "hour"].tolist())

    col_machine = t("opt_col_machine")
    col_old = t("opt_col_old")
    col_new = t("opt_col_new")
    col_saved = t("opt_col_saved")
    col_reason = t("opt_col_reason")

    move_rows: list[dict[str, str]] = []
    for _, m_row in opt.machine_summary_df.iterrows():
        m_name = str(m_row["Machine"])
        base_hrs = sched.loc[sched[f"{m_name}_base_active"] == 1, "hour"].tolist()
        opt_hrs = sched.loc[sched[f"{m_name}_opt_active"] == 1, "hour"].tolist()

        old_timing = _hours_to_ranges(base_hrs)
        new_timing = _hours_to_ranges(opt_hrs)
        daily_save = float(m_row["Daily_Savings_INR"])
        monthly_save = daily_save * 30.0

        used_peak_before = any(h in peak_set for h in base_hrs)
        uses_night_now = any(h in night_set for h in opt_hrs)

        if m_name == "Base HVAC":
            reason = t("opt_reason_hvac")
        elif used_peak_before and uses_night_now:
            reason = t(
                "opt_reason_night",
                peak_win=peak_window,
                peak_rate=cfg.peak_rate_inr,
                night_win=night_window,
                night_rate=cfg.off_peak_rate_inr,
            )
        elif used_peak_before:
            reason = t(
                "opt_reason_day",
                peak_win=peak_window,
                peak_rate=cfg.peak_rate_inr,
                day_rate=cfg.normal_rate_inr,
            )
        else:
            reason = t("opt_reason_keep")

        move_rows.append(
            {
                col_machine: m_name,
                col_old: old_timing,
                col_new: new_timing,
                col_saved: f"₹{daily_save:,.0f}/day (₹{monthly_save:,.0f}/mo)",
                col_reason: reason,
            }
        )

    st.dataframe(pd.DataFrame(move_rows), hide_index=True)

    with st.expander(t("opt_expander"), expanded=False):
        st.write(t("opt_chart_desc"))
        if len(gantt) > 0:
            fig_gantt = px.timeline(
                gantt,
                x_start="start_dt",
                x_end="end_dt",
                y="machine",
                color="machine",
                color_discrete_map={
                    "Furnace": LIGHT_PALETTE["amber"],
                    "Rolling Mill": LIGHT_PALETTE["blue"],
                    "Annealing": LIGHT_PALETTE["green"],
                    "Base HVAC": LIGHT_PALETTE["violet"],
                },
            )
            base_day = gantt["start_dt"].min().normalize()
            if cfg.peak_start < cfg.peak_end:
                fig_gantt.add_vrect(
                    x0=base_day + pd.Timedelta(hours=cfg.peak_start),
                    x1=base_day + pd.Timedelta(hours=cfg.peak_end),
                    fillcolor="rgba(220, 38, 38, 0.10)",
                    line_width=1,
                    line_color="rgba(220, 38, 38, 0.4)",
                    annotation_text=t("opt_peak_annot"),
                    annotation_position="top left",
                )
            fig_gantt.update_yaxes(autorange="reversed", title_text="")
            fig_gantt.update_xaxes(tickformat="%I %p", title_text=t("ov_x_axis"))
            apply_light_plotly(fig_gantt, title=t("opt_gantt_title"), height=320)
            st.plotly_chart(fig_gantt)

        period_colors = {
            "Off-Peak": LIGHT_PALETTE["green"],
            "Normal": LIGHT_PALETTE["blue"],
            "Peak": LIGHT_PALETTE["red"],
        }
        bar_cols = [period_colors.get(p, LIGHT_PALETTE["amber"]) for p in opt.tariff_df["period"]]
        fig_tod = go.Figure(
            go.Bar(
                x=[_fmt_hour_short(int(h)) for h in opt.tariff_df["hour"]],
                y=opt.tariff_df["rate_inr_per_kwh"],
                marker_color=bar_cols,
                name=t("fc_col_rate"),
            )
        )
        apply_light_plotly(fig_tod, title=t("opt_rate_title"), height=320)
        fig_tod.update_xaxes(title_text=t("ov_x_axis"))
        fig_tod.update_yaxes(title_text=t("opt_y_price"))
        st.plotly_chart(fig_tod)
