"""
start_hydrosight.py — HydroSight launcher
Run: python start_hydrosight.py
"""

import subprocess
import sys
import os
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# ENV LOADER
# ─────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    env_path = Path(__file__).parent / ".env"

    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()

            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                os.environ.setdefault(
                    k.strip(),
                    v.strip().strip('"').strip("'")
                )

# ─────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.resolve()
PYTHON = sys.executable

G  = "\033[92m"
Y  = "\033[93m"
R  = "\033[91m"
C  = "\033[96m"
B  = "\033[1m"
RS = "\033[0m"

# Set True to force retraining
retrain = False

# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
def ok(msg):
    print(f"  {G}✔{RS}  {msg}")

def warn(msg):
    print(f"  {Y}⚠{RS}  {msg}")

def err(msg):
    print(f"  {R}✘{RS}  {msg}")

def info(msg):
    print(f"  {C}→{RS}  {msg}")

def run(cmd, title):
    print(f"\n{B}  {title}...{RS}")

    result = subprocess.run(cmd, cwd=ROOT)

    if result.returncode == 0:
        ok(f"{title} completed")
    else:
        warn(f"{title} exited with code {result.returncode}")

# ─────────────────────────────────────────────────────────────
# REQUIRED FILES
# ─────────────────────────────────────────────────────────────
REQUIRED_FILES = [
    "app.py",
    "ui/__init__.py",
    "ui/theme.py",
    "ui/components.py",
    "ui/html_blocks.py",
    "ui/sidebar_ui.py",
    "ui/home_ui.py",
    "ui/page_layouts.py",
    "modules/dashboard/page1_reservoir_overview.py",
    "modules/dashboard/page2_water_demand.py",
    "modules/dashboard/page3_storage_intelligence.py",
    "modules/dashboard/page4_climate_scenarios.py",
    "modules/dashboard/page5_alert_center.py",
    "modules/dashboard/page6_model_benchmarking.py",
    "modules/dashboard/page7_hydropower_generation.py",
    "modules/dashboard/page8_aqualens_corporate.py",
]

# ─────────────────────────────────────────────────────────────
# BANNER
# ─────────────────────────────────────────────────────────────
def banner():

    print(f"""
{C}{B}
  ██╗  ██╗██╗   ██╗██████╗ ██████╗  ██████╗ ███████╗██╗ ██████╗ ██╗  ██╗████████╗
  ██║  ██║╚██╗ ██╔╝██╔══██╗██╔══██╗██╔═══██╗██╔════╝██║██╔════╝ ██║  ██║╚══██╔══╝
  ███████║ ╚████╔╝ ██║  ██║██████╔╝██║   ██║███████╗██║██║  ███╗███████║   ██║
  ██╔══██║  ╚██╔╝  ██║  ██║██╔══██╗██║   ██║╚════██║██║██║   ██║██╔══██║   ██║
  ██║  ██║   ██║   ██████╔╝██║  ██║╚██████╔╝███████║██║╚██████╔╝██║  ██║   ██║
  ╚═╝  ╚═╝   ╚═╝   ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝
{RS}

  {B}Integrated Reservoir Intelligence & Hydropower Optimization Platform{RS}
  {C}CWC · IMD · NASA POWER{RS}
""")

# ─────────────────────────────────────────────────────────────
# CHECK PYTHON
# ─────────────────────────────────────────────────────────────
def check_python():

    v = sys.version_info

    if v.major < 3 or (v.major == 3 and v.minor < 9):
        err(f"Python 3.9+ required. Found {v.major}.{v.minor}")
        sys.exit(1)

    ok(f"Python {v.major}.{v.minor}.{v.micro}")

# ─────────────────────────────────────────────────────────────
# CHECK FILES
# ─────────────────────────────────────────────────────────────
def check_files(base: Path):

    print(f"\n{B}  Checking project files...{RS}")

    for init in [
        "modules/__init__.py",
        "modules/dashboard/__init__.py"
    ]:
        p = base / init

        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# auto-generated\n")

    missing = []

    for rel in REQUIRED_FILES:

        p = base / rel

        if p.exists():
            ok(rel)
        else:
            err(f"MISSING: {rel}")
            missing.append(rel)

    return missing

# ─────────────────────────────────────────────────────────────
# ENV CHECK
# ─────────────────────────────────────────────────────────────
def check_env():

    print(f"\n{B}  Checking environment variables...{RS}")

    gemini = os.environ.get("GOOGLE_API_KEY", "")

    if gemini:
        ok(f"GOOGLE_API_KEY loaded ({gemini[:8]}...********)")
    else:
        warn("GOOGLE_API_KEY not found")
        info("Create .env file with:")
        info("GOOGLE_API_KEY=your_key_here")

# ─────────────────────────────────────────────────────────────
# TRAIN MODELS
# ─────────────────────────────────────────────────────────────
def train_models():

    print(f"\n{B}  Checking ML models...{RS}")

    model_file = (
        ROOT /
        "models" /
        "saved" /
        "xgb_generation_bhakra_nangal.pkl"
    )

    if not model_file.exists() or retrain:

        run(
            [PYTHON, "scripts/train_all_models.py", "--all"],
            "Training All Models"
        )

    else:
        ok("Models exist — skipping training")

# ─────────────────────────────────────────────────────────────
# RUN TESTS
# ─────────────────────────────────────────────────────────────
def run_tests():

    print(f"\n{B}  Running test suite...{RS}")

    test = subprocess.run(
        [
            PYTHON,
            "-m",
            "pytest",
            "tests/",
            "-v",
            "--tb=short",
        ],
        cwd=ROOT,
    )

    if test.returncode == 0:
        ok("Tests passed")
    else:
        warn("Some tests failed")

# ─────────────────────────────────────────────────────────────
# LAUNCH STREAMLIT
# ─────────────────────────────────────────────────────────────
def launch(base: Path):

    app = base / "app.py"

    if not app.exists():

        found = list(base.rglob("app.py"))

        if found:
            app = found[0]
            warn(f"app.py found at {app}")
        else:
            err("app.py not found")
            sys.exit(1)

    print(f"\n{G}{B}  ✔ All checks passed. Launching HydroSight...{RS}")
    print(f"  {C}URL: http://localhost:8501{RS}\n")

    subprocess.run([
        PYTHON,
        "-m",
        "streamlit",
        "run",
        str(app),

        "--server.port", "8501",
        "--server.headless", "false",

        "--theme.base", "dark",
        "--theme.primaryColor", "#00d4ff",
        "--theme.backgroundColor", "#020c18",
        "--theme.secondaryBackgroundColor", "#061525",
        "--theme.textColor", "#eaf6ff",
    ])

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
def main():

    banner()

    os.chdir(ROOT)

    info(f"Project root: {ROOT}")

    check_python()

    missing_files = check_files(ROOT)

    check_env()

    if missing_files:

        print(f"\n{R}{B}  ✘ Missing required files. Cannot launch.{RS}")

        sys.exit(1)

    # NEW STEPS
    train_models()

    run_tests()

    launch(ROOT)

# ─────────────────────────────────────────────────────────────
# ENTRY
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()