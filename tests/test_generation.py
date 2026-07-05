import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
import numpy as np
from utils.data_loader import load_reservoir_data
from modules.generation_forecasting.turbine_efficiency import (
    turbine_efficiency_curve, compute_net_head, compute_generation_mw
)
from modules.generation_forecasting.xgboost_model import XGBoostGenerationForecaster


def test_turbine_efficiency_peak():
    eta_peak = turbine_efficiency_curve(0.85)
    eta_low  = turbine_efficiency_curve(0.20)
    assert eta_peak > eta_low
    assert 0.55 <= eta_peak <= 0.92

def test_hydraulic_head_range():
    head_full  = compute_net_head(9340, 9340)
    head_empty = compute_net_head(500,  9340)
    assert head_full > head_empty
    assert head_full <= 100

def test_generation_clamped():
    mw = compute_generation_mw(9340, 9340, 100, 1325)
    assert 0 <= mw <= 1325

def test_xgboost_fit_predict():
    df  = load_reservoir_data("Bhakra Nangal")
    xgb = XGBoostGenerationForecaster(n_estimators=50)
    xgb.fit(df, verbose=0)
    assert xgb.test_metrics_["r2"] > 0.90
    assert xgb.test_metrics_["rmse"] > 0
    preds = xgb.predict(df.tail(60))
    assert len(preds) > 0
    assert all(preds >= 0)

def test_feature_importance():
    df  = load_reservoir_data("Bhakra Nangal")
    xgb = XGBoostGenerationForecaster(n_estimators=50)
    xgb.fit(df, verbose=0)
    imp = xgb.get_feature_importance()
    assert "feature"    in imp.columns
    assert "importance" in imp.columns
    assert len(imp) > 0