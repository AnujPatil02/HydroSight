import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import mlflow
from pathlib import Path

MLFLOW_DIR = Path(__file__).resolve().parent.parent / "mlflow_runs"
MLFLOW_DIR.mkdir(exist_ok=True)
MLFLOW_URI = MLFLOW_DIR.as_uri()          # file:///D:/Anuj/HydroSight/mlflow_runs
EXPERIMENT  = "hydrosight"

mlflow.set_tracking_uri(MLFLOW_URI)
exp = mlflow.get_experiment_by_name(EXPERIMENT)
if exp is None:
    mlflow.create_experiment(EXPERIMENT)
    print(f"Created: {EXPERIMENT}")
else:
    print(f"Exists: {EXPERIMENT} (id={exp.experiment_id})")
print(f"URI: {MLFLOW_URI}")

if __name__ == "__main__":
    pass