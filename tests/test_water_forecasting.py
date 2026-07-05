import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
import pandas as pd
import numpy as np
from utils.data_loader import load_reservoir_data
from utils.preprocessor import build_water_features, time_split, make_sequences


def test_load_reservoir_data():
    df = load_reservoir_data("Bhakra Nangal")
    assert len(df) > 3000
    assert "storage_mcm" in df.columns
    assert df.isnull().sum().sum() == 0

def test_load_all_reservoirs():
    df = load_reservoir_data()
    assert df["reservoir_name"].nunique() == 10

def test_time_split_no_overlap():
    df = load_reservoir_data("Bhakra Nangal")
    train, val, test = time_split(df)
    assert train["date"].max() < val["date"].min()
    assert val["date"].max()   < test["date"].min()

def test_build_water_features():
    df   = load_reservoir_data("Bhakra Nangal")
    feat = build_water_features(df)
    assert "storage_mcm_lag1"       in feat.columns
    assert "inflow_mcm_roll7_mean"  in feat.columns
    assert feat.isnull().sum().sum() == 0

def test_make_sequences():
    X = np.random.rand(100, 5)
    y = np.random.rand(100)
    Xs, ys = make_sequences(X, y, seq_len=10)
    assert Xs.shape == (90, 10, 5)
    assert len(ys) == 90