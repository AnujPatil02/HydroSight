import numpy as np
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.constants import (
    DROUGHT_ALERT_PCT, DROUGHT_LOOKAHEAD_DAYS,
    MIN_STORAGE_PCT, DEAD_STORAGE_PCT,
)
from utils.helpers import mw_loss_to_revenue, format_crore


class DroughtRiskAnalyzer:
    """
    Scans 90-day storage forecast for drought threshold crossings.
    Outputs: alert level, days-to-drought, estimated MW loss, revenue impact.
    """

    def __init__(self, capacity_mcm: float, installed_mw: float,
                 reservoir_name: str):
        self.capacity_mcm  = capacity_mcm
        self.installed_mw  = installed_mw
        self.reservoir_name = reservoir_name

    def analyze(self, forecast_df: pd.DataFrame,
                current_storage_pct: float) -> dict:
        """
        forecast_df must have columns: date, storage_pct_forecast
        Returns alert dict consumed by alert_engine.
        """
        alert = {
            "reservoir":          self.reservoir_name,
            "type":               "DROUGHT",
            "triggered":          False,
            "severity":           None,
            "current_storage_pct": round(current_storage_pct, 2),
            "days_to_drought":    None,
            "breach_date":        None,
            "breach_storage_pct": None,
            "estimated_mw_loss":  None,
            "revenue_impact_cr":  None,
            "confidence_pct":     None,
            "recommendation":     None,
        }

        fc = forecast_df.copy()
        fc = fc[fc["storage_pct_forecast"] <= DROUGHT_ALERT_PCT]

        if fc.empty:
            # Check if already below MIN_STORAGE_PCT
            if current_storage_pct <= MIN_STORAGE_PCT:
                alert["triggered"]   = True
                alert["severity"]    = "High"
                alert["days_to_drought"] = 0
                alert["recommendation"] = "Immediately reduce releases to conservation mode."
            return alert

        first_breach    = fc.iloc[0]
        days_to_drought = (first_breach["date"] - pd.Timestamp.today()).days
        breach_pct      = first_breach["storage_pct_forecast"]

        # Severity
        if breach_pct <= DEAD_STORAGE_PCT:
            severity = "Critical"
        elif breach_pct <= 20:
            severity = "Critical"
        elif breach_pct <= DROUGHT_ALERT_PCT:
            severity = "High"
        else:
            severity = "Moderate"

        # MW loss: proportional to storage drop below MIN_STORAGE_PCT
        storage_deficit_pct = max(0, MIN_STORAGE_PCT - breach_pct)
        mw_loss = self.installed_mw * (storage_deficit_pct / 100) * 0.6
        revenue = mw_loss_to_revenue(mw_loss, days=max(1, days_to_drought))

        # Confidence from forecast interval width (if available)
        if "forecast_upper" in forecast_df.columns and "forecast_lower" in forecast_df.columns:
            avg_width = (forecast_df["forecast_upper"] - forecast_df["forecast_lower"]).mean()
            confidence = max(50, 100 - (avg_width / self.capacity_mcm * 100))
        else:
            confidence = 75.0

        alert.update({
            "triggered":          True,
            "severity":           severity,
            "days_to_drought":    max(0, days_to_drought),
            "breach_date":        first_breach["date"].strftime("%Y-%m-%d"),
            "breach_storage_pct": round(breach_pct, 2),
            "estimated_mw_loss":  round(mw_loss, 1),
            "revenue_impact_cr":  round(revenue, 2),
            "confidence_pct":     round(confidence, 1),
            "recommendation":     self._get_recommendation(severity, days_to_drought),
        })
        return alert

    def _get_recommendation(self, severity, days):
        if severity == "Critical":
            return (f"CRITICAL: Activate emergency conservation protocol. "
                    f"Reduce all non-essential releases immediately. "
                    f"Notify downstream irrigation boards.")
        elif severity == "High":
            return (f"HIGH RISK in {days} days: Shift to Water Security scenario. "
                    f"Reduce generation releases by 30%. "
                    f"Begin demand-side management coordination.")
        else:
            return (f"MODERATE: Monitor closely. Consider incremental "
                    f"release reduction of 15% over next 2 weeks.")

    def conservation_schedule(self, current_release_mcm: float,
                               days_to_drought: int, n_days: int = 30) -> np.ndarray:
        """
        Recommended conservation release schedule.
        Linearly reduces releases to ecological minimum over the alert window.
        """
        from config.constants import ECOLOGICAL_FLOW_MCM
        target = ECOLOGICAL_FLOW_MCM * 2
        return np.linspace(current_release_mcm, target, n_days)