import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from fastapi import APIRouter, Query
from utils.data_loader import load_reservoir_data
import pandas as pd, numpy as np

router = APIRouter()

@router.get("/alerts")
def get_alerts(reservoir: str = Query("Bhakra Nangal")):
    try:
        from modules.risk_intelligence.alert_engine import RiskAlertEngine
        engine   = RiskAlertEngine(reservoir)
        engine.load_and_prepare()
        last_pct = float(engine.df["storage_pct"].iloc[-1])
        dates    = pd.date_range(pd.Timestamp.today(), periods=90, freq="D")
        forecast = pd.DataFrame({
            "date":                dates,
            "storage_pct_forecast": np.linspace(last_pct, last_pct * 0.88, 90),
        })
        report = engine.run_all(forecast)
        report.pop("meta", None)
        return report
    except Exception as e:
        return {"error": str(e)}

@router.get("/anomalies")
def get_anomalies(reservoir: str = Query("Bhakra Nangal"), days: int = Query(90)):
    try:
        from modules.risk_intelligence.anomaly_detection import AnomalyDetector
        df  = load_reservoir_data(reservoir)
        det = AnomalyDetector()
        det.fit(df)
        res       = det.detect(df.tail(days))
        anomalies = res[res["is_anomaly"] == True][
            ["date", "anomaly_type", "anomaly_score"]
        ].copy()
        anomalies["date"] = anomalies["date"].astype(str)
        return {
            "reservoir": reservoir,
            "total":     int(len(anomalies)),
            "anomalies": anomalies.to_dict("records"),
        }
    except Exception as e:
        return {"error": str(e)}