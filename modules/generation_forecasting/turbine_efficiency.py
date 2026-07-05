"""
Turbine efficiency curves and hydraulic calculations.
Used as domain features for generation forecasting.
"""

import numpy as np
import pandas as pd
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.constants import TURBINE_PEAK_FLOW_FRAC, MAX_TURBINE_ETA, MIN_TURBINE_ETA


def turbine_efficiency_curve(flow_fraction: float) -> float:
    """Francis turbine hill-chart approximation. Peaks at 0.85 rated flow."""
    eta = 0.90 - 2.5 * (np.clip(flow_fraction, 0, 1.2) - TURBINE_PEAK_FLOW_FRAC) ** 2
    return float(np.clip(eta, MIN_TURBINE_ETA, MAX_TURBINE_ETA))


def compute_net_head(storage_mcm: float, capacity_mcm: float,
                     max_head_m: float = 100.0) -> float:
    """Net hydraulic head (m) — sqrt relationship with fill fraction."""
    fill = np.clip(storage_mcm / capacity_mcm, 0.01, 1.0)
    return max_head_m * np.sqrt(fill)


def compute_flow_rate_m3s(flow_mcm_day: float) -> float:
    """Convert MCM/day to m³/s."""
    return (flow_mcm_day * 1e6) / 86400.0


def compute_generation_mw(storage_mcm, capacity_mcm, flow_mcm_day,
                           installed_mw, max_head=100.0) -> float:
    """
    P = η × ρg × Q × H / 1000  (MW)
    Clamped to installed capacity.
    """
    head      = compute_net_head(storage_mcm, capacity_mcm, max_head)
    flow_m3s  = compute_flow_rate_m3s(flow_mcm_day)
    rated_m3s = installed_mw * 0.12
    ff        = np.clip(flow_m3s / (rated_m3s + 1e-6), 0.0, 1.2)
    eta       = turbine_efficiency_curve(min(ff, 1.0))
    raw_mw    = eta * 9.81 * flow_m3s * head / 1000.0
    return float(np.clip(raw_mw, 0, installed_mw))


def add_turbine_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrich df with computed turbine features.
    Adds: computed_net_head_m, flow_m3s, flow_fraction, computed_efficiency, load_factor
    """
    df = df.copy()
    cap = df["capacity_mcm"].values
    mw  = df["installed_mw"].values

    df["computed_net_head_m"]  = [
        compute_net_head(s, c) for s, c in zip(df["storage_mcm"].values, cap)
    ]
    df["flow_m3s"] = df["flow_rate_mcm_day"].apply(compute_flow_rate_m3s)
    rated_m3s      = mw * 0.12
    df["flow_fraction"] = np.clip(df["flow_m3s"] / (rated_m3s + 1e-6), 0, 1.2)
    df["computed_efficiency"] = df["flow_fraction"].apply(
        lambda ff: turbine_efficiency_curve(min(ff, 1.0))
    )
    # Load factor: actual generation / installed capacity
    df["load_factor"] = np.clip(df["generation_mw"] / (df["installed_mw"] + 1e-6), 0, 1)
    return df