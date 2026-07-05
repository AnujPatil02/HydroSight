"""
HydroSight — Data Loader
Loads all CSV datasets into DataFrames with validation and caching.
"""

import pandas as pd
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import (
    RESERVOIR_DATA_FILE, GROUNDWATER_DATA_FILE,
    CORPORATE_RISK_FILE, DISTRICT_RAINFALL_FILE,
    RESERVOIR_METADATA_FILE, TURBINE_PROFILES_FILE,
)

# Simple in-memory cache so we don't reload CSVs on every call
_CACHE = {}


def _load(path, parse_dates=None, cache_key=None):
    """Generic loader with optional caching and date parsing."""
    key = cache_key or str(path)
    if key in _CACHE:
        return _CACHE[key].copy()

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Dataset not found: {path}\n"
            "Run:  python data/generate_synthetic_data.py"
        )

    df = pd.read_csv(path, parse_dates=parse_dates)
    _CACHE[key] = df
    return df.copy()


# ── Public loaders ─────────────────────────────────────────────────────────────

def load_reservoir_data(reservoir_name=None):
    """
    Load daily reservoir time-series (36,530 rows).
    Optionally filter to one reservoir by name.
    """
    df = _load(RESERVOIR_DATA_FILE, parse_dates=["date"], cache_key="reservoir")

    # Add derived time features (used by ML models)
    df["day_of_year"] = df["date"].dt.dayofyear
    df["month"]       = df["date"].dt.month
    df["year"]        = df["date"].dt.year
    df["week"]        = df["date"].dt.isocalendar().week.astype(int)

    # Season: 1=Winter 2=Summer 3=Monsoon 4=Post-Monsoon
    df["season"] = df["month"].map(lambda m:
        3 if m in [6,7,8,9] else
        4 if m in [10,11]   else
        1 if m in [12,1,2]  else 2
    )

    if reservoir_name:
        df = df[df["reservoir_name"] == reservoir_name].reset_index(drop=True)
        if df.empty:
            raise ValueError(f"Reservoir '{reservoir_name}' not found.")
    return df


def load_groundwater_data(district=None):
    """Load quarterly district groundwater data (1,800 rows)."""
    df = _load(GROUNDWATER_DATA_FILE, cache_key="groundwater")
    if district:
        df = df[df["district"] == district].reset_index(drop=True)
    return df


def load_corporate_water_risk(sector=None, year=None):
    """Load corporate water risk data (329 rows)."""
    df = _load(CORPORATE_RISK_FILE, cache_key="corporate")
    if sector:
        df = df[df["sector"] == sector]
    if year:
        df = df[df["year"] == year]
    return df.reset_index(drop=True)


def load_district_rainfall(district=None):
    """Load monthly district rainfall data (2,400 rows)."""
    df = _load(DISTRICT_RAINFALL_FILE, cache_key="rainfall")
    if district:
        df = df[df["district"] == district].reset_index(drop=True)
    return df


def load_reservoir_metadata():
    """Load reservoir static metadata (10 rows)."""
    return _load(RESERVOIR_METADATA_FILE, cache_key="metadata")


def load_turbine_profiles(reservoir_name=None):
    """Load turbine efficiency hill-chart profiles (1,000 rows)."""
    df = _load(TURBINE_PROFILES_FILE, cache_key="turbine")
    if reservoir_name:
        df = df[df["reservoir_name"] == reservoir_name].reset_index(drop=True)
    return df


def clear_cache():
    """Clear in-memory cache (call if data files are regenerated)."""
    _CACHE.clear()


def dataset_summary():
    """Print a summary of all available datasets."""
    datasets = {
        "reservoir_data":       (RESERVOIR_DATA_FILE,     "date"),
        "groundwater_data":     (GROUNDWATER_DATA_FILE,   None),
        "corporate_water_risk": (CORPORATE_RISK_FILE,     None),
        "district_rainfall":    (DISTRICT_RAINFALL_FILE,  None),
        "reservoir_metadata":   (RESERVOIR_METADATA_FILE, None),
        "turbine_profiles":     (TURBINE_PROFILES_FILE,   None),
    }
    print(f"\n{'Dataset':<30} {'Rows':>8}  {'Columns':>8}  {'Size':>8}")
    print("-" * 60)
    for name, (path, _) in datasets.items():
        if os.path.exists(path):
            df   = pd.read_csv(path, nrows=0)
            size = os.path.getsize(path) / 1e6
            rows = sum(1 for _ in open(path)) - 1
            print(f"  {name:<28} {rows:>8,}  {len(df.columns):>8}  {size:>6.2f} MB")
        else:
            print(f"  {name:<28}  !! NOT FOUND — run generate_synthetic_data.py")


if __name__ == "__main__":
    dataset_summary()