"""
ui/sidebar_ui.py — HydroSight SCADA-style sidebar navigation
"""

import streamlit as st
from ui.components import fill_bar, status_badge
from data.dam_registry import DAM_REGISTRY


# ─────────────────────────────────────────────────────────────
# Sidebar Data
# ─────────────────────────────────────────────────────────────
DAM_DATA = {
    name: {
        "storage": d["storage_pct"],
        "status": (
            "warning"
            if d["storage_pct"] < 40 or d["flood_risk"] == "HIGH"
            else "online"
        ),
        "state": d["state"],
        "mw": d["installed_mw"],
    }
    for name, d in DAM_REGISTRY.items()
}


# ─────────────────────────────────────────────────────────────
# Navigation Pages
# ─────────────────────────────────────────────────────────────
PAGES = [
    ("🎛️", "Command Center", "home"),
    ("🌊", "Reservoir Monitoring", "page1"),
    ("💧", "Demand Forecasting", "page2"),
    ("🏔️", "Storage & Sedimentation", "page3"),
    ("🌦️", "Climate Simulation", "page4"),
    ("🚨", "Risk & Alert System", "page5"),
    ("🧠", "Model Intelligence", "page6"),
    ("⚡", "Generation Analytics", "page7"),
    ("🏢", "AquaLens", "page8"),
]


# ─────────────────────────────────────────────────────────────
# Sidebar Renderer
# ─────────────────────────────────────────────────────────────
def render_sidebar():

    if "hs_page" not in st.session_state:
        st.session_state.hs_page = "home"

    if "hs_dam" not in st.session_state:
        st.session_state.hs_dam = list(DAM_DATA.keys())[0]

    active_page = st.session_state.hs_page

    with st.sidebar:

        # ─────────────────────────────────────────────────────
        # PERFECTLY CENTERED LOGO
        # ─────────────────────────────────────────────────────
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.image(
                "assets/logo.png",
                use_container_width="always",
            )

        st.markdown(
            """
            <div style="
                text-align:center;
                margin-top:-6px;
                margin-bottom:14px;
                font-family:'JetBrains Mono',monospace;
                font-size:0.75rem;
                color:#3a6a84;
                letter-spacing:2px;
                text-transform:uppercase;">
                HydroSight
                <div style="font-size:0.6rem;color:#5a8aa8;letter-spacing:0.5px;margin-top:4px;">Integrated Water Intelligence Platform</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # ─────────────────────────────────────────────────────
        # Navigation
        # ─────────────────────────────────────────────────────
        st.caption("Navigation")

        for icon, label, key in PAGES:

            is_active = active_page == key
            btn_type = "primary" if is_active else "secondary"

            if st.button(
                f"{icon}  {label}",
                key=f"nav_{key}",
                use_container_width=True,
                type=btn_type,
            ):
                st.session_state.hs_page = key
                st.rerun()

        active_page = st.session_state.hs_page

        st.divider()

        # ─────────────────────────────────────────────────────
        # Dam Selector
        # ─────────────────────────────────────────────────────
        st.caption("Active Dam")

        selected_dam = st.selectbox(
            "Select Dam",
            list(DAM_DATA.keys()),
            key="hs_dam",
            label_visibility="collapsed",
        )

        d = DAM_DATA[selected_dam]

        st.markdown(
            f"""
            **📍 {d['state']}**  
            **⚡ {d['mw']:,} MW**
            """
        )

        fill_bar(d["storage"], "Current Storage")

        c1, c2 = st.columns(2)

        with c1:
            status_badge("System", d["status"])

        with c2:
            status_badge("Feed", "online")

        st.divider()

        # ─────────────────────────────────────────────────────
        # All Reservoirs
        # ─────────────────────────────────────────────────────
        st.caption("All Reservoirs")

        for name, data in DAM_DATA.items():
            fill_bar(data["storage"], name[:18])

        st.divider()

        # ─────────────────────────────────────────────────────
        # System Status
        # ─────────────────────────────────────────────────────
        st.caption("System Status")

        systems = [
            ("ML Models", "online"),
            ("CWC Feed", "online"),
            ("IMD API", "warning"),
            ("Optimizer", "online"),
        ]

        for svc, stat in systems:

            color = {
                "online": "🟢",
                "warning": "🟡",
                "offline": "🔴",
            }.get(stat, "⚪")

            st.markdown(
                f"{color} **{svc}** — {stat.upper()}"
            )

        st.divider()

        # ─────────────────────────────────────────────────────
        # Quick Links — External Services
        # ─────────────────────────────────────────────────────
        st.caption("Quick Links")

        st.link_button(
            "📘  API Docs",
            "http://127.0.0.1:8000/docs",
            use_container_width=True,
        )

        st.link_button(
            "📊  MLflow UI",
            "http://127.0.0.1:5000",
            use_container_width=True,
        )

        st.divider()

        # ─────────────────────────────────────────────────────
        # Footer
        # ─────────────────────────────────────────────────────
        st.caption(
            "HydroSight\n\n"
            "CWC · IMD · NASA POWER\n\n"
            "© 2026"
        )

    return active_page, selected_dam