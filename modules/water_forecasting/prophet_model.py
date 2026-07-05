"""
Prophet Water Level Forecaster (baseline model).
Uses Facebook Prophet for trend + seasonality decomposition.
Serves as interpretable baseline vs LSTM.
"""

import pandas as pd
import numpy as np
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.metrics import evaluate_model
from utils.preprocessor import time_split
from config.settings import MODEL_DIR
from config.constants import TARGET_WATER, WATER_FORECAST_DAYS


class ProphetWaterForecaster:
    """
    Prophet-based storage forecasting.
    Strengths: interpretable trend/seasonality decomposition, handles missing data.
    Weaknesses: cannot capture non-linear feature interactions (hence LSTM wins).

    Install: pip install prophet
    """

    def __init__(self, yearly_seasonality=True, weekly_seasonality=False,
                 daily_seasonality=False, changepoint_prior=0.1):
        self.yearly_seasonality  = yearly_seasonality
        self.weekly_seasonality  = weekly_seasonality
        self.daily_seasonality   = daily_seasonality
        self.changepoint_prior   = changepoint_prior
        self.model               = None
        self.test_metrics_       = None
        self.capacity_mcm_       = None

    def fit(self, df: pd.DataFrame):
        """
        Fit Prophet on training split.
        Prophet expects columns: ds (datetime) and y (target).
        Regressors: rainfall_mm, inflow_mcm, temperature_c.
        """
        try:
            from prophet import Prophet
        except ImportError:
            raise ImportError("Install prophet: pip install prophet")

        train, val, test = time_split(df)
        self.capacity_mcm_ = df["capacity_mcm"].iloc[0]

        # Build Prophet input
        def to_prophet(d):
            return d.rename(columns={"date": "ds", TARGET_WATER: "y"})[
                ["ds", "y", "rainfall_mm", "inflow_mcm", "temperature_c"]
            ]

        train_p = to_prophet(train)
        test_p  = to_prophet(test)

        self.model = Prophet(
            yearly_seasonality  = self.yearly_seasonality,
            weekly_seasonality  = self.weekly_seasonality,
            daily_seasonality   = self.daily_seasonality,
            changepoint_prior_scale = self.changepoint_prior,
        )
        # Add regressors
        for reg in ["rainfall_mm", "inflow_mcm", "temperature_c"]:
            self.model.add_regressor(reg)

        self.model.fit(train_p)

        # Evaluate on test
        future   = test_p[["ds", "rainfall_mm", "inflow_mcm", "temperature_c"]]
        forecast = self.model.predict(future)
        y_pred   = forecast["yhat"].values
        y_true   = test_p["y"].values

        # Clamp to valid storage range
        y_pred = np.clip(y_pred, 0, self.capacity_mcm_)
        self.test_metrics_ = evaluate_model(y_true, y_pred, "Prophet")
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """Predict storage for dates in df."""
        future = df.rename(columns={"date": "ds"})[
            ["ds", "rainfall_mm", "inflow_mcm", "temperature_c"]
        ]
        forecast = self.model.predict(future)
        return np.clip(forecast["yhat"].values, 0, self.capacity_mcm_)

    def forecast_future(self, horizon=90,
                        avg_rainfall=15.0, avg_inflow=None) -> pd.DataFrame:
        """
        Forecast `horizon` days into the future.
        Uses average regressor values as future inputs.
        """
        future = self.model.make_future_dataframe(periods=horizon)
        future["rainfall_mm"]   = avg_rainfall
        future["inflow_mcm"]    = avg_inflow or 50.0
        future["temperature_c"] = 28.0
        forecast = self.model.predict(future)
        result   = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(horizon)
        result   = result.rename(columns={
            "ds":         "date",
            "yhat":       "storage_mcm_forecast",
            "yhat_lower": "forecast_lower",
            "yhat_upper": "forecast_upper",
        })
        result["storage_mcm_forecast"] = np.clip(
            result["storage_mcm_forecast"], 0, self.capacity_mcm_)
        return result.reset_index(drop=True)

    def get_components(self) -> dict:
        """Return trend + seasonality component names (for dashboard)."""
        if self.model:
            return {
                "trend":    "Long-term storage trend",
                "yearly":   "Annual monsoon cycle",
                "regressors": ["rainfall_mm", "inflow_mcm", "temperature_c"],
            }
        return {}

    def save(self, filename="prophet_water"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "model":        self.model,
                "test_metrics": self.test_metrics_,
                "capacity_mcm": self.capacity_mcm_,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="prophet_water"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            data = pickle.load(f)
        self.model         = data["model"]
        self.test_metrics_ = data["test_metrics"]
        self.capacity_mcm_ = data["capacity_mcm"]
        print(f"  Loaded Prophet from {path}")
        return self