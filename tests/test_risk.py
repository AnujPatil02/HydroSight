import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
import pandas as pd
import numpy as np
from modules.risk_intelligence.drought_risk import DroughtRiskAnalyzer
from modules.risk_intelligence.flood_risk   import FloodRiskAnalyzer
from modules.risk_intelligence.anomaly_detection import AnomalyDetector
from utils.data_loader import load_reservoir_data


def make_forecast(start_pct, end_pct, n=90):
    dates = pd.date_range(pd.Timestamp.today(), periods=n, freq="D")
    return pd.DataFrame({
        "date":                dates,
        "storage_pct_forecast": np.linspace(start_pct, end_pct, n),
    })

def test_drought_triggered():
    da     = DroughtRiskAnalyzer(9340, 1325, "Test")
    fc     = make_forecast(50, 20)
    alert  = da.analyze(fc, 50)
    assert alert["triggered"] == True
    assert alert["severity"] in ["High","Critical"]

def test_drought_not_triggered():
    da    = DroughtRiskAnalyzer(9340, 1325, "Test")
    fc    = make_forecast(60, 50)
    alert = da.analyze(fc, 60)
    assert alert["triggered"] == False

def test_flood_triggered():
    fa    = FloodRiskAnalyzer(9340, 850, "Test")
    fc    = make_forecast(90, 97)
    alert = fa.analyze(fc, 90)
    assert alert["triggered"] == True

def test_anomaly_detector():
    df  = load_reservoir_data("Bhakra Nangal")
    det = AnomalyDetector()
    det.fit(df)
    res = det.detect(df.tail(90))
    assert "is_anomaly"    in res.columns
    assert "anomaly_score" in res.columns
    assert "anomaly_type"  in res.columns
    assert len(res) == 90