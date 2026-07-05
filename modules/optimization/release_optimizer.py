"""
Water Release Optimizer — SciPy linprog.
Computes optimal 30-day daily release schedule.

Objective (Power Priority):
    Maximize sum of generation_revenue(release[t]) over 30 days
    = Minimize -sum(eta * head(storage[t]) * release[t])

Objective (Water Security):
    Minimize sum of unmet_demand(t) over 30 days
    + penalty for low storage
"""

import numpy as np
import pandas as pd
from scipy.optimize import linprog
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from modules.optimization.constraints import build_constraints
from modules.generation_forecasting.turbine_efficiency import (
    turbine_efficiency_curve, compute_net_head,
)
from config.constants import (
    FORECAST_HORIZON_DAYS, ECOLOGICAL_FLOW_MCM,
    SCENARIO_POWER, SCENARIO_WATER,
    OPT_MIN_STORAGE_PCT, OPT_MAX_STORAGE_PCT,
)
from utils.helpers import gwh_to_units_cr, mw_loss_to_revenue


class WaterReleaseOptimizer:
    """
    Multi-objective water release optimizer.

    Usage:
        opt = WaterReleaseOptimizer(reservoir_meta)
        result = opt.optimize(scenario="Power Priority", ...)
    """

    def __init__(self, reservoir_meta: dict):
        """
        reservoir_meta keys:
            capacity_mcm, installed_mw, spillway_capacity_mcm_day,
            reservoir_name
        """
        self.capacity_mcm  = reservoir_meta["capacity_mcm"]
        self.installed_mw  = reservoir_meta["installed_mw"]
        self.spillway      = reservoir_meta["spillway_capacity_mcm_day"]
        self.name          = reservoir_meta["reservoir_name"]

    def _generation_coeff(self, storage_mcm: float) -> float:
        """
        Linear proxy for generation value of releasing 1 MCM.
        g = eta * head * (1e6/86400) * 9.81 / 1000  [MW per MCM/day]
        Used as objective coefficient in linprog.
        """
        head = compute_net_head(storage_mcm, self.capacity_mcm)
        ff   = 0.80  # assume near-optimal flow fraction
        eta  = turbine_efficiency_curve(ff)
        flow_m3s_per_mcm = 1e6 / 86400.0
        return eta * 9.81 * flow_m3s_per_mcm * head / 1000.0

    def optimize(self,
                 scenario: str,
                 initial_storage_mcm: float,
                 inflow_forecast: np.ndarray,
                 irrigation_demand: np.ndarray,
                 drinking_demand: np.ndarray,
                 generation_forecast_mw: np.ndarray = None,
                 horizon: int = FORECAST_HORIZON_DAYS,
                 tariff_per_unit: float = 4.5) -> dict:
        """
        Run optimization for given scenario.

        Parameters:
            scenario             : SCENARIO_POWER or SCENARIO_WATER
            initial_storage_mcm  : current storage (MCM)
            inflow_forecast      : array[horizon] of forecast inflow (MCM/day)
            irrigation_demand    : array[horizon] of irrigation demand (MCM/day)
            drinking_demand      : array[horizon] of drinking demand (MCM/day)
            generation_forecast_mw: array[horizon] optional — used for revenue calc
            horizon              : days (default 30)
            tariff_per_unit      : Rs/kWh for revenue calculation

        Returns dict with:
            release_schedule, storage_trajectory, revenue_cr,
            unmet_demand_mcm, scenario, status
        """
        n = horizon

        # Pad or trim demand arrays
        irr = np.resize(irrigation_demand, n)
        drk = np.resize(drinking_demand,   n)
        inf = np.resize(inflow_forecast,   n)

        # Build constraints
        A_ub, b_ub, A_eq, b_eq, bounds = build_constraints(
            n_days=n,
            capacity_mcm=self.capacity_mcm,
            initial_storage_mcm=initial_storage_mcm,
            inflow_forecast=inf,
            irrigation_demand=irr,
            drinking_demand=drk,
            spillway_mcm=self.spillway,
        )

        # ── Objective function ──────────────────────────────────────────────
        if scenario == SCENARIO_POWER:
            # Maximize generation: minimize -generation_value(release[t])
            # Approximate: generation ∝ head × release
            # Head depends on storage → use current storage as proxy
            c = np.array([
                -self._generation_coeff(
                    max(initial_storage_mcm - i * 5, self.capacity_mcm * 0.4)
                )
                for i in range(n)
            ])

        else:  # SCENARIO_WATER — minimize unmet demand
            # Penalty for releasing less than demand
            # c[t] = penalty if release < irr + drk
            # Since linprog minimizes, use: c[t] = -(irr[t]+drk[t]) encourages more release
            demand = irr + drk
            # We want to MAXIMIZE demand coverage → minimize -release weighted by demand
            c = -demand / (demand.max() + 1e-6)

        # ── Solve ───────────────────────────────────────────────────────────
        result = linprog(
            c=c,
            A_ub=A_ub,
            b_ub=b_ub,
            bounds=bounds,
            method="highs",
        )

        if result.status != 0:
            print(f"  Warning: linprog status={result.status} — {result.message}")
            # Fallback: release = inflow (pass-through)
            release = inf.copy()
        else:
            release = result.x

        # ── Compute storage trajectory ──────────────────────────────────────
        storage = np.zeros(n + 1)
        storage[0] = initial_storage_mcm
        for t in range(n):
            storage[t+1] = np.clip(
                storage[t] + inf[t] - release[t],
                self.capacity_mcm * (OPT_MIN_STORAGE_PCT / 100),
                self.capacity_mcm * (OPT_MAX_STORAGE_PCT / 100),
            )

        storage_pct = storage[1:] / self.capacity_mcm * 100

        # ── Generation estimate ─────────────────────────────────────────────
        gen_mw = np.array([
            self._generation_coeff(storage[t]) * release[t]
            for t in range(n)
        ])
        gen_mw = np.clip(gen_mw, 0, self.installed_mw)

        # Revenue (INR crore)
        gen_mwh       = gen_mw * 24
        revenue_cr    = gen_mwh * tariff_per_unit * 1000 / 1e7

        # Unmet demand
        total_demand  = irr + drk
        unmet_demand  = np.maximum(0, total_demand - release)

        # Build output DataFrame
        from datetime import date, timedelta
        today   = pd.Timestamp.today().normalize()
        dates   = [today + pd.Timedelta(days=i) for i in range(n)]

        schedule_df = pd.DataFrame({
            "date":              dates,
            "release_mcm":       np.round(release,       2),
            "storage_mcm":       np.round(storage[1:],   2),
            "storage_pct":       np.round(storage_pct,   2),
            "inflow_mcm":        np.round(inf,            2),
            "irrigation_demand": np.round(irr,            2),
            "drinking_demand":   np.round(drk,            2),
            "total_demand":      np.round(total_demand,   2),
            "unmet_demand_mcm":  np.round(unmet_demand,   2),
            "generation_mw":     np.round(gen_mw,         2),
            "revenue_cr":        np.round(revenue_cr,     4),
            "scenario":          scenario,
        })

        return {
            "schedule":           schedule_df,
            "total_revenue_cr":   round(float(revenue_cr.sum()), 3),
            "total_unmet_mcm":    round(float(unmet_demand.sum()), 3),
            "avg_storage_pct":    round(float(storage_pct.mean()), 2),
            "min_storage_pct":    round(float(storage_pct.min()), 2),
            "max_storage_pct":    round(float(storage_pct.max()), 2),
            "total_generation_gwh": round(float(gen_mwh.sum()) / 1000, 3),
            "scenario":           scenario,
            "status":             result.status if result.status == 0 else "fallback",
            "solver_message":     result.message if hasattr(result, "message") else "OK",
        }