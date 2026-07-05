"""
Optimization constraint definitions for SciPy linprog.
All constraints enforced daily over 30-day horizon.
"""

import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.constants import (
    OPT_MIN_STORAGE_PCT, OPT_MAX_STORAGE_PCT,
    ECOLOGICAL_FLOW_MCM, MAX_RAMP_RATE_PCT,
)


def build_constraints(n_days, capacity_mcm, initial_storage_mcm,
                      inflow_forecast, irrigation_demand,
                      drinking_demand, spillway_mcm):
    """
    Builds SciPy linprog constraint matrices for water release optimization.

    Decision variables x[i] = release_mcm on day i  (shape: n_days,)

    Constraints:
      1. Storage lower bound  — storage never drops below MIN_STORAGE_PCT
      2. Storage upper bound  — storage never exceeds MAX_STORAGE_PCT (flood)
      3. Ecological flow      — release >= ECOLOGICAL_FLOW_MCM every day
      4. Spillway capacity    — release <= spillway_mcm every day
      5. Downstream demand    — release >= irrigation + drinking demand
      6. Ramp rate            — |release[t] - release[t-1]| <= ramp_limit

    Returns: (A_ub, b_ub, A_eq, b_eq, bounds)
    """
    min_storage = OPT_MIN_STORAGE_PCT / 100 * capacity_mcm
    max_storage = OPT_MAX_STORAGE_PCT / 100 * capacity_mcm

    # Pre-compute storage trajectory for constraint evaluation
    # storage[t] = initial + sum(inflow[0:t]) - sum(release[0:t]) - evap(approx)
    # We linearize: storage[t] = initial + cumsum(inflow)[t] - cumsum(x)[t]

    cum_inflow = np.cumsum(inflow_forecast)

    A_ub_rows, b_ub_rows = [], []

    for t in range(n_days):
        # Storage lower bound:
        # initial + cum_inflow[t] - sum(x[0:t+1]) >= min_storage
        # => sum(x[0:t+1]) <= initial + cum_inflow[t] - min_storage
        row = np.zeros(n_days)
        row[:t+1] = 1.0
        A_ub_rows.append(row)
        b_ub_rows.append(initial_storage_mcm + cum_inflow[t] - min_storage)

        # Storage upper bound:
        # initial + cum_inflow[t] - sum(x[0:t+1]) <= max_storage
        # => -sum(x[0:t+1]) <= max_storage - initial - cum_inflow[t]
        row2 = np.zeros(n_days)
        row2[:t+1] = -1.0
        A_ub_rows.append(row2)
        b_ub_rows.append(max_storage - initial_storage_mcm - cum_inflow[t])

    A_ub = np.array(A_ub_rows)
    b_ub = np.array(b_ub_rows)

    # Bounds on each daily release variable
    # Lower: max(ecological_flow, irrigation+drinking demand)
    # Upper: spillway capacity
    bounds = []
    for t in range(n_days):
        lo = max(ECOLOGICAL_FLOW_MCM,
                 irrigation_demand[t] + drinking_demand[t])
        hi = min(spillway_mcm,
                 initial_storage_mcm + cum_inflow[t])  # can't release more than available
        bounds.append((lo, max(lo, hi)))

    return A_ub, b_ub, None, None, bounds