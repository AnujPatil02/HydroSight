import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from modules.aqualens.water_risk_scorer  import WaterRiskScorer
from modules.aqualens.sector_benchmarking import SectorBenchmarking
from modules.aqualens.brsr_parser        import BRSRParser


def test_scorer_loads():
    scorer = WaterRiskScorer().load()
    assert scorer.df is not None
    assert len(scorer.df) > 0

def test_top_risk_companies():
    scorer = WaterRiskScorer().load()
    top    = scorer.get_top_risk_companies(5)
    assert len(top) == 5
    assert "water_risk_score" in top.columns
    assert top["water_risk_score"].is_monotonic_decreasing

def test_score_company():
    scorer = WaterRiskScorer().load()
    sc     = scorer.score_company("Tata Steel")
    assert "error" not in sc
    assert 0 <= sc["water_risk_score"] <= 100
    assert sc["risk_category"] in ["Critical","High","Moderate","Low","Minimal"]

def test_sector_summary():
    scorer  = WaterRiskScorer().load()
    summary = scorer.get_sector_risk_summary()
    assert "sector"    in summary.columns
    assert "avg_score" in summary.columns

def test_clustering():
    bench = SectorBenchmarking()
    bench.fit()
    arch = bench.get_archetype_summary()
    assert len(arch) == 4
    assert "archetype" in arch.columns

def test_brsr_scorecard():
    parser = BRSRParser().load()
    sc     = parser.get_disclosure_scorecard("Tata Steel")
    assert "grade"           in sc
    assert "disclosure_score" in sc
    assert sc["grade"] in ["A","B","C","D"]