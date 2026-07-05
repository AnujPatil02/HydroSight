import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from modules.risk_intelligence.drought_risk   import DroughtRiskAnalyzer
from modules.risk_intelligence.flood_risk     import FloodRiskAnalyzer
from modules.risk_intelligence.anomaly_detection import AnomalyDetector
from utils.data_loader import load_reservoir_data, load_reservoir_metadata
from utils.helpers import stress_emoji


class RiskAlertEngine:
    """
    Unified risk engine — runs drought, flood, and anomaly checks
    for a reservoir. Called by dashboard and API.

    Usage:
        engine = RiskAlertEngine("Bhakra Nangal")
        engine.load_and_prepare()
        report = engine.run_all(forecast_df)
    """

    def __init__(self, reservoir_name: str):
        self.reservoir_name = reservoir_name
        self.df             = None
        self.meta           = None
        self.drought_analyzer = None
        self.flood_analyzer   = None
        self.anomaly_detector = None

    def load_and_prepare(self):
        """Load data and initialize sub-analyzers."""
        self.df   = load_reservoir_data(self.reservoir_name)
        meta_df   = load_reservoir_metadata()
        self.meta = meta_df[
            meta_df["reservoir_name"] == self.reservoir_name
        ].iloc[0].to_dict()

        self.drought_analyzer = DroughtRiskAnalyzer(
            capacity_mcm   = self.meta["capacity_mcm"],
            installed_mw   = self.meta["installed_mw"],
            reservoir_name = self.reservoir_name,
        )
        self.flood_analyzer = FloodRiskAnalyzer(
            capacity_mcm   = self.meta["capacity_mcm"],
            spillway_mcm   = self.meta["spillway_capacity_mcm_day"],
            reservoir_name = self.reservoir_name,
        )
        self.anomaly_detector = AnomalyDetector()
        self.anomaly_detector.fit(self.df)
        return self

    def run_all(self, forecast_df: pd.DataFrame,
                inflow_72h: float = None) -> dict:
        """
        Run all risk checks. Returns unified report dict.

        forecast_df: from StorageForecaster.forecast()
            columns: date, storage_pct_forecast, [forecast_lower, forecast_upper]
        inflow_72h: optional 72-hour cumulative inflow forecast (MCM)
        """
        current_pct = float(self.df["storage_pct"].iloc[-1])

        # 1. Drought
        drought = self.drought_analyzer.analyze(forecast_df, current_pct)

        # 2. Flood
        flood = self.flood_analyzer.analyze(forecast_df, current_pct, inflow_72h)

        # 3. Anomaly on recent 90 days
        recent      = self.df.tail(90).copy()
        recent_det  = self.anomaly_detector.detect(recent)
        anomaly_sum = self.anomaly_detector.get_anomaly_summary(recent_det)
        recent_anomalies = recent_det[recent_det["is_anomaly"] == True][
            ["date", "anomaly_type", "anomaly_score"]
        ].tail(5).to_dict("records")

        # 4. Overall risk level
        risk_level = self._overall_risk(drought, flood, anomaly_sum)

        report = {
            "reservoir":       self.reservoir_name,
            "as_of_date":      pd.Timestamp.today().strftime("%Y-%m-%d"),
            "current_storage_pct": current_pct,
            "overall_risk":    risk_level,
            "drought":         drought,
            "flood":           flood,
            "anomalies": {
                "summary":       anomaly_sum.to_dict("records") if not anomaly_sum.empty else [],
                "recent_events": recent_anomalies,
                "total_90d":     int(recent_det["is_anomaly"].sum()),
            },
            "meta": self.meta,
        }

        self._print_report(report)
        return report

    def _overall_risk(self, drought, flood, anomaly_sum) -> str:
        if (drought["severity"] == "Critical" or flood["severity"] == "Critical"):
            return "Critical"
        if (drought["triggered"] and drought["severity"] == "High") or \
           (flood["triggered"] and flood["severity"] == "High"):
            return "High"
        if drought["triggered"] or flood["triggered"]:
            return "Moderate"
        if not anomaly_sum.empty and anomaly_sum["count"].sum() > 5:
            return "Moderate"
        return "Low"

    def _print_report(self, report):
        emoji = stress_emoji(report["overall_risk"])
        print(f"\n  {emoji} Risk Report — {report['reservoir']}")
        print(f"  Overall Risk  : {report['overall_risk']}")
        print(f"  Storage       : {report['current_storage_pct']:.1f}%")
        print(f"  Drought Alert : {report['drought']['triggered']} "
              f"({report['drought']['severity']})")
        print(f"  Flood Alert   : {report['flood']['triggered']} "
              f"({report['flood']['severity']})")
        print(f"  Anomalies(90d): {report['anomalies']['total_90d']}")


if __name__ == "__main__":
    # Quick test
    import sys
    from modules.water_forecasting.storage_forecaster import StorageForecaster

    name   = "Bhakra Nangal"
    engine = RiskAlertEngine(name)
    engine.load_and_prepare()

    # Build a dummy forecast
    df     = engine.df
    cap    = engine.meta["capacity_mcm"]
    dates  = pd.date_range(pd.Timestamp.today(), periods=90, freq="D")
    last   = float(df["storage_pct"].iloc[-1])
    fc_df  = pd.DataFrame({
        "date":                dates,
        "storage_pct_forecast": np.linspace(last, last - 15, 90),
    })

    report = engine.run_all(fc_df)