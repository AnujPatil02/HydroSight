import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pandas as pd
from utils.data_loader import load_reservoir_data
from config.constants import RESERVOIR_NAMES


def evaluate_all(reservoirs=None):
    names   = reservoirs or RESERVOIR_NAMES[:3]
    results = []

    for name in names:
        slug = name.lower().replace(" ", "_")
        try:
            from modules.generation_forecasting.xgboost_model import XGBoostGenerationForecaster
            df  = load_reservoir_data(name)
            xgb = XGBoostGenerationForecaster()
            xgb.fit(df, verbose=0)
            m   = xgb.test_metrics_
            results.append({
                "reservoir": name,
                "rmse":      round(m["rmse"], 2),
                "mae":       round(m["mae"],  2),
                "r2":        round(m["r2"],   4),
                "mape_pct":  round(m["mape_pct"], 2),
            })
        except Exception as e:
            results.append({"reservoir": name, "error": str(e)})

    df_out = pd.DataFrame(results)
    print("\nEvaluation Results:")
    print(df_out.to_string(index=False))
    df_out.to_csv("data/processed/model_evaluation.csv", index=False)
    print("\nSaved → data/processed/model_evaluation.csv")
    return df_out


if __name__ == "__main__":
    evaluate_all()