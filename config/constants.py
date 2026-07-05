"""
HydroSight — Domain Constants
All threshold values, physical constants, and domain parameters.
"""

# ── Physical Constants ────────────────────────────────────────────────────────
GRAVITY          = 9.81          # m/s²
WATER_DENSITY    = 1000          # kg/m³
MCM_TO_M3        = 1_000_000     # 1 MCM = 1,000,000 m³
SECONDS_PER_DAY  = 86_400
KW_TO_MW         = 0.001

# ── Reservoir Operational Thresholds ─────────────────────────────────────────
MIN_STORAGE_PCT       = 40.0    # % — below this = drought alert
DROUGHT_ALERT_PCT     = 30.0    # % — drought risk alert fires
FLOOD_RISK_PCT        = 90.0    # % — flood watch threshold
FLOOD_ALERT_PCT       = 95.0    # % — controlled release trigger
DEAD_STORAGE_PCT      = 5.0     # % — minimum operable level

# ── Optimization Constraints ──────────────────────────────────────────────────
OPT_MIN_STORAGE_PCT   = 40.0    # % — lower bound for optimizer
OPT_MAX_STORAGE_PCT   = 95.0    # % — upper bound for optimizer
ECOLOGICAL_FLOW_MCM   = 0.5     # MCM/day — mandatory downstream release
MAX_RAMP_RATE_PCT     = 0.15    # max storage change per day (fraction)

# ── Generation Forecasting ────────────────────────────────────────────────────
FORECAST_HORIZON_DAYS = 30
WATER_FORECAST_DAYS   = 90
CONFORMAL_COVERAGE    = 0.90    # 90% prediction interval
TURBINE_PEAK_FLOW_FRAC= 0.85    # efficiency peaks here
MAX_TURBINE_ETA       = 0.92
MIN_TURBINE_ETA       = 0.55

# ── Risk Intelligence ─────────────────────────────────────────────────────────
DROUGHT_LOOKAHEAD_DAYS    = 60   # days ahead to check drought risk
FLOOD_LOOKAHEAD_HOURS     = 72   # hours ahead for flood alert
ANOMALY_CONTAMINATION     = 0.05 # Isolation Forest contamination rate

# ── AquaLens Thresholds ───────────────────────────────────────────────────────
RISK_CRITICAL_SCORE   = 70
RISK_HIGH_SCORE       = 55
RISK_MODERATE_SCORE   = 40
RISK_LOW_SCORE        = 25

GW_STRESS_CRITICAL_MBGL  = 30   # metres below ground level
GW_STRESS_HIGH_MBGL      = 20
GW_STRESS_MODERATE_MBGL  = 12

# ── Scenario Names ────────────────────────────────────────────────────────────
SCENARIO_POWER    = "Power Priority"
SCENARIO_WATER    = "Water Security Priority"

# ── Reservoir Names (for validation) ─────────────────────────────────────────
RESERVOIR_NAMES = [
    "Bhakra Nangal", "Sardar Sarovar", "Tehri Dam", "Hirakud",
    "Nagarjuna Sagar", "Tungabhadra", "Rihand", "Koyna",
    "Srisailam", "Indira Sagar",
]

# ── Sector Names ──────────────────────────────────────────────────────────────
SECTORS = [
    "Textile", "Steel", "Cement", "Thermal Power",
    "Pharma", "Agri-Food", "Chemicals", "IT / Services",
]

# ── Indian River Basins ───────────────────────────────────────────────────────
BASINS = [
    "Indus", "Ganga", "Brahmaputra", "Mahanadi",
    "Godavari", "Krishna", "Cauvery", "Narmada", "Tapi", "Sabarmati",
]

# ── Feature Column Groups (used by preprocessor) ─────────────────────────────
WATER_FEATURES = [
    "storage_mcm", "storage_pct", "inflow_mcm", "outflow_mcm",
    "rainfall_mm", "temperature_c", "evaporation_mcm",
]

GENERATION_FEATURES = [
    "storage_pct", "net_head_m", "flow_rate_mcm_day",
    "turbine_efficiency", "rainfall_mm", "temperature_c",
    "inflow_mcm", "day_of_year", "month", "season",
]

TARGET_WATER      = "storage_mcm"
TARGET_GENERATION = "generation_mw"

# ── Time-Series Split ─────────────────────────────────────────────────────────
TRAIN_END_DATE  = "2022-12-31"
VAL_END_DATE    = "2023-12-31"
TEST_START_DATE = "2024-01-01"