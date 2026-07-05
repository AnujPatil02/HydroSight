"""ui/home_ui.py — Command Center using dam registry."""
import streamlit as st
import plotly.graph_objects as go
from ui.components import (
    topbar, section_header, kpi_card, alert_banner,
    fill_bar, gauge_chart, info_card, divider,
    confidence_chart, bar_grouped,
)
from data.dam_registry import (
    get_dam, get_rng, storage_forecast,
    inflow_history, DAM_REGISTRY,
)


def render_home(dam_name: str = "Bhakra Nangal"):
    d   = get_dam(dam_name)
    rng = get_rng(dam_name)

    n_dams   = len(DAM_REGISTRY)
    total_mw = sum(v["installed_mw"] for v in DAM_REGISTRY.values())

    st.markdown(f"""
<div style="text-align:center;padding:24px 0 18px;position:relative;
background:radial-gradient(ellipse 65% 90% at 50% 0%,
rgba(15,155,186,0.16),transparent 70%);
border-bottom:1px solid rgba(15,155,186,0.15)">
<div style="display:inline-flex;align-items:center;gap:8px;padding:4px 14px;
border:1px solid rgba(15,155,186,0.4);border-radius:18px;
background:rgba(15,155,186,0.08);margin-bottom:12px">
<span style="width:6px;height:6px;border-radius:50%;background:#00ff9d;
box-shadow:0 0 8px #00ff9d;animation:pulse 1.8s ease-in-out infinite"></span>
<span style="font-family:'Inter',sans-serif;font-size:0.62rem;font-weight:600;
letter-spacing:2.5px;color:#9be8ff;text-transform:uppercase">
INTEGRATED WATER INTELLIGENCE PLATFORM</span>
</div>
<div style="font-family:'Sora',sans-serif;font-size:clamp(2.1rem,4.5vw,3.4rem);
font-weight:700;letter-spacing:-1.5px;line-height:1;
background:linear-gradient(120deg,#1d5a7d 0%,#0f9bba 35%,#99f3ff 60%,#0f9bba 100%);
background-size:250% 250%;-webkit-background-clip:text;-webkit-text-fill-color:transparent;
animation:gradientShift 5s ease-in-out infinite">HydroSight</div>
<div style="font-family:'Inter',sans-serif;font-size:0.92rem;font-weight:300;
color:#cfeffb;margin-top:8px;letter-spacing:0.3px">
Reservoir Intelligence · Hydropower Analytics · ESG Water Risk</div>
<div style="width:70px;height:2px;
background:linear-gradient(90deg,transparent,#0f9bba,transparent);
margin:16px auto 18px"></div>
<div style="display:flex;justify-content:center;gap:44px;flex-wrap:wrap">
<div style="text-align:center">
  <div style="font-family:'Sora',sans-serif;font-size:1.25rem;font-weight:700;
  color:#0f9bba">{n_dams}</div>
  <div style="font-family:'Inter',sans-serif;font-size:0.6rem;color:#7fb8cc;
  letter-spacing:1px;text-transform:uppercase">Reservoirs Monitored</div>
</div>
<div style="text-align:center">
  <div style="font-family:'Sora',sans-serif;font-size:1.25rem;font-weight:700;
  color:#0f9bba">{total_mw:,} MW</div>
  <div style="font-family:'Inter',sans-serif;font-size:0.6rem;color:#7fb8cc;
  letter-spacing:1px;text-transform:uppercase">Combined Installed Capacity</div>
</div>
<div style="text-align:center">
  <div style="font-family:'Sora',sans-serif;font-size:1.25rem;font-weight:700;
  color:#0f9bba">9</div>
  <div style="font-family:'Inter',sans-serif;font-size:0.6rem;color:#7fb8cc;
  letter-spacing:1px;text-transform:uppercase">Intelligence Modules</div>
</div>
</div>
</div>
<style>
@keyframes gradientShift{{0%,100%{{background-position:0% 50%}}50%{{background-position:100% 50%}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:0.35}}}}
</style>
""", unsafe_allow_html=True)

    topbar("Operations Overview",
           f"INTEGRATED RESERVOIR & HYDROPOWER INTELLIGENCE  ·  {dam_name.upper()}",
           "LIVE")

    # ── Smart alerts based on real risk thresholds ──────────
    if d["flood_risk"] == "HIGH":
        alert_banner(
            f"⚠ FLOOD RISK HIGH — {dam_name}: "
            f"Inflow {d['inflow_24h_mcm']} MCM approaching spillway capacity. "
            f"Storage at {d['storage_pct']}%. Pre-release recommended.", "critical")
    elif d["drought_risk_pct"] >= 50:
        alert_banner(
            f"☀ DROUGHT WATCH — {dam_name}: "
            f"Storage {d['storage_pct']}% — "
            f"drought threshold risk {d['drought_risk_pct']}%.", "warning")
    else:
        alert_banner(
            f"✅ All systems nominal · {dam_name} · "
            f"Storage {d['storage_pct']}% · "
            f"Generation {d['gen_today_mw']:,} MW", "safe")

    section_header("Real-Time Overview")
    c1, c2, c3, c4 = st.columns(4, gap="small")
    with c1:
        kpi_card("Storage Level",
                 f"{d['storage_pct']}%",
                 f"Live: {d['live_mcm']:,} MCM",
                 "up" if d['storage_pct'] > 50 else "down",
                 "🏞️", "#00d4ff")
    with c2:
        # Generation MUST be <= installed_mw — enforced by dam_registry
        gen_delta = d['gen_today_mw'] - d['gen_forecast_mw']
        kpi_card("Generation Today",
                 f"{d['gen_today_mw']:,} MW",
                 f"Forecast: {d['gen_forecast_mw']:,} MW",
                 "up" if gen_delta >= 0 else "down",
                 "⚡", "#ffb700")
    with c3:
        kpi_card("24h Inflow",
                 f"{d['inflow_24h_mcm']:,} MCM",
                 f"Outflow: {d['outflow_24h_mcm']:,} MCM",
                 "up", "🌧️", "#00ff9d")
    with c4:
        flood_dir = "down" if d["flood_risk"] == "HIGH" else "neutral"
        kpi_card("Flood Risk",
                 d["flood_risk"],
                 f"Drought risk: {d['drought_risk_pct']}%",
                 flood_dir, "🌊", "#3a6a84")

    st.markdown("<br>", unsafe_allow_html=True)
    col_main, col_side = st.columns([3, 2], gap="medium")

    with col_main:
        section_header("30-Day Storage Forecast")
        days, mid, upper, lower = storage_forecast(dam_name, 30)
        fig = confidence_chart(days, mid, upper, lower,
                               name="Storage Forecast",
                               line_color="#00d4ff",
                               band_color="rgba(0,212,255,0.07)",
                               height=280)
        fig.add_hline(y=40, line_dash="dot", line_color="#ff4566",
                      annotation_text="Min 40%",
                      annotation_font_color="#ff4566",
                      annotation_position="bottom right",
                      annotation_font_size=9)
        fig.add_hline(y=95, line_dash="dot", line_color="#ffb700",
                      annotation_text="Flood 95%",
                      annotation_font_color="#ffb700",
                      annotation_position="top right",
                      annotation_font_size=9)
        fig.update_layout(xaxis_title="Days Ahead",
                          yaxis_title="Storage (%)",
                          legend=dict(orientation="h", y=1.08, x=0))
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})

        section_header("Operational Intelligence")
        tab1, tab2 = st.tabs(["💧 Water Balance", "⚡ Inflow History"])
        with tab1:
            inf  = inflow_history(dam_name, 30)
            out  = inf * rng.uniform(0.82, 0.96, 30)
            evap = inf * rng.uniform(0.03, 0.05, 30)
            lbls = [f"D-{30-i}" for i in range(30)]
            fig2 = bar_grouped(lbls, [
                {"name": "Inflow",      "y": inf,  "color": "#00d4ff"},
                {"name": "Outflow",     "y": out,  "color": "#00ff9d"},
                {"name": "Evaporation", "y": evap, "color": "#ffb700"},
            ], height=230)
            fig2.update_layout(legend=dict(orientation="h", y=1.08, x=0))
            st.plotly_chart(fig2, use_container_width=True,
                            config={"displayModeBar": False})
        with tab2:
            inf90 = inflow_history(dam_name, 90)
            fig3  = go.Figure(go.Scatter(
                x=list(range(90)), y=inf90, mode="lines",
                fill="tozeroy", fillcolor="rgba(0,255,157,0.07)",
                line=dict(color="#00ff9d", width=1.8)))
            fig3.update_layout(height=230, showlegend=False,
                               xaxis_title="Days", yaxis_title="MCM/day")
            st.plotly_chart(fig3, use_container_width=True,
                            config={"displayModeBar": False})

    with col_side:
        section_header("Current Generation")
        installed = d["installed_mw"]
        # Gauge max = installed_mw (never exceed capacity)
        st.plotly_chart(
            gauge_chart(
                d["gen_today_mw"],
                installed,          # ← max = installed, not installed*1.1
                "Output", "MW",
                height=210,
                zones=[
                    {"range": [0,           installed * 0.30], "color": "rgba(255,69,102,0.07)"},
                    {"range": [installed*0.30, installed*0.75], "color": "rgba(0,255,157,0.07)"},
                    {"range": [installed*0.75, installed],      "color": "rgba(255,183,0,0.07)"},
                ]),
            use_container_width=True,
            config={"displayModeBar": False})

        section_header("Downstream Security")
        fill_bar(d["irrig_demand_pct"],  "Irrigation Demand")
        fill_bar(d["drinking_pct"],      "Drinking Water")
        fill_bar(d["eco_flow_pct"],      "Ecological Flow")

        divider()
        section_header("Dam Specifications")
        # Use real CWC values from registry — no hardcoding
        specs = [
            ("River",           d["river"]),
            ("State",           d["state"]),
            ("Gross Capacity",  f"{d['gross_capacity_mcm']:,} MCM"),
            ("Installed Cap.",  f"{d['installed_mw']:,} MW"),
            ("Turbine Units",   str(d["turbine_units"])),
            ("Net Head",        f"{d['net_head_m']} m"),
            ("Sedimentation",   f"{d['sedimentation_mcm']:,} MCM"),
            ("Useful Life",     f"~{d['useful_life_yr']} years"),
        ]
        for k, v in specs:
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;'
                f'padding:5px 0;border-bottom:1px solid #0d2d4a;font-size:0.8rem">'
                f'<span style="color:#ABF5F7">{k}</span>'
                f'<span style="color:#eaf6ff;font-family:JetBrains Mono,monospace">{v}</span>'
                f'</div>',
                unsafe_allow_html=True)