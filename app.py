"""
HydroSight — Integrated Reservoir Intelligence & Hydropower Optimization
app.py — Main entry point

RULE: st.set_page_config() MUST be the very first Streamlit call.
      Never import ui.* or any st.* before this block.
"""
import sys
import os

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
    
import streamlit as st
import ui

# ══════════════════════════════════════════════════════════════════
# MUST BE ABSOLUTE FIRST STREAMLIT CALL — NOTHING ST.* BEFORE THIS
# ══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="HydroSight",
    page_icon="assets/logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "HydroSight · Integrated Reservoir & Hydropower Intelligence"}
)
# ══════════════════════════════════════════════════════════════════

# ── Now safe to import everything else ────────────────────────────
from ui.theme     import inject_theme
from ui.sidebar_ui import render_sidebar
from ui.home_ui   import render_home
from ui.components import topbar, section_header, alert_banner

# ── 1. Inject global AquaCommand CSS theme ────────────────────────
inject_theme()

# ── 2. Render sidebar → get active page + selected dam ────────────
active_page, selected_dam = render_sidebar()


# ══════════════════════════════════════════════════════════════════
# UTILITY: safe page loader with graceful fallback
# ══════════════════════════════════════════════════════════════════
def _load_page(module_path: str, tb_title: str,
               tb_sub: str = "", tb_badge: str = "MODULE"):
    """
    Import module_path.render_page(dam_name).
    Shows a styled warning if the file hasn't been created yet.
    """
    try:
        import importlib
        mod = importlib.import_module(module_path)
        topbar(tb_title, tb_sub, tb_badge)
        mod.render_page(selected_dam)
    except ModuleNotFoundError:
        topbar(tb_title, tb_sub, tb_badge)
        section_header("Module Not Loaded")
        alert_banner(
            f"<b>{module_path.split('.')[-1]}.py</b> not found in "
            f"<code>modules/dashboard/</code>. "
            f"Create the file and define <code>render_page(dam_name: str)</code>.",
            "warning"
        )
        st.markdown("""
        <div style="background:#061525;border:1px solid #0d2d4a;border-radius:12px;
             padding:20px 24px;margin-top:16px;font-family:'JetBrains Mono',monospace;
             font-size:0.8rem;color:#3a6a84;line-height:2">
            <span style="color:#00d4ff"># Minimal page template</span><br>
            <span style="color:#7ab8d4">def</span>
            <span style="color:#eaf6ff"> render_page</span>
            <span style="color:#7ab8d4">(dam_name: str):</span><br>
            &nbsp;&nbsp;&nbsp;&nbsp;<span style="color:#7ab8d4">import</span>
            <span style="color:#eaf6ff"> streamlit as st</span><br>
            &nbsp;&nbsp;&nbsp;&nbsp;<span style="color:#eaf6ff">
            st.write(f"Page for {'{dam_name}'}")</span>
        </div>
        """, unsafe_allow_html=True)
    except Exception as e:
        topbar(tb_title, tb_sub, tb_badge)
        section_header("Runtime Error")
        alert_banner(f"Error in {module_path}: {e}", "critical")
        with st.expander("🔍 Traceback", expanded=False):
            st.exception(e)


# ══════════════════════════════════════════════════════════════════
# ROUTING
# ══════════════════════════════════════════════════════════════════

if active_page == "home":
    render_home(selected_dam)

elif active_page == "page1":
    _load_page(
        "modules.dashboard.page1_reservoir_overview",
        "Reservoir Overview",
        f"{selected_dam.upper()}  ·  STORAGE & INFLOW ANALYSIS  ·  90-DAY FORECAST",
        "MODULE 1"
    )

elif active_page == "page2":
    _load_page(
        "modules.dashboard.page2_water_demand",
        "Water Demand Forecasting",
        f"{selected_dam.upper()}  ·  MULTI-SECTOR DEMAND INTELLIGENCE",
        "MODULE 2"
    )

elif active_page == "page3":
    _load_page(
        "modules.dashboard.page3_storage_intelligence",
        "Storage Intelligence",
        f"{selected_dam.upper()}  ·  SEDIMENTATION & CAPACITY ANALYSIS",
        "MODULE 3"
    )

elif active_page == "page4":
    _load_page(
        "modules.dashboard.page4_climate_scenarios",
        "Climate Scenario Simulation",
        f"{selected_dam.upper()}  ·  DROUGHT · MONSOON · EXTREME EVENT MODELLING",
        "MODULE 4"
    )

elif active_page == "page5":
    _load_page(
        "modules.dashboard.page5_alert_center",
        "Alert Monitoring Center",
        f"{selected_dam.upper()}  ·  DROUGHT & FLOOD RISK INTELLIGENCE",
        "MONITORING"
    )

elif active_page == "page6":
    _load_page(
        "modules.dashboard.page6_model_benchmarking",
        "Model Benchmarking & Explainability",
        "XGBOOST vs PROPHET  ·  SHAP ANALYSIS  ·  CONFORMAL PREDICTION",
        "XAI ACTIVE"
    )

elif active_page == "page7":
    _load_page(
        "modules.dashboard.page7_hydropower_generation",
        "Hydropower Generation Intelligence",
        f"{selected_dam.upper()}  ·  30-DAY MW FORECAST  ·  RELEASE OPTIMIZATION",
        "GENERATION"
    )

elif active_page == "page8":
    _load_page(
        "modules.dashboard.page8_aqualens_corporate",
        "AquaLens Corporate Water Risk",
        "ESG ANALYTICS  ·  BASIN STRESS  ·  BRSR SCORING  ·  GROUNDWATER FORECAST",
        "AQUALENS"
    )

else:
    render_home(selected_dam)