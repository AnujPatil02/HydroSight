"""
page4_climate_scenarios.py — Climate Scenario Simulation
All base values from dam_registry. Scenarios adjust inflow multipliers.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
from data.dam_registry import get_dam, get_rng, storage_forecast, _SPECS
from ui.components import (
    section_header, alert_banner, kpi_card, fill_bar,
    confidence_chart, metric_mini, info_card, divider,
)

SCENARIOS = {
    "Normal Year":         {"rain_pct": 100, "color": "#00d4ff",  "inflow_mult": 1.00},
    "Monsoon Deficit 15%": {"rain_pct":  85, "color": "#ffb700",  "inflow_mult": 0.85},
    "Monsoon Deficit 30%": {"rain_pct":  70, "color": "#ff8c42",  "inflow_mult": 0.70},
    "Severe Drought":      {"rain_pct":  55, "color": "#ff4566",  "inflow_mult": 0.55},
    "Above-Normal Year":   {"rain_pct": 120, "color": "#00ff9d",  "inflow_mult": 1.20},
}


def _scenario_forecast(dam_name, inflow_mult, days=90):
    """
    Physics-based storage forecast with inflow multiplier applied.
    Returns (days_list, storage_pct_list).
    """
    import datetime
    d       = get_dam(dam_name)
    spec    = _SPECS[dam_name]
    cap     = spec["gross_capacity_mcm"]
    storage = d["storage_pct"] / 100 * cap
    avg_out = d["outflow_24h_mcm"]
    avg_in  = d["inflow_24h_mcm"] * inflow_mult
    evap    = storage * 0.00025
    today   = datetime.datetime.now()
    levels  = []
    for i in range(days):
        m    = (today.month + i // 30) % 12 + 1
        seas = 1.8 if m in [7,8,9] else 0.4 if m in [3,4,5] else 1.0
        net  = (avg_in * seas) - avg_out - evap
        storage = float(np.clip(storage + net, cap*0.05, cap*0.98))
        levels.append(round(storage / cap * 100, 2))
    return list(range(days)), levels


def render_page(dam_name: str = "Bhakra Nangal"):
    d    = get_dam(dam_name)
    rng  = get_rng(dam_name)
    spec = _SPECS[dam_name]

    section_header("Climate Intelligence")
    c1, c2, c3, c4 = st.columns(4, gap="small")
    with c1:
        lpa_label = "Normal" if d["rainfall_lpa_pct"] >= 96 else "Below Normal"
        kpi_card("IMD Forecast",   lpa_label,
                 f"{d['rainfall_lpa_pct']}% of LPA",
                 "up", "🌦️", "#00d4ff")
    with c2:
        dr_col = "#ff4566" if d["drought_risk_pct"] >= 50 else "#ffb700"
        kpi_card("Drought Prob.",  f"{d['drought_risk_pct']}%",
                 "90-day outlook", "neutral", "☀️", dr_col)
    with c3:
        fl_col = "#ff4566" if d["flood_risk_pct"] > 40 else "#00ff9d"
        kpi_card("Flood Prob.",    f"{d['flood_risk_pct']}%",
                 "72h window",     "neutral", "🌊", fl_col)
    with c4:
        kpi_card("ENSO Status",   d["enso"],
                 "ENSO monitoring","neutral", "🌐", "#3a6a84")

    st.markdown("<br>", unsafe_allow_html=True)
    section_header("Scenario Panels")
    t1, t2, t3, t4 = st.tabs([
        "🔮 Scenario Simulator",
        "🌧️ Rainfall Distribution",
        "📉 Stress Test",
        "🔥 Extreme Events",
    ])

    # ── TAB 1: Scenario Simulator ─────────────────────────────
    with t1:
        alert_banner(
            f"Physics-based scenario engine · "
            f"5 climate scenarios · "
            f"Base: {d['inflow_24h_mcm']:,} MCM/day inflow · "
            f"Storage: {d['storage_pct']}%", "info")

        col_ctrl, col_chart = st.columns([1, 3], gap="medium")
        with col_ctrl:
            selected = st.radio("Scenario", list(SCENARIOS.keys()),
                                label_visibility="collapsed",
                                key="clim_scenario")
            s = SCENARIOS[selected]
            st.markdown("<br>", unsafe_allow_html=True)
            _, levels = _scenario_forecast(dam_name, s["inflow_mult"], 90)
            end_storage = levels[-1]
            metric_mini("Rainfall",        f"{s['rain_pct']}% of LPA",
                        "vs normal",       s["color"])
            metric_mini("End-Season Lvl",  f"{end_storage:.1f}%",
                        "Day 90 forecast", s["color"])
            fill_bar(end_storage, "Projected Storage")

        with col_chart:
            fig = go.Figure()
            for nm, sc in SCENARIOS.items():
                _, lvls = _scenario_forecast(dam_name, sc["inflow_mult"], 90)
                is_sel  = nm == selected
                fig.add_trace(go.Scatter(
                    x=list(range(90)), y=lvls, name=nm, mode="lines",
                    line=dict(color=sc["color"],
                              width=2.5 if is_sel else 1.2,
                              dash="solid" if is_sel else "dot"),
                    opacity=1.0 if is_sel else 0.25,
                ))
            fig.add_hline(y=30, line_dash="dot", line_color="#ff4566",
                          annotation_text="Drought Alert 30%",
                          annotation_font_color="#ff4566",
                          annotation_font_size=9,
                          annotation_position="bottom right")
            fig.add_hline(y=40, line_dash="dot", line_color="#ffb700",
                          annotation_text="Min Operating 40%",
                          annotation_font_color="#ffb700",
                          annotation_font_size=9,
                          annotation_position="bottom right")
            fig.update_layout(
                height=320, xaxis_title="Days",
                yaxis_title="Storage (%)",
                legend=dict(orientation="h", y=1.08, x=0))
            st.plotly_chart(fig, use_container_width=True,
                            config={"displayModeBar": False})

    # ── TAB 2: Rainfall Distribution ──────────────────────────
    with t2:
        months = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"]
        # Realistic rainfall for dam's state/region
        # Values calibrated to Indian monsoon pattern
        lpa_pct = d["rainfall_lpa_pct"] / 100

        # LPA normal based on catchment size proxy
        base_mm   = 850 if spec["catchment_km2"] > 50000 else 650
        monthly_f = [0.010, 0.012, 0.018, 0.022, 0.046,
                     0.112, 0.268, 0.284, 0.185, 0.062,
                     0.018, 0.009]
        normal    = [round(base_mm * f, 0) for f in monthly_f]
        actual    = [round(v * lpa_pct * rng.uniform(0.9, 1.1), 0)
                     for v in normal]
        lpa_30yr  = [round(v * 0.97, 0) for v in normal]

        col_l, col_r = st.columns([3, 1], gap="medium")
        with col_l:
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=months, y=normal, name="LPA Normal",
                marker_color="rgba(0,212,255,0.3)",
                marker_line=dict(color="#00d4ff", width=1)))
            fig2.add_trace(go.Scatter(
                x=months, y=actual, name="Current Year",
                mode="lines+markers",
                line=dict(color="#00ff9d", width=2.2),
                marker=dict(size=6)))
            fig2.add_trace(go.Scatter(
                x=months, y=lpa_30yr, name="30yr LPA",
                mode="lines",
                line=dict(color="#ffb700", width=1.5, dash="dot")))
            fig2.update_layout(
                height=300, xaxis_title="Month",
                yaxis_title="Rainfall (mm)",
                legend=dict(orientation="h", y=1.08, x=0))
            st.plotly_chart(fig2, use_container_width=True,
                            config={"displayModeBar": False})

        with col_r:
            total_normal = sum(normal)
            total_actual = sum(actual)
            diff = total_actual - total_normal
            metric_mini("LPA Normal",   f"{int(total_normal)} mm",
                        "30yr average", "#00d4ff")
            metric_mini("Current Year", f"{int(total_actual)} mm",
                        f"{'▲' if diff >= 0 else '▼'} {abs(int(diff))} mm",
                        "#00ff9d" if diff >= 0 else "#ffb700")
            metric_mini("Monsoon Share","~80%",
                        "Jun–Sep contribution", "#3a6a84")
            divider()
            info_card("IMD Classification",
                      f"{'Normal' if lpa_pct >= 0.96 else 'Below Normal'} "
                      f"monsoon year ({d['rainfall_lpa_pct']}% of LPA). "
                      f"Catchment: {spec['catchment_km2']:,} km². "
                      f"River: {spec['river']}.")

    # ── TAB 3: Stress Test ────────────────────────────────────
    with t3:
        alert_banner(
            "P10/P50/P90 stress test · "
            "Physics-based percentile scenarios · 90-day rolling", "info")

        fig3 = go.Figure()
        percentile_configs = [
            ("P90 (Optimistic)",  1.20, "#00ff9d"),
            ("P50 (Median)",      1.00, "#00d4ff"),
            ("P10 (Pessimistic)", 0.65, "#ff4566"),
        ]
        p10_end = p50_end = p90_end = 0
        for label, mult, col in percentile_configs:
            _, lvls = _scenario_forecast(dam_name, mult, 90)
            fig3.add_trace(go.Scatter(
                x=list(range(90)), y=lvls, name=label,
                mode="lines", line=dict(color=col, width=2.2)))
            if "P10" in label:  p10_end = lvls[-1]
            if "P50" in label:  p50_end = lvls[-1]
            if "P90" in label:  p90_end = lvls[-1]

        fig3.add_hline(y=30, line_dash="dot", line_color="#ff4566",
                       annotation_text="Drought Alert",
                       annotation_font_color="#ff4566",
                       annotation_font_size=9)
        fig3.update_layout(height=300,
                           xaxis_title="Days",
                           yaxis_title="Storage (%)",
                           legend=dict(orientation="h", y=1.08, x=0))
        st.plotly_chart(fig3, use_container_width=True,
                        config={"displayModeBar": False})

        ca, cb, cc = st.columns(3)
        with ca:
            metric_mini("P10 End Level", f"{p10_end:.1f}%",
                        "Pessimistic",   "#ff4566")
        with cb:
            metric_mini("P50 End Level", f"{p50_end:.1f}%",
                        "Median",        "#00d4ff")
        with cc:
            metric_mini("P90 End Level", f"{p90_end:.1f}%",
                        "Optimistic",    "#00ff9d")

    # ── TAB 4: Extreme Events ─────────────────────────────────
    with t4:
        spillway = spec["spillway_capacity_cumecs"]
        events = [
            ("100yr Return Flood",
             f"{spillway:,} m³/s",
             "CRITICAL", "#ff4566",
             "Controlled pre-release 48h prior. Alert all downstream districts."),
            ("50yr Return Flood",
             f"{int(spillway*0.73):,} m³/s",
             "HIGH", "#ff8c42",
             "Alert downstream · monitor inflow hourly · prepare spillway gates."),
            ("Consecutive Drought",
             "3 dry seasons",
             "HIGH", "#ffb700",
             "Trigger demand-side rationing · agricultural allocation cut 30%."),
            ("Flash Flood 72h",
             "180 mm / 72h",
             "HIGH", "#ffb700",
             "Automated spillway gates · downstream evacuation protocol."),
            ("Seismic Event M>6.5",
             "Structural review",
             "MEDIUM", "#3a6a84",
             f"Dam safety inspection · reduce storage to 60% of {spec['gross_capacity_mcm']:,} MCM."),
        ]
        for ev, val, sev, col, action in events:
            st.markdown(f"""
<div style="background:#081b2e;border:1px solid {col}30;
     border-left:3px solid {col};border-radius:10px;
     padding:14px 16px;margin-bottom:8px;
     display:flex;align-items:center;gap:16px">
    <div style="min-width:120px">
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.62rem;
             color:{col};text-transform:uppercase;letter-spacing:1px">{sev}</div>
        <div style="font-family:'Oxanium',sans-serif;font-size:0.88rem;
             font-weight:600;color:#eaf6ff;margin-top:2px">{val}</div>
    </div>
    <div style="flex:1">
        <div style="font-size:0.82rem;color:#7ab8d4;font-weight:500">{ev}</div>
        <div style="font-size:0.74rem;color:#3a6a84;margin-top:3px">{action}</div>
    </div>
</div>""", unsafe_allow_html=True)