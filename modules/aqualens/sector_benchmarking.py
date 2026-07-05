import pandas as pd
import numpy as np
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from utils.data_loader import load_corporate_water_risk
from config.settings import MODEL_DIR


CLUSTER_FEATURES = [
    "basin_stress_score", "groundwater_depletion_score",
    "rainfall_deficit_score", "water_intensity_m3_cr",
    "annual_withdrawal_mcm", "disclosure_quality_score",
]

ARCHETYPE_LABELS = {
    0: "Water-Intensive High-Stress",
    1: "Moderate Risk Disclosing",
    2: "Low Risk Well-Managed",
    3: "High Stress Low Disclosure",
}


class SectorBenchmarking:
    """
    K-Means clustering groups companies into water-risk archetypes.
    Used for ESG sector benchmarking in AquaLens dashboard.
    """

    def __init__(self, n_clusters: int = 4):
        self.n_clusters = n_clusters
        self.kmeans     = None
        self.scaler     = StandardScaler()
        self.df         = None
        self.clustered_ = None

    def fit(self, year: int = None):
        df = load_corporate_water_risk()
        if year:
            df = df[df["year"] == year]
        else:
            df = df[df["year"] == df["year"].max()]

        self.df = df.copy()
        X = df[CLUSTER_FEATURES].fillna(df[CLUSTER_FEATURES].mean()).values
        X_s = self.scaler.fit_transform(X)

        self.kmeans = KMeans(
            n_clusters=self.n_clusters,
            random_state=42, n_init=10
        )
        labels = self.kmeans.fit_predict(X_s)

        self.clustered_ = df.copy()
        self.clustered_["cluster_id"]    = labels
        self.clustered_["archetype"] = [
            ARCHETYPE_LABELS.get(l, f"Cluster {l}") for l in labels
        ]
        print(f"  Sector clustering done | {self.n_clusters} archetypes")
        return self

    def get_company_archetype(self, company_name: str) -> dict:
        if self.clustered_ is None:
            raise RuntimeError("Call fit() first")
        row = self.clustered_[self.clustered_["company_name"] == company_name]
        if row.empty:
            return {}
        row = row.iloc[0]
        return {
            "company":   company_name,
            "archetype": row["archetype"],
            "cluster_id": int(row["cluster_id"]),
            "sector":    row["sector"],
            "risk_score": row["water_risk_score"],
        }

    def get_archetype_summary(self) -> pd.DataFrame:
        return (
            self.clustered_.groupby("archetype")
            .agg(
                companies=("company_name", "nunique"),
                avg_risk_score=("water_risk_score", "mean"),
                avg_withdrawal=("annual_withdrawal_mcm", "mean"),
                top_sector=("sector", lambda x: x.value_counts().index[0]),
            )
            .round(2)
            .reset_index()
        )

    def get_sector_position(self, sector: str) -> pd.DataFrame:
        """All companies in a sector with their archetype and risk score."""
        if self.clustered_ is None:
            raise RuntimeError("Call fit() first")
        return (
            self.clustered_[self.clustered_["sector"] == sector][
                ["company_name", "archetype", "water_risk_score",
                 "risk_category", "annual_withdrawal_mcm"]
            ]
            .sort_values("water_risk_score", ascending=False)
            .reset_index(drop=True)
        )

    def save(self, filename="sector_benchmark"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "kmeans":     self.kmeans,
                "scaler":     self.scaler,
                "clustered":  self.clustered_,
            }, f)
        print(f"  Saved → {path}")

    def load(self, filename="sector_benchmark"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.kmeans     = d["kmeans"]
        self.scaler     = d["scaler"]
        self.clustered_ = d["clustered"]
        return self