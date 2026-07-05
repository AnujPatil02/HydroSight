"""
Trains XGBoost + Prophet generation forecasting models + MAPIE intervals.
Saves all artifacts to models/saved/.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from utils.data_loader import load_reservoir_data
from modules.generation_forecasting.xgboost_model    import XGBoostGenerationForecaster
from modules.generation_forecasting.prophet_model    import ProphetGenerationForecaster
from modules.generation_forecasting.conformal_prediction import ConformalGenerationForecaster
from modules.generation_forecasting.benchmark        import benchmark_generation_models
from config.constants import RESERVOIR_NAMES


def train_generation_models(reservoir_name=None, use_prophet=True):
    names = [reservoir_name] if reservoir_name else RESERVOIR_NAMES
    all_results = {}

    for name in names:
        print(f"\n{'#'*55}\n  {name}\n{'#'*55}")
        slug = name.lower().replace(" ", "_")

        try:
            df = load_reservoir_data(reservoir_name=name)

            # 1. XGBoost
            xgb = XGBoostGenerationForecaster()
            xgb.fit(df)
            xgb.save(f"xgb_generation_{slug}")

            # 2. Prophet (optional)
            prophet = None
            if use_prophet:
                try:
                    prophet = ProphetGenerationForecaster()
                    prophet.fit(df)
                    prophet.save(f"prophet_generation_{slug}")
                except ImportError:
                    print("  Prophet not installed — skipping.")

            # 3. MAPIE conformal intervals on XGBoost
            mapie = ConformalGenerationForecaster()
            mapie.fit(df, xgb_model=xgb)
            mapie.save(f"mapie_generation_{slug}")

            # 4. Benchmark
            report = benchmark_generation_models(xgb, prophet)

            all_results[name] = {
                "xgb_r2":      xgb.test_metrics_["r2"],
                "xgb_rmse":    xgb.test_metrics_["rmse"],
                "mapie_cov":   mapie.coverage_,
                "winner":      report.get("winner", "XGBoost"),
            }

        except Exception as e:
            print(f"  ERROR: {e}")
            all_results[name] = {"error": str(e)}

    # Summary table
    print(f"\n{'='*55}\n  GENERATION TRAINING COMPLETE\n{'='*55}")
    for name, r in all_results.items():
        if "error" in r:
            print(f"  {name:25s}  ERROR: {r['error']}")
        else:
            print(f"  {name:25s}  R²={r['xgb_r2']:.4f}  "
                  f"RMSE={r['xgb_rmse']:.1f}  "
                  f"Coverage={r['mapie_cov']:.3f}")
    return all_results


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--reservoir",   type=str,  default=None)
    p.add_argument("--no-prophet",  action="store_true")
    args = p.parse_args()
    train_generation_models(args.reservoir, use_prophet=not args.no_prophet)