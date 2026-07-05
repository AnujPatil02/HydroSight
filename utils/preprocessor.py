"""
HydroSight — Preprocessor
Feature engineering, scaling, and train/val/test splitting.
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler, StandardScaler
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.constants import (
    TRAIN_END_DATE, VAL_END_DATE,
    TARGET_WATER, TARGET_GENERATION,
)


# ── Time-series split ──────────────────────────────────────────────────────────

def time_split(df, date_col="date"):
    """
    Chronological split — NO shuffling for time-series.
    Train: 2015-2022  |  Val: 2023  |  Test: 2024
    """
    df    = df.sort_values(date_col).reset_index(drop=True)
    train = df[df[date_col] <= TRAIN_END_DATE]
    val   = df[(df[date_col] > TRAIN_END_DATE) & (df[date_col] <= VAL_END_DATE)]
    test  = df[df[date_col] > VAL_END_DATE]
    print(f"  Split → train={len(train):,}  val={len(val):,}  test={len(test):,}")
    return train, val, test


# ── Feature engineering ────────────────────────────────────────────────────────

def add_lag_features(df, col, lags=[1, 3, 7, 14, 30]):
    for lag in lags:
        df[f"{col}_lag{lag}"] = df[col].shift(lag)
    return df


def add_rolling_features(df, col, windows=[7, 14, 30]):
    for w in windows:
        df[f"{col}_roll{w}_mean"] = df[col].shift(1).rolling(w).mean()
        df[f"{col}_roll{w}_std"]  = df[col].shift(1).rolling(w).std()
    return df


def add_time_features(df, date_col="date"):
    """Add cyclical time encodings — avoids ordinal bias."""
    df["day_of_year"] = df[date_col].dt.dayofyear
    df["month"]       = df[date_col].dt.month
    df["week"]        = df[date_col].dt.isocalendar().week.astype(int)
    df["year"]        = df[date_col].dt.year
    df["month_sin"]   = np.sin(2 * np.pi * df["month"] / 12)
    df["month_cos"]   = np.cos(2 * np.pi * df["month"] / 12)
    df["doy_sin"]     = np.sin(2 * np.pi * df["day_of_year"] / 365)
    df["doy_cos"]     = np.cos(2 * np.pi * df["day_of_year"] / 365)
    df["season"]      = df["month"].map(lambda m:
        3 if m in [6,7,8,9] else
        4 if m in [10,11]   else
        1 if m in [12,1,2]  else 2
    )
    return df


def build_water_features(df):
    """Feature pipeline for water level forecasting (Module 1)."""
    df = df.copy().sort_values("date").reset_index(drop=True)
    df = add_time_features(df)
    df = add_lag_features(df, "storage_mcm",  lags=[1,3,7,14,30])
    df = add_lag_features(df, "inflow_mcm",   lags=[1,3,7])
    df = add_lag_features(df, "rainfall_mm",  lags=[1,3,7])
    df = add_rolling_features(df, "inflow_mcm",  windows=[7,14,30])
    df = add_rolling_features(df, "rainfall_mm", windows=[7,14])
    df = df.dropna().reset_index(drop=True)
    return df


def build_generation_features(df):
    """Feature pipeline for generation forecasting (Module 2)."""
    df = df.copy().sort_values("date").reset_index(drop=True)
    df = add_time_features(df)
    df = add_lag_features(df, "generation_mw", lags=[1,3,7])
    df = add_lag_features(df, "storage_pct",   lags=[1,7])
    df = add_lag_features(df, "net_head_m",    lags=[1,3])
    df = add_rolling_features(df, "generation_mw", windows=[7,14])
    df = add_rolling_features(df, "inflow_mcm",    windows=[7])
    df = df.dropna().reset_index(drop=True)
    return df


# ── Scaling ────────────────────────────────────────────────────────────────────

def scale_features(X_train, X_val, X_test, method="standard"):
    """Fit on train only — no leakage into val/test."""
    scaler    = StandardScaler() if method == "standard" else MinMaxScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_val_s   = scaler.transform(X_val)
    X_test_s  = scaler.transform(X_test)
    return X_train_s, X_val_s, X_test_s, scaler


def scale_target(y_train, y_val, y_test):
    """MinMax scale target (useful for LSTM sigmoid/tanh output)."""
    scaler    = MinMaxScaler()
    y_train_s = scaler.fit_transform(y_train.values.reshape(-1,1)).flatten()
    y_val_s   = scaler.transform(y_val.values.reshape(-1,1)).flatten()
    y_test_s  = scaler.transform(y_test.values.reshape(-1,1)).flatten()
    return y_train_s, y_val_s, y_test_s, scaler


# ── LSTM sequence builder ──────────────────────────────────────────────────────

def make_sequences(X, y, seq_len=30):
    """
    Build (samples, seq_len, features) tensors for LSTM.
    Uses seq_len past days to predict the next day.
    """
    Xs, ys = [], []
    for i in range(seq_len, len(X)):
        Xs.append(X[i - seq_len:i])
        ys.append(y[i])
    return np.array(Xs), np.array(ys)


# ── Missing values ─────────────────────────────────────────────────────────────

def handle_missing(df, strategy="ffill"):
    """strategy: 'ffill' | 'interpolate' | 'drop'"""
    numeric_cols = df.select_dtypes(include=np.number).columns
    if strategy == "ffill":
        df[numeric_cols] = df[numeric_cols].ffill().bfill()
    elif strategy == "interpolate":
        df[numeric_cols] = df[numeric_cols].interpolate(method="linear").bfill()
    elif strategy == "drop":
        df = df.dropna(subset=numeric_cols)
    nulls = df[numeric_cols].isnull().sum().sum()
    if nulls > 0:
        print(f"  Warning: {nulls} nulls remain after {strategy}")
    return df