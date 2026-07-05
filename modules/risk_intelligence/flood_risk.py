import numpy as np
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.constants import (
    FLOOD_ALERT_PCT, FLOOD_RISK_PCT,
    FLOOD_LOOKAHEAD_HOURS, ECOLOGICAL_FLOW_MCM,
)
from utils.helpers import format_mcm


class FloodRiskAnalyzer:
    """
    Detects flood risk from storage forecast + 72-hour inflow surge.
    Generates pre-emptive controlled release recommendation.
    """

    def __init__(self, capacity_mcm: float, spillway_mcm: float,
                 reservoir_name: str):
        self.capacity_mcm   = capacity_mcm
        self.spillway_mcm   = spillway_mcm
        self.reservoir_name = reservoir_name

    def analyze(self, forecast_df: pd.DataFrame,
                current_storage_pct: float,
                inflow_72h: float = None) -> dict:
        """
        forecast_df: columns date, storage_pct_forecast
        inflow_72h:  total forecast inflow over next 72 hours (MCM)
        """
        alert = {
            "reservoir":           self.reservoir_name,
            "type":                "FLOOD",
            "triggered":           False,
            "severity":            None,
            "current_storage_pct": round(current_storage_pct, 2),
            "breach_date":         None,
            "peak_storage_pct":    None,
            "inflow_72h_mcm":      inflow_72h,
            "spillway_pct_used":   None,
            "recommended_release": None,
            "release_timing":      None,
            "confidence_pct":      None,
            "recommendation":      None,
        }

        # Check forecast breach
        fc = forecast_df[forecast_df["storage_pct_forecast"] >= FLOOD_ALERT_PCT]

        # Check 72-hour inflow surge
        inflow_triggers = False
        if inflow_72h is not None:
            daily_equiv = inflow_72h / 3
            if daily_equiv >= self.spillway_mcm * 0.85:
                inflow_triggers = True

        if fc.empty and not inflow_triggers and current_storage_pct < FLOOD_RISK_PCT:
            return alert

        # Determine peak storage
        peak_pct = forecast_df["storage_pct_forecast"].max()

        # Severity
        if current_storage_pct >= FLOOD_ALERT_PCT or peak_pct >= 98:
            severity = "Critical"
        elif peak_pct >= FLOOD_ALERT_PCT or inflow_triggers:
            severity = "High"
        else:
            severity = "Moderate"

        # Recommended pre-emptive release to bring storage to 85%
        current_storage_mcm = current_storage_pct / 100 * self.capacity_mcm
        target_storage_mcm  = 0.85 * self.capacity_mcm
        excess_mcm          = max(0, current_storage_mcm - target_storage_mcm)

        # Release over 3 days
        daily_release = min(
            (excess_mcm / 3) + (inflow_72h or 0) / 3,
            self.spillway_mcm
        )
        spillway_pct = daily_release / self.spillway_mcm * 100

        breach_date = fc.iloc[0]["date"].strftime("%Y-%m-%d") if not fc.empty else "Imminent"

        alert.update({
            "triggered":           True,
            "severity":            severity,
            "breach_date":         breach_date,
            "peak_storage_pct":    round(peak_pct, 2),
            "spillway_pct_used":   round(spillway_pct, 1),
            "recommended_release": round(daily_release, 2),
            "release_timing":      "Immediate — start within 6 hours",
            "confidence_pct":      80.0,
            "recommendation":      self._get_recommendation(
                severity, daily_release, excess_mcm),
        })
        return alert

    def _get_recommendation(self, severity, daily_release, excess_mcm):
        if severity == "Critical":
            return (f"CRITICAL FLOOD RISK: Initiate emergency spillway operation. "
                    f"Release {format_mcm(daily_release)}/day for 3 days. "
                    f"Alert downstream authorities immediately.")
        elif severity == "High":
            return (f"HIGH FLOOD RISK: Begin controlled pre-release of "
                    f"{format_mcm(daily_release)}/day over 3 days. "
                    f"Excess storage to evacuate: {format_mcm(excess_mcm)}.")
        else:
            return (f"MODERATE: Increase releases by 20% as precautionary measure. "
                    f"Monitor 72-hour IMD forecast closely.")

    def pre_release_schedule(self, current_storage_pct: float,
                              n_days: int = 3) -> np.ndarray:
        """
        Returns recommended daily releases for pre-emptive drawdown.
        Targets 85% storage in n_days.
        """
        current_mcm = current_storage_pct / 100 * self.capacity_mcm
        target_mcm  = 0.85 * self.capacity_mcm
        excess      = max(0, current_mcm - target_mcm)
        daily       = min(excess / n_days, self.spillway_mcm)
        return np.full(n_days, round(daily, 2))