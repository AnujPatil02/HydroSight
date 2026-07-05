"""
HydroSight — Settings
Loads paths and API keys. Edit .env for secrets.
"""

import os
from pathlib import Path

# ── Project root (2 levels up from this file) ────────────────────────────────
ROOT_DIR      = Path(__file__).resolve().parent.parent

# ── Data paths ────────────────────────────────────────────────────────────────
DATA_DIR      = ROOT_DIR / "data"
PROC_DIR      = DATA_DIR / "processed"
RAW_DIR       = DATA_DIR / "raw"
SYN_DIR       = DATA_DIR / "synthetic"

# ── Model save path ───────────────────────────────────────────────────────────
MODEL_DIR     = ROOT_DIR / "models" / "saved"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# ── MLflow ────────────────────────────────────────────────────────────────────
from pathlib import Path
_MLFLOW_DIR = ROOT_DIR / "mlflow_runs"
_MLFLOW_DIR.mkdir(exist_ok=True)
MLFLOW_URI = os.getenv("MLFLOW_URI", _MLFLOW_DIR.as_uri())
MLFLOW_EXPERIMENT = os.getenv("MLFLOW_EXPERIMENT", "hydrosight")

# ── API Keys (loaded from .env or environment) ────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ── FastAPI ───────────────────────────────────────────────────────────────────
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))

# ── Dataset file names ────────────────────────────────────────────────────────
RESERVOIR_DATA_FILE     = PROC_DIR / "reservoir_data.csv"
GROUNDWATER_DATA_FILE   = PROC_DIR / "groundwater_data.csv"
CORPORATE_RISK_FILE     = PROC_DIR / "corporate_water_risk.csv"
DISTRICT_RAINFALL_FILE  = PROC_DIR / "district_rainfall.csv"
RESERVOIR_METADATA_FILE = PROC_DIR / "reservoir_metadata.csv"
TURBINE_PROFILES_FILE   = SYN_DIR  / "turbine_profiles.csv"

# ── Streamlit dashboard ────────────────────────────────────────────────────────
DASHBOARD_TITLE  = "HydroSight — Integrated Water Intelligence Platform"
DASHBOARD_ICON   = "💧"
DASHBOARD_LAYOUT = "wide"