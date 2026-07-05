"""
XGBoost Generation Forecaster — primary model.
Captures non-linear interactions: head × flow × season × turbine load.
"""

import numpy as np
import pandas as pd
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from xgboost import XGBRegressor
from utils.preprocessor import build_generation_features, time_split, scale_features
from utils.metrics import evaluate_model
from modules.generation_forecasting.turbine_efficiency import add_turbine_features
from config.settings import MODEL_DIR
from config.constants import TARGET_GENERATION

FEATURES = [
    "storage_pct", "net_head_m", "flow_rate_mcm_day",
    "turbine_efficiency", "rainfall_mm", "temperature_c", "inflow_mcm",
    "month_sin", "month_cos", "doy_sin", "doy_cos", "season",
    "computed_net_head_m", "flow_m3s", "flow_fraction",
    "computed_efficiency", "load_factor",
    "generation_mw_lag1", "generation_mw_lag3", "generation_mw_lag7",
    "storage_pct_lag1",   "storage_pct_lag7",
    "net_head_m_lag1",    "net_head_m_lag3",
    "generation_mw_roll7_mean",  "generation_mw_roll14_mean",
    "inflow_mcm_roll7_mean",
]


class XGBoostGenerationForecaster:

    def __init__(self, n_estimators=500, max_depth=6, learning_rate=0.05,
                 subsample=0.8, colsample_bytree=0.8, random_state=42):
        self.params = dict(
            n_estimators=n_estimators, max_depth=max_depth,
            learning_rate=learning_rate, subsample=subsample,
            colsample_bytree=colsample_bytree, random_state=random_state,
            objective="reg:squarederror", tree_method="hist",
            early_stopping_rounds=30,
        )
        self.model        = None
        self.feature_cols = None
        self.scaler       = None
        self.test_metrics_= None
        self.capacity_mcm_= None
        self.installed_mw_= None

    def fit(self, df: pd.DataFrame, verbose=50):
        print("\n[XGBoost] Building generation features ...")
        df = add_turbine_features(df)
        df = build_generation_features(df)

        self.capacity_mcm_ = df["capacity_mcm"].iloc[0]
        self.installed_mw_ = df["installed_mw"].iloc[0]

        self.feature_cols = [c for c in FEATURES if c in df.columns]
        print(f"  Features: {len(self.feature_cols)}")

        train, val, test = time_split(df)

        X_tr = train[self.feature_cols].values
        X_v  = val[self.feature_cols].values
        X_te = test[self.feature_cols].values
        y_tr = train[TARGET_GENERATION].values
        y_v  = val[TARGET_GENERATION].values
        y_te = test[TARGET_GENERATION].values

        # Scale
        X_tr_s, X_v_s, X_te_s, self.scaler = scale_features(X_tr, X_v, X_te)

        self.model = XGBRegressor(**self.params)
        self.model.fit(
            X_tr_s, y_tr,
            eval_set=[(X_v_s, y_v)],
            verbose=verbose,
        )

        y_pred = np.clip(self.model.predict(X_te_s), 0, self.installed_mw_)
        self.test_metrics_ = evaluate_model(y_te, y_pred, "XGBoost")
        self.test_metrics_["y_true"] = y_te
        self.test_metrics_["y_pred"] = y_pred
        return self

    def predict(self, df):
  

        df = add_turbine_features(df.copy())
        df = build_generation_features(df)

    # Remove rows with missing engineered features
        df = df.dropna().reset_index(drop=True)

        if len(df) == 0:
            raise ValueError(
            "No valid rows available after feature engineering. "
            "Prediction requires sufficient historical data "
            "for lag/rolling features."
            )

        X = self.scaler.transform(df[self.feature_cols].values)

        preds = self.model.predict(X)

        return preds

    def get_feature_importance(self) -> pd.DataFrame:
        """Returns feature importance as DataFrame (used by XAI module)."""
        imp = self.model.feature_importances_
        return pd.DataFrame({
            "feature":    self.feature_cols,
            "importance": imp,
        }).sort_values("importance", ascending=False).reset_index(drop=True)

    def save(self, filename="xgb_generation"):
        os.makedirs(MODEL_DIR, exist_ok=True)
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "wb") as f:
            pickle.dump({
                "model":        self.model,
                "feature_cols": self.feature_cols,
                "scaler":       self.scaler,
                "test_metrics": self.test_metrics_,
                "capacity_mcm": self.capacity_mcm_,
                "installed_mw": self.installed_mw_,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="xgb_generation"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.model         = d["model"]
        self.feature_cols  = d["feature_cols"]
        self.scaler        = d["scaler"]
        self.test_metrics_ = d["test_metrics"]
        self.capacity_mcm_ = d["capacity_mcm"]
        self.installed_mw_ = d["installed_mw"]
        return self