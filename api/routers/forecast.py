import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from fastapi import APIRouter, Query
from utils.data_loader import load_reservoir_data
from config.constants import RESERVOIR_NAMES
import pandas as pd, numpy as np

router = APIRouter()

@router.get("/demand")
def forecast_demand(reservoir: str = Query("Bhakra Nangal"), horizon: int = Query(30)):
    df    = load_reservoir_data(reservoir)
    cap   = float(df["capacity_mcm"].iloc[0])
    today = pd.Timestamp.today()
    days  = pd.date_range(today, periods=horizon, freq="D")
    months   = [d.month for d in days]
    seasonal = [1.4 if m in [3,4,5] else 0.6 if m in [7,8,9] else 1.0 for m in months]
    return {
        "reservoir": reservoir, "horizon": horizon,
        "forecast": [
            {"date": (today + pd.Timedelta(days=i)).strftime("%Y-%m-%d"),
             "irrigation": round(cap * 0.012 * seasonal[i], 2),
             "drinking":   round(cap * 0.003, 2),
             "industrial": round(cap * 0.004, 2),
             "ecological": round(cap * 0.001, 2)}
            for i in range(horizon)
        ],
    }

@router.get("/storage")
def forecast_storage(reservoir: str = Query("Bhakra Nangal")):
    df       = load_reservoir_data(reservoir)
    last_pct = float(df["storage_pct"].iloc[-1])
    dates    = pd.date_range(pd.Timestamp.today(), periods=90, freq="D")
    forecast = np.linspace(last_pct, last_pct * 0.90, 90)
    return {
        "reservoir": reservoir,
        "current_storage_pct": round(last_pct, 2),
        "forecast": [
            {"date": d.strftime("%Y-%m-%d"), "storage_pct": round(float(v), 2)}
            for d, v in zip(dates, forecast)
        ],
    }

@router.get("/reservoirs")
def list_reservoirs():
    return {"reservoirs": RESERVOIR_NAMES}