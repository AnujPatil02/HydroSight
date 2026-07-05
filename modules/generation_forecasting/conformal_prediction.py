import numpy as np
import pandas as pd
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from utils.preprocessor import build_generation_features, time_split
from modules.generation_forecasting.turbine_efficiency import add_turbine_features
from utils.metrics import coverage_rate, interval_width
from config.settings import MODEL_DIR
from config.constants import TARGET_GENERATION
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor


class ConformalGenerationForecaster:
    """
    Manual split-conformal prediction intervals for XGBoost.
    No MAPIE dependency — works with any sklearn version.
    Method: calibration residuals → symmetric coverage guarantee.
    """

    def __init__(self, alpha=0.10):
        self.alpha         = alpha
        self.model         = None
        self.scaler        = None
        self.feature_cols  = None
        self.installed_mw_ = None
        self.q_hat_        = None   # conformal quantile
        self.coverage_     = None
        self.width_        = None

    def fit(self, df: pd.DataFrame, xgb_model=None):
        print("\n[Conformal] Fitting prediction intervals ...")
        df = add_turbine_features(df)
        df = build_generation_features(df)

        if xgb_model is not None:
            self.feature_cols  = xgb_model.feature_cols
            self.installed_mw_ = xgb_model.installed_mw_
        else:
            from modules.generation_forecasting.xgboost_model import FEATURES
            self.feature_cols  = [c for c in FEATURES if c in df.columns]
            self.installed_mw_ = float(df["installed_mw"].iloc[0])

        train, val, test = time_split(df)

        # Fit scaler on train only
        self.scaler  = StandardScaler()
        X_train = self.scaler.fit_transform(train[self.feature_cols].values)
        X_val   = self.scaler.transform(val[self.feature_cols].values)
        X_test  = self.scaler.transform(test[self.feature_cols].values)
        y_train = train[TARGET_GENERATION].values
        y_val   = val[TARGET_GENERATION].values
        y_test  = test[TARGET_GENERATION].values

        # Train fresh XGBoost (no early stopping)
        self.model = XGBRegressor(
            n_estimators=300, max_depth=5, learning_rate=0.05,
            subsample=0.8, random_state=42, tree_method="hist",
        )
        self.model.fit(X_train, y_train)

        # Conformal calibration on validation set
        val_preds  = self.model.predict(X_val)
        residuals  = np.abs(y_val - val_preds)

        # Quantile at (1-alpha) level with finite-sample correction
        n          = len(residuals)
        level      = np.ceil((n + 1) * (1 - self.alpha)) / n
        level      = min(level, 1.0)
        self.q_hat_ = float(np.quantile(residuals, level))

        # Evaluate coverage on test set
        test_preds = self.model.predict(X_test)
        lower      = np.clip(test_preds - self.q_hat_, 0, self.installed_mw_)
        upper      = np.clip(test_preds + self.q_hat_, 0, self.installed_mw_)

        self.coverage_ = coverage_rate(y_test, lower, upper)
        self.width_    = interval_width(lower, upper)

        print(f"  q_hat (conformal quantile): {self.q_hat_:.2f} MW")
        print(f"  Coverage: {self.coverage_:.3f}  (target >= {1-self.alpha:.2f})")
        print(f"  Avg interval width: {self.width_:.1f} MW")
        return self

    def predict_with_intervals(self, df: pd.DataFrame) -> pd.DataFrame:
        df_feat = add_turbine_features(df)
        df_feat = build_generation_features(df_feat)
        X       = self.scaler.transform(df_feat[self.feature_cols].values)
        preds   = self.model.predict(X)

        result  = df_feat[["date"]].copy().reset_index(drop=True)
        result["generation_mw_p50"] = np.round(np.clip(preds, 0, self.installed_mw_), 2)
        result["generation_mw_p10"] = np.round(np.clip(preds - self.q_hat_, 0, self.installed_mw_), 2)
        result["generation_mw_p90"] = np.round(np.clip(preds + self.q_hat_, 0, self.installed_mw_), 2)
        result["interval_width_mw"] = np.round(self.q_hat_ * 2, 2)
        return result

    def save(self, filename="mapie_generation"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "model": self.model, "scaler": self.scaler,
                "feature_cols": self.feature_cols,
                "installed_mw": self.installed_mw_,
                "q_hat": self.q_hat_, "coverage": self.coverage_,
                "width": self.width_, "alpha": self.alpha,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="mapie_generation"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.model         = d["model"]
        self.scaler        = d["scaler"]
        self.feature_cols  = d["feature_cols"]
        self.installed_mw_ = d["installed_mw"]
        self.q_hat_        = d["q_hat"]
        self.coverage_     = d["coverage"]
        self.width_        = d["width"]
        self.alpha         = d["alpha"]
        return self