"""
page5_alert_center.py — Risk & Alert System
Fixed: flood risk logic, storage-based drought, real thresholds.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
from ui.html_blocks import styled_table, alert_card
from data.dam_registry import get_dam, get_rng, storage_forecast, _SPECS
from ui.components import (
    section_header, alert_banner, kpi_card,
    confidence_chart, metric_mini, info_card, divider,
)


def _risk_gauge(value, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": "%", "font": {"size": 24, "color": "#eaf6ff"}},
        title={"text": title, "font": {"size": 10, "color": "#99d4e8"}},
        gauge={
            "axis": {"range": [0, 100]},
            "bar":  {"color": color},
            "bgcolor": "#031530",
            "steps": [
                {"range": [0,  33], "color": "rgba(0,255,157,0.07)"},
                {"range": [33, 66], "color": "rgba(255,183,0,0.07)"},
                {"range": [66,100], "color": "rgba(255,69,102,0.07)"},
            ],
        },
    ))
    fig.update_layout(height=200, margin=dict(l=10,r=10,t=40,b=10),
                      paper_bgcolor="#031530")
    return fig


def _build_alerts(d, dam_name, spec):
    alerts = []
    storage    = d["storage_pct"]
    flood_risk = d["flood_risk"]
    drought    = d["drought_risk_pct"]
    inflow     = d["inflow_24h_mcm"]
    spillway_c = spec["spillway_capacity_cumecs"]
    # Convert spillway to MCM/day for comparison
    spillway_mcm = spillway_c * 86400 / 1e6

    # Drought alert — storage-based with drought_risk override
    if storage <= 30:
        alerts.append({
            "id": "ALT-D01", "type": "DROUGHT CRITICAL",
            "color": "#ff4566",
            "message": (f"{dam_name} storage at {storage}% — "
                        f"below drought threshold of 30%. "
                        f"Estimated {max(0, int((storage-30)*2))} days to dead storage."),
            "action": "Activate emergency conservation protocol. "
                      "Reduce all non-essential releases immediately.",
            "confidence": 92,
        })
    elif storage <= 40 or drought >= 60:
        alerts.append({
            "id": "ALT-D02", "type": "DROUGHT WATCH",
            "color": "#ffb700",
            "message": (f"{dam_name} storage at {storage}% — "
                        f"{'approaching minimum operating level of 40%.' if storage <= 40 else ''}"
                        f"{'Drought risk index at ' + str(drought) + '% — elevated risk.' if drought >= 60 and storage > 40 else ''}"),
            "action": f"Reduce irrigation releases by 20%. Monitor IMD forecast daily.",
            "confidence": 78,
        })

    # Flood alert — only if storage >= 85% OR inflow > 60% of spillway
    inflow_spillway_pct = inflow / spillway_mcm * 100
    if storage >= 90 or inflow_spillway_pct >= 70:
        alerts.append({
            "id": "ALT-F01", "type": "FLOOD CRITICAL",
            "color": "#ff4566",
            "message": (f"Storage {storage}% / "
                        f"Inflow {inflow_spillway_pct:.0f}% of spillway capacity "
                        f"({spillway_c:,} m³/s). Immediate action required."),
            "action": "Initiate emergency pre-release. Alert downstream districts.",
            "confidence": 91,
        })
    elif storage >= 80 or inflow_spillway_pct >= 50:
        alerts.append({
            "id": "ALT-F02", "type": "FLOOD WATCH",
            "color": "#ffb700",
            "message": (f"Storage {storage}% approaching flood buffer zone. "
                        f"Inflow at {inflow_spillway_pct:.0f}% of spillway capacity."),
            "action": "Begin controlled pre-release. Notify downstream irrigation boards.",
            "confidence": 81,
        })

    # All clear
    if not alerts:
        alerts.append({
            "id": "ALT-OK", "type": "ALL CLEAR",
            "color": "#00ff9d",
            "message": (f"{dam_name} operating within all safe limits. "
                        f"Storage {storage}% · "
                        f"Inflow {inflow:,} MCM · "
                        f"No threshold breaches forecast."),
            "action": "Continue standard operations schedule.",
            "confidence": 95,
        })
    return alerts


def render_page(dam_name: str = "Bhakra Nangal"):
    d    = get_dam(dam_name)
    rng  = get_rng(dam_name)
    spec = _SPECS[dam_name]

    alerts = _build_alerts(d, dam_name, spec)

    # ── KPIs ──────────────────────────────────────────────────
    section_header("Risk Summary")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Active Alerts",    str(len(alerts)),
                 "System generated", "neutral", "🚨", "#ffb700")
    with c2:
        dr_col = "#ff4566" if d["drought_risk_pct"] >= 50 else "#ffb700"
        kpi_card("Drought Risk",     f"{d['drought_risk_pct']}%",
                 "Storage-based",    "down", "☀️", dr_col)
    with c3:
        fl_col = "#ff4566" if d["flood_risk"] == "HIGH" else "#00d4ff"
        kpi_card("Flood Risk",       f"{d['flood_risk_pct']}%",
                 d["flood_risk"],    "neutral", "🌊", fl_col)
    with c4:
        kpi_card("Spillway Cap.",
                 f"{spec['spillway_capacity_cumecs']:,} m³/s",
                 f"FRL: {spec['frl_m']} m",
                 "neutral", "🌉", "#3a6a84")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Risk Gauges ───────────────────────────────────────────
    section_header("Risk Gauges")
    g1, g2, g3, g4 = st.columns(4)
    with g1:
        st.plotly_chart(_risk_gauge(d["drought_risk_pct"], "DROUGHT", "#ff4566"),
                        use_container_width=True)
    with g2:
        st.plotly_chart(_risk_gauge(d["flood_risk_pct"], "FLOOD", "#00d4ff"),
                        use_container_width=True)
    with g3:
        st.plotly_chart(_risk_gauge(d["storage_pct"], "STORAGE", "#00ff9d"),
                        use_container_width=True)
    with g4:
        system_risk = min(100, int(
            d["drought_risk_pct"] * 0.5 + d["flood_risk_pct"] * 0.5))
        st.plotly_chart(_risk_gauge(system_risk, "SYSTEM", "#ffb700"),
                        use_container_width=True)

    # ── Active Alerts ─────────────────────────────────────────
    section_header("Active Alerts")
    for a in alerts:
        # Determine ETA string
        if "DROUGHT" in a["type"] and d["drought_risk_pct"] >= 50:
            # Days to reach 30% = (storage - 30) / daily_depletion_rate
            # Approximate depletion: outflow - inflow (net loss) as % of capacity
            net_loss_pct_day = max(0.1, (d["outflow_24h_mcm"] - d["inflow_24h_mcm"]) /
                                   _SPECS[dam_name]["gross_capacity_mcm"] * 100)
            days_to_threshold = max(1, int((d["storage_pct"] - 30) / net_loss_pct_day)) \
                                 if d["storage_pct"] > 30 else 0
            eta = f"{days_to_threshold} days" if days_to_threshold > 0 else "Imminent"
        elif "FLOOD" in a["type"]:
            eta = "72 hours"
        else:
            eta = "No breach forecast"

        alert_card(
            alert_id=a["id"],
            alert_type=a["type"],
            dam=dam_name,
            message=a["message"],
            action=a["action"],
            eta=eta,
            confidence=a["confidence"],
            color=a["color"],
        )

    # ── 60-Day Forecast ───────────────────────────────────────
    section_header("60-Day Storage Forecast")
    days, mid, upper, lower = storage_forecast(dam_name, 60)
    fig = confidence_chart(days, mid, upper, lower,
                           name="Storage Forecast",
                           line_color="#00d4ff",
                           band_color="rgba(0,212,255,0.08)",
                           height=300)
    fig.add_hline(y=30, line_dash="dot", line_color="#ff4566",
                  annotation_text="Drought Critical 30%")
    fig.add_hline(y=40, line_dash="dot", line_color="#ffb700",
                  annotation_text="Min Operating 40%")
    fig.add_hline(y=95, line_dash="dot", line_color="#ff8c42",
                  annotation_text="Flood Risk 95%")
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_mini("Current Storage",   f"{d['storage_pct']}%",
                    "Live status",       "#00d4ff")
    with c2:
        metric_mini("Spillway Capacity", f"{spec['spillway_capacity_cumecs']:,}",
                    "m³/s",              "#ffb700")
    with c3:
        metric_mini("Useful Life",       f"{d['useful_life_yr']} yrs",
                    f"Sed: {d['sedimentation_mcm']:,} MCM", "#00ff9d")

    divider()
    info_card("Operational Recommendation",
              f"{'DROUGHT: Reduce releases to conservation mode.' if d['drought_risk_pct'] >= 50 else ''}"
              f"{'FLOOD: Initiate controlled pre-release.' if d['flood_risk'] == 'HIGH' else ''}"
              f"{'Maintain controlled releases. Monitor IMD rainfall. Continue telemetry.' if d['drought_risk_pct'] < 50 and d['flood_risk'] != 'HIGH' else ''}")

    # ── Alert History ─────────────────────────────────────────
    section_header("Historical Alerts")
    from data.dam_registry import DAM_REGISTRY
    history = []
    for nm, dv in DAM_REGISTRY.items():
        if dv["drought_risk_pct"] >= 50:
            history.append([f"ALT-D{nm[:3].upper()}", "Drought Watch",
                            nm, "Active"])
        elif dv["flood_risk"] == "HIGH":
            history.append([f"ALT-F{nm[:3].upper()}", "Flood Watch",
                            nm, "Active"])

    # Pad with resolved historical entries
    history += [
        ["ALT-041", "Flood Warning",    "Hirakud",         "Resolved"],
        ["ALT-039", "Drought Watch",    "Nagarjuna Sagar", "Resolved"],
        ["ALT-032", "Telemetry Loss",   "Tehri Dam",       "Resolved"],
    ]
    styled_table(
        headers=["Alert ID", "Type", "Dam", "Status"],
        rows=history[:8])