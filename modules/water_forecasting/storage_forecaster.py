"""
StorageForecaster — main interface for Module 1.
Wraps LSTM + Prophet, provides unified forecast + 90-day projection.
This is what the dashboard and other modules call.
"""

import pandas as pd
import numpy as np
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from modules.water_forecasting.lstm_model    import LSTMWaterForecaster
from modules.water_forecasting.prophet_model import ProphetWaterForecaster
from modules.water_forecasting.inflow_processor import clean_inflow
from utils.metrics import compare_models
from config.constants import (
    WATER_FORECAST_DAYS, DROUGHT_ALERT_PCT, FLOOD_ALERT_PCT
)


class StorageForecaster:
    """
    High-level interface for water storage forecasting.

    Usage:
        sf = StorageForecaster(reservoir_name="Bhakra Nangal")
        sf.fit(df)
        forecast_df = sf.forecast(horizon=90)
        alerts      = sf.check_thresholds(forecast_df)
    """

    def __init__(self, reservoir_name: str, use_lstm=True, use_prophet=True):
        self.reservoir_name = reservoir_name
        self.use_lstm       = use_lstm
        self.use_prophet    = use_prophet
        self.lstm           = LSTMWaterForecaster() if use_lstm   else None
        self.prophet        = ProphetWaterForecaster() if use_prophet else None
        self.capacity_mcm_  = None
        self.benchmark_     = None

    def fit(self, df: pd.DataFrame):
        """Train both models. Compare on test set."""
        df = clean_inflow(df)
        self.capacity_mcm_ = df["capacity_mcm"].iloc[0]
        results = []

        if self.use_lstm:
            print(f"\n{'='*50}\n  Training LSTM — {self.reservoir_name}\n{'='*50}")
            self.lstm.fit(df)
            results.append(self.lstm.test_metrics_)

        if self.use_prophet:
            print(f"\n{'='*50}\n  Training Prophet — {self.reservoir_name}\n{'='*50}")
            try:
                self.prophet.fit(df)
                results.append(self.prophet.test_metrics_)
            except ImportError as e:
                print(f"  Skipping Prophet: {e}")
                self.use_prophet = False

        if len(results) > 1:
            self.benchmark_ = compare_models(results)
        return self

    def forecast(self, df: pd.DataFrame, horizon=90) -> pd.DataFrame:
        """
        Return 90-day forecast from best available model.
        Prefers LSTM; falls back to Prophet.
        Adds storage_pct and confidence band columns.
        """
        if self.use_lstm and self.lstm.model is not None:
            fc = self.lstm.forecast_future(df, horizon=horizon)
            fc["model_used"] = "LSTM"
        elif self.use_prophet and self.prophet.model is not None:
            fc = self.prophet.forecast_future(horizon=horizon)
            fc["model_used"] = "Prophet"
        else:
            raise RuntimeError("No trained model available. Call fit() first.")

        # Derive storage_pct
        fc["storage_pct_forecast"] = (
            fc["storage_mcm_forecast"] / self.capacity_mcm_ * 100
        ).round(2)

        # Add simple confidence band (±5% of forecast, or use MAPIE in Module 2)
        fc["forecast_lower"] = fc.get("forecast_lower",
            fc["storage_mcm_forecast"] * 0.95)
        fc["forecast_upper"] = fc.get("forecast_upper",
            fc["storage_mcm_forecast"] * 1.05)

        return fc

    def check_thresholds(self, forecast_df: pd.DataFrame) -> list:
        """
        Scan forecast for drought / flood threshold crossings.
        Returns list of alert dicts consumed by risk_intelligence module.
        """
        alerts = []
        for _, row in forecast_df.iterrows():
            pct = row["storage_pct_forecast"]
            if pct <= DROUGHT_ALERT_PCT:
                alerts.append({
                    "type":          "DROUGHT",
                    "date":          row["date"],
                    "storage_pct":   pct,
                    "reservoir":     self.reservoir_name,
                    "severity":      "Critical" if pct <= 20 else "High",
                })
            elif pct >= FLOOD_ALERT_PCT:
                alerts.append({
                    "type":          "FLOOD",
                    "date":          row["date"],
                    "storage_pct":   pct,
                    "reservoir":     self.reservoir_name,
                    "severity":      "Critical",
                })
        return alerts

    def get_water_balance(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Returns daily water balance components for dashboard chart.
        water_balance = inflow - outflow - evaporation
        """
        cols = ["date", "inflow_mcm", "outflow_mcm", "evaporation_mcm", "storage_mcm"]
        wb = df[cols].copy()
        wb["net_balance_mcm"] = (
            wb["inflow_mcm"] - wb["outflow_mcm"] - wb["evaporation_mcm"]
        ).round(2)
        return wb