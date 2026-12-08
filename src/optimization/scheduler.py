"""Step 4: Steel-plant 24-hour production schedule MILP optimizer using PuLP."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import pulp

from src.optimization.tariff import TariffConfig, build_24h_tariff_table


@dataclass(frozen=True)
class MachineSpec:
    """Operating specification for a steel-plant machine or subsystem."""

    name: str
    rated_kw: float
    standby_kw_baseline: float
    standby_kw_optimized: float
    output_tonnes_per_hr: float
    daily_target_tonnes: float
    min_hours: int
    max_hours: int
    allowed_hours: tuple[int, ...]
    baseline_hours: tuple[int, ...]
    startup_penalty_inr: float = 20.0


DEFAULT_MACHINES: list[MachineSpec] = [
    MachineSpec(
        name="Furnace",
        rated_kw=140.0,
        standby_kw_baseline=18.0,
        standby_kw_optimized=3.0,
        output_tonnes_per_hr=4.5,
        daily_target_tonnes=45.0,  # >= 10 hours/day
        min_hours=10,
        max_hours=14,
        allowed_hours=tuple(h for h in range(24) if h != 5),  # 05:00 daily electrode check
        baseline_hours=(8, 9, 10, 11, 12, 13, 14, 17, 18, 19),
        startup_penalty_inr=35.0,
    ),
    MachineSpec(
        name="Rolling Mill",
        rated_kw=95.0,
        standby_kw_baseline=12.0,
        standby_kw_optimized=2.0,
        output_tonnes_per_hr=5.0,
        daily_target_tonnes=45.0,  # >= 9 hours/day
        min_hours=9,
        max_hours=13,
        allowed_hours=tuple(range(6, 23)),  # Active daytime + evening shift window
        baseline_hours=(9, 10, 11, 12, 14, 15, 16, 17, 18),
        startup_penalty_inr=25.0,
    ),
    MachineSpec(
        name="Annealing",
        rated_kw=65.0,
        standby_kw_baseline=10.0,
        standby_kw_optimized=2.0,
        output_tonnes_per_hr=4.0,
        daily_target_tonnes=36.0,  # >= 9 hours/day
        min_hours=9,
        max_hours=14,
        allowed_hours=tuple(h for h in range(24) if h != 4),
        baseline_hours=(11, 12, 13, 14, 15, 16, 17, 18, 19),
        startup_penalty_inr=20.0,
    ),
    MachineSpec(
        name="Base HVAC",
        rated_kw=28.0,
        standby_kw_baseline=22.0,  # Unoptimized: runs high even when plant is idle
        standby_kw_optimized=10.0,  # Optimized eco-setback mode during off-production hours
        output_tonnes_per_hr=0.0,
        daily_target_tonnes=0.0,
        min_hours=10,
        max_hours=24,
        allowed_hours=tuple(range(24)),
        baseline_hours=tuple(range(6, 22)),
        startup_penalty_inr=2.0,
    ),
]


@dataclass
class OptimizationResult:
    """Complete MILP schedule optimization outputs, Gantt blocks, and savings metrics."""

    solver_status: str
    schedule_df: pd.DataFrame
    gantt_df: pd.DataFrame
    machine_summary_df: pd.DataFrame
    tariff_df: pd.DataFrame
    daily_baseline_cost_inr: float
    daily_optimized_cost_inr: float
    daily_savings_inr: float
    monthly_savings_inr: float
    cost_reduction_pct: float
    daily_baseline_kwh: float
    daily_optimized_kwh: float
    daily_co2_baseline_kg: float
    daily_co2_optimized_kg: float
    daily_co2_saved_kg: float
    monthly_co2_saved_kg: float
    peak_load_baseline_kw: float
    peak_load_optimized_kw: float
    targets_met: bool
    execution_time_s: float


def _build_gantt_blocks(
    schedule_df: pd.DataFrame,
    machines: list[MachineSpec],
    schedule_type: str = "Optimized",
) -> pd.DataFrame:
    """Convert hourly binary/kW columns into contiguous Gantt timeline blocks."""
    base_date = pd.Timestamp("2025-06-01 00:00:00")
    blocks: list[dict[str, Any]] = []

    for m in machines:
        col = f"{m.name}_{'opt' if schedule_type == 'Optimized' else 'base'}_active"
        active = schedule_df[col].to_numpy(dtype=int)
        h = 0
        while h < 24:
            if active[h] == 1:
                start_h = h
                while h < 24 and active[h] == 1:
                    h += 1
                end_h = h
                periods = schedule_df["period"].iloc[start_h:end_h].unique().tolist()
                blocks.append(
                    {
                        "machine": m.name,
                        "schedule": schedule_type,
                        "start_hour": start_h,
                        "end_hour": end_h,
                        "duration_hrs": end_h - start_h,
                        "start_dt": base_date + pd.Timedelta(hours=start_h),
                        "end_dt": base_date + pd.Timedelta(hours=end_h),
                        "rated_kw": m.rated_kw,
                        "tariff_periods": ", ".join(periods),
                    }
                )
            else:
                h += 1
    return pd.DataFrame(blocks)


def optimize_production_schedule(
    tariff_config: TariffConfig | None = None,
    machines: list[MachineSpec] | None = None,
    plant_max_demand_kw: float = 285.0,
    target_multiplier: float = 1.0,
    active_start_hour: int = 6,
    active_end_hour: int = 22,
) -> OptimizationResult:
    """Solve 24-hour steel-plant MILP schedule minimizing ToD electricity cost (INR).

    Strictly satisfies daily production output targets for Furnace, Rolling Mill,
    and Annealing, enforces plant demand ceiling, couples Base HVAC full cooling to
    thermal machines, and compares against an unoptimized daytime/peak baseline.
    """
    t0 = time.perf_counter()
    cfg = tariff_config or TariffConfig()
    specs = machines or DEFAULT_MACHINES
    tariff_df = build_24h_tariff_table(cfg)
    rates = tariff_df["rate_inr_per_kwh"].to_numpy(dtype=float)
    co2_factors = tariff_df["co2_kg_per_kwh"].to_numpy(dtype=float)

    # Adjust Rolling Mill allowed window cleanly around user's active shift if widened
    effective_specs: list[MachineSpec] = []
    for m in specs:
        target_tonnes = round(m.daily_target_tonnes * target_multiplier, 2)
        min_hrs = int(np.ceil(target_tonnes / m.output_tonnes_per_hr)) if m.output_tonnes_per_hr > 0 else m.min_hours
        min_hrs = min(min_hrs, m.max_hours)

        allowed = m.allowed_hours
        if m.name == "Rolling Mill":
            # Allow Rolling Mill from active_start_hour up to 23:00 (including evening/morning flexibility)
            s_hr = max(0, min(active_start_hour, 8))
            e_hr = max(22, active_end_hour)
            allowed = tuple(range(s_hr, min(24, e_hr + 1)))

        effective_specs.append(
            MachineSpec(
                name=m.name,
                rated_kw=m.rated_kw,
                standby_kw_baseline=m.standby_kw_baseline,
                standby_kw_optimized=m.standby_kw_optimized,
                output_tonnes_per_hr=m.output_tonnes_per_hr,
                daily_target_tonnes=target_tonnes,
                min_hours=min_hrs,
                max_hours=m.max_hours,
                allowed_hours=allowed,
                baseline_hours=m.baseline_hours,
                startup_penalty_inr=m.startup_penalty_inr,
            )
        )

    # Build PuLP MILP problem
    prob = pulp.LpProblem("Steel_Plant_24h_ToD_Optimization", pulp.LpMinimize)

    x: dict[tuple[str, int], pulp.LpVariable] = {}
    u: dict[tuple[str, int], pulp.LpVariable] = {}

    for m in effective_specs:
        for h in range(24):
            x[(m.name, h)] = prob.add_variable(f"run_{m.name.replace(' ', '_')}_{h}", cat="Binary")
            u[(m.name, h)] = prob.add_variable(f"start_{m.name.replace(' ', '_')}_{h}", cat="Binary")

    for m in effective_specs:
        for h in range(24):
            # Enforce allowed operating hours
            if h not in m.allowed_hours:
                prob += x[(m.name, h)] == 0, f"Forbidden_{m.name}_{h}"

            # Startup detection (u = 1 if turning on at hour h)
            prev_h = (h - 1) % 24
            prob += u[(m.name, h)] >= x[(m.name, h)] - x[(m.name, prev_h)], f"Startup_{m.name}_{h}"

    # 1. Production output target constraints + min/max hours
    for m in effective_specs:
        if m.output_tonnes_per_hr > 0 and m.daily_target_tonnes > 0:
            prob += (
                pulp.lpSum(m.output_tonnes_per_hr * x[(m.name, h)] for h in range(24))
                >= m.daily_target_tonnes
            ), f"Target_{m.name}"
        prob += (
            pulp.lpSum(x[(m.name, h)] for h in range(24)) >= m.min_hours
        ), f"MinHours_{m.name}"
        prob += (
            pulp.lpSum(x[(m.name, h)] for h in range(24)) <= m.max_hours
        ), f"MaxHours_{m.name}"

    # 2. Base HVAC coupling: Full HVAC must run whenever Furnace or Annealing operates
    for h in range(24):
        prob += x[("Base HVAC", h)] >= x[("Furnace", h)], f"HVAC_Furnace_{h}"
        prob += x[("Base HVAC", h)] >= x[("Annealing", h)], f"HVAC_Annealing_{h}"

    # 3. Hourly plant power capacity cap (kW)
    for h in range(24):
        hourly_kw = pulp.lpSum(
            m.standby_kw_optimized + (m.rated_kw - m.standby_kw_optimized) * x[(m.name, h)]
            for m in effective_specs
        )
        prob += hourly_kw <= plant_max_demand_kw, f"MaxDemand_{h}"

    # Objective: Minimize 24-hour ToD electricity cost + small startup smoothness penalty
    energy_cost_expr = pulp.lpSum(
        rates[h]
        * pulp.lpSum(
            m.standby_kw_optimized + (m.rated_kw - m.standby_kw_optimized) * x[(m.name, h)]
            for m in effective_specs
        )
        for h in range(24)
    )
    startup_cost_expr = pulp.lpSum(
        m.startup_penalty_inr * u[(m.name, h)]
        for m in effective_specs
        for h in range(24)
    )
    prob += energy_cost_expr + startup_cost_expr, "Total_Daily_Electricity_Cost"

    prob.solve(pulp.PULP_CBC_CMD(msg=False))
    solver_status = pulp.LpStatus[prob.status]

    # Build 24h comparison schedule DataFrame
    sched_rows: list[dict[str, Any]] = []
    for h in range(24):
        row: dict[str, Any] = {
            "hour": h,
            "time_label": f"{h:02d}:00",
            "period": tariff_df.loc[h, "period"],
            "rate_inr_per_kwh": float(rates[h]),
            "co2_kg_per_kwh": float(co2_factors[h]),
        }
        opt_total_kw = 0.0
        base_total_kw = 0.0

        for m in effective_specs:
            opt_on = int(round(pulp.value(x[(m.name, h)]) or 0))
            # Ensure baseline also meets increased target_multiplier if user raised target
            base_hrs_list = list(m.baseline_hours)
            if len(base_hrs_list) < m.min_hours:
                extra = [hr for hr in range(24) if hr not in base_hrs_list and hr in m.allowed_hours]
                base_hrs_list.extend(extra[: (m.min_hours - len(base_hrs_list))])
            base_on = 1 if h in base_hrs_list else 0

            opt_kw = m.rated_kw if opt_on == 1 else m.standby_kw_optimized
            base_kw = m.rated_kw if base_on == 1 else m.standby_kw_baseline

            row[f"{m.name}_opt_active"] = opt_on
            row[f"{m.name}_base_active"] = base_on
            row[f"{m.name}_opt_kW"] = round(opt_kw, 2)
            row[f"{m.name}_base_kW"] = round(base_kw, 2)

            opt_total_kw += opt_kw
            base_total_kw += base_kw

        row["optimized_total_kW"] = round(opt_total_kw, 2)
        row["baseline_total_kW"] = round(base_total_kw, 2)
        row["optimized_cost_inr"] = round(opt_total_kw * rates[h], 2)
        row["baseline_cost_inr"] = round(base_total_kw * rates[h], 2)
        row["optimized_co2_kg"] = round(opt_total_kw * co2_factors[h], 2)
        row["baseline_co2_kg"] = round(base_total_kw * co2_factors[h], 2)
        sched_rows.append(row)

    schedule_df = pd.DataFrame(sched_rows)

    # Machine summary table
    machine_rows: list[dict[str, Any]] = []
    targets_met = True
    for m in effective_specs:
        opt_hrs = int(schedule_df[f"{m.name}_opt_active"].sum())
        base_hrs = int(schedule_df[f"{m.name}_base_active"].sum())
        opt_kwh = float(schedule_df[f"{m.name}_opt_kW"].sum())
        base_kwh = float(schedule_df[f"{m.name}_base_kW"].sum())
        opt_cost = float((schedule_df[f"{m.name}_opt_kW"] * schedule_df["rate_inr_per_kwh"]).sum())
        base_cost = float((schedule_df[f"{m.name}_base_kW"] * schedule_df["rate_inr_per_kwh"]).sum())

        opt_tonnes = round(opt_hrs * m.output_tonnes_per_hr, 2)
        base_tonnes = round(base_hrs * m.output_tonnes_per_hr, 2)
        met = opt_tonnes >= m.daily_target_tonnes - 1e-6
        if not met:
            targets_met = False

        machine_rows.append(
            {
                "Machine": m.name,
                "Rated_kW": m.rated_kw,
                "Target_Tonnes": m.daily_target_tonnes,
                "Baseline_Hours": base_hrs,
                "Optimized_Hours": opt_hrs,
                "Baseline_Tonnes": base_tonnes,
                "Optimized_Tonnes": opt_tonnes,
                "Target_Met": met,
                "Baseline_kWh": round(base_kwh, 1),
                "Optimized_kWh": round(opt_kwh, 1),
                "Baseline_Cost_INR": round(base_cost, 2),
                "Optimized_Cost_INR": round(opt_cost, 2),
                "Daily_Savings_INR": round(base_cost - opt_cost, 2),
            }
        )

    machine_summary_df = pd.DataFrame(machine_rows)
    gantt_df = _build_gantt_blocks(schedule_df, effective_specs, schedule_type="Optimized")

    daily_base_cost = float(schedule_df["baseline_cost_inr"].sum())
    daily_opt_cost = float(schedule_df["optimized_cost_inr"].sum())
    daily_savings_inr = max(0.0, daily_base_cost - daily_opt_cost)
    monthly_savings_inr = daily_savings_inr * 30.0
    cost_reduction_pct = (daily_savings_inr / daily_base_cost * 100.0) if daily_base_cost > 0 else 0.0

    daily_base_kwh = float(schedule_df["baseline_total_kW"].sum())
    daily_opt_kwh = float(schedule_df["optimized_total_kW"].sum())

    daily_co2_base = float(schedule_df["baseline_co2_kg"].sum())
    daily_co2_opt = float(schedule_df["optimized_co2_kg"].sum())
    daily_co2_saved = max(0.0, daily_co2_base - daily_co2_opt)
    monthly_co2_saved = daily_co2_saved * 30.0

    elapsed = time.perf_counter() - t0
    return OptimizationResult(
        solver_status=solver_status,
        schedule_df=schedule_df,
        gantt_df=gantt_df,
        machine_summary_df=machine_summary_df,
        tariff_df=tariff_df,
        daily_baseline_cost_inr=round(daily_base_cost, 2),
        daily_optimized_cost_inr=round(daily_opt_cost, 2),
        daily_savings_inr=round(daily_savings_inr, 2),
        monthly_savings_inr=round(monthly_savings_inr, 2),
        cost_reduction_pct=round(cost_reduction_pct, 2),
        daily_baseline_kwh=round(daily_base_kwh, 2),
        daily_optimized_kwh=round(daily_opt_kwh, 2),
        daily_co2_baseline_kg=round(daily_co2_base, 2),
        daily_co2_optimized_kg=round(daily_co2_opt, 2),
        daily_co2_saved_kg=round(daily_co2_saved, 2),
        monthly_co2_saved_kg=round(monthly_co2_saved, 2),
        peak_load_baseline_kw=float(schedule_df["baseline_total_kW"].max()),
        peak_load_optimized_kw=float(schedule_df["optimized_total_kW"].max()),
        targets_met=targets_met,
        execution_time_s=round(elapsed, 4),
    )
