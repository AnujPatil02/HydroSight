"""
HydroSight — Evaluation Metrics
Regression metrics + conformal prediction coverage check.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


def rmse(y_true, y_pred):
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def mae(y_true, y_pred):
    return float(mean_absolute_error(y_true, y_pred))


def r2(y_true, y_pred):
    return float(r2_score(y_true, y_pred))


def mape(y_true, y_pred, eps=1e-6):
    """Mean Absolute Percentage Error — skips near-zero actuals."""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    mask = np.abs(y_true) > eps
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def coverage_rate(y_true, y_lower, y_upper):
    """
    Conformal prediction interval coverage.
    Target: >= 90% (CONFORMAL_COVERAGE).
    """
    y_true  = np.array(y_true)
    covered = np.sum((y_true >= y_lower) & (y_true <= y_upper))
    return float(covered / len(y_true))


def interval_width(y_lower, y_upper):
    """Average prediction interval width."""
    return float(np.mean(np.array(y_upper) - np.array(y_lower)))


def evaluate_model(y_true, y_pred, model_name="Model"):
    """Full evaluation — prints table, returns metrics dict."""
    metrics = {
        "model":    model_name,
        "rmse":     rmse(y_true, y_pred),
        "mae":      mae(y_true, y_pred),
        "r2":       r2(y_true, y_pred),
        "mape_pct": mape(y_true, y_pred),
    }
    print(f"\n  {'Metric':<12} {model_name}")
    print(f"  {'-'*30}")
    print(f"  {'RMSE':<12} {metrics['rmse']:.4f}")
    print(f"  {'MAE':<12} {metrics['mae']:.4f}")
    print(f"  {'R²':<12} {metrics['r2']:.4f}")
    print(f"  {'MAPE %':<12} {metrics['mape_pct']:.2f}%")
    return metrics


def compare_models(results: list):
    """results: list of dicts from evaluate_model(). Prints comparison table."""
    df   = pd.DataFrame(results).set_index("model")
    print("\n  Model Comparison:")
    print(df.round(4).to_string())
    best = df["rmse"].idxmin()
    print(f"\n  Winner (lowest RMSE): {best}")
    return df