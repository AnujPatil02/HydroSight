"""
Cleans and prepares inflow time-series for forecasting.
Handles outliers, missing values, and feature alignment.
"""

import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.preprocessor import handle_missing, add_lag_features, add_rolling_features


def clean_inflow(df: pd.DataFrame) -> pd.DataFrame:
    """
    Removes outliers from inflow using IQR method.
    Replaces them with rolling median — better than dropping for time-series.
    """
    df = df.copy().sort_values("date").reset_index(drop=True)
    col = "inflow_mcm"

    Q1, Q3 = df[col].quantile(0.05), df[col].quantile(0.95)
    IQR     = Q3 - Q1
    lo, hi  = Q1 - 2.5 * IQR, Q3 + 2.5 * IQR

    outlier_mask = (df[col] < lo) | (df[col] > hi)
    n_outliers   = outlier_mask.sum()

    if n_outliers > 0:
        rolling_med = df[col].rolling(7, center=True, min_periods=1).median()
        df.loc[outlier_mask, col] = rolling_med[outlier_mask]
        print(f"  Inflow: replaced {n_outliers} outliers with 7-day rolling median")

    df = handle_missing(df, strategy="ffill")
    return df


def prepare_inflow_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build features specifically for inflow-driven storage forecasting.
    Called internally by StorageForecaster.
    """
    df = clean_inflow(df)
    df = add_lag_features(df, "inflow_mcm",  lags=[1, 3, 7, 14])
    df = add_lag_features(df, "rainfall_mm", lags=[1, 3, 7])
    df = add_rolling_features(df, "inflow_mcm",  windows=[7, 14, 30])
    df = add_rolling_features(df, "rainfall_mm", windows=[7, 14])

    # Inflow anomaly: deviation from 30-day rolling mean
    roll_mean = df["inflow_mcm"].rolling(30, min_periods=1).mean()
    df["inflow_anomaly"] = df["inflow_mcm"] - roll_mean

    # Cumulative inflow last 7 / 30 days
    df["inflow_cum7"]  = df["inflow_mcm"].rolling(7,  min_periods=1).sum()
    df["inflow_cum30"] = df["inflow_mcm"].rolling(30, min_periods=1).sum()

    df = df.dropna().reset_index(drop=True)
    return df