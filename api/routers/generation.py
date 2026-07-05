import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from fastapi import APIRouter, Query
from utils.data_loader import load_reservoir_data
import pandas as pd, numpy as np

router = APIRouter()

@router.get("/forecast")
def generation_forecast(reservoir: str = Query("Bhakra Nangal"), horizon: int = Query(30)):
    df         = load_reservoir_data(reservoir)
    latest     = df.iloc[-1]
    installed  = float(latest["installed_mw"])

    # Use last 30-day pattern repeated with seasonal adjustment
    last_30    = df["generation_mw"].tail(30).values
    today_month = pd.Timestamp.today().month
    seas_mult   = 1.3 if today_month in [7,8,9] else 0.7 if today_month in [3,4,5] else 1.0

    dates = pd.date_range(pd.Timestamp.today(), periods=horizon, freq="D")
    preds = []
    for i in range(horizon):
        base  = float(last_30[i % 30]) * seas_mult
        noise = float(np.random.normal(0, base * 0.03))
        preds.append(round(np.clip(base + noise, 0, installed), 2))

    return {
        "reservoir": reservoir, "installed_mw": int(installed),
        "forecast": [
            {"date":               d.strftime("%Y-%m-%d"),
             "generation_mw_p50": p,
             "generation_mw_p10": round(p * 0.88, 2),
             "generation_mw_p90": round(p * 1.12, 2)}
            for d, p in zip(dates, preds)
        ],
    }

@router.get("/summary")
def generation_summary(reservoir: str = Query("Bhakra Nangal")):
    df     = load_reservoir_data(reservoir)
    latest = df.iloc[-1]
    return {
        "reservoir":       reservoir,
        "current_mw":      round(float(latest["generation_mw"]), 2),
        "installed_mw":    int(latest["installed_mw"]),
        "load_factor_pct": round(float(latest["generation_mw"]) / float(latest["installed_mw"]) * 100, 2),
        "net_head_m":      round(float(latest["net_head_m"]), 2),
        "turbine_eff":     round(float(latest["turbine_efficiency"]), 4),
        "last_30d_gwh":    round(float(df["generation_mwh"].tail(30).sum()) / 1000, 3),
    }