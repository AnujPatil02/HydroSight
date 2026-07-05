import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import mlflow
import argparse
from config.settings import MLFLOW_URI, MLFLOW_EXPERIMENT
from config.constants import RESERVOIR_NAMES
from utils.data_loader import load_reservoir_data
from pathlib import Path
_mlflow_dir = Path(__file__).resolve().parent.parent / "mlflow_runs"
_mlflow_dir.mkdir(exist_ok=True)
mlflow.set_tracking_uri(_mlflow_dir.as_uri())
mlflow.set_experiment(MLFLOW_EXPERIMENT)
mlflow.set_tracking_uri(MLFLOW_URI)
mlflow.set_experiment(MLFLOW_EXPERIMENT)


def train_generation(reservoir, use_prophet=False):
    df = load_reservoir_data(reservoir)
    slug = reservoir.lower().replace(" ", "_")

    with mlflow.start_run(run_name=f"xgb_gen_{slug}"):
        from modules.generation_forecasting.xgboost_model import XGBoostGenerationForecaster
        from modules.generation_forecasting.conformal_prediction import ConformalGenerationForecaster

        xgb = XGBoostGenerationForecaster()
        xgb.fit(df, verbose=0)
        xgb.save(f"xgb_generation_{slug}")

        m = xgb.test_metrics_
        mlflow.log_params({"reservoir": reservoir, "model": "XGBoost",
                           "n_estimators": 500, "max_depth": 6})
        mlflow.log_metrics({"rmse": m["rmse"], "mae": m["mae"],
                            "r2": m["r2"], "mape": m["mape_pct"]})

        mapie = ConformalGenerationForecaster()
        mapie.fit(df, xgb_model=xgb)
        mapie.save(f"mapie_generation_{slug}")
        mlflow.log_metrics({"mapie_coverage": mapie.coverage_,
                            "mapie_width":    mapie.width_})

        print(f"  {reservoir}: R²={m['r2']:.4f} RMSE={m['rmse']:.1f} "
              f"Coverage={mapie.coverage_:.3f}")
        return m


def train_anomaly(reservoir):
    df   = load_reservoir_data(reservoir)
    slug = reservoir.lower().replace(" ", "_")
    with mlflow.start_run(run_name=f"anomaly_{slug}"):
        from modules.risk_intelligence.anomaly_detection import AnomalyDetector
        det = AnomalyDetector()
        det.fit(df)
        det.save(f"anomaly_detector_{slug}")
        mlflow.log_params({"reservoir": reservoir, "model": "IsolationForest",
                           "contamination": 0.05})
        print(f"  {reservoir}: Anomaly detector trained")


def train_sector_benchmark():
    with mlflow.start_run(run_name="sector_benchmark"):
        from modules.aqualens.sector_benchmarking import SectorBenchmarking
        bench = SectorBenchmarking()
        bench.fit()
        bench.save()
        mlflow.log_param("n_clusters", 4)
        print("  Sector benchmarking complete")


def main(reservoirs=None, skip_prophet=True):
    names = reservoirs or RESERVOIR_NAMES
    print(f"\nTraining {len(names)} reservoirs...\n")

    all_metrics = {}
    for name in names:
        print(f"\n{'='*45}\n  {name}\n{'='*45}")
        try:
            m = train_generation(name, use_prophet=not skip_prophet)
            train_anomaly(name)
            all_metrics[name] = m
        except Exception as e:
            print(f"  ERROR: {e}")

    train_sector_benchmark()

    print(f"\n{'='*45}\n  SUMMARY\n{'='*45}")
    for name, m in all_metrics.items():
        print(f"  {name:25s} R²={m['r2']:.4f} RMSE={m['rmse']:.1f}")
    print(f"\nMLflow UI: mlflow ui --backend-store-uri {MLFLOW_URI}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--reservoir", type=str, default=None)
    p.add_argument("--all",       action="store_true")
    args = p.parse_args()

    reservoirs = RESERVOIR_NAMES if args.all else (
        [args.reservoir] if args.reservoir else [RESERVOIR_NAMES[0]]
    )
    main(reservoirs)