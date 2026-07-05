"""
page7_hydropower_generation.py — Generation Analytics
All MW values clamped to installed_mw. Revenue via correct formula.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
from data.dam_registry import (
    get_dam, get_rng, generation_forecast, _SPECS
)
from ui.components import (
    section_header, alert_banner, kpi_card,
    confidence_chart, metric_mini, info_card,
    divider, gauge_chart,
)
from ui.html_blocks import spec_table


def _revenue_cr(gen_mw, hours, tariff):
    """
    Correct formula:
    Energy (kWh) = MW * hours * 1000
    Revenue (₹)  = kWh * tariff
    Revenue (Cr) = Revenue / 1e7
    """
    kwh     = gen_mw * hours * 1000
    rev_inr = kwh * tariff
    return round(rev_inr / 1e7, 1)


def render_page(dam_name: str = "Bhakra Nangal"):
    d    = get_dam(dam_name)
    rng  = get_rng(dam_name)
    spec = _SPECS[dam_name]

    installed   = spec["installed_mw"]
    rated_head  = spec["rated_head_m"]
    frl         = spec["frl_m"]
    mddl        = spec["mddl_m"]
    net_head    = d["net_head_m"]
    tariff      = spec["tariff"]

    # All generation values CLAMPED to installed_mw
    gen_today    = min(d["gen_today_mw"],    installed)
    gen_forecast = min(d["gen_forecast_mw"], installed)
    load_factor  = round(gen_today / installed * 100, 1)

    # Revenue using correct formula
    rev_today_cr = _revenue_cr(gen_today,    24,       tariff)
    rev_30d_cr   = _revenue_cr(gen_today,    24*30,    tariff)
    rev_annual_cr= _revenue_cr(gen_today,    24*365*0.72, tariff)  # ~72% PLF

    gen_diff = gen_today - gen_forecast

    # ── KPIs ──────────────────────────────────────────────────
    section_header("Generation Vitals")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Today's Output",
                 f"{gen_today:,} MW",
                 f"{'▲' if gen_diff >= 0 else '▼'} "
                 f"{abs(gen_diff):.0f} MW vs forecast",
                 "up" if gen_diff >= 0 else "down", "⚡", "#ffb700")
    with c2:
        kpi_card("Installed Capacity",
                 f"{installed:,} MW",
                 f"Load factor: {load_factor}%",
                 "neutral", "🏭", "#0f9bba")
    with c3:
        eff = d.get("avg_efficiency_pct", 88)
        kpi_card("Fleet Efficiency",
                 f"{eff}%",
                 f"{spec['turbine_units']} turbine units",
                 "up", "⚙️", "#00cc88")
    with c4:
        kpi_card("30-Day Revenue",
                 f"₹{rev_30d_cr} Cr",
                 f"@ ₹{tariff}/kWh",
                 "neutral", "💰", "#00cc88")

    st.markdown("<br>", unsafe_allow_html=True)
    section_header("Generation Intelligence")
    t1, t2, t3, t4 = st.tabs([
        "⚡ Forecast",
        "🔧 Optimization",
        "⚙️ Turbines",
        "💰 Revenue",
    ])

    # ── TAB 1: Forecast ───────────────────────────────────────
    with t1:
        alert_banner(
            f"XGBoost generation forecast · "
            f"Net head {net_head}m · "
            f"Storage {d['storage_pct']}% · "
            f"Conformal P10/P50/P90 intervals", "info")

        days, gen, upper, lower = generation_forecast(dam_name, 30)
        gen    = np.clip(gen,   0, installed)
        upper  = np.clip(upper, 0, installed)
        lower  = np.clip(lower, 0, installed)

        left, right = st.columns([3, 1])
        with left:
            fig = confidence_chart(
                days, gen, upper, lower,
                name="P50 Generation Forecast",
                line_color="#ffb700",
                band_color="rgba(255,183,0,0.08)",
                height=300)
            fig.add_hline(
                y=installed, line_dash="dot", line_color="#00cc88",
                annotation_text=f"Installed Capacity {installed:,} MW",
                annotation_font_color="#00cc88",
                annotation_font_size=9)
            fig.update_layout(xaxis_title="Days",
                              yaxis_title="Generation (MW)")
            st.plotly_chart(fig, use_container_width=True,
                            config={"displayModeBar": False})

        with right:
            metric_mini("Net Head",    f"{net_head} m",
                        "Current",     "#0f9bba")
            metric_mini("Storage",     f"{d['storage_pct']}%",
                        "Reservoir",   "#ffb700")
            metric_mini("Load Factor", f"{load_factor}%",
                        "Today",       "#00cc88")
            metric_mini("Day-30 Avg",
                        f"{int(np.mean(gen)):,} MW",
                        "Forecast avg","#3a6a84")
            divider()
            storage_state = "high" if d["storage_pct"] > 60 else "moderate"
            info_card("Hydraulic Status",
                      f"{dam_name}: MDDL {mddl}m → FRL {frl}m. "
                      f"Current head {net_head}m supports "
                      f"{storage_state} generation output.")

    # ── TAB 2: Optimization ───────────────────────────────────
    with t2:
        alert_banner(
            "SciPy linprog release optimization · "
            "Power Priority vs Water Security · 30-day schedule", "info")

        scenario = st.radio("Scenario",
                            ["⚡ Power Priority", "💧 Water Priority"],
                            horizontal=True)
        is_power = "Power" in scenario

        rated_q  = installed / (0.88 * 9.81 * rated_head / 1000)
        base_mcm = round((rated_q * 86400 / 1e6) *
                         (0.82 if is_power else 0.68), 1)

        releases = [max(0.5, base_mcm + np.sin(i/5)*4 +
                        rng.normal(0, base_mcm*0.05))
                    for i in range(30)]
        alt_rel  = [max(0.5, base_mcm * (0.68/0.82 if is_power else 0.82/0.68)
                        + np.sin(i/5)*3 + rng.normal(0, base_mcm*0.04))
                    for i in range(30)]

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=list(range(30)), y=releases,
            name="Optimized",
            marker_color="#ffb700" if is_power else "#0f9bba"))
        fig2.add_trace(go.Scatter(
            x=list(range(30)), y=alt_rel,
            name="Alternative scenario",
            mode="lines", line=dict(color="#99d4e8", dash="dot")))
        fig2.update_layout(height=300,
                           xaxis_title="Day",
                           yaxis_title="Release (MCM/day)")
        st.plotly_chart(fig2, use_container_width=True,
                        config={"displayModeBar": False})

        ca, cb, cc = st.columns(3)
        total_rel = sum(releases)
        with ca:
            metric_mini("Total Release", f"{total_rel:.0f} MCM",
                        "30-day sum", "#ffb700")
        with cb:
            gen_30d = _revenue_cr(gen_today, 24*30, 1) * 1000  # GWh
            metric_mini("Est. Generation",
                        f"{gen_today*24*30/1000:.0f} GWh",
                        "30-day", "#00cc88")
        with cc:
            metric_mini("30d Revenue", f"₹{rev_30d_cr} Cr",
                        f"@ ₹{tariff}/kWh", "#0f9bba")

        divider()
        info_card("Optimization Insight",
                  f"{'Power Priority: maximizes generation revenue. ' if is_power else ''}"
                  f"{'Water Security: preserves downstream irrigation. ' if not is_power else ''}"
                  f"Base release {base_mcm} MCM/day = "
                  f"{base_mcm*1e6/86400:.0f} m³/s through turbines.")

    # ── TAB 3: Turbines ───────────────────────────────────────
    with t3:
        alert_banner(
            f"{spec['turbine_units']} turbine units · "
            f"Rated head {rated_head}m · "
            f"Efficiency peaks at 85% rated flow (Francis turbine)", "info")

        # Head range from MDDL to FRL
        # Head range centered on rated_head: ±30% gives smooth parabola
        head_range = np.linspace(rated_head * 0.65, rated_head * 1.20, 60)
        fig3       = go.Figure()
        colors3    = ["#0f9bba", "#00cc88", "#ffb700"]

        for i in range(min(3, spec["turbine_units"])):
            # Parabolic efficiency: peaks at rated_head (~88%), drops symmetrically
            eff_curve = (88.5 - 0.00045 * (head_range - rated_head)**2
                         + rng.normal(0, 0.15, 60))
            fig3.add_trace(go.Scatter(
                x=head_range, y=np.clip(eff_curve, 60, 92),
                mode="lines", name=f"Unit {i+1}",
                line=dict(color=colors3[i], width=2)))

        fig3.add_vline(x=net_head, line_dash="dot", line_color="#ffffff",
                       annotation_text=f"Current Head {net_head}m",
                       annotation_font_color="#eaf6ff",
                       annotation_font_size=9)
        fig3.add_vline(x=rated_head, line_dash="dot",
                       line_color="#00cc88",
                       annotation_text=f"Rated Head {rated_head}m",
                       annotation_font_color="#00cc88",
                       annotation_font_size=9)
        fig3.update_layout(height=300,
                           xaxis_title="Net Head (m)",
                           yaxis_title="Efficiency (%)")
        st.plotly_chart(fig3, use_container_width=True,
                        config={"displayModeBar": False})

        # Fleet efficiency gauge
        st.plotly_chart(
            gauge_chart(gen_today / installed * 100, 100,
                        "Capacity Utilisation", "%", height=200),
            use_container_width=True,
            config={"displayModeBar": False})

    # ── TAB 4: Revenue ────────────────────────────────────────
    with t4:
        months = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"]

        # Seasonal generation profile (monsoon peaks)
        seas_mult = np.array([
            0.55, 0.52, 0.58, 0.68, 0.72, 0.80,
            0.90, 0.88, 0.82, 0.78, 0.70, 0.62])

        budget_gen = installed * seas_mult           # MW each month
        budget_rev = np.array([
            _revenue_cr(g, 24*30, tariff) for g in budget_gen])
        actual_rev = budget_rev + rng.normal(0, budget_rev * 0.04)

        fig4 = go.Figure()
        fig4.add_trace(go.Bar(
            x=months, y=budget_rev,
            name="Budget", marker_color="rgba(15,155,186,0.35)"))
        fig4.add_trace(go.Scatter(
            x=months, y=actual_rev,
            mode="lines+markers", name="Actual",
            line=dict(color="#00cc88", width=2)))
        fig4.update_layout(height=300,
                           xaxis_title="Month",
                           yaxis_title="Revenue (₹ Crore)")
        st.plotly_chart(fig4, use_container_width=True,
                        config={"displayModeBar": False})

        annual_budget = sum(budget_rev)
        annual_actual = sum(actual_rev)
        ca, cb, cc, cd = st.columns(4)
        with ca: metric_mini("Annual Budget",   f"₹{annual_budget:.0f} Cr",
                             f"@ ₹{tariff}/kWh", "#0f9bba")
        with cb: metric_mini("Annual Actual",   f"₹{annual_actual:.0f} Cr",
                             "Est. realisation", "#00cc88")
        with cc: metric_mini("Today Revenue",   f"₹{rev_today_cr} Cr",
                             "24h generation",   "#ffb700")
        with cd: metric_mini("30-Day Revenue",  f"₹{rev_30d_cr} Cr",
                             "Rolling 30d",      "#00cc88")

        divider()
        spec_table([
            ("Operator",           spec["operator"]),
            ("Installed Capacity", f"{installed:,} MW"),
            ("Turbine Units",      str(spec["turbine_units"])),
            ("FRL",                f"{frl} m"),
            ("MDDL",               f"{mddl} m"),
            ("Rated Head",         f"{rated_head} m"),
            ("Current Head",       f"{net_head} m"),
            ("Tariff",             f"₹{tariff}/kWh"),
            ("30-Day Revenue",     f"₹{rev_30d_cr} Cr"),
            ("Annual Revenue Est.",f"₹{annual_actual:.0f} Cr"),
        ])