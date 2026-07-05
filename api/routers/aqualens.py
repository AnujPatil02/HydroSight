import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from fastapi import APIRouter, Query, Path
from modules.aqualens.water_risk_scorer import WaterRiskScorer

router  = APIRouter()
_scorer = None

def get_scorer():
    global _scorer
    if _scorer is None:
        _scorer = WaterRiskScorer().load()
    return _scorer

@router.get("/water-risk/{company_id}")
def company_water_risk(company_id: str = Path(...)):
    return get_scorer().score_company(company_id)

@router.get("/sector-summary")
def sector_summary():
    return get_scorer().get_sector_risk_summary().to_dict("records")

@router.get("/top-risk")
def top_risk(n: int = Query(10)):
    return get_scorer().get_top_risk_companies(n).to_dict("records")

@router.get("/basin-summary")
def basin_summary():
    return get_scorer().get_basin_risk_summary().to_dict("records")

@router.get("/trend/{company_id}")
def company_trend(company_id: str = Path(...)):
    return get_scorer().get_trend(company_id).to_dict("records")