import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.data_loader import load_corporate_water_risk


class BRSRParser:
    """
    Parses and scores BRSR (Business Responsibility & Sustainability Report)
    water disclosure quality from corporate_water_risk data.
    BRSR is mandatory for top 1000 NSE-listed companies from FY2022-23.
    """

    DISCLOSURE_FIELDS = [
        "water_intensity_m3_cr",
        "annual_withdrawal_mcm",
        "disclosure_quality_score",
        "brsr_disclosed",
    ]

    def __init__(self):
        self.df = None

    def load(self):
        self.df = load_corporate_water_risk()
        return self

    def get_disclosure_scorecard(self, company_name: str,
                                  year: int = None) -> dict:
        df = self.df.copy()
        if year:
            df = df[df["year"] == year]
        row = df[df["company_name"] == company_name]
        if row.empty:
            return {"error": "Company not found"}
        row = row.sort_values("year").iloc[-1]

        score   = row["disclosure_quality_score"]
        grade   = ("A" if score >= 8 else "B" if score >= 6 else
                   "C" if score >= 4 else "D")
        gaps    = []
        if score < 6:
            gaps.append("Water withdrawal data incomplete")
        if not row["brsr_disclosed"]:
            gaps.append("BRSR not filed")
        if row["water_intensity_m3_cr"] == 0:
            gaps.append("Water intensity not reported")

        return {
            "company":           company_name,
            "year":              int(row["year"]),
            "disclosure_score":  round(score, 2),
            "grade":             grade,
            "brsr_filed":        bool(row["brsr_disclosed"]),
            "water_intensity":   row["water_intensity_m3_cr"],
            "annual_withdrawal": row["annual_withdrawal_mcm"],
            "gaps":              gaps,
            "recommendation":    (
                "Strong disclosure. Maintain and expand Scope 3 water accounting."
                if grade in ["A", "B"] else
                "Improve BRSR water section. Add withdrawal, recycling, and intensity data."
            ),
        }

    def get_sector_disclosure_ranking(self, year: int = None) -> pd.DataFrame:
        df = self.df.copy()
        if year:
            df = df[df["year"] == year]
        else:
            df = df[df["year"] == df["year"].max()]

        return (
            df.groupby("sector")
            .agg(
                avg_disclosure=("disclosure_quality_score", "mean"),
                brsr_pct=("brsr_disclosed", "mean"),
                companies=("company_name", "nunique"),
            )
            .round(3)
            .sort_values("avg_disclosure", ascending=False)
            .reset_index()
        )