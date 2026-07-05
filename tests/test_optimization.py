import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
import numpy as np
from modules.optimization.release_optimizer import WaterReleaseOptimizer
from modules.optimization.scenarios import run_both_scenarios, build_demand_forecast
from config.constants import SCENARIO_POWER, SCENARIO_WATER


META = {
    "reservoir_name":          "Bhakra Nangal",
    "capacity_mcm":            9340,
    "installed_mw":            1325,
    "spillway_capacity_mcm_day": 850,
}

def test_optimizer_power_scenario():
    opt    = WaterReleaseOptimizer(META)
    inflow = np.full(30, 50.0)
    irr, drk = build_demand_forecast(9340, 30)
    result = opt.optimize(SCENARIO_POWER, 6000, inflow, irr, drk)
    assert result["status"] in [0, "fallback"]
    assert len(result["schedule"]) == 30
    assert result["total_generation_gwh"] >= 0

def test_optimizer_water_scenario():
    opt    = WaterReleaseOptimizer(META)
    inflow = np.full(30, 50.0)
    irr, drk = build_demand_forecast(9340, 30)
    result = opt.optimize(SCENARIO_WATER, 6000, inflow, irr, drk)
    assert result["total_unmet_mcm"] >= 0

def test_storage_bounds():
    opt    = WaterReleaseOptimizer(META)
    inflow = np.full(30, 50.0)
    irr, drk = build_demand_forecast(9340, 30)
    result = opt.optimize(SCENARIO_POWER, 6000, inflow, irr, drk)
    df = result["schedule"]
    assert df["storage_pct"].min() >= 30.0
    assert df["storage_pct"].max() <= 100.0

def test_both_scenarios():
    result = run_both_scenarios("Bhakra Nangal")
    assert "power"      in result
    assert "water"      in result
    assert "comparison" in result
    assert "trade_off"  in result