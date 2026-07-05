import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pandas as pd
from utils.data_loader import load_reservoir_data
from modules.optimization.scenarios import run_both_scenarios


def generate_ops_report(reservoir="Bhakra Nangal"):
    print(f"\nGenerating operations report for {reservoir}...")
    df     = load_reservoir_data(reservoir)
    latest = df.iloc[-1]

    result = run_both_scenarios(reservoir)

    # Build dummy forecast for LLM
    import numpy as np, pandas as pd2
    last_pct = float(latest["storage_pct"])
    dates    = pd2.date_range(pd2.Timestamp.today(), periods=90, freq="D")
    fc_df    = pd2.DataFrame({
        "date":                dates,
        "storage_pct_forecast": np.linspace(last_pct, last_pct*0.90, 90),
    })

    # Risk report
    from modules.risk_intelligence.alert_engine import RiskAlertEngine
    engine = RiskAlertEngine(reservoir)
    engine.load_and_prepare()
    risk_report = engine.run_all(fc_df)
    risk_report.pop("meta", None)

    # LLM brief
    from modules.llm.operations_brief import OperationsBriefGenerator
    gen   = OperationsBriefGenerator()
    brief = gen.generate_daily_brief(
        reservoir_name=reservoir,
        current_row=latest,
        forecast_df=fc_df,
        risk_report=risk_report,
        scenario_result=result,
    )
    print("\n" + "="*50)
    print(brief)
    print("="*50)

    # Save
    path = f"data/processed/ops_report_{reservoir.lower().replace(' ','_')}.txt"
    with open(path, "w") as f:
        f.write(brief)
    print(f"\nSaved → {path}")
    return brief


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--reservoir", default="Bhakra Nangal")
    args = p.parse_args()
    generate_ops_report(args.reservoir)