import numpy as np
import pandas as pd
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import shap
from utils.data_loader import load_reservoir_data
from modules.generation_forecasting.turbine_efficiency import add_turbine_features
from utils.preprocessor import build_generation_features
from config.settings import MODEL_DIR


class SHAPExplainer:
    """
    SHAP explanations for XGBoost generation forecasting model.
    Provides global (portfolio) and local (per-day) explanations.
    """

    def __init__(self):
        self.explainer      = None
        self.shap_values    = None
        self.feature_cols   = None
        self.X_explain      = None
        self.feature_names  = None

    def fit(self, xgb_forecaster, df: pd.DataFrame):
        """
        xgb_forecaster: fitted XGBoostGenerationForecaster
        df: reservoir dataframe
        """
        print("\n[SHAP] Building explainer ...")
        df_feat = add_turbine_features(df)
        df_feat = build_generation_features(df_feat)

        self.feature_cols  = xgb_forecaster.feature_cols
        self.feature_names = self.feature_cols

        X = xgb_forecaster.scaler.transform(
            df_feat[self.feature_cols].values
        )
        self.X_explain = X

        # TreeExplainer is fast and exact for XGBoost
        self.explainer   = shap.TreeExplainer(xgb_forecaster.model)
        self.shap_values = self.explainer.shap_values(X)
        print(f"  SHAP values computed | shape={self.shap_values.shape}")
        return self

    def global_importance(self, top_n: int = 15) -> pd.DataFrame:
        """
        Mean absolute SHAP value per feature — global importance.
        """
        mean_abs = np.abs(self.shap_values).mean(axis=0)
        df = pd.DataFrame({
            "feature":    self.feature_names,
            "importance": mean_abs,
        }).sort_values("importance", ascending=False).head(top_n)
        return df.reset_index(drop=True)

    def local_explanation(self, day_index: int) -> dict:
        """
        SHAP explanation for a single prediction (day_index row).
        Returns feature contributions sorted by absolute impact.
        """
        sv   = self.shap_values[day_index]
        base = float(self.explainer.expected_value)
        contributions = pd.DataFrame({
            "feature":      self.feature_names,
            "shap_value":   sv,
            "feature_value": self.X_explain[day_index],
        }).sort_values("shap_value", key=abs, ascending=False)

        return {
            "base_value":     round(base, 3),
            "prediction":     round(base + sv.sum(), 3),
            "contributions":  contributions.head(10).reset_index(drop=True),
        }

    def get_narrative(self, day_index: int,
                      date_label: str = "Today") -> str:
        """
        Plain-English explanation of what's driving generation forecast.
        Used in dashboard SHAP panel.
        """
        exp   = self.local_explanation(day_index)
        top3  = exp["contributions"].head(3)
        lines = [f"Generation forecast for {date_label}: "
                 f"{exp['prediction']:.0f} MW"]
        for _, row in top3.iterrows():
            direction = "increased" if row["shap_value"] > 0 else "decreased"
            lines.append(
                f"  • {row['feature']} {direction} forecast by "
                f"{abs(row['shap_value']):.1f} MW"
            )
        return "\n".join(lines)

    def seasonal_importance(self, df_dates: pd.Series,
                             top_n: int = 8) -> pd.DataFrame:
        """
        Average SHAP values per season for top features.
        Shows which features matter most in monsoon vs summer etc.
        """
        seasons = df_dates.dt.month.map(lambda m:
            "Monsoon"      if m in [6,7,8,9]  else
            "Post-Monsoon" if m in [10,11]    else
            "Winter"       if m in [12,1,2]   else "Summer"
        ).values[-len(self.shap_values):]

        top_features = self.global_importance(top_n)["feature"].tolist()
        feat_idx     = [self.feature_names.index(f) for f in top_features
                        if f in self.feature_names]

        records = []
        for season in ["Monsoon","Post-Monsoon","Winter","Summer"]:
            mask = seasons == season
            if mask.sum() == 0:
                continue
            sv_season = self.shap_values[mask]
            for i, feat in zip(feat_idx, top_features):
                records.append({
                    "season":     season,
                    "feature":    feat,
                    "mean_shap":  round(float(np.mean(sv_season[:, i])), 4),
                })
        return pd.DataFrame(records)

    def save(self, filename="shap_explainer"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "explainer":    self.explainer,
                "shap_values":  self.shap_values,
                "feature_cols": self.feature_cols,
                "X_explain":    self.X_explain,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="shap_explainer"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.explainer    = d["explainer"]
        self.shap_values  = d["shap_values"]
        self.feature_cols = d["feature_cols"]
        self.feature_names= d["feature_cols"]
        self.X_explain    = d["X_explain"]
        return self