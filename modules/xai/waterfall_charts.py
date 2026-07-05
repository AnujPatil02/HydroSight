import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class WaterfallCharts:
    """
    Plotly waterfall charts for SHAP explanations.
    Used in notebooks and dashboard local explanation panel.
    """
def plot_waterfall(local_exp: dict, title: str = "Generation Forecast Explanation") -> go.Figure:
    """
    Plotly waterfall chart for local SHAP explanation.
    local_exp: output of SHAPExplainer.local_explanation()
    """
    contrib = local_exp["contributions"].head(10)
    base    = local_exp["base_value"]
    pred    = local_exp["prediction"]

    features = contrib["feature"].tolist()
    values   = contrib["shap_value"].tolist()

    # Build waterfall: base → contributions → prediction
    x = ["Base"] + features + ["Prediction"]
    y = [base]   + values   + [pred]
    measure = ["absolute"] + ["relative"] * len(features) + ["total"]

    colors = ["#1976d2"] + [
        "#388e3c" if v > 0 else "#d32f2f" for v in values
    ] + ["#f57c00"]

    fig = go.Figure(go.Waterfall(
        x=x, y=y,
        measure=measure,
        connector={"line": {"color": "rgb(63,63,63)"}},
        increasing={"marker": {"color": "#388e3c"}},
        decreasing={"marker": {"color": "#d32f2f"}},
        totals={"marker": {"color": "#f57c00"}},
        text=[f"{v:+.1f}" if i > 0 and i < len(y)-1
              else f"{v:.1f}" for i, v in enumerate(y)],
        textposition="outside",
    ))
    fig.update_layout(
        title=title,
        yaxis_title="Generation MW",
        xaxis_title="Features",
        height=450,
        plot_bgcolor="white",
        showlegend=False,
    )
    return fig


def plot_global_importance(importance_df: pd.DataFrame,
                            title: str = "Global Feature Importance (SHAP)") -> go.Figure:
    df = importance_df.head(15).sort_values("importance")
    fig = px.bar(
        df, x="importance", y="feature",
        orientation="h",
        color="importance",
        color_continuous_scale="Blues",
        title=title,
        labels={"importance": "Mean |SHAP|", "feature": ""},
    )
    fig.update_layout(height=500, plot_bgcolor="white", coloraxis_showscale=False)
    return fig


def plot_seasonal_shap(seasonal_df: pd.DataFrame) -> go.Figure:
    """Heatmap of SHAP values by season × feature."""
    pivot = seasonal_df.pivot(index="feature", columns="season", values="mean_shap")
    fig = px.imshow(
        pivot,
        color_continuous_scale="RdBu",
        color_continuous_midpoint=0,
        title="SHAP Values by Season",
        labels={"color": "Mean SHAP"},
        aspect="auto",
    )
    fig.update_layout(height=400)
    return fig


def plot_shap_scatter(shap_explainer, feature: str) -> go.Figure:
    """SHAP dependence plot: feature value vs SHAP value."""
    if feature not in shap_explainer.feature_names:
        return go.Figure()

    idx    = shap_explainer.feature_names.index(feature)
    x_vals = shap_explainer.X_explain[:, idx]
    y_vals = shap_explainer.shap_values[:, idx]

    fig = go.Figure(go.Scatter(
        x=x_vals, y=y_vals,
        mode="markers",
        marker=dict(
            color=y_vals,
            colorscale="RdBu",
            opacity=0.5,
            size=4,
        ),
    ))
    fig.update_layout(
        title=f"SHAP Dependence — {feature}",
        xaxis_title=feature,
        yaxis_title="SHAP value (impact on MW)",
        height=380,
        plot_bgcolor="white",
    )
    return fig