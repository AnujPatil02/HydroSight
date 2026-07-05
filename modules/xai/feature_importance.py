import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def xgb_native_importance(xgb_forecaster, top_n=15) -> pd.DataFrame:
    """XGBoost built-in feature importance (gain)."""
    imp = xgb_forecaster.model.get_booster().get_score(importance_type="gain")
    df  = pd.DataFrame(list(imp.items()), columns=["feature","gain"])
    return df.sort_values("gain", ascending=False).head(top_n).reset_index(drop=True)


def compare_importance_methods(xgb_forecaster, shap_explainer,
                                top_n=10) -> pd.DataFrame:
    """
    Side-by-side comparison: XGBoost gain vs SHAP importance.
    Useful for research depth documentation.
    """
    xgb_imp  = xgb_native_importance(xgb_forecaster, top_n)
    shap_imp = shap_explainer.global_importance(top_n)

    xgb_imp  = xgb_imp.rename(columns={"gain": "xgb_gain"})
    shap_imp = shap_imp.rename(columns={"importance": "shap_importance"})

    merged = pd.merge(xgb_imp, shap_imp, on="feature", how="outer").fillna(0)
    # Normalise both to 0-1
    merged["xgb_norm"]  = merged["xgb_gain"]        / (merged["xgb_gain"].max()        + 1e-6)
    merged["shap_norm"] = merged["shap_importance"]  / (merged["shap_importance"].max() + 1e-6)
    merged["avg_rank"]  = (merged["xgb_norm"] + merged["shap_norm"]) / 2
    return merged.sort_values("avg_rank", ascending=False).reset_index(drop=True)


def domain_commentary(importance_df: pd.DataFrame) -> str:
    """
    Auto-generates domain narrative from top SHAP features.
    Printed in notebooks and dashboard SHAP panel.
    """
    top = importance_df["feature"].head(5).tolist()
    commentary = {
        "net_head_m":           "Net hydraulic head is the primary driver — higher reservoir level means more generation potential.",
        "computed_net_head_m":  "Computed hydraulic head confirms head dominates generation output.",
        "flow_rate_mcm_day":    "Release flow rate directly determines turbine throughput and output.",
        "storage_pct":          "Storage percentage drives head and available water for generation.",
        "turbine_efficiency":   "Turbine operating efficiency — deviations signal maintenance needs.",
        "generation_mw_lag1":   "Yesterday's generation has strong autocorrelation — operations are slow to change.",
        "season":               "Season encodes monsoon inflow patterns affecting available water.",
        "rainfall_mm":          "Rainfall drives inflow 3-7 days later — leading indicator.",
        "load_factor":          "Load factor captures utilisation — low values indicate curtailment.",
        "inflow_mcm":           "Inflow replenishes storage, indirectly boosting generation headroom.",
    }
    lines = ["  Top Feature Commentary:"]
    for f in top:
        note = commentary.get(f, f"Feature '{f}' contributes significantly to generation forecast.")
        lines.append(f"  • {f}: {note}")
    return "\n".join(lines)