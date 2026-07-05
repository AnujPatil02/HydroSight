import numpy as np
import pandas as pd
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from config.constants import ANOMALY_CONTAMINATION
from config.settings import MODEL_DIR


class AnomalyDetector:
    """
    Isolation Forest detects anomalies in reservoir operations.
    Flags: sudden storage collapse, inflow surge, unexpected demand spikes,
           sedimentation signals (long-term storage capacity reduction).
    """

    FEATURES = [
        "storage_pct", "inflow_mcm", "outflow_mcm",
        "rainfall_mm", "temperature_c", "generation_mw",
        "net_head_m", "flow_rate_mcm_day",
    ]

    def __init__(self, contamination=ANOMALY_CONTAMINATION):
        self.contamination = contamination
        self.model         = None
        self.scaler        = StandardScaler()
        self.feature_cols  = None
        self.threshold_    = None

    def fit(self, df: pd.DataFrame):
        """Train on historical data. Anomaly = bottom contamination% of scores."""
        self.feature_cols = [c for c in self.FEATURES if c in df.columns]
        X = df[self.feature_cols].dropna().values
        X_s = self.scaler.fit_transform(X)

        self.model = IsolationForest(
            n_estimators=200,
            contamination=self.contamination,
            random_state=42,
            n_jobs=-1,
        )
        self.model.fit(X_s)

        # Decision threshold from training scores
        scores = self.model.score_samples(X_s)
        self.threshold_ = np.percentile(scores, self.contamination * 100)
        print(f"  Anomaly detector trained | threshold={self.threshold_:.4f} "
              f"| contamination={self.contamination}")
        return self

    def detect(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Returns df with added columns:
            anomaly_score, is_anomaly, anomaly_type
        """
        df = df.copy()
        X  = df[self.feature_cols].ffill().values
        X_s = self.scaler.transform(X)

        scores      = self.model.score_samples(X_s)
        predictions = self.model.predict(X_s)  # -1=anomaly, 1=normal

        df["anomaly_score"] = np.round(scores, 4)
        df["is_anomaly"]    = predictions == -1
        df["anomaly_type"]  = df.apply(
            lambda row: self._classify_anomaly(row), axis=1
        )
        n_anomalies = df["is_anomaly"].sum()
        print(f"  Detected {n_anomalies} anomalies in {len(df)} records "
              f"({n_anomalies/len(df)*100:.1f}%)")
        return df

    def _classify_anomaly(self, row) -> str:
        """Rule-based anomaly type classification for detected anomalies."""
        if not row.get("is_anomaly", False):
            return "Normal"

        if "storage_pct" in row and row["storage_pct"] < 15:
            return "Storage Collapse"
        if "inflow_mcm" in row and row["inflow_mcm"] > row.get("spillway_capacity_mcm_day", 9e9):
            return "Inflow Surge"
        if "generation_mw" in row and row["generation_mw"] < 1:
            return "Generation Outage"
        if "net_head_m" in row and row["net_head_m"] < 40:
            return "Low Head / Sedimentation"
        return "Operational Anomaly"

    def get_anomaly_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        """Summary table of anomalies by type and month."""
        anomalies = df[df["is_anomaly"] == True].copy()
        if anomalies.empty:
            return pd.DataFrame()
        anomalies["month"] = pd.to_datetime(anomalies["date"]).dt.month
        summary = anomalies.groupby("anomaly_type").agg(
            count=("is_anomaly", "sum"),
            avg_score=("anomaly_score", "mean"),
        ).reset_index()
        return summary.sort_values("count", ascending=False)

    def save(self, filename="anomaly_detector"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "model":       self.model,
                "scaler":      self.scaler,
                "feature_cols": self.feature_cols,
                "threshold":   self.threshold_,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="anomaly_detector"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.model         = d["model"]
        self.scaler        = d["scaler"]
        self.feature_cols  = d["feature_cols"]
        self.threshold_    = d["threshold"]
        return self