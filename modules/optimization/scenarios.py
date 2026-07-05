"""
Scenario runner — computes Power Priority vs Water Security and compares them.
This is the key output: side-by-side 30-day schedule comparison.
"""

import numpy as np
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from modules.optimization.release_optimizer import WaterReleaseOptimizer
from utils.data_loader import load_reservoir_data, load_reservoir_metadata
from utils.helpers import format_crore, format_mcm
from config.constants import (
    SCENARIO_POWER, SCENARIO_WATER,
    FORECAST_HORIZON_DAYS, ECOLOGICAL_FLOW_MCM,
)


def build_demand_forecast(capacity_mcm, n_days=30,
                           irrigation_pct=0.012, drinking_pct=0.003):
    today  = pd.Timestamp.today()
    months = [(today + pd.Timedelta(days=i)).month for i in range(n_days)]

    # Irrigation: peaks Rabi (Nov-Feb) and Kharif (Jun-Sep), low in Mar-May
    irr_mult = np.array([
        1.6 if m in [11,12,1,2] else   # Rabi season
        1.3 if m in [6,7,8,9]   else   # Kharif season
        0.5 if m in [3,4,5]     else   # Summer fallow
        0.9
        for m in months
    ])
    # Drinking: slight summer peak (+20%) for evaporation losses
    drk_mult = np.array([
        1.2 if m in [4,5,6] else 1.0
        for m in months
    ])

    irr = capacity_mcm * irrigation_pct * irr_mult
    drk = capacity_mcm * drinking_pct   * drk_mult

    # Add small day-to-day variation
    irr = irr * np.random.uniform(0.97, 1.03, n_days)
    drk = drk * np.random.uniform(0.98, 1.02, n_days)

    return np.round(irr, 3), np.round(drk, 3)


def run_both_scenarios(reservoir_name: str,
                       horizon: int = FORECAST_HORIZON_DAYS,
                       inflow_override: np.ndarray = None) -> dict:
    """
    Runs Power Priority + Water Security scenarios for a reservoir.
    Uses last known state from historical data as starting point.

    Returns:
        {
          "power":      {schedule_df, metrics...},
          "water":      {schedule_df, metrics...},
          "comparison": comparison_df,
          "reservoir":  reservoir_meta dict,
        }
    """
    # Load data
    df   = load_reservoir_data(reservoir_name=reservoir_name)
    meta = load_reservoir_metadata()
    meta = meta[meta["reservoir_name"] == reservoir_name].iloc[0].to_dict()

    # Last known state
    last_row          = df.iloc[-1]
    initial_storage   = float(last_row["storage_mcm"])
    capacity          = float(meta["capacity_mcm"])

    # Inflow forecast: use 30-day rolling mean of recent inflow as naive forecast
    if inflow_override is not None:
        inflow = inflow_override[:horizon]
    else:
        recent_inflow = df["inflow_mcm"].tail(90).values
        avg_inflow    = np.mean(recent_inflow)
        # Add slight seasonal decay
        inflow = np.array([
            max(ECOLOGICAL_FLOW_MCM, avg_inflow * (1 - 0.005 * i))
            for i in range(horizon)
        ])

    irr, drk = build_demand_forecast(capacity, horizon)

    optimizer = WaterReleaseOptimizer(meta)

    # Run both scenarios
    power_result = optimizer.optimize(
        scenario=SCENARIO_POWER,
        initial_storage_mcm=initial_storage,
        inflow_forecast=inflow,
        irrigation_demand=irr,
        drinking_demand=drk,
        horizon=horizon,
    )

    water_result = optimizer.optimize(
        scenario=SCENARIO_WATER,
        initial_storage_mcm=initial_storage,
        inflow_forecast=inflow,
        irrigation_demand=irr,
        drinking_demand=drk,
        horizon=horizon,
    )

    # Comparison table
    comparison = pd.DataFrame({
        "Metric": [
            "Total Generation (GWh)",
            "Total Revenue (INR Cr)",
            "Avg Storage (%)",
            "Min Storage (%)",
            "Total Unmet Demand (MCM)",
        ],
        SCENARIO_POWER: [
            power_result["total_generation_gwh"],
            power_result["total_revenue_cr"],
            power_result["avg_storage_pct"],
            power_result["min_storage_pct"],
            power_result["total_unmet_mcm"],
        ],
        SCENARIO_WATER: [
            water_result["total_generation_gwh"],
            water_result["total_revenue_cr"],
            water_result["avg_storage_pct"],
            water_result["min_storage_pct"],
            water_result["total_unmet_mcm"],
        ],
    })

    print(f"\n  Scenario Comparison — {reservoir_name}")
    print(comparison.to_string(index=False))

    # Trade-off summary
    gen_diff  = power_result["total_generation_gwh"] - water_result["total_generation_gwh"]
    dem_diff  = water_result["total_unmet_mcm"]      - power_result["total_unmet_mcm"]
    rev_diff  = power_result["total_revenue_cr"]      - water_result["total_revenue_cr"]

    print(f"\n  Power Priority gains:  +{gen_diff:.2f} GWh  |  +{format_crore(rev_diff)} revenue")
    print(f"  Water Security gains:  -{abs(dem_diff):.2f} MCM unmet demand")

    return {
        "power":       power_result,
        "water":       water_result,
        "comparison":  comparison,
        "reservoir":   meta,
        "inflow_used": inflow,
        "trade_off": {
            "extra_generation_gwh":   round(gen_diff, 3),
            "extra_revenue_cr":       round(rev_diff, 3),
            "extra_unmet_demand_mcm": round(dem_diff, 3),
        },
    }


def export_schedules(result: dict, out_dir: str = "data/processed") -> str:
    """
    Export both scenario schedules to a single CSV.
    Returns file path.
    """
    os.makedirs(out_dir, exist_ok=True)
    name = result["reservoir"]["reservoir_name"].lower().replace(" ", "_")
    path = os.path.join(out_dir, f"release_schedule_{name}.csv")

    power_df = result["power"]["schedule"]
    water_df = result["water"]["schedule"]
    combined = pd.concat([power_df, water_df], ignore_index=True)
    combined.to_csv(path, index=False)
    print(f"  Exported schedules → {path}")
    return path


if __name__ == "__main__":
    result = run_both_scenarios("Bhakra Nangal")
    export_schedules(result)