"""
HydroSight — Helpers
Unit converters, date utilities, and formatting functions.
"""

import numpy as np
import pandas as pd
from config.constants import MCM_TO_M3, SECONDS_PER_DAY


# ── Unit Converters ────────────────────────────────────────────────────────────

def mcm_to_m3s(mcm_per_day):
    """MCM/day → m³/s"""
    return (mcm_per_day * MCM_TO_M3) / SECONDS_PER_DAY


def m3s_to_mcm(m3s):
    """m³/s → MCM/day"""
    return (m3s * SECONDS_PER_DAY) / MCM_TO_M3


def mwh_to_gwh(mwh):
    return mwh / 1000.0


def gwh_to_units_cr(gwh, tariff_per_unit=4.5):
    """GWh → INR Crore.  1 GWh = 10 lakh kWh.  1 Crore = 100 lakh."""
    lakh_units = gwh * 10          # 1 GWh = 10 lakh kWh
    revenue_cr = lakh_units * tariff_per_unit / 100   # ₹/kWh → crore
    return revenue_cr

def mw_loss_to_revenue(mw_loss_daily, tariff=4.5, days=1):
    """MW loss per day → INR Crore lost."""
    mwh_loss   = mw_loss_daily * 24 * days
    gwh_loss   = mwh_loss / 1000
    return gwh_to_units_cr(gwh_loss, tariff)


# ── Storage helpers ────────────────────────────────────────────────────────────

def storage_pct_to_mcm(pct, capacity_mcm):
    return (pct / 100.0) * capacity_mcm


def storage_mcm_to_pct(mcm, capacity_mcm):
    return (mcm / capacity_mcm) * 100.0


# ── Date Utilities ─────────────────────────────────────────────────────────────

def get_season_name(month):
    if month in [6, 7, 8, 9]:   return "Monsoon"
    elif month in [10, 11]:      return "Post-Monsoon"
    elif month in [12, 1, 2]:    return "Winter"
    else:                        return "Summer"


def days_until_threshold(series, threshold_pct, capacity_mcm):
    """
    Given forecast storage series, return days until it drops below threshold.
    Returns None if threshold not crossed in the series.
    """
    threshold_mcm = storage_pct_to_mcm(threshold_pct, capacity_mcm)
    for i, val in enumerate(series):
        if val <= threshold_mcm:
            return i
    return None


# ── Formatting ─────────────────────────────────────────────────────────────────

def format_mcm(val):
    if val >= 1000:
        return f"{val/1000:.1f} BCM"
    return f"{val:.1f} MCM"


def format_mw(val):
    if val >= 1000:
        return f"{val/1000:.2f} GW"
    return f"{val:.0f} MW"


def format_crore(val):
    if val >= 100:
        return f"₹{val:.0f} Cr"
    return f"₹{val:.1f} Cr"


def risk_color(category):
    return {
        "Critical": "#d32f2f",
        "High":     "#f57c00",
        "Moderate": "#fbc02d",
        "Low":      "#388e3c",
        "Minimal":  "#1976d2",
    }.get(category, "#757575")


def stress_emoji(level):
    return {
        "Critical": "🔴",
        "High":     "🟠",
        "Moderate": "🟡",
        "Low":      "🟢",
        "Minimal":  "🔵",
    }.get(level, "⚪")


# ── Validation helpers ─────────────────────────────────────────────────────────

def validate_dataframe(df, required_cols, name="DataFrame"):
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"{name} missing columns: {missing}")
    nulls = df[required_cols].isnull().sum().sum()
    if nulls > 0:
        print(f"  Warning: {nulls} nulls in {name}")
    return True


def safe_divide(numerator, denominator, default=0.0):
    if denominator == 0:
        return default
    return numerator / denominator