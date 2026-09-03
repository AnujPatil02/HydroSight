"""
ui/theme.py — HydroSight AquaCommand Elite Theme
Design: Deep-ocean SCADA control room
Fonts:  Oxanium (display) · DM Sans (body) · JetBrains Mono (data)
Colors: #020c18 void · #00d4ff cyan · #00ff9d emerald · #ff6b35 amber
"""
import streamlit as st


def inject_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap&family=Sora:wght@400;600;700;800');

    /* ── VARIABLES ─────────────────────────────────── */
    :root {
        --bg-void:      #010129;
        --bg-deep:      #010d2a;
        --bg-panel:     #021028;
        --bg-card:      #031530;
        --bg-elevated:  #062040;
        --bg-hover:     #082848;
        --border-dim:   #0a2240;
        --border-mid:   #1d5a7d;
        --border-hi:    #0f9bba;
        --cyan:         #0f9bba;
        --cyan-dim:     rgba(15,155,186,0.14);
        --cyan-glow:    rgba(15,155,186,0.30);
        --emerald:      #00ff9d;
        --emerald-dim:  rgba(0,255,157,0.10);
        --amber:        #ffb700;
        --amber-dim:    rgba(255,183,0,0.10);
        --danger:       #ff4566;
        --danger-dim:   rgba(255,69,102,0.10);
        --text-1:       #e8f6ff;
        --text-2:       #99d4e8;
        --text-3:       #3296cf;
        --text-4:       #0a2240;
        --font-d:       'Space Grotesk', sans-serif;
        --font-b:       'Inter', sans-serif;
        --font-m:       'JetBrains Mono', monospace;
        --r-sm:   6px;
        --r-md:  12px;
        --r-lg:  18px;
    }

    /* ── HIDE STREAMLIT CHROME ─────────────────────── */
    [data-testid="stSidebarNav"],
    #MainMenu, footer,
    .stDeployButton,
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] { display: none !important; }
    /* Make header transparent */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.875rem !important;
    }

    /* ── PERMANENT SIDEBAR — NO TOGGLE ─────────────── */
    /* CONFIRMED via DevTools: the "key" text is the Material Symbols
       icon ligature "keyboard_double_arrow_left" rendering as raw text
       (icon font blocked/slow), truncated by the button's small size.
       Real element: [data-testid="stSidebarCollapseButton"]. */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
        overflow: hidden !important;
        pointer-events: none !important;
    }


    /* Lock sidebar always open at fixed width */
    section[data-testid="stSidebar"] {
        transform: none !important;
        width: 270px !important;
        min-width: 270px !important;
        max-width: 270px !important;
        visibility: visible !important;
        pointer-events: auto !important;
    }
    section[data-testid="stSidebar"][aria-expanded="false"] {
        display: block !important;
        width: 270px !important;
        min-width: 270px !important;
        transform: none !important;
    }

    .block-container { padding: 0 1.5rem 3rem !important; max-width: 100% !important; }

    /* ── BASE ──────────────────────────────────────── */
    html, body, [class*="css"] {
        font-family: var(--font-b) !important;
        background-color: var(--bg-void) !important;
        color: var(--text-1) !important;
    }

    .stApp {
        background:
            radial-gradient(ellipse 100% 60% at 8% 0%, rgba(15,155,186,0.08) 0%, transparent 55%),
            radial-gradient(ellipse 70% 50% at 92% 100%, rgba(29,90,125,0.06) 0%, transparent 55%),
            linear-gradient(170deg, #010129 0%, #010d2a 55%, #010129 100%) !important;
        min-height: 100vh;
    }

    /* noise overlay */
    .stApp::before {
        content: '';
        position: fixed; inset: 0;
        background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.025'/%3E%3C/svg%3E");
        pointer-events: none; z-index: 0; opacity: 0.5;
    }

    /* page-in animation */
    .main .block-container {
        animation: pageIn 0.35s ease forwards;
    }
    @keyframes pageIn {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* ── SIDEBAR ───────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #010129 0%, #010d2a 40%, #010129 100%) !important;
        border-right: 1px solid var(--border-mid) !important;
        box-shadow: 4px 0 40px rgba(0,0,0,0.6) !important;
        position: relative;
    }

    /* cyan edge line */
    section[data-testid="stSidebar"]::after {
        content: '';
        position: absolute; top: 0; right: 0;
        width: 1px; height: 100%;
        background: linear-gradient(180deg, transparent 0%, var(--cyan) 25%, var(--cyan) 75%, transparent 100%);
        opacity: 0.2;
    }

    section[data-testid="stSidebar"] * { color: var(--text-2) !important; font-family: var(--font-b) !important; }

    /* sidebar nav radio */
    section[data-testid="stSidebar"] .stRadio > div { flex-direction: column !important; gap: 2px !important; }
    section[data-testid="stSidebar"] .stRadio label {
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: var(--r-sm) !important;
        padding: 9px 12px !important;
        margin: 0 !important;
        width: 100% !important;
        cursor: pointer !important;
        font-size: 0.81rem !important;
        font-weight: 500 !important;
        transition: all 0.2s cubic-bezier(0.4,0,0.2,1) !important;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: var(--bg-elevated) !important;
        border-color: var(--border-mid) !important;
        color: var(--text-1) !important;
        transform: translateX(4px) !important;
    }
    section[data-testid="stSidebar"] .stSelectbox > div > div {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-mid) !important;
        border-radius: var(--r-sm) !important;
        color: var(--text-1) !important;
        font-size: 0.83rem !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"] {
    background: linear-gradient(90deg, rgba(15,155,186,0.20), rgba(15,155,186,0.04)) !important;
    border-left: 3px solid #0f9bba !important;
    color: #0f9bba !important;
    font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] button[kind="secondary"] {
    background: transparent !important;
    border-left: 3px solid transparent !important;
    color: #8aa8c4 !important;
    }
    /* ── TOPBAR ────────────────────────────────────── */
    .hs-topbar {
        background: linear-gradient(90deg, #010129 0%, #010d2a 50%, #010129 100%);
        border-bottom: 1px solid var(--border-mid);
        border-top: 2px solid #0f9bba;
        padding: 0 32px;
        height: 62px;
        display: flex; align-items: center; gap: 14px;
        margin: 0 -1.5rem 28px;
        position: relative; overflow: hidden;
    }

    /* scan shimmer */
    .hs-topbar::before {
        content: '';
        position: absolute; top: 0; left: -60%;
        width: 50%; height: 100%;
        background: linear-gradient(90deg, transparent, var(--cyan-dim), transparent);
        animation: scan 7s ease-in-out infinite;
    }
    @keyframes scan {
        0%   { left: -60%; opacity: 0; }
        10%  { opacity: 1; }
        90%  { opacity: 1; }
        100% { left: 120%; opacity: 0; }
    }

    .hs-tb-icon { font-size: 1.7rem; filter: drop-shadow(0 0 10px var(--cyan)); animation: glowPulse 3s ease-in-out infinite; }
    @keyframes glowPulse {
        0%,100% { filter: drop-shadow(0 0 6px var(--cyan)); }
        50%      { filter: drop-shadow(0 0 18px var(--cyan)) drop-shadow(0 0 36px var(--cyan-dim)); }
    }

    .hs-tb-title {
        font-family: var(--font-d) !important;
        font-size: 1.35rem !important; font-weight: 700 !important;
        background: linear-gradient(90deg, var(--cyan), #60e8ff, var(--text-1));
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        letter-spacing: 0.5px; margin: 0; line-height: 1;
    }
    .hs-tb-sub {
        font-family: var(--font-m) !important;
        font-size: 0.68rem; color: var(--text-3); margin-top: 3px; letter-spacing: 0.5px;
    }
    .hs-live {
        margin-left: auto; display: flex; align-items: center; gap: 6px;
        background: var(--cyan-dim); border: 1px solid var(--cyan-glow);
        border-radius: 20px; padding: 4px 12px;
        font-family: var(--font-m) !important;
        font-size: 0.62rem; font-weight: 600; color: var(--cyan) !important; letter-spacing: 1.5px;
    }
    .hs-live-dot {
        width: 6px; height: 6px; background: var(--cyan); border-radius: 50%;
        box-shadow: 0 0 6px var(--cyan); animation: blink 1.4s ease-in-out infinite;
    }
    @keyframes blink { 0%,100% { opacity:1; } 50% { opacity:0.2; } }

    /* ── SECTION HEADERS ────────────────────────────── */
    .hs-section {
        display: flex; align-items: center; gap: 10px;
        font-family: var(--font-m) !important; font-size: 0.63rem; font-weight: 600;
        letter-spacing: 2.5px; color: var(--cyan); text-transform: uppercase;
        margin: 26px 0 12px;
        animation: fadeUp 0.45s ease both;
    }
    .hs-section::before {
        content: ''; width: 3px; height: 13px;
        background: linear-gradient(180deg, var(--cyan), #0094b8);
        border-radius: 2px; box-shadow: 0 0 8px var(--cyan-glow); flex-shrink: 0;
    }
    .hs-section::after {
        content: ''; flex: 1; height: 1px;
        background: linear-gradient(90deg, var(--border-mid), transparent);
    }
    @keyframes fadeUp { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:translateY(0); } }

    /* ── KPI CARDS ──────────────────────────────────── */
.hs-kpi {
    background: var(--bg-card);
    border: 1px solid var(--border-dim);
    border-radius: var(--r-md);
    padding: 20px 18px 16px;
    position: relative;
    overflow: hidden;
    cursor: default;

    /* Reduced ambient shadow */
    box-shadow:
        0 3px 16px rgba(0,0,0,0.40),
        0 1px 0 var(--border-dim) inset;

    transition: all 0.3s cubic-bezier(0.4,0,0.2,1);
    animation: cardUp 0.5s ease both;
}

.hs-kpi:hover {
    border-color: var(--border-hi);
    transform: translateY(-3px);

    /* Much softer hover shadow */
    box-shadow:
        0 6px 22px rgba(0,0,0,0.50),
        0 0 10px var(--cyan-dim),
        0 1px 0 var(--border-mid) inset;
}

@keyframes cardUp {
    from {
        opacity: 0;
        transform: translateY(14px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}


/* ── TOP ACCENT BAR ────────────────────────────── */
.hs-kpi::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 2px;

    background: linear-gradient(
        90deg,
        var(--kpi-c, var(--cyan)),
        transparent
    );

    opacity: 0.75;
}


/* ── HOVER SHIMMER ─────────────────────────────── */
.hs-kpi::after {
    content: '';
    position: absolute;
    inset: 0;

    background: linear-gradient(
        135deg,
        transparent 0%,
        var(--cyan-dim) 50%,
        transparent 100%
    );

    /* Reduced shimmer visibility */
    opacity: 0;
    transition: opacity 0.4s;
}

.hs-kpi:hover::after {
    opacity: 0.18;
}


/* ── KPI AMBIENT ORB ───────────────────────────── */
.kpi-orb {
    position: absolute;
    right: -25px;
    bottom: -25px;

    /* Smaller orb */
    width: 70px;
    height: 70px;

    border-radius: 50%;

    /* Softer radial gradient */
    background: radial-gradient(
        circle,
        var(--kpi-c, var(--cyan-dim)) 0%,
        transparent 65%
    );

    pointer-events: none;

    /* Reduced intensity */
    opacity: 0.25;
}


/* ── KPI LABEL ─────────────────────────────────── */
.kpi-label {
    font-family: var(--font-m) !important;
    font-size: 0.6rem;
    color: var(--text-3);
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 8px;
}


/* ── KPI VALUE ─────────────────────────────────── */
.kpi-value {
    font-family: var(--font-d) !important;
    font-size: 2rem;
    font-weight: 700;
    color: var(--text-1);
    line-height: 1;
    margin-bottom: 6px;
    letter-spacing: -0.5px;
}


/* ── KPI DELTA ─────────────────────────────────── */
.kpi-delta {
    font-family: var(--font-m) !important;
    font-size: 0.7rem;
    display: flex;
    align-items: center;
    gap: 3px;
}

.kpi-delta.up {
    color: var(--emerald);
}

.kpi-delta.down {
    color: var(--danger);
}

.kpi-delta.neutral {
    color: var(--amber);
}


/* ── KPI ICON ──────────────────────────────────── */
.kpi-icon {
    position: absolute;
    top: 14px;
    right: 14px;
    font-size: 1.4rem;

    /* Slightly more visible than before */
    opacity: 0.40;

    transition: opacity 0.3s;
}

.hs-kpi:hover .kpi-icon {
    opacity: 0.60;
}

    /* ── ALERTS ─────────────────────────────────────── */
    .hs-alert {
        border-radius: var(--r-md); padding: 11px 18px 11px 22px;
        font-size: 0.83rem; font-family: var(--font-b) !important;
        display: flex; align-items: center; gap: 10px;
        margin-bottom: 10px; position: relative; overflow: hidden;
        animation: slideIn 0.35s ease both;
    }
    @keyframes slideIn { from { opacity:0; transform:translateX(-10px); } to { opacity:1; transform:translateX(0); } }
    .hs-alert::before { content:''; position:absolute; left:0; top:0; width:3px; height:100%; }

    .hs-alert-safe     { background:var(--emerald-dim); border:1px solid rgba(0,255,157,0.2); color:#80ffcc; }
    .hs-alert-safe::before     { background:var(--emerald); box-shadow:0 0 8px var(--emerald); }
    .hs-alert-warning  { background:var(--amber-dim);   border:1px solid rgba(255,183,0,0.2);  color:#ffd480; }
    .hs-alert-warning::before  { background:var(--amber);   box-shadow:0 0 8px var(--amber); animation: blink 1.2s ease-in-out infinite; }
    .hs-alert-critical { background:var(--danger-dim);  border:1px solid rgba(255,69,102,0.2); color:#ffaaaa; }
    .hs-alert-critical::before { background:var(--danger);  box-shadow:0 0 8px var(--danger); animation: blink 0.8s ease-in-out infinite; }
    .hs-alert-info     { background:var(--cyan-dim);    border:1px solid var(--cyan-glow);     color:#90e8ff; }
    .hs-alert-info::before     { background:var(--cyan);    box-shadow:0 0 8px var(--cyan); }

    /* ── PANEL / CHART BOX ──────────────────────────── */
    .hs-panel {
        background: var(--bg-card); border: 1px solid var(--border-dim);
        border-radius: var(--r-lg); padding: 18px 18px 10px;
        margin-bottom: 14px; position: relative; overflow: hidden;
        box-shadow: 0 4px 24px rgba(0,0,0,0.45);
        transition: border-color 0.3s;
    }
    .hs-panel:hover { border-color: var(--border-mid); }
    /* corner bracket */
    .hs-panel::before {
        content: ''; position: absolute; top:0; right:0;
        width:36px; height:36px;
        border-top: 1px solid var(--border-hi); border-right: 1px solid var(--border-hi);
        border-radius: 0 var(--r-lg) 0 0; pointer-events:none;
    }
    .hs-panel-title {
        font-family: var(--font-m) !important; font-size: 0.63rem; font-weight: 600;
        color: var(--cyan); text-transform: uppercase; letter-spacing: 2px;
        margin-bottom: 12px; display: flex; align-items: center; gap: 7px;
    }
    .hs-panel-title::before {
        content:''; width:5px; height:5px; background:var(--cyan); border-radius:50%;
        box-shadow:0 0 6px var(--cyan); animation: blink 2s ease-in-out infinite; flex-shrink:0;
    }

    /* ── FILL BARS ──────────────────────────────────── */
    .hs-fb { margin-bottom: 9px; }
    .hs-fb-hdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; }
    .hs-fb-lbl { font-size:0.69rem; color:var(--text-2); font-family:var(--font-b) !important; }
    .hs-fb-pct { font-family:var(--font-m) !important; font-size:0.69rem; font-weight:600; }
    .hs-fb-track {
        background:var(--bg-void); border:1px solid var(--border-dim);
        border-radius:4px; height:5px; overflow:hidden;
    }
    .hs-fb-fill {
        height:100%; border-radius:4px;
        transition:width 0.8s cubic-bezier(0.4,0,0.2,1); position:relative;
    }
    .hs-fb-fill::after {
        content:''; position:absolute; right:0; top:0; width:6px; height:100%;
        background:white; opacity:0.4; border-radius:2px; filter:blur(1px);
    }

    /* ── STATUS BADGES ──────────────────────────────── */
    .hs-sbadge {
        display:inline-flex; align-items:center; gap:5px;
        border-radius:20px; padding:3px 9px;
        font-family:var(--font-m) !important; font-size:0.6rem; font-weight:600; letter-spacing:0.8px;
    }
    .hs-sbadge-dot { width:5px; height:5px; border-radius:50%; flex-shrink:0; }
    .hs-sbadge.online  { background:var(--emerald-dim); border:1px solid rgba(0,255,157,0.3); color:var(--emerald); }
    .hs-sbadge.online .hs-sbadge-dot  { background:var(--emerald); box-shadow:0 0 5px var(--emerald); animation:blink 2s ease-in-out infinite; }
    .hs-sbadge.warning { background:var(--amber-dim);   border:1px solid rgba(255,183,0,0.3);  color:var(--amber); }
    .hs-sbadge.warning .hs-sbadge-dot { background:var(--amber);   box-shadow:0 0 5px var(--amber); animation:blink 1s ease-in-out infinite; }
    .hs-sbadge.offline { background:var(--danger-dim);  border:1px solid rgba(255,69,102,0.3); color:var(--danger); }
    .hs-sbadge.offline .hs-sbadge-dot { background:var(--danger); }

    /* ── LLM BRIEF ──────────────────────────────────── */
    .hs-brief {
        background: linear-gradient(135deg, var(--bg-panel), var(--bg-elevated));
        border: 1px solid var(--cyan-glow); border-left: 3px solid var(--cyan);
        border-radius: var(--r-lg); padding: 24px 26px;
        font-family: var(--font-b) !important; font-size: 0.87rem; line-height: 1.85;
        color: #bce8f8; white-space: pre-wrap; position: relative;
        box-shadow: 0 0 32px var(--cyan-dim);
    }
    .hs-brief::before {
        content: 'AI BRIEF'; position: absolute; top:-1px; right:20px;
        background: var(--cyan); color: var(--bg-void);
        font-family: var(--font-m) !important; font-size:0.58rem; font-weight:700;
        padding: 2px 8px; border-radius: 0 0 5px 5px; letter-spacing:1.5px;
    }

    /* ── INFO CARD ──────────────────────────────────── */
    .hs-info {
        background:var(--bg-card); border:1px solid var(--border-dim);
        border-radius:var(--r-md); padding:14px 16px; margin-bottom:10px;
    }
    .hs-info-title {
        font-family:var(--font-m) !important; font-size:0.6rem; color:var(--cyan);
        text-transform:uppercase; letter-spacing:1.5px; margin-bottom:5px;
    }
    .hs-info-body { font-size:0.83rem; color:var(--text-2); line-height:1.6; }

    /* ── METRIC MINI ────────────────────────────────── */
    .hs-metric {
        background:var(--bg-elevated); border:1px solid var(--border-dim);
        border-radius:var(--r-md); padding:13px 15px; margin-bottom:8px;
        border-top:2px solid var(--mc, var(--cyan)); transition:all 0.25s ease;
    }
    .hs-metric:hover { background:var(--bg-hover); border-color:var(--border-hi); }
    .hs-metric-label { font-family:var(--font-m) !important; font-size:0.59rem; color:var(--text-3); text-transform:uppercase; letter-spacing:1.2px; margin-bottom:3px; }
    .hs-metric-value { font-family:var(--font-d) !important; font-size:1.35rem; font-weight:700; color:var(--text-1); line-height:1.1; }
    .hs-metric-sub   { font-size:0.7rem; color:var(--mc, var(--cyan)); margin-top:2px; font-family:var(--font-m) !important; }

    /* ── STREAMLIT OVERRIDES ────────────────────────── */
    [data-testid="metric-container"] {
        background:var(--bg-card) !important; border:1px solid var(--border-dim) !important;
        border-radius:var(--r-md) !important; padding:16px !important;
        border-top:2px solid var(--cyan) !important;
    }
    [data-testid="stMetricLabel"]  { font-family:var(--font-m) !important; font-size:0.6rem !important; color:var(--text-3) !important; text-transform:uppercase; letter-spacing:1px; }
    [data-testid="stMetricValue"]  { font-family:var(--font-d) !important; color:var(--text-1) !important; font-size:1.8rem !important; }
    [data-testid="stMetricDelta"]  { font-family:var(--font-m) !important; font-size:0.73rem !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background:var(--bg-panel) !important; border-radius:var(--r-md) !important;
        border:1px solid var(--border-dim) !important; gap:3px !important; padding:4px !important;
    }
    .stTabs [data-baseweb="tab"] {
        background:transparent !important; color:var(--text-3) !important;
        border-radius:var(--r-sm) !important; font-family:var(--font-b) !important;
        font-size:0.81rem !important; font-weight:500 !important; padding:7px 16px !important; border:none !important; transition:all 0.2s !important;
    }
    .stTabs [data-baseweb="tab"]:hover { background:var(--bg-elevated) !important; color:var(--text-2) !important; }
    .stTabs [aria-selected="true"]     { background:var(--bg-elevated) !important; color:var(--cyan) !important; box-shadow:0 0 12px var(--cyan-dim) !important; }
    .stTabs [data-baseweb="tab-highlight"] { background:var(--cyan) !important; height:2px !important; border-radius:2px !important; }

    /* Expander */
    .streamlit-expanderHeader {
        background:var(--bg-elevated) !important; border:1px solid var(--border-dim) !important;
        border-radius:var(--r-sm) !important; color:var(--text-2) !important;
        font-family:var(--font-b) !important; font-size:0.83rem !important; font-weight:500 !important;
        padding:9px 14px !important; transition:all 0.2s ease !important;
    }
    .streamlit-expanderHeader:hover { border-color:var(--border-hi) !important; color:var(--text-1) !important; }
    .streamlit-expanderContent {
        background:var(--bg-card) !important; border:1px solid var(--border-dim) !important;
        border-top:none !important; border-radius:0 0 var(--r-sm) var(--r-sm) !important; padding:14px !important;
    }

    /* Inputs */
    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background:var(--bg-elevated) !important; border:1px solid var(--border-mid) !important;
        border-radius:var(--r-sm) !important; color:var(--text-1) !important;
        font-family:var(--font-b) !important; font-size:0.83rem !important;
    }
    .stSelectbox > div > div:focus-within { border-color:var(--cyan) !important; box-shadow:0 0 0 1px var(--cyan-glow) !important; }

    /* Slider */
    .stSlider [role="slider"] { background:var(--cyan) !important; border-color:var(--cyan) !important; box-shadow:0 0 8px var(--cyan-glow) !important; }

    /* Buttons */
    .stButton > button {
        background:linear-gradient(135deg,#004d6e,#006d99) !important;
        color:var(--cyan) !important; border:1px solid var(--cyan-glow) !important;
        border-radius:var(--r-sm) !important; font-family:var(--font-b) !important;
        font-weight:600 !important; font-size:0.83rem !important; padding:8px 22px !important;
        transition:all 0.25s cubic-bezier(0.4,0,0.2,1) !important;
        box-shadow:0 0 12px rgba(0,109,153,0.25) !important;
    }
    .stButton > button:hover {
        background:linear-gradient(135deg,#005d82,#0083b8) !important;
        border-color:var(--cyan) !important; color:#fff !important;
        box-shadow:0 0 22px var(--cyan-glow), 0 4px 14px rgba(0,0,0,0.5) !important;
        transform:translateY(-2px) !important;
    }
    .stButton > button:active { transform:translateY(0) !important; }

    /* Radio */
    .stRadio > div { gap:5px !important; }
    .stRadio label {
        background:var(--bg-elevated) !important; border:1px solid var(--border-dim) !important;
        border-radius:var(--r-sm) !important; padding:7px 14px !important; font-size:0.81rem !important;
        color:var(--text-2) !important; transition:all 0.2s ease !important; cursor:pointer !important;
    }
    .stRadio label:hover { border-color:var(--border-hi) !important; color:var(--text-1) !important; }

    /* Dataframe */
    .stDataFrame, iframe { border-radius:var(--r-md) !important; overflow:hidden !important; border:1px solid var(--border-dim) !important; }

    /* Divider */
    hr { border:none !important; border-top:1px solid var(--border-dim) !important; margin:18px 0 !important; }

    /* Scrollbar */
    ::-webkit-scrollbar { width:4px; height:4px; }
    ::-webkit-scrollbar-track { background:#010129; }
    ::-webkit-scrollbar-thumb { background:var(--border-mid); border-radius:2px; }
    ::-webkit-scrollbar-thumb:hover { background:var(--border-hi); }

    /* ── SIDEBAR NAV BUTTONS ───────────────────────────────── */
    section[data-testid="stSidebar"] .stButton > button {
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: var(--r-sm) !important;
        color: var(--text-2) !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        padding: 9px 12px !important;
        text-align: left !important;
        width: 100% !important;
        justify-content: flex-start !important;
        letter-spacing: 0 !important;
        box-shadow: none !important;
        transition: all 0.18s ease !important;
        margin-bottom: 2px !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: var(--bg-elevated) !important;
        border-color: var(--border-mid) !important;
        color: var(--text-1) !important;
        transform: translateX(4px) !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button:focus,
    section[data-testid="stSidebar"] .stButton > button:active {
        background: #0a2238 !important;
        border-color: var(--cyan) !important;
        color: var(--cyan) !important;
        box-shadow: 0 0 10px rgba(0,212,255,0.12) !important;
        transform: translateX(4px) !important;
    }

    /* Responsive */
    @media (max-width:768px) {
        .hs-topbar { padding:0 16px; margin:0 -1rem 20px; height:54px; }
        .hs-tb-title { font-size:1.05rem !important; }
        .kpi-value { font-size:1.6rem; }
    }
    </style>
    """, unsafe_allow_html=True)