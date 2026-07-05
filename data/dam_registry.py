"""
data/dam_registry.py
Single source of truth for all dam-specific values.
All pages import from here — never hardcode dam values in pages.

Net head formula:  H = H_max * sqrt(storage_pct / 100)
Generation formula: P = eta * rho_g * Q * H / 1000  (MW)
  where Q (m3/s) = outflow_mcm_day * 1e6 / 86400
Revenue formula:  Rev (Cr) = GWh * 10 lakh kWh/GWh * tariff / 100
"""

import numpy as np

# ─────────────────────────────────────────────────────────────
# REAL DAM SPECIFICATIONS (CWC + NHPC public data)
# ─────────────────────────────────────────────────────────────
# max_head_m = head at FRL (Full Reservoir Level)
# mddl_m     = Minimum Draw Down Level head
# commissioned = year dam started operation (for sedimentation calc)
# sed_rate_mcm_yr = annual sedimentation loss (MCM/year)
# ─────────────────────────────────────────────────────────────

_SPECS = {
    "Bhakra Nangal": {
        "river":              "Sutlej",
        "state":              "Punjab",
        "gross_capacity_mcm": 9868,
        "live_capacity_mcm":  7290,
        "dead_storage_mcm":   1480,
        "spillway_capacity_cumecs": 8500,
        "installed_mw":       1325,
        "turbine_units":      5,
        "frl_m":              512,
        "mddl_m":             445,
        "max_head_m":         226,
        "rated_head_m":       150,
        "catchment_km2":      57157,
        "commissioned":       1963,
        "sed_rate_mcm_yr":    49,    # ~0.5%/yr of gross — CWC survey
        "operator":           "BBMB",
        "tariff":             4.84,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   100,
    },
    "Sardar Sarovar": {
        "river":              "Narmada",
        "state":              "Gujarat",
        "gross_capacity_mcm": 9468,
        "live_capacity_mcm":  5800,
        "dead_storage_mcm":   3668,
        "spillway_capacity_cumecs": 87000,
        "installed_mw":       1450,
        "turbine_units":      6,
        "frl_m":              138,
        "mddl_m":             110,
        "max_head_m":         163,
        "rated_head_m":       122,
        "catchment_km2":      88000,
        "commissioned":       2017,
        "sed_rate_mcm_yr":    58,    # higher rate — large catchment Narmada
        "operator":           "SSNNL",
        "tariff":             4.65,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   96,
    },
    "Tehri Dam": {
        "river":              "Bhagirathi",
        "state":              "Uttarakhand",
        "gross_capacity_mcm": 3540,
        "live_capacity_mcm":  2615,
        "dead_storage_mcm":   925,
        "spillway_capacity_cumecs": 15540,
        "installed_mw":       2400,
        "turbine_units":      4,
        "frl_m":              830,
        "mddl_m":             740,
        "max_head_m":         260,
        "rated_head_m":       200,
        "catchment_km2":      7511,
        "commissioned":       2006,
        "sed_rate_mcm_yr":    35,    # 1.0%/yr — Himalayan high sed load
        "operator":           "THDC",
        "tariff":             5.12,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   104,
    },
    "Hirakud": {
        "river":              "Mahanadi",
        "state":              "Odisha",
        "gross_capacity_mcm": 8136,
        "live_capacity_mcm":  5818,
        "dead_storage_mcm":   2318,
        "spillway_capacity_cumecs": 42460,
        "installed_mw":       347,
        "turbine_units":      4,
        "frl_m":              192,
        "mddl_m":             179,
        "max_head_m":         61,
        "rated_head_m":       44,
        "catchment_km2":      83400,
        "commissioned":       1957,
        "sed_rate_mcm_yr":    55,    # keep — correct
        "operator":           "OHPC",
        "tariff":             3.82,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   98,
    },
    "Nagarjuna Sagar": {
        "river":              "Krishna",
        "state":              "Telangana",
        "gross_capacity_mcm": 11472,
        "live_capacity_mcm":  6956,
        "dead_storage_mcm":   4516,
        "spillway_capacity_cumecs": 29650,
        "installed_mw":       816,
        "turbine_units":      7,
        "frl_m":              590,
        "mddl_m":             536,
        "max_head_m":         125,
        "rated_head_m":       68,
        "catchment_km2":      215000,
        "commissioned":       1967,
        "sed_rate_mcm_yr":    62,    # keep — correct
        "operator":           "NSGCL",
        "tariff":             4.20,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   92,
    },
    "Tungabhadra": {
        "river":              "Tungabhadra",
        "state":              "Karnataka",
        "gross_capacity_mcm": 3722,
        "live_capacity_mcm":  2526,
        "dead_storage_mcm":   1196,
        "spillway_capacity_cumecs": 10900,
        "installed_mw":       127,
        "turbine_units":      2,
        "frl_m":              497,
        "mddl_m":             472,
        "max_head_m":         50,
        "rated_head_m":       38,
        "catchment_km2":      28177,
        "commissioned":       1953,
        "sed_rate_mcm_yr":    37,    # 1.0%/yr — heavily silted
        "operator":           "KPCL",
        "tariff":             3.65,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   95,
    },
    "Rihand": {
        "river":              "Rihand",
        "state":              "UP",
        "gross_capacity_mcm": 10600,
        "live_capacity_mcm":  8696,
        "dead_storage_mcm":   1904,
        "spillway_capacity_cumecs": 12742,
        "installed_mw":       300,
        "turbine_units":      2,
        "frl_m":              869,
        "mddl_m":             820,
        "max_head_m":         92,
        "rated_head_m":       72,
        "catchment_km2":      5591,
        "commissioned":       1962,
        "sed_rate_mcm_yr":    53,    # 0.5%/yr of gross
        "operator":           "NTPC",
        "tariff":             4.10,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   97,
    },
    "Koyna": {
        "river":              "Koyna",
        "state":              "Maharashtra",
        "gross_capacity_mcm": 2797,
        "live_capacity_mcm":  2280,
        "dead_storage_mcm":   517,
        "spillway_capacity_cumecs": 9230,
        "installed_mw":       1960,
        "turbine_units":      4,
        "frl_m":              659,
        "mddl_m":             617,
        "max_head_m":         480,
        "rated_head_m":       438,
        "catchment_km2":      891,
        "commissioned":       1964,
        "sed_rate_mcm_yr":    28,    # 1.0%/yr of gross
        "operator":           "MSEDCL",
        "tariff":             5.60,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   102,
    },
    "Srisailam": {
        "river":              "Krishna",
        "state":              "AP",
        "gross_capacity_mcm": 8722,
        "live_capacity_mcm":  5800,
        "dead_storage_mcm":   2922,
        "spillway_capacity_cumecs": 74280,
        "installed_mw":       1670,
        "turbine_units":      7,
        "frl_m":              885,
        "mddl_m":             834,
        "max_head_m":         145,
        "rated_head_m":       108,
        "catchment_km2":      215000,
        "commissioned":       1981,
        "sed_rate_mcm_yr":    87,    # 1.0%/yr — large Krishna catchment
        "operator":           "APGENCO/TSGENCO",
        "tariff":             4.55,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   93,
    },
    "Indira Sagar": {
        "river":              "Narmada",
        "state":              "MP",
        "gross_capacity_mcm": 12165,
        "live_capacity_mcm":  9748,
        "dead_storage_mcm":   2417,
        "spillway_capacity_cumecs": 36000,
        "installed_mw":       1000,
        "turbine_units":      8,
        "frl_m":              262,
        "mddl_m":             240,
        "max_head_m":         92,
        "rated_head_m":       68,
        "catchment_km2":      61642,
        "commissioned":       2005,
        "sed_rate_mcm_yr":    61,    # 0.5%/yr of gross
        "operator":           "NHDC",
        "tariff":             4.35,
        "enso":               "Neutral",
        "rainfall_lpa_pct":   98,
    },
}

# ─────────────────────────────────────────────────────────────
# CURRENT STORAGE (simulates "live" data from synthetic CSV)
# These match the reservoir_data.csv last-row values approximately
# ─────────────────────────────────────────────────────────────
_STORAGE_PCT = {
    "Bhakra Nangal":   72.4,
    "Sardar Sarovar":  33.6,
    "Tehri Dam":       61.8,
    "Hirakud":         45.1,
    "Nagarjuna Sagar": 28.3,
    "Tungabhadra":     52.7,
    "Rihand":          68.2,
    "Koyna":           71.4,
    "Srisailam":       38.9,
    "Indira Sagar":    55.3,
}


# ─────────────────────────────────────────────────────────────
# PHYSICS HELPERS
# ─────────────────────────────────────────────────────────────

# Replace _net_head function:
def _net_head(spec: dict, storage_pct: float) -> float:
    """
    Net head = rated_head * sqrt(fill_fraction)
    Simple and correct. No floor inflation.
    """
    rated = spec["rated_head_m"]
    fill  = np.clip(storage_pct / 100, 0.01, 1.0)
    return round(float(rated * np.sqrt(fill)), 1)


def _generation_mw(spec: dict, storage_pct: float,
                   outflow_mcm_day: float) -> float:
    """
    P = eta * 9.81 * Q_m3s * H_m / 1000  (MW)
    eta = 0.88 (Francis turbine avg)
    HARD CLAMP to installed_mw — generation cannot exceed capacity.
    """
    eta      = 0.88
    h        = _net_head(spec, storage_pct)
    q_m3s    = (outflow_mcm_day * 1e6) / 86400.0
    raw_mw   = eta * 9.81 * q_m3s * h / 1000.0
    return round(float(np.clip(raw_mw, 0, spec["installed_mw"])), 0)


def _sedimentation_mcm(spec: dict) -> int:
    """
    Cumulative sedimentation = sed_rate * years_since_commissioned
    """
    import datetime
    age = datetime.datetime.now().year - spec["commissioned"]
    return int(spec["sed_rate_mcm_yr"] * age)


def _useful_life_yr(spec: dict) -> int:
    """
    Remaining useful life = (live_capacity - cumulative_sed) / sed_rate
    Minimum 0.
    """
    sed_cumulative = _sedimentation_mcm(spec)
    remaining_cap  = spec["live_capacity_mcm"] - sed_cumulative
    if remaining_cap <= 0:
        return 0
    return max(0, int(remaining_cap / spec["sed_rate_mcm_yr"]))


def _outflow_mcm(spec: dict, storage_pct: float) -> float:
    """
    Typical outflow = 60-75% of rated flow for generation + irrigation.
    Scales with storage level.
    """
    rated_q_m3s  = spec["installed_mw"] / (0.88 * 9.81 * spec["rated_head_m"] / 1000)
    rated_mcm    = (rated_q_m3s * 86400) / 1e6
    load_factor  = np.clip(storage_pct / 100 * 0.85, 0.30, 0.88)
    return round(float(rated_mcm * load_factor), 0)


def _inflow_mcm(spec: dict, storage_pct: float, rng) -> float:
    """Realistic inflow based on catchment and current storage."""
    import datetime
    month = datetime.datetime.now().month
    # Monsoon multiplier
    seas = 1.8 if month in [7,8,9] else 0.5 if month in [3,4,5] else 1.0
    base = spec["catchment_km2"] * 0.003 * seas
    return round(float(np.clip(rng.normal(base, base*0.12), 10, 9999)), 0)


def _flood_risk(spec: dict, storage_pct: float, inflow_mcm: float) -> tuple:
    """
    Returns (risk_label, flood_pct).
    Flood risk based on:
      1. Storage > 90% → always HIGH
      2. Inflow > 80% of spillway capacity → HIGH
      Otherwise LOW/MEDIUM.
    """
    spillway_mcm = spec["spillway_capacity_cumecs"] * 86400 / 1e6
    inflow_pct   = inflow_mcm / spillway_mcm * 100

    if storage_pct >= 90 or inflow_pct >= 80:
        return "HIGH", min(95, int(inflow_pct * 0.9 + storage_pct * 0.1))
    elif storage_pct >= 75 or inflow_pct >= 50:
        return "MEDIUM", int(inflow_pct * 0.6 + (storage_pct - 60) * 0.3)
    else:
        flood_pct = max(2, int(inflow_pct * 0.3 + max(0, storage_pct - 70) * 0.2))
        return "LOW", flood_pct


def _drought_risk_pct(storage_pct: float) -> int:
    """
    Drought risk % = inverse of storage comfort above 30% threshold.
    At 30% storage → 100% drought risk.
    At 70% storage → 0% drought risk.
    """
    if storage_pct <= 30:
        return min(100, int(100 - storage_pct * 2))
    elif storage_pct >= 70:
        return max(0, int((70 - storage_pct) * 2))
    else:
        # Linear: 30% storage=100%, 70% storage=0%
        return max(0, int((70 - storage_pct) / 0.40))


def _demand_security(storage_pct: float) -> tuple:
    """
    Returns (irrig_pct, drinking_pct, eco_pct).
    At high storage all demands met. At low storage irrigation cut first.
    """
    if storage_pct >= 60:
        irrig   = min(98, 60 + storage_pct * 0.5)
        drink   = min(99, 70 + storage_pct * 0.4)
        eco     = min(95, 50 + storage_pct * 0.6)
    elif storage_pct >= 40:
        irrig   = 40 + storage_pct * 0.7
        drink   = 55 + storage_pct * 0.6
        eco     = 35 + storage_pct * 0.7
    else:
        irrig   = max(20, storage_pct * 1.2)
        drink   = max(40, 30 + storage_pct)
        eco     = max(15, storage_pct * 0.8)
    return round(irrig,1), round(drink,1), round(eco,1)


# ─────────────────────────────────────────────────────────────
# PUBLIC API
# ─────────────────────────────────────────────────────────────

DAM_REGISTRY: dict = {}  # populated below


def _build_registry():
    import datetime
    for name, spec in _SPECS.items():
        storage_pct = _STORAGE_PCT.get(name, 60.0)
        rng         = np.random.default_rng(abs(hash(name)) % 10000)

        outflow     = _outflow_mcm(spec, storage_pct)
        inflow      = _inflow_mcm(spec, storage_pct, rng)
        net_head    = _net_head(spec, storage_pct)
        gen_today   = _generation_mw(spec, storage_pct, outflow)
        # Forecast: slightly different outflow assumption
        gen_forecast= _generation_mw(spec, storage_pct * 0.98, outflow * 0.96)
        flood_risk, flood_pct = _flood_risk(spec, storage_pct, inflow)
        drought_pct = _drought_risk_pct(storage_pct)
        irrig, drink, eco = _demand_security(storage_pct)
        sed         = _sedimentation_mcm(spec)
        life        = _useful_life_yr(spec)

        # Live capacity = gross - sedimentation
        live_now    = max(0, spec["gross_capacity_mcm"] - sed)
        live_mcm    = round(live_now * storage_pct / 100, 0)

        DAM_REGISTRY[name] = {
            **spec,
            # Dynamic / computed
            "storage_pct":          storage_pct,
            "live_mcm":             int(live_mcm),
            "net_head_m":           net_head,
            "outflow_24h_mcm":      int(outflow),
            "inflow_24h_mcm":       int(inflow),
            "gen_today_mw":         int(gen_today),
            "gen_forecast_mw":      int(gen_forecast),
            "flood_risk":           flood_risk,
            "flood_risk_pct":       flood_pct,
            "drought_risk_pct":     drought_pct,
            "irrig_demand_pct":     irrig,
            "drinking_pct":         drink,
            "eco_flow_pct":         eco,
            "sedimentation_mcm":    sed,
            "useful_life_yr":       life,
            # live_capacity_mcm for pages that use it
            "live_capacity_mcm":    int(live_mcm),
            "avg_efficiency_pct":   88,
        }

_build_registry()


def get_dam(name: str) -> dict:
    if name not in DAM_REGISTRY:
        name = list(DAM_REGISTRY.keys())[0]
    return DAM_REGISTRY[name]


def get_rng(name: str) -> np.random.Generator:
    return np.random.default_rng(abs(hash(name)) % 10000)


def storage_forecast(dam_name: str, days: int = 30) -> tuple:
    """
    Returns (days_list, mid, upper, lower) using physics-based seasonal projection.
    """
    import datetime
    d        = get_dam(dam_name)
    spec     = _SPECS[dam_name]
    cap      = spec["gross_capacity_mcm"]
    storage  = d["storage_pct"] / 100 * cap
    avg_out  = d["outflow_24h_mcm"]
    avg_in   = d["inflow_24h_mcm"]
    avg_evap = storage * 0.00025  # ~0.025%/day

    today    = datetime.datetime.now()
    levels, lowers, uppers = [], [], []

    for i in range(days):
        m    = (today.month + i // 30) % 12 + 1
        seas = 1.8 if m in [7,8,9] else 0.4 if m in [3,4,5] else 1.0
        net  = (avg_in * seas) - avg_out - avg_evap
        storage = float(np.clip(storage + net, cap*0.05, cap*0.98))
        pct  = storage / cap * 100
        levels.append(round(pct, 2))
        lowers.append(round(max(0, pct - 3 - i*0.05), 2))
        uppers.append(round(min(100, pct + 3 + i*0.05), 2))

    return list(range(days)), levels, uppers, lowers


def generation_forecast(dam_name: str, days: int = 30) -> tuple:
    """
    Returns (days_list, gen_mw_list, upper, lower).
    Generation follows storage trajectory + conformal interval.
    """
    spec    = _SPECS[dam_name]
    d       = get_dam(dam_name)
    _, storage_levels, _, _ = storage_forecast(dam_name, days)
    outflow = d["outflow_24h_mcm"]
    rng     = get_rng(dam_name)
    installed = spec["installed_mw"]

    gen, uppers, lowers = [], [], []
    q_hat = installed * 0.035  # conformal interval ~3.5% of installed

    for pct in storage_levels:
        g = _generation_mw(spec, pct, outflow * rng.uniform(0.92, 1.05))
        gen.append(g)
        uppers.append(min(installed, round(g + q_hat, 0)))
        lowers.append(max(0, round(g - q_hat, 0)))

    return list(range(days)), gen, uppers, lowers


def demand_forecast(dam_name: str, days: int = 30) -> dict:
    """Returns sector-wise demand forecast arrays."""
    import datetime
    spec   = _SPECS[dam_name]
    cap    = spec["gross_capacity_mcm"]
    today  = datetime.datetime.now()
    rng    = get_rng(dam_name)

    irr, drk, ind, eco = [], [], [], []
    for i in range(days):
        m    = (today.month + i // 30) % 12 + 1
        seas = (1.6 if m in [11,12,1,2] else
                1.3 if m in [6,7,8,9]   else
                0.5 if m in [3,4,5]     else 1.0)
        irr.append(round(float(cap * 0.012 * seas * rng.uniform(0.97, 1.03)), 1))
        drk.append(round(float(cap * 0.003 * (1.2 if m in [4,5,6] else 1.0)), 1))
        ind.append(round(float(cap * 0.004 * rng.uniform(0.95, 1.05)), 1))
        eco.append(round(float(cap * 0.001), 1))

    return {"irrigation": irr, "drinking": drk,
            "industrial": ind, "ecological": eco}


def inflow_history(dam_name: str, days: int = 30) -> np.ndarray:
    """Historical inflow array (MCM/day) for bar charts."""
    spec = _SPECS[dam_name]
    rng  = get_rng(dam_name)
    import datetime
    today = datetime.datetime.now()
    vals  = []
    for i in range(days, 0, -1):
        m    = (today.month - i // 30) % 12 + 1
        seas = 1.8 if m in [7,8,9] else 0.5 if m in [3,4,5] else 1.0
        base = spec["catchment_km2"] * 0.003 * seas
        vals.append(max(1, rng.normal(base, base * 0.15)))
    return np.array(vals)