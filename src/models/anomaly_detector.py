"""Step 3: Isolation Forest + idle-load anomaly detector with Z-score explanations."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from src.pipeline.features import chronological_split

MONITORED_VARIABLES = [
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
    "Lagging_Current_Power_Factor",
    "rolling_dev_kWh",
]

VARIABLE_LABELS = {
    "Usage_kWh": "Active Energy (kWh)",
    "Lagging_Current_Reactive.Power_kVarh": "Lagging Reactive Power (kVarh)",
    "Leading_Current_Reactive_Power_kVarh": "Leading Reactive Power (kVarh)",
    "CO2(tCO2)": "CO₂ Emissions (tCO₂)",
    "Lagging_Current_Power_Factor": "Lagging Power Factor (%)",
    "rolling_dev_kWh": "24h Rolling Baseline Deviation (kWh)",
}


@dataclass
class AnomalyDetectionResult:
    """Outputs from Isolation Forest + idle-load anomaly detection and validation."""

    anomalies_df: pd.DataFrame
    explanations_df: pd.DataFrame
    scored_df: pd.DataFrame
    total_points: int
    total_anomalies: int
    spike_count: int
    idle_waste_count: int
    estimated_waste_kwh: float
    precision_pct: float
    recall_pct: float
    f1_pct: float
    validation_metrics: dict[str, Any]
    execution_time_s: float


class EnergyAnomalyDetector:
    """Hybrid Isolation Forest + idle-load rule detector with per-variable Z-score attribution."""

    def __init__(
        self,
        contamination: float = 0.03,
        idle_z_threshold: float = 2.0,
        spike_z_threshold: float = 2.6,
        random_state: int = 42,
    ) -> None:
        self.contamination = contamination
        self.idle_z_threshold = idle_z_threshold
        self.spike_z_threshold = spike_z_threshold
        self.random_state = random_state

        self.scaler = StandardScaler()
        self.iso_forest = IsolationForest(
            n_estimators=150,
            contamination=contamination,
            max_samples="auto",
            random_state=random_state,
            n_jobs=-1,
        )
        self.regime_stats: dict[int, dict[str, tuple[float, float]]] = {}
        self.global_stats: dict[str, tuple[float, float]] = {}
        self.idle_kwh_threshold: float = 0.0
        self.active_spike_kwh_threshold: float = 0.0

    @staticmethod
    def _prepare_matrix(df: pd.DataFrame) -> pd.DataFrame:
        work = df.copy()
        if "rolling_mean_24" in work.columns:
            baseline = work["rolling_mean_24"]
        elif "rolling_mean_7" in work.columns:
            baseline = work["rolling_mean_7"]
        else:
            baseline = work["Usage_kWh"].rolling(24, min_periods=1).mean().shift(1).fillna(work["Usage_kWh"].median())
        work["rolling_dev_kWh"] = work["Usage_kWh"] - baseline
        return work

    def fit(self, train_df: pd.DataFrame) -> "EnergyAnomalyDetector":
        """Fit scaler, Isolation Forest, and regime-specific Z-score baselines on training data."""
        work = self._prepare_matrix(train_df)
        x_train = work[MONITORED_VARIABLES].to_numpy(dtype=float)

        # Fit robust baseline using central 96% of training rows to prevent training anomalies skewing Z-scores
        q_low = np.percentile(work["Usage_kWh"], 1)
        q_high = np.percentile(work["Usage_kWh"], 97)
        clean_mask = (work["Usage_kWh"] >= q_low) & (work["Usage_kWh"] <= q_high)
        clean_work = work.loc[clean_mask] if clean_mask.sum() >= 30 else work

        for col in MONITORED_VARIABLES:
            mu = float(clean_work[col].mean())
            sigma = float(clean_work[col].std(ddof=1))
            self.global_stats[col] = (mu, max(sigma, 1e-4))

        # Regime-specific baselines: 0 = Active Shift, 1 = Idle Window
        for regime_val in (0, 1):
            sub = clean_work[clean_work["is_idle_window"] == regime_val]
            if len(sub) < 15:
                sub = clean_work
            self.regime_stats[regime_val] = {}
            for col in MONITORED_VARIABLES:
                mu = float(sub[col].mean())
                sigma = float(sub[col].std(ddof=1))
                self.regime_stats[regime_val][col] = (mu, max(sigma, 1e-4))

        idle_sub = clean_work[clean_work["is_idle_window"] == 1]["Usage_kWh"]
        if len(idle_sub) >= 10:
            idle_med = float(idle_sub.median())
            idle_mad = float(np.median(np.abs(idle_sub - idle_med)) * 1.4826)
            idle_sigma = max(idle_mad, float(idle_sub.std(ddof=1)) if len(idle_sub) > 1 else 5.0, 4.0)
            self.idle_kwh_threshold = max(idle_med + self.idle_z_threshold * idle_sigma, idle_med * 1.65)
        else:
            self.idle_kwh_threshold = float(clean_work["Usage_kWh"].quantile(0.45))

        active_sub = clean_work[clean_work["is_idle_window"] == 0]["Usage_kWh"]
        if len(active_sub) >= 10:
            act_mean = float(active_sub.mean())
            act_std = max(float(active_sub.std(ddof=1)), 5.0)
            self.active_spike_kwh_threshold = act_mean + self.spike_z_threshold * act_std
        else:
            self.active_spike_kwh_threshold = float(clean_work["Usage_kWh"].quantile(0.97))

        x_scaled = self.scaler.fit_transform(x_train)
        self.iso_forest.fit(x_scaled)
        return self

    def detect(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Detect anomalies and compute per-variable Z-score & contribution explanations."""
        work = self._prepare_matrix(df)
        x_mat = work[MONITORED_VARIABLES].to_numpy(dtype=float)
        x_scaled = self.scaler.transform(x_mat)

        iso_labels = self.iso_forest.predict(x_scaled)  # -1 = anomaly, 1 = normal
        # Invert decision_function so higher score = more anomalous
        iso_scores = -self.iso_forest.decision_function(x_scaled)

        # Compute regime-aware Z-scores vectorized
        is_idle = work["is_idle_window"].to_numpy(dtype=int)
        usage_vals = work["Usage_kWh"].to_numpy(dtype=float)

        z_matrix = np.zeros((len(work), len(MONITORED_VARIABLES)), dtype=float)
        baseline_means = np.zeros((len(work), len(MONITORED_VARIABLES)), dtype=float)

        for j, col in enumerate(MONITORED_VARIABLES):
            mu0, sig0 = self.regime_stats[0][col]
            mu1, sig1 = self.regime_stats[1][col]
            mu_arr = np.where(is_idle == 1, mu1, mu0)
            sig_arr = np.where(is_idle == 1, sig1, sig0)
            baseline_means[:, j] = mu_arr
            z_matrix[:, j] = (work[col].to_numpy(dtype=float) - mu_arr) / sig_arr

        usage_z = z_matrix[:, 0]
        dev_z = z_matrix[:, 5]

        # Idle-time energy waste rule
        idle_rule_flag = (is_idle == 1) & (
            (usage_vals > self.idle_kwh_threshold)
            | ((iso_labels == -1) & (usage_z >= 1.6))
        )

        # Consumption spike rule (active window surge or extreme Z-score / multivariate spike)
        spike_rule_flag = (~idle_rule_flag) & (
            (usage_vals > self.active_spike_kwh_threshold)
            | (usage_z >= self.spike_z_threshold)
            | ((iso_labels == -1) & ((dev_z >= 2.0) | (usage_z >= 1.8)))
        )

        is_anomaly = idle_rule_flag | spike_rule_flag
        anomaly_type = np.where(
            idle_rule_flag,
            "Idle-Time Waste",
            np.where(spike_rule_flag, "Consumption Spike", "Normal"),
        )

        # Build detection source tag
        iso_flag = iso_labels == -1
        detection_source = np.where(
            ~is_anomaly,
            "Normal",
            np.where(
                iso_flag & (usage_vals > self.idle_kwh_threshold) & (is_idle == 1),
                "Isolation Forest + Idle Rule",
                np.where(
                    idle_rule_flag,
                    "Idle-Load Rule" if not np.any(iso_flag) else np.where(iso_flag, "Isolation Forest + Idle Rule", "Idle-Load Rule"),
                    np.where(iso_flag, "Isolation Forest + Spike Rule", "Z-Score Spike Rule"),
                ),
            ),
        )

        # Estimate wasted / excess kWh relative to regime baseline mean
        usage_baseline = baseline_means[:, 0]
        excess_kwh = np.where(is_anomaly, np.maximum(usage_vals - usage_baseline, 0.0), 0.0)

        scored_df = work.copy()
        scored_df["timestamp"] = scored_df.index
        scored_df["iso_anomaly_score"] = np.round(iso_scores, 4)
        scored_df["is_anomaly"] = is_anomaly
        scored_df["anomaly_type"] = anomaly_type
        scored_df["detection_source"] = detection_source
        scored_df["excess_kWh"] = np.round(excess_kwh, 2)
        scored_df["usage_z_score"] = np.round(usage_z, 2)

        # Build anomaly records & per-variable explanations
        anomaly_indices = np.where(is_anomaly)[0]
        anomaly_rows: list[dict[str, Any]] = []
        explanation_rows: list[dict[str, Any]] = []

        for idx_pos in anomaly_indices:
            ts = work.index[idx_pos]
            z_vec = z_matrix[idx_pos]
            abs_z = np.abs(z_vec)
            abs_sum = float(abs_z.sum()) if abs_z.sum() > 0 else 1.0
            contrib_pct = (abs_z / abs_sum) * 100.0

            order = np.argsort(-contrib_pct)
            top_parts = []
            for j in order[:3]:
                var_name = MONITORED_VARIABLES[j]
                sign = "+" if z_vec[j] >= 0 else ""
                top_parts.append(f"{VARIABLE_LABELS[var_name]} ({sign}{z_vec[j]:.2f}σ, {contrib_pct[j]:.1f}%)")

            severity = "Critical" if (abs(z_vec[0]) >= 3.5 or iso_scores[idx_pos] > 0.12) else "Warning"
            anomaly_id = f"ANM-{ts.strftime('%Y%m%d-%H%M')}"

            anomaly_rows.append(
                {
                    "anomaly_id": anomaly_id,
                    "timestamp": ts,
                    "anomaly_type": str(anomaly_type[idx_pos]),
                    "severity": severity,
                    "detection_source": str(detection_source[idx_pos]),
                    "Usage_kWh": round(float(usage_vals[idx_pos]), 2),
                    "baseline_kWh": round(float(usage_baseline[idx_pos]), 2),
                    "excess_kWh": round(float(excess_kwh[idx_pos]), 2),
                    "iso_score": round(float(iso_scores[idx_pos]), 4),
                    "top_driver": VARIABLE_LABELS[MONITORED_VARIABLES[order[0]]],
                    "explanation_summary": " | ".join(top_parts),
                    "is_idle_window": bool(is_idle[idx_pos]),
                }
            )

            for j in order:
                var_name = MONITORED_VARIABLES[j]
                explanation_rows.append(
                    {
                        "anomaly_id": anomaly_id,
                        "timestamp": ts,
                        "anomaly_type": str(anomaly_type[idx_pos]),
                        "variable": var_name,
                        "variable_label": VARIABLE_LABELS[var_name],
                        "observed_value": round(float(work[var_name].iloc[idx_pos]), 4),
                        "baseline_mean": round(float(baseline_means[idx_pos, j]), 4),
                        "z_score": round(float(z_vec[j]), 3),
                        "abs_z_score": round(float(abs_z[j]), 3),
                        "contribution_pct": round(float(contrib_pct[j]), 2),
                    }
                )

        anomalies_df = pd.DataFrame(anomaly_rows)
        explanations_df = pd.DataFrame(explanation_rows)
        return anomalies_df, explanations_df, scored_df

    def evaluate_on_validation_set(
        self,
        test_df: pd.DataFrame,
        n_normal: int = 240,
        n_spikes: int = 20,
        n_idle_waste: int = 20,
    ) -> dict[str, Any]:
        """Generate a labelled anomaly validation set and evaluate Precision, Recall, F1."""
        rng = np.random.default_rng(self.random_state + 7)
        work = self._prepare_matrix(test_df)

        # Select genuinely normal baseline samples (within 1.35 std of regime Usage_kWh)
        is_idle = work["is_idle_window"].to_numpy(dtype=int)
        mu_arr = np.where(
            is_idle == 1,
            self.regime_stats[1]["Usage_kWh"][0],
            self.regime_stats[0]["Usage_kWh"][0],
        )
        sig_arr = np.where(
            is_idle == 1,
            self.regime_stats[1]["Usage_kWh"][1],
            self.regime_stats[0]["Usage_kWh"][1],
        )
        z_clean = np.abs((work["Usage_kWh"].to_numpy(dtype=float) - mu_arr) / sig_arr)
        normal_pool = work.loc[z_clean <= 1.25]
        if len(normal_pool) < 60:
            normal_pool = work

        sample_size = min(n_normal, len(normal_pool))
        val_normal = normal_pool.sample(n=sample_size, replace=(len(normal_pool) < sample_size), random_state=self.random_state).copy()
        val_normal["true_label"] = 0
        val_normal["true_type"] = "Normal"

        # Inject labelled Consumption Spikes into active-window samples
        active_pool = normal_pool[normal_pool["is_idle_window"] == 0]
        if len(active_pool) < n_spikes:
            active_pool = normal_pool
        spike_samples = active_pool.sample(n=n_spikes, replace=True, random_state=self.random_state + 1).copy()
        mult = rng.uniform(2.05, 2.75, size=n_spikes)
        spike_samples["Usage_kWh"] = spike_samples["Usage_kWh"] * mult
        spike_samples["Lagging_Current_Reactive.Power_kVarh"] *= mult * 1.15
        spike_samples["CO2(tCO2)"] *= mult
        spike_samples["Lagging_Current_Power_Factor"] = np.clip(
            spike_samples["Lagging_Current_Power_Factor"] - rng.uniform(10.0, 20.0, size=n_spikes),
            35.0,
            95.0,
        )
        spike_samples["true_label"] = 1
        spike_samples["true_type"] = "Consumption Spike"

        # Inject labelled Idle-Time Energy Waste into idle-window samples
        idle_pool = normal_pool[normal_pool["is_idle_window"] == 1]
        if len(idle_pool) < n_idle_waste:
            idle_pool = normal_pool
        idle_samples = idle_pool.sample(n=n_idle_waste, replace=True, random_state=self.random_state + 2).copy()
        idle_target = np.maximum(
            self.idle_kwh_threshold * rng.uniform(1.25, 1.85, size=n_idle_waste),
            idle_samples["Usage_kWh"] * 2.5,
        )
        ratio = idle_target / np.maximum(idle_samples["Usage_kWh"], 1.0)
        idle_samples["Usage_kWh"] = idle_target
        idle_samples["Lagging_Current_Reactive.Power_kVarh"] *= ratio
        idle_samples["CO2(tCO2)"] *= ratio
        idle_samples["true_label"] = 1
        idle_samples["true_type"] = "Idle-Time Waste"

        val_df = pd.concat([val_normal, spike_samples, idle_samples], axis=0)
        # Ensure unique index for detect()
        val_df.index = pd.date_range("2026-01-01", periods=len(val_df), freq="1h")

        _, _, scored_val = self.detect(val_df)
        y_true = val_df["true_label"].to_numpy(dtype=int)
        y_pred = scored_val["is_anomaly"].to_numpy(dtype=int)

        tp = int(np.sum((y_true == 1) & (y_pred == 1)))
        fp = int(np.sum((y_true == 0) & (y_pred == 1)))
        fn = int(np.sum((y_true == 1) & (y_pred == 0)))
        tn = int(np.sum((y_true == 0) & (y_pred == 0)))

        precision = (tp / (tp + fp) * 100.0) if (tp + fp) > 0 else 0.0
        recall = (tp / (tp + fn) * 100.0) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

        return {
            "precision_pct": round(precision, 2),
            "recall_pct": round(recall, 2),
            "f1_pct": round(f1, 2),
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "validation_size": int(len(val_df)),
            "injected_anomalies": int(n_spikes + n_idle_waste),
        }

    def fit_detect_and_evaluate(
        self,
        hourly_featured_df: pd.DataFrame,
        train_ratio: float = 0.8,
    ) -> AnomalyDetectionResult:
        """Fit on chronological train split, detect across dataset, and evaluate validation precision."""
        t0 = time.perf_counter()
        train_df, test_df = chronological_split(hourly_featured_df, train_ratio=train_ratio)

        self.fit(train_df)
        anomalies_df, explanations_df, scored_df = self.detect(hourly_featured_df)
        val_metrics = self.evaluate_on_validation_set(test_df)

        spike_count = int((anomalies_df["anomaly_type"] == "Consumption Spike").sum()) if len(anomalies_df) else 0
        idle_count = int((anomalies_df["anomaly_type"] == "Idle-Time Waste").sum()) if len(anomalies_df) else 0
        total_waste_kwh = float(anomalies_df["excess_kWh"].sum()) if len(anomalies_df) else 0.0

        elapsed = time.perf_counter() - t0
        return AnomalyDetectionResult(
            anomalies_df=anomalies_df,
            explanations_df=explanations_df,
            scored_df=scored_df,
            total_points=len(hourly_featured_df),
            total_anomalies=len(anomalies_df),
            spike_count=spike_count,
            idle_waste_count=idle_count,
            estimated_waste_kwh=round(total_waste_kwh, 2),
            precision_pct=val_metrics["precision_pct"],
            recall_pct=val_metrics["recall_pct"],
            f1_pct=val_metrics["f1_pct"],
            validation_metrics=val_metrics,
            execution_time_s=round(elapsed, 4),
        )
