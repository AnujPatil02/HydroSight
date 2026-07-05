"""
ui/components.py — HydroSight reusable UI components
All Plotly charts auto-use the AquaCommand dark template.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio

# ══════════════════════════════════════════════════════════
# PLOTLY AQUACOMMAND TEMPLATE (auto-applied to all charts)
# ══════════════════════════════════════════════════════════
_tpl = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor='#031530',
        plot_bgcolor='#021028',
        font=dict(family='DM Sans', color='#99d4e8', size=11),
        colorway=['#0f9bba', '#00ff9d', '#ffb700', '#ff4566', '#60e8ff', '#80ffc0', '#ffd480'],
        xaxis=dict(
            gridcolor='#0a2240', linecolor='#0a2240', zerolinecolor='#0a2240',
            tickcolor='#1d5a7d', tickfont=dict(color='#1d5a7d', size=10),
        ),
        yaxis=dict(
            gridcolor='#0a2240', linecolor='#0a2240', zerolinecolor='#0a2240',
            tickcolor='#1d5a7d', tickfont=dict(color='#1d5a7d', size=10),
        ),
        legend=dict(
            bgcolor='#021028', bordercolor='#0a2240', borderwidth=1,
            font=dict(color='#99d4e8', size=10),
        ),
        margin=dict(l=44, r=16, t=36, b=36),
        hoverlabel=dict(
            bgcolor='#0a2238', bordercolor='#0f3a5e',
            font=dict(color='#eaf6ff', size=11, family='JetBrains Mono'),
        ),
    )
)
pio.templates['aqc'] = _tpl
pio.templates.default = 'aqc'


# ══════════════════════════════════════════════════════════
# LAYOUT COMPONENTS
# ══════════════════════════════════════════════════════════

def topbar(title: str, subtitle: str = "", badge: str = "LIVE"):
    st.markdown(f"""
    <div class="hs-topbar">
        <span class="hs-tb-icon">💧</span>
        <div style="flex:1; min-width:0">
            <div class="hs-tb-title">{title}</div>
            {f'<div class="hs-tb-sub">{subtitle}</div>' if subtitle else ''}
        </div>
        <div class="hs-live">
            <span class="hs-live-dot"></span>
            {badge}
        </div>
    </div>
    """, unsafe_allow_html=True)


def section_header(text: str):
    st.markdown(f'<div class="hs-section">{text}</div>', unsafe_allow_html=True)


def divider():
    st.markdown('<hr>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# KPI CARDS
# ══════════════════════════════════════════════════════════

def kpi_card(label: str, value: str, delta: str = "",
             delta_dir: str = "neutral", icon: str = "📊",
             accent: str = "#00d4ff"):
    """
    accent: hex color for top border and orb glow.
    delta_dir: up | down | neutral
    """
    delta_html = f'<div class="kpi-delta {delta_dir}">{delta}</div>' if delta else ''
    st.markdown(f"""
    <div class="hs-kpi" style="--kpi-c:{accent}">
        <span class="kpi-icon">{icon}</span>
        <div class="kpi-orb"></div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# ALERTS
# ══════════════════════════════════════════════════════════

def alert_banner(message: str, level: str = "info"):
    """level: info | safe | warning | critical"""
    icons = {"safe": "✅", "warning": "⚠️", "critical": "🚨", "info": "ℹ️"}
    st.markdown(
        f'<div class="hs-alert hs-alert-{level}">'
        f'<span>{icons.get(level,"ℹ️")}</span>'
        f'<span>{message}</span>'
        f'</div>',
        unsafe_allow_html=True
    )


# ══════════════════════════════════════════════════════════
# PANELS
# ══════════════════════════════════════════════════════════

def panel_start(title: str = ""):
    """Open a styled panel. Call panel_end() after content."""
    title_html = f'<div class="hs-panel-title">{title}</div>' if title else ''
    st.markdown(f'<div class="hs-panel">{title_html}', unsafe_allow_html=True)


def panel_end():
    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# FILL BARS
# ══════════════════════════════════════════════════════════

def fill_bar(percent: float, label: str = "", show_label: bool = True):
    """Animated fill bar. Color auto-grades green→amber→red."""
    pct = min(max(float(percent), 0), 100)
    if pct > 60:
        color, glow = "#00ff9d", "#00ff9d40"
    elif pct > 30:
        color, glow = "#ffb700", "#ffb70040"
    else:
        color, glow = "#ff4566", "#ff456640"

    label_html = f"""
    <div class="hs-fb-hdr">
        <span class="hs-fb-lbl">{label}</span>
        <span class="hs-fb-pct" style="color:{color}">{pct:.1f}%</span>
    </div>""" if show_label else ""

    st.markdown(f"""
    <div class="hs-fb">
        {label_html}
        <div class="hs-fb-track">
            <div class="hs-fb-fill" style="width:{pct}%;
                background:linear-gradient(90deg,{color}70,{color});
                box-shadow:0 0 6px {glow}">
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# STATUS BADGE
# ══════════════════════════════════════════════════════════

def status_badge(label: str, status: str = "online"):
    """status: online | warning | offline"""
    st.markdown(
        f'<span class="hs-sbadge {status}">'
        f'<span class="hs-sbadge-dot"></span>'
        f'{label}'
        f'</span>',
        unsafe_allow_html=True
    )


# ══════════════════════════════════════════════════════════
# METRIC MINI CARD
# ══════════════════════════════════════════════════════════

def metric_mini(label: str, value: str, sub: str = "", color: str = "#00d4ff"):
    st.markdown(f"""
    <div class="hs-metric" style="--mc:{color}">
        <div class="hs-metric-label">{label}</div>
        <div class="hs-metric-value">{value}</div>
        {f'<div class="hs-metric-sub">{sub}</div>' if sub else ''}
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# INFO CARD
# ══════════════════════════════════════════════════════════

def info_card(title: str, body: str):
    st.markdown(f"""
    <div class="hs-info">
        <div class="hs-info-title">{title}</div>
        <div class="hs-info-body">{body}</div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# LLM BRIEF CARD
# ══════════════════════════════════════════════════════════

def llm_brief_card(text: str):
    st.markdown(f'<div class="hs-brief">{text}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# PLOTLY HELPERS — all use AquaCommand template automatically
# ══════════════════════════════════════════════════════════

def gauge_chart(value: float, max_val: float, title: str,
                unit: str = "", height: int = 220,
                zones: list = None) -> go.Figure:
    """Styled gauge indicator."""
    if zones is None:
        zones = [
            {'range': [0,            max_val*0.33], 'color': 'rgba(255,69,102,0.07)'},
            {'range': [max_val*0.33, max_val*0.75], 'color': 'rgba(0,255,157,0.07)'},
            {'range': [max_val*0.75, max_val],      'color': 'rgba(255,183,0,0.07)'},
        ]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={'suffix': f' {unit}', 'font': {'color': '#eaf6ff', 'size': 26,
                                                'family': 'Oxanium'}},
        title={'text': title, 'font': {'color': '#7ab8d4', 'size': 11,
                                       'family': 'JetBrains Mono'}},
        gauge={
            'axis': {
                'range': [0, max_val],
                'tickcolor': '#3a6a84',
                'tickfont': {'color': '#3a6a84', 'size': 9},
            },
            'bar': {'color': '#0f9bba', 'thickness': 0.22},
            'bgcolor': '#021028',
            'bordercolor': '#0a2240',
            'borderwidth': 1,
            'steps': zones,
            'threshold': {
                'line': {'color': '#ffb700', 'width': 2},
                'thickness': 0.7,
                'value': max_val * 0.9,
            },
        }
    ))
    fig.update_layout(
        paper_bgcolor='#031530',
        font=dict(color='#99d4e8'),
        margin=dict(l=20, r=20, t=38, b=10),
        height=height,
    )
    return fig


def area_chart(x, y, name: str = "Value", color: str = "#00d4ff",
               fill_color: str = None, height: int = 280,
               title: str = "") -> go.Figure:
    """Styled area / line chart with glow effect."""
    fc = fill_color or color.replace('#', 'rgba(').rstrip(')') + ',0.08)'
    # Convert hex fill to rgba if not already done
    if fill_color is None and color.startswith('#'):
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        fc = f'rgba({r},{g},{b},0.10)'

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=y, name=name, mode='lines',
        fill='tozeroy', fillcolor=fc,
        line=dict(color=color, width=2.2),
    ))
    if title:
        fig.update_layout(title=dict(text=title, font=dict(size=11, color='#1d5a7d', family='JetBrains Mono')))
    fig.update_layout(height=height, showlegend=False)
    return fig


def confidence_chart(x, y_mid, y_upper, y_lower,
                     name: str = "Forecast",
                     line_color: str = "#00d4ff",
                     band_color: str = "rgba(0,212,255,0.08)",
                     height: int = 280) -> go.Figure:
    """Line chart with shaded confidence band."""
    fig = go.Figure()
    # Upper bound (invisible)
    fig.add_trace(go.Scatter(
        x=x, y=y_upper, mode='lines',
        line=dict(width=0), showlegend=False, hoverinfo='skip',
    ))
    # Filled band
    fig.add_trace(go.Scatter(
        x=x, y=y_lower, fill='tonexty',
        fillcolor=band_color, mode='lines',
        line=dict(width=0), name='Confidence Band',
        hoverinfo='skip',
    ))
    # Main line
    fig.add_trace(go.Scatter(
        x=x, y=y_mid, name=name, mode='lines',
        line=dict(color=line_color, width=2.5),
    ))
    fig.update_layout(height=height)
    return fig


def bar_grouped(x, traces: list, height: int = 240) -> go.Figure:
    """
    traces: list of dicts with keys: name, y, color (optional)
    """
    fig = go.Figure()
    for t in traces:
        fig.add_trace(go.Bar(
            name=t['name'], x=x, y=t['y'],
            marker_color=t.get('color'),
        ))
    fig.update_layout(barmode='group', height=height,
                      xaxis=dict(tickangle=-40, tickfont=dict(size=9)))
    return fig