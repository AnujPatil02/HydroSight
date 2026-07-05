import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from fastapi import APIRouter, Query
from utils.data_loader import load_groundwater_data

router = APIRouter()

@router.get("/forecast")
def groundwater_forecast(district: str = Query("Ludhiana")):
    df = load_groundwater_data(district=district)
    if df.empty:
        return {"error": f"District {district} not found"}
    latest = df.sort_values(["year","quarter"]).iloc[-1]
    rate   = float(latest["depletion_rate_m_per_year"])
    depth  = float(latest["groundwater_depth_mbgl"])
    return {
        "district":          district,
        "current_depth_mbgl": round(depth, 2),
        "depletion_rate":    rate,
        "forecast_2030": [
            {"year": y,
             "depth": round(depth + rate * (y - 2024), 2),
             "stress": ("Critical" if depth+rate*(y-2024) > 30 else
                        "High"     if depth+rate*(y-2024) > 20 else
                        "Moderate" if depth+rate*(y-2024) > 12 else "Low")}
            for y in range(2025, 2031)
        ],
    }

@router.get("/districts")
def list_districts():
    df = load_groundwater_data()
    return {"districts": sorted(df["district"].unique().tolist())}

@router.get("/stress-summary")
def stress_summary():
    df      = load_groundwater_data()
    latest  = df[df["year"] == df["year"].max()]
    summary = (latest.groupby("stress_level")["district"]
               .count().reset_index()
               .rename(columns={"district": "count"}))
    return summary.to_dict("records")