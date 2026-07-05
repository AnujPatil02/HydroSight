"""
ui/html_blocks.py — Pure HTML/CSS rendering functions.

ARCHITECTURE ANSWER:
  page files      → logic, data, chart config only
  html_blocks.py  → all raw HTML/CSS strings
  components.py   → Streamlit wrappers that call html_blocks
  theme.py        → global CSS injected once at startup

Usage in any page:
    from ui.html_blocks import styled_table, alert_card, risk_badge, kpi_html
"""
import streamlit as st


# ══════════════════════════════════════════════════════════
# TABLE
# ══════════════════════════════════════════════════════════

def styled_table(headers: list, rows: list):
    """
    Render a fully styled dark table.
    Cells can contain raw HTML strings (badges, colored text).
    """
    TH = (
        "padding:9px 14px;"
        "color:#3a6a84;"
        "font-family:JetBrains Mono,monospace;"
        "font-size:0.62rem;"
        "text-transform:uppercase;"
        "letter-spacing:1px;"
        "font-weight:600;"
        "background:#0a2238;"
        "text-align:left;"
        "white-space:nowrap;"
        "border-bottom:1px solid #0f3a5e;"
    )
    TD = (
        "padding:9px 14px;"
        "font-size:0.78rem;"
        "color:#eaf6ff;"
        "border-bottom:1px solid #0d2d4a;"
        "vertical-align:middle;"
    )
    head = "".join(f'<th style="{TH}">{h}</th>' for h in headers)
    body = "".join(
        "<tr>" + "".join(f'<td style="{TD}">{cell}</td>' for cell in row) + "</tr>"
        for row in rows
    )
    st.markdown(
        f'<div style="overflow-x:auto;border-radius:12px;overflow:hidden;'
        f'border:1px solid #0d2d4a">'
        f'<table style="width:100%;border-collapse:collapse;background:#081b2e">'
        f'<thead><tr>{head}</tr></thead>'
        f'<tbody>{body}</tbody>'
        f'</table></div>',
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════
# BADGES
# ══════════════════════════════════════════════════════════

def risk_badge(level: str) -> str:
    """Returns inline HTML badge. Use inside styled_table cells."""
    colors = {"LOW":"#00ff9d","MEDIUM":"#ffb700","HIGH":"#ff4566","CRITICAL":"#ff0040"}
    c = colors.get(level.upper(), "#7ab8d4")
    return (
        f'<span style="background:{c}20;border:1px solid {c}50;color:{c};'
        f'font-family:JetBrains Mono,monospace;font-size:0.6rem;'
        f'padding:2px 8px;border-radius:20px;letter-spacing:0.8px">'
        f'{level}</span>'
    )


def status_dot(label: str, status: str) -> str:
    """Inline dot + label HTML."""
    colors = {"online":"#00ff9d","warning":"#ffb700","offline":"#ff4566"}
    c = colors.get(status, "#7ab8d4")
    return (
        f'<span style="display:inline-flex;align-items:center;gap:5px;'
        f'background:{c}18;border:1px solid {c}40;'
        f'border-radius:20px;padding:3px 9px;'
        f'font-family:JetBrains Mono,monospace;font-size:0.6rem;color:{c}">'
        f'<span style="width:5px;height:5px;border-radius:50%;'
        f'background:{c};box-shadow:0 0 5px {c}"></span>'
        f'{label}</span>'
    )


def mono_value(value: str, color: str = "#eaf6ff") -> str:
    """Monospace-styled value for table cells."""
    return f'<span style="font-family:JetBrains Mono,monospace;color:{color};font-weight:600">{value}</span>'


# ══════════════════════════════════════════════════════════
# ALERT CARDS (richer than alert_banner)
# ══════════════════════════════════════════════════════════

def alert_card(alert_id: str, alert_type: str, dam: str,
               message: str, action: str, eta: str,
               confidence: int, color: str):
    """Full-width alert card with confidence bar."""
    icons = {"CRITICAL":"🚨","HIGH":"⚠️","MEDIUM":"ℹ️","LOW":"✅"}
    icon  = icons.get(alert_type.upper(), "ℹ️")
    st.markdown(f"""
    <div style="background:#081b2e;border:1px solid {color}30;
         border-left:4px solid {color};border-radius:12px;
         padding:16px 20px;margin-bottom:10px">
        <div style="display:flex;align-items:flex-start;gap:14px">
            <span style="font-size:1.3rem">{icon}</span>
            <div style="flex:1">
                <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px;align-items:center">
                    <span style="background:{color}20;border:1px solid {color}50;color:{color};
                          font-family:JetBrains Mono,monospace;font-size:0.6rem;
                          padding:2px 8px;border-radius:20px;letter-spacing:1px">{alert_type.upper()}</span>
                    <span style="font-family:JetBrains Mono,monospace;font-size:0.6rem;color:#3a6a84">{alert_id}</span>
                    <span style="font-size:0.74rem;color:#7ab8d4">📍 {dam}</span>
                    <span style="margin-left:auto;font-family:JetBrains Mono,monospace;
                          font-size:0.68rem;color:{color}">⏱ ETA: {eta}</span>
                </div>
                <div style="font-size:0.83rem;color:#c0d8e8;margin-bottom:6px">{message}</div>
                <div style="font-size:0.76rem;color:#3a6a84">▶ {action}</div>
                <div style="margin-top:10px">
                    <div style="display:flex;justify-content:space-between;
                         font-family:JetBrains Mono,monospace;font-size:0.6rem;
                         color:#3a6a84;margin-bottom:3px">
                        <span>MODEL CONFIDENCE</span>
                        <span style="color:{color}">{confidence}%</span>
                    </div>
                    <div style="background:#020c18;border-radius:3px;height:3px;overflow:hidden">
                        <div style="width:{confidence}%;height:100%;background:{color};border-radius:3px"></div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# RECOMMENDATION LIST
# ══════════════════════════════════════════════════════════

def recommendation_list(items: list):
    """
    items: list of (title, body) tuples
    """
    for i, (title, body) in enumerate(items, 1):
        st.markdown(f"""
        <div style="display:flex;gap:14px;padding:10px 0;border-bottom:1px solid #0d2d4a">
            <div style="font-family:'Oxanium',sans-serif;font-size:1.2rem;
                 color:#00d4ff;font-weight:700;min-width:26px;flex-shrink:0">{i:02d}</div>
            <div>
                <div style="font-family:JetBrains Mono,monospace;font-size:0.68rem;
                     color:#00d4ff;margin-bottom:3px;text-transform:uppercase;
                     letter-spacing:1px">{title}</div>
                <div style="font-size:0.81rem;color:#7ab8d4;line-height:1.6">{body}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# RISK EVENT CARDS
# ══════════════════════════════════════════════════════════

def risk_event_card(title: str, value: str, severity: str,
                    color: str, action: str):
    st.markdown(f"""
    <div style="background:#081b2e;border:1px solid {color}30;
         border-left:3px solid {color};border-radius:10px;
         padding:14px 16px;margin-bottom:8px;
         display:flex;align-items:center;gap:16px">
        <div style="min-width:100px;flex-shrink:0">
            <div style="font-family:JetBrains Mono,monospace;font-size:0.6rem;
                 color:{color};text-transform:uppercase;letter-spacing:1px">{severity}</div>
            <div style="font-family:'Oxanium',sans-serif;font-size:0.9rem;
                 font-weight:600;color:#eaf6ff;margin-top:2px">{value}</div>
        </div>
        <div style="flex:1">
            <div style="font-size:0.82rem;color:#7ab8d4;font-weight:500">{title}</div>
            <div style="font-size:0.74rem;color:#3a6a84;margin-top:3px">{action}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# SPEC / DATA ROWS
# ══════════════════════════════════════════════════════════

def spec_table(rows: list):
    """
    Simple 2-column key-value spec table.
    rows: list of (key, value) tuples
    """
    cells = "".join(
        f'<tr style="border-bottom:1px solid #0d2d4a">'
        f'<td style="padding:8px 14px;color:#3a6a84;font-size:0.78rem;width:45%">{k}</td>'
        f'<td style="padding:8px 14px;color:#eaf6ff;font-family:JetBrains Mono,monospace;font-size:0.78rem">{v}</td>'
        f'</tr>'
        for k, v in rows
    )
    st.markdown(
        f'<table style="width:100%;border-collapse:collapse;background:#081b2e;'
        f'border:1px solid #0d2d4a;border-radius:10px;overflow:hidden">'
        f'<tbody>{cells}</tbody></table>',
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════
# METRIC ROW (inline HTML — use inside styled_table cells)
# ══════════════════════════════════════════════════════════

def metric_row_html(label: str, value: str, color: str = "#00d4ff") -> str:
    """Returns HTML string, not rendered directly. Use inside table cells."""
    return (
        f'<div style="font-family:JetBrains Mono,monospace;font-size:0.68rem;'
        f'color:#3a6a84;margin-bottom:2px">{label}</div>'
        f'<div style="font-family:Oxanium,sans-serif;font-size:0.95rem;'
        f'font-weight:700;color:{color}">{value}</div>'
    )