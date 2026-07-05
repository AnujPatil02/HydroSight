import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from fastapi import APIRouter, Query
from modules.optimization.scenarios import run_both_scenarios

router = APIRouter()

@router.get("/optimize")
def optimize_release(
    reservoir: str = Query("Bhakra Nangal"),
    horizon:   int = Query(30),
    scenario:  str = Query("both"),
):
    try:
        result = run_both_scenarios(reservoir, horizon=horizon)
        if scenario == "power":
            return {
                "scenario": "Power Priority",
                "metrics":  {k: v for k, v in result["power"].items() if k != "schedule"},
                "schedule": result["power"]["schedule"].to_dict("records"),
            }
        elif scenario == "water":
            return {
                "scenario": "Water Security",
                "metrics":  {k: v for k, v in result["water"].items() if k != "schedule"},
                "schedule": result["water"]["schedule"].to_dict("records"),
            }
        else:
            return {
                "comparison":      result["comparison"].to_dict("records"),
                "trade_off":       result["trade_off"],
                "power_schedule":  result["power"]["schedule"].to_dict("records"),
                "water_schedule":  result["water"]["schedule"].to_dict("records"),
            }
    except Exception as e:
        return {"error": str(e)}