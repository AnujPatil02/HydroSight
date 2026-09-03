"""
start_hydrosight.py — HydroSight launcher
Run: python start_hydrosight.py

Launches, in order:
  1. FastAPI backend  (api.main:app)   -> http://127.0.0.1:8000/docs
  2. MLflow UI                          -> http://127.0.0.1:5000
  3. Streamlit dashboard (foreground)   -> http://localhost:8501

FastAPI and MLflow are started as background subprocesses and health-checked
before Streamlit launches, so "site can't be reached" no longer happens.
"""

import subprocess
import sys
import os
import time
from pathlib import Path

try:
    import requests
except ImportError:
    print("Installing missing dependency: requests")
    subprocess.run([sys.executable, "-m", "pip", "install", "requests"])
    import requests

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

# Same folder your training script points MLflow at (ROOT / "mlflow_runs").
# .as_uri() produces the correct file:/// form on Windows automatically.
MLFLOW_DIR = ROOT / "mlflow_runs"
MLFLOW_URI = MLFLOW_DIR.as_uri()

API_HOST, API_PORT = "127.0.0.1", 8000
MLFLOW_HOST, MLFLOW_PORT = "127.0.0.1", 5000

G  = "\033[92m"
Y  = "\033[93m"
R  = "\033[91m"
C  = "\033[96m"
B  = "\033[1m"
RS = "\033[0m"

# Set True to force retraining
retrain = False

# Track background processes so we can clean them up on exit
BACKGROUND_PROCS = []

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

def free_port(port):
    """Kill any process already listening on `port` (stale runs on Windows)."""
    if sys.platform.startswith("win"):
        try:
            result = subprocess.run(
                ["netstat", "-ano"], capture_output=True, text=True
            )
            killed = set()
            for line in result.stdout.splitlines():
                if f":{port} " in line and "LISTENING" in line:
                    pid = line.strip().split()[-1]
                    if pid not in killed:
                        subprocess.run(
                            ["taskkill", "/F", "/PID", pid],
                            capture_output=True,
                        )
                        killed.add(pid)
                        warn(f"Freed port {port} (killed stale PID {pid})")
        except Exception as e:
            warn(f"Could not check/free port {port}: {e}")
    else:
        try:
            result = subprocess.run(
                ["lsof", "-ti", f":{port}"], capture_output=True, text=True
            )
            for pid in result.stdout.split():
                subprocess.run(["kill", "-9", pid])
                warn(f"Freed port {port} (killed stale PID {pid})")
        except Exception as e:
            warn(f"Could not check/free port {port}: {e}")

def wait_for_service(url, name, timeout=30):
    """Poll a URL until it responds or timeout is hit."""
    info(f"Waiting for {name} to become healthy at {url} ...")
    start = time.time()

    while time.time() - start < timeout:
        try:
            r = requests.get(url, timeout=1)
            if r.status_code < 500:
                ok(f"{name} is up ({url})")
                return True
        except requests.exceptions.ConnectionError:
            pass
        except requests.exceptions.RequestException:
            pass

        time.sleep(0.5)

    err(f"{name} did not respond within {timeout}s at {url}")
    return False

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
    "api/main.py",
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
        "modules/dashboard/__init__.py",
        "api/__init__.py",
    ]:
        p = base / init

        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# auto-generated\n")
            ok(f"Created missing package init: {init}")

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
# LAUNCH FASTAPI (background)
# ─────────────────────────────────────────────────────────────
def launch_api():

    api_file = ROOT / "api" / "main.py"

    if not api_file.exists():
        err("api/main.py not found — skipping FastAPI launch")
        return False

    print(f"\n{B}  Launching FastAPI backend...{RS}")

    free_port(API_PORT)

    # Module path is "api.main:app" because main.py lives inside the
    # api/ package, run from ROOT so the import resolves correctly.
    proc = subprocess.Popen(
        [
            PYTHON, "-m", "uvicorn",
            "api.main:app",
            "--host", API_HOST,
            "--port", str(API_PORT),
        ],
        cwd=ROOT,
    )
    BACKGROUND_PROCS.append(proc)

    # Give uvicorn a moment, then check it didn't die immediately
    # (import errors / missing "app" object exit within ~1-2s).
    time.sleep(2.5)

    if proc.poll() is not None:
        err(f"FastAPI process exited immediately (code {proc.returncode}).")
        err("Scroll up in this terminal for the uvicorn traceback — ")
        err("common causes: import error inside api/main.py, missing")
        err("'app = FastAPI()' object, or a broken router import.")
        return False

    return wait_for_service(f"http://{API_HOST}:{API_PORT}/docs", "FastAPI")

# ─────────────────────────────────────────────────────────────
# LAUNCH MLFLOW UI (background)
# ─────────────────────────────────────────────────────────────
def launch_mlflow():

    print(f"\n{B}  Launching MLflow UI...{RS}")
    info(f"Tracking store: {MLFLOW_URI}")

    free_port(MLFLOW_PORT)

    if not MLFLOW_DIR.exists():
        warn(f"{MLFLOW_DIR} does not exist yet — no runs have been logged.")
        warn("Run training first so MLflow has data to display.")

    proc = subprocess.Popen(
        [
            PYTHON, "-m", "mlflow", "ui",
            "--backend-store-uri", MLFLOW_URI,
            "--host", MLFLOW_HOST,
            "--port", str(MLFLOW_PORT),
        ],
        cwd=ROOT,
    )
    BACKGROUND_PROCS.append(proc)

    return wait_for_service(f"http://{MLFLOW_HOST}:{MLFLOW_PORT}", "MLflow UI")

# ─────────────────────────────────────────────────────────────
# LAUNCH STREAMLIT (foreground)
# ─────────────────────────────────────────────────────────────
def launch_streamlit(base: Path):

    app = base / "app.py"

    if not app.exists():

        found = list(base.rglob("app.py"))

        if found:
            app = found[0]
            warn(f"app.py found at {app}")
        else:
            err("app.py not found")
            sys.exit(1)

    free_port(8501)

    print(f"\n{G}{B}  ✔ All checks passed. Launching HydroSight...{RS}")
    print(f"  {C}Streamlit : http://localhost:8501{RS}")
    print(f"  {C}FastAPI   : http://{API_HOST}:{API_PORT}/docs{RS}")
    print(f"  {C}MLflow    : http://{MLFLOW_HOST}:{MLFLOW_PORT}{RS}\n")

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
# CLEANUP
# ─────────────────────────────────────────────────────────────
def cleanup():
    """Terminate background FastAPI/MLflow processes when Streamlit exits."""
    for proc in BACKGROUND_PROCS:
        if proc.poll() is None:
            proc.terminate()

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

    train_models()

    run_tests()

    try:
        launch_api()
        launch_mlflow()
        launch_streamlit(ROOT)
    finally:
        cleanup()

# ─────────────────────────────────────────────────────────────
# ENTRY
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()