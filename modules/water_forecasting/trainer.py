"""
Trainer script — trains water forecasting models for all 10 reservoirs
or a single specified reservoir. Saves models to models/saved/.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from utils.data_loader import load_reservoir_data, load_reservoir_metadata
from modules.water_forecasting.storage_forecaster import StorageForecaster
from config.constants import RESERVOIR_NAMES


def train_water_models(reservoir_name=None, use_lstm=True, use_prophet=True):
    """
    Train water forecasting models.
    If reservoir_name is None, trains for all 10 reservoirs.
    """
    names = [reservoir_name] if reservoir_name else RESERVOIR_NAMES

    results = {}
    for name in names:
        print(f"\n{'#'*55}")
        print(f"  Reservoir: {name}")
        print(f"{'#'*55}")
        try:
            df = load_reservoir_data(reservoir_name=name)
            sf = StorageForecaster(
                reservoir_name=name,
                use_lstm=use_lstm,
                use_prophet=use_prophet,
            )
            sf.fit(df)

            # Save each model with reservoir slug
            slug = name.lower().replace(" ", "_")
            if sf.use_lstm and sf.lstm.model:
                sf.lstm.save(f"lstm_water_{slug}")
            if sf.use_prophet and sf.prophet.model:
                sf.prophet.save(f"prophet_water_{slug}")

            results[name] = {
                "lstm_metrics":    sf.lstm.test_metrics_ if sf.use_lstm else None,
                "prophet_metrics": sf.prophet.test_metrics_ if sf.use_prophet else None,
                "benchmark":       sf.benchmark_,
            }
        except Exception as e:
            print(f"  ERROR for {name}: {e}")
            results[name] = {"error": str(e)}

    # Summary
    print(f"\n{'='*55}")
    print("  TRAINING COMPLETE — Summary")
    print(f"{'='*55}")
    for name, res in results.items():
        if "error" in res:
            print(f"  {name:25s}  ERROR: {res['error']}")
        else:
            lstm_r2 = res["lstm_metrics"]["r2"] if res["lstm_metrics"] else "N/A"
            print(f"  {name:25s}  LSTM R²={lstm_r2:.4f}" if isinstance(lstm_r2, float)
                  else f"  {name:25s}  LSTM={lstm_r2}")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--reservoir", type=str, default=None,
                        help="Single reservoir name (default: all)")
    parser.add_argument("--no-lstm",    action="store_true")
    parser.add_argument("--no-prophet", action="store_true")
    args = parser.parse_args()

    train_water_models(
        reservoir_name=args.reservoir,
        use_lstm=not args.no_lstm,
        use_prophet=not args.no_prophet,
    )