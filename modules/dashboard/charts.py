import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np


def storage_gauge(storage_pct, reservoir_name):
    color = ("#d32f2f" if storage_pct < 30 else
             "#f57c00" if storage_pct < 40 else
             "#388e3c" if storage_pct > 70 else "#1976d2")
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=storage_pct,
        title={"text": f"{reservoir_name}<br>Storage %"},
        delta={"reference": 60},
        gauge={
            "axis": {"range": [0, 100]},
            "bar":  {"color": color},
            "steps": [
                {"range": [0,  30], "color": "#ffcdd2"},
                {"range": [30, 40], "color": "#ffe0b2"},
                {"range": [40, 70], "color": "#e3f2fd"},
                {"range": [70,100], "color": "#e8f5e9"},
            ],
            "threshold": {"line": {"color": "red", "width": 3}, "value": 30},
        },
    ))
    fig.update_layout(height=250, margin=dict(t=50, b=0, l=20, r=20))
    return fig


def storage_forecast_chart(historical, forecast):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=historical["date"], y=historical["storage_pct"],
        name="Historical", line=dict(color="#1976d2", width=1.5),
    ))
    if "storage_pct_forecast" in forecast.columns:
        fig.add_trace(go.Scatter(
            x=forecast["date"], y=forecast["storage_pct_forecast"],
            name="Forecast", line=dict(color="#f57c00", width=2, dash="dash"),
        ))
    fig.add_hline(y=30, line_dash="dot", line_color="red",   annotation_text="Drought 30%")
    fig.add_hline(y=95, line_dash="dot", line_color="orange", annotation_text="Flood 95%")
    fig.update_layout(
        title="90-Day Storage Forecast", yaxis_title="Storage (%)",
        height=380, plot_bgcolor="white",
        legend=dict(orientation="h", y=1.02),
    )
    return fig


def generation_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["generation_mw"],
        name="Actual MW", line=dict(color="#388e3c"),
        fill="tozeroy", fillcolor="rgba(56,142,60,0.1)",
    ))
    if "generation_mw_p50" in df.columns:
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["generation_mw_p50"],
            name="Forecast P50", line=dict(color="#f57c00", dash="dash"),
        ))
        fig.add_trace(go.Scatter(
            x=pd.concat([df["date"], df["date"][::-1]]),
            y=pd.concat([df["generation_mw_p90"], df["generation_mw_p10"][::-1]]),
            fill="toself", fillcolor="rgba(255,152,0,0.15)",
            line=dict(color="rgba(0,0,0,0)"), name="P10-P90",
        ))
    fig.update_layout(
        title="Generation (MW)", yaxis_title="MW",
        height=380, plot_bgcolor="white",
    )
    return fig


def water_balance_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df["date"], y=df["inflow_mcm"],    name="Inflow",      marker_color="#1976d2"))
    fig.add_trace(go.Bar(x=df["date"], y=-df["outflow_mcm"],  name="Outflow",     marker_color="#d32f2f"))
    fig.add_trace(go.Bar(x=df["date"], y=-df["evaporation_mcm"], name="Evaporation", marker_color="#ff9800"))
    fig.update_layout(
        barmode="relative", title="Water Balance (MCM/day)",
        yaxis_title="MCM/day", height=350, plot_bgcolor="white",
    )
    return fig


def release_schedule_chart(power_df, water_df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=power_df["date"], y=power_df["release_mcm"],
                             name="Power Priority", line=dict(color="#f57c00", width=2)))
    fig.add_trace(go.Scatter(x=water_df["date"], y=water_df["release_mcm"],
                             name="Water Security", line=dict(color="#1976d2", width=2)))
    fig.add_trace(go.Scatter(x=power_df["date"], y=power_df["total_demand"],
                             name="Demand", line=dict(color="#d32f2f", dash="dot")))
    fig.update_layout(
        title="30-Day Optimal Release Schedule (MCM/day)",
        yaxis_title="MCM/day", height=380, plot_bgcolor="white",
    )
    return fig


def risk_score_bar(df):
    fig = px.bar(
        df.head(15), x="water_risk_score", y="company_name",
        orientation="h", color="risk_category",
        color_discrete_map={
            "Critical":"#d32f2f","High":"#f57c00",
            "Moderate":"#fbc02d","Low":"#388e3c","Minimal":"#1976d2",
        },
        title="Top Corporate Water Risk Scores",
    )
    fig.update_layout(height=450, plot_bgcolor="white",
                      yaxis={"categoryorder":"total ascending"})
    return fig


def groundwater_trend_chart(fc_df, district):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=fc_df["date"], y=fc_df["depth_forecast_mbgl"],
        name="Forecast", line=dict(color="#d32f2f", width=2),
    ))
    if "depth_upper" in fc_df.columns:
        fig.add_trace(go.Scatter(
            x=pd.concat([fc_df["date"], fc_df["date"][::-1]]),
            y=pd.concat([fc_df["depth_upper"], fc_df["depth_lower"][::-1]]),
            fill="toself", fillcolor="rgba(211,47,47,0.1)",
            line=dict(color="rgba(0,0,0,0)"), name="Uncertainty",
        ))
    fig.add_hline(y=30, line_dash="dot", line_color="red",    annotation_text="Critical 30 mbgl")
    fig.add_hline(y=20, line_dash="dot", line_color="orange", annotation_text="High 20 mbgl")
    fig.update_layout(
        title=f"Groundwater Depth Forecast — {district}",
        yaxis_title="Depth (mbgl)", yaxis_autorange="reversed",
        height=380, plot_bgcolor="white",
    )
    return fig