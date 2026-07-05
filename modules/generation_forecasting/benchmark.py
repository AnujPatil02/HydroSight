"""
Benchmarks XGBoost vs Prophet on generation forecasting.
Documents winner with reasoning — required for medium research depth.
"""

import pandas as pd
import numpy as np
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.metrics import compare_models


def benchmark_generation_models(xgb_forecaster, prophet_forecaster) -> dict:
    """
    Compares two fitted forecasters.
    Returns benchmark report dict consumed by XAI + Dashboard.
    """
    results = []

    if xgb_forecaster and xgb_forecaster.test_metrics_:
        m = {k: v for k, v in xgb_forecaster.test_metrics_.items()
             if k not in ("y_true", "y_pred")}
        results.append(m)

    if prophet_forecaster and prophet_forecaster.test_metrics_:
        m = {k: v for k, v in prophet_forecaster.test_metrics_.items()
             if k not in ("y_true", "y_pred")}
        results.append(m)

    if not results:
        print("  No fitted models to benchmark.")
        return {}

    comparison_df = compare_models(results)

    # Winner selection
    winner = comparison_df["rmse"].idxmin()

    reasoning = {
        "XGBoost": (
            "XGBoost captures non-linear interactions between hydraulic head, "
            "flow rate, turbine efficiency, and seasonal features. "
            "These interactions cannot be modelled by Prophet's additive decomposition. "
            "XGBoost also benefits from lag features encoding recent generation momentum."
        ),
        "Prophet-Gen": (
            "Prophet wins — likely due to strong seasonality dominating this reservoir. "
            "Consider adding more turbine/hydraulic features to XGBoost."
        ),
    }.get(winner, "See metrics table.")

    report = {
        "comparison_df": comparison_df,
        "winner":        winner,
        "reasoning":     reasoning,
        "metrics": {
            "XGBoost": xgb_forecaster.test_metrics_ if xgb_forecaster else None,
            "Prophet":  prophet_forecaster.test_metrics_ if prophet_forecaster else None,
        }
    }

    print(f"\n  Winner: {winner}")
    print(f"  Reasoning: {reasoning}")
    return report