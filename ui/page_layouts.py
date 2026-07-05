"""
ui/page_layouts.py — Shared layout helpers and per-page header shortcuts.
Import these in any page module instead of repeating topbar() calls.
"""
from ui.components import topbar, section_header, alert_banner, divider


# ── Per-page header shortcuts ──────────────────────────────────────────────────

def home_header(dam: str):
    topbar("HydroSight Command Center",
           f"INTEGRATED RESERVOIR & HYDROPOWER INTELLIGENCE  ·  {dam.upper()}", "LIVE")

def page1_header(dam: str):
    topbar("Reservoir Overview",
           f"{dam.upper()}  ·  STORAGE & INFLOW ANALYSIS  ·  90-DAY FORECAST", "MODULE 1")

def page2_header(dam: str):
    topbar("Water Demand Forecasting",
           f"{dam.upper()}  ·  MULTI-SECTOR DEMAND INTELLIGENCE", "MODULE 2")

def page3_header(dam: str):
    topbar("Storage Intelligence",
           f"{dam.upper()}  ·  SEDIMENTATION & CAPACITY ANALYSIS", "MODULE 3")

def page4_header(dam: str):
    topbar("Climate Scenario Simulation",
           f"{dam.upper()}  ·  DROUGHT · MONSOON · EXTREME EVENT MODELLING", "MODULE 4")

def page5_header(dam: str):
    topbar("Alert Monitoring Center",
           f"{dam.upper()}  ·  DROUGHT & FLOOD RISK INTELLIGENCE", "MONITORING")

def page6_header(dam: str = ""):
    topbar("Model Benchmarking & Explainability",
           "XGBOOST vs PROPHET  ·  SHAP ANALYSIS  ·  CONFORMAL PREDICTION", "XAI ACTIVE")

def page7_header(dam: str):
    topbar("Hydropower Generation Intelligence",
           f"{dam.upper()}  ·  30-DAY MW FORECAST  ·  RELEASE OPTIMIZATION", "GENERATION")

def page8_header(dam: str = ""):
    topbar("AquaLens Corporate Water Risk",
           "ESG ANALYTICS  ·  BASIN STRESS  ·  BRSR SCORING  ·  GROUNDWATER FORECAST",
           "AQUALENS")


# ── Reusable two-column layout ─────────────────────────────────────────────────

def two_col(left_weight: int = 3, right_weight: int = 2, gap: str = "medium"):
    """
    Usage:
        col_l, col_r = two_col()
        with col_l: ...
        with col_r: ...
    """
    import streamlit as st
    return st.columns([left_weight, right_weight], gap=gap)


def kpi_row(*cards):
    """
    Render up to 4 KPI cards in equal columns.
    cards: list of dicts with keys matching kpi_card() signature.
    Usage:
        kpi_row(
            dict(label="Storage", value="72%", delta="▲ 3%", delta_dir="up", icon="🏞️", accent="#00d4ff"),
            dict(label="Gen",     value="1840 MW"),
        )
    """
    import streamlit as st
    from ui.components import kpi_card
    cols = st.columns(len(cards), gap="small")
    for col, card in zip(cols, cards):
        with col:
            kpi_card(
                label=card.get("label",""),
                value=card.get("value","—"),
                delta=card.get("delta",""),
                delta_dir=card.get("delta_dir","neutral"),
                icon=card.get("icon","📊"),
                accent=card.get("accent","#00d4ff"),
            )


def model_table(rows: list, headers: list = None):
    """
    Render a styled dark table.
    rows:    list of tuples
    headers: list of column names
    """
    import streamlit as st
    if headers:
        head_html = "".join(
            f'<th style="padding:9px 12px;color:#3a6a84;font-family:JetBrains Mono,monospace;'
            f'font-size:0.62rem;text-transform:uppercase;letter-spacing:1px;font-weight:600;'
            f'background:#0a2238;text-align:left">{h}</th>'
            for h in headers
        )
    rows_html = "".join(
        '<tr style="border-bottom:1px solid #0d2d4a">'
        + "".join(
            f'<td style="padding:9px 12px;font-family:JetBrains Mono,monospace;'
            f'font-size:0.78rem;color:#eaf6ff">{cell}</td>'
            for cell in row
        )
        + "</tr>"
        for row in rows
    )
    thead = f"<thead><tr>{head_html}</tr></thead>" if headers else ""
    st.markdown(
        f'<div style="overflow-x:auto">'
        f'<table style="width:100%;border-collapse:collapse">'
        f'{thead}<tbody>{rows_html}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def recommendation_list(items: list):
    """
    Numbered recommendation cards.
    items: list of (title, body) tuples
    """
    import streamlit as st
    for i, (title, body) in enumerate(items, 1):
        st.markdown(f"""
        <div style="display:flex;gap:14px;padding:10px 0;border-bottom:1px solid #0d2d4a">
            <div style="font-family:'Oxanium',sans-serif;font-size:1.2rem;
                 color:#00d4ff;font-weight:700;min-width:28px;flex-shrink:0">{i:02d}</div>
            <div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;
                     color:#00d4ff;margin-bottom:3px;text-transform:uppercase;
                     letter-spacing:1px">{title}</div>
                <div style="font-size:0.82rem;color:#7ab8d4;line-height:1.6">{body}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


def risk_event_list(events: list):
    """
    Risk event cards for climate/alert pages.
    events: list of (title, value, severity, color, action) tuples
    """
    import streamlit as st
    for title, val, sev, col, action in events:
        st.markdown(f"""
        <div style="background:#081b2e;border:1px solid {col}30;border-left:3px solid {col};
             border-radius:10px;padding:14px 16px;margin-bottom:8px;
             display:flex;align-items:center;gap:16px">
            <div style="min-width:100px">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;
                     color:{col};text-transform:uppercase;letter-spacing:1px">{sev}</div>
                <div style="font-family:'Oxanium',sans-serif;font-size:0.9rem;
                     font-weight:600;color:#eaf6ff;margin-top:2px">{val}</div>
            </div>
            <div style="flex:1">
                <div style="font-size:0.82rem;color:#7ab8d4;font-weight:500">{title}</div>
                <div style="font-size:0.74rem;color:#3a6a84;margin-top:3px">{action}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)