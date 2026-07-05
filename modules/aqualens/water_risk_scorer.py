import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.data_loader import load_corporate_water_risk
from utils.helpers import risk_color, stress_emoji
from config.constants import (
    RISK_CRITICAL_SCORE, RISK_HIGH_SCORE,
    RISK_MODERATE_SCORE, RISK_LOW_SCORE,
)

WEIGHTS = {
    "basin_stress_score":           0.30,
    "groundwater_depletion_score":  0.25,
    "rainfall_deficit_score":       0.20,
    "disclosure_quality_score":     0.15,  # inverted — poor disclosure = higher risk
    "water_intensity_score":        0.10,
}


class WaterRiskScorer:
    """
    Scores companies Low → Critical based on basin stress,
    groundwater depletion, rainfall deficit, and disclosure quality.
    """

    def __init__(self):
        self.df = None

    def load(self, year: int = 2024):
        self.df = load_corporate_water_risk()
        latest_year = self.df["year"].max()
        self.df = self.df[self.df["year"] == latest_year].copy()
        return self

    def score_company(self, company_name: str) -> dict:
        row = self.df[self.df["company_name"] == company_name]
        if row.empty:
            return {"error": f"{company_name} not found"}
        row = row.iloc[0]
        return {
            "company":           company_name,
            "sector":            row["sector"],
            "basin":             row["basin"],
            "water_risk_score":  row["water_risk_score"],
            "risk_category":     row["risk_category"],
            "color":             risk_color(row["risk_category"]),
            "emoji":             stress_emoji(row["risk_category"]),
            "components": {
                "basin_stress":    row["basin_stress_score"],
                "gw_depletion":    row["groundwater_depletion_score"],
                "rainfall_deficit": row["rainfall_deficit_score"],
                "disclosure":      row["disclosure_quality_score"],
                "water_intensity": row["water_intensity_m3_cr"],
            },
            "brsr_disclosed":    row["brsr_disclosed"],
            "annual_withdrawal": row["annual_withdrawal_mcm"],
        }

    def get_sector_risk_summary(self) -> pd.DataFrame:
        return (
            self.df.groupby("sector")
            .agg(
                avg_score=("water_risk_score", "mean"),
                max_score=("water_risk_score", "max"),
                companies=("company_name", "nunique"),
                critical_count=("risk_category", lambda x: (x == "Critical").sum()),
                high_count=("risk_category", lambda x: (x == "High").sum()),
            )
            .round(2)
            .sort_values("avg_score", ascending=False)
            .reset_index()
        )

    def get_basin_risk_summary(self) -> pd.DataFrame:
        return (
            self.df.groupby("basin")
            .agg(
                avg_score=("water_risk_score", "mean"),
                companies=("company_name", "nunique"),
                avg_withdrawal=("annual_withdrawal_mcm", "mean"),
            )
            .round(2)
            .sort_values("avg_score", ascending=False)
            .reset_index()
        )

    def get_top_risk_companies(self, n: int = 10) -> pd.DataFrame:
        return (
            self.df.nlargest(n, "water_risk_score")[
                ["company_name", "sector", "basin", "state",
                 "water_risk_score", "risk_category", "annual_withdrawal_mcm"]
            ].reset_index(drop=True)
        )

    def get_trend(self, company_name: str) -> pd.DataFrame:
        """Year-on-year risk score trend for a company."""
        df_all = load_corporate_water_risk()
        trend  = df_all[df_all["company_name"] == company_name][
            ["year", "water_risk_score", "risk_category", "disclosure_quality_score"]
        ].sort_values("year")
        return trend.reset_index(drop=True)