"""
Prophet Generation Forecaster — baseline model for benchmarking.
Trend + seasonality only; cannot capture head/flow non-linearity.
"""

import numpy as np
import pandas as pd
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.metrics import evaluate_model
from utils.preprocessor import time_split
from config.settings import MODEL_DIR
from config.constants import TARGET_GENERATION


class ProphetGenerationForecaster:

    def __init__(self, changepoint_prior=0.05):
        self.changepoint_prior = changepoint_prior
        self.model             = None
        self.test_metrics_     = None
        self.installed_mw_     = None

    def fit(self, df: pd.DataFrame):
        try:
            from prophet import Prophet
        except ImportError:
            raise ImportError("pip install prophet")

        self.installed_mw_ = df["installed_mw"].iloc[0]
        train, val, test   = time_split(df)

        def to_prophet(d):
            return d.rename(columns={"date": "ds", TARGET_GENERATION: "y"})[
                ["ds", "y", "storage_pct", "net_head_m", "rainfall_mm"]
            ]

        m = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=False,
            daily_seasonality=False,
            changepoint_prior_scale=self.changepoint_prior,
        )
        for reg in ["storage_pct", "net_head_m", "rainfall_mm"]:
            m.add_regressor(reg)

        m.fit(to_prophet(train))
        self.model = m

        future  = to_prophet(test)[["ds", "storage_pct", "net_head_m", "rainfall_mm"]]
        fc      = m.predict(future)
        y_pred  = np.clip(fc["yhat"].values, 0, self.installed_mw_)
        y_true  = test[TARGET_GENERATION].values

        self.test_metrics_ = evaluate_model(y_true, y_pred, "Prophet-Gen")
        self.test_metrics_["y_true"] = y_true
        self.test_metrics_["y_pred"] = y_pred
        return self

    def forecast_future(self, horizon=30, avg_storage_pct=65.0,
                        avg_head=75.0, avg_rainfall=15.0) -> pd.DataFrame:
        future = self.model.make_future_dataframe(periods=horizon)
        future["storage_pct"] = avg_storage_pct
        future["net_head_m"]  = avg_head
        future["rainfall_mm"] = avg_rainfall
        fc = self.model.predict(future)
        res = fc[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(horizon)
        res = res.rename(columns={
            "ds": "date", "yhat": "generation_mw_forecast",
            "yhat_lower": "forecast_lower", "yhat_upper": "forecast_upper",
        })
        res["generation_mw_forecast"] = np.clip(
            res["generation_mw_forecast"], 0, self.installed_mw_)
        return res.reset_index(drop=True)

    def save(self, filename="prophet_generation"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "model":        self.model,
                "test_metrics": self.test_metrics_,
                "installed_mw": self.installed_mw_,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="prophet_generation"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.model         = d["model"]
        self.test_metrics_ = d["test_metrics"]
        self.installed_mw_ = d["installed_mw"]
        return self