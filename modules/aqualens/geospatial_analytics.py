import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.data_loader import load_reservoir_metadata, load_groundwater_data
from utils.helpers import risk_color


class GeospatialAnalytics:
    """
    Builds Folium interactive map with:
    - Reservoir locations + current storage
    - Groundwater stress zones by district
    - Corporate water risk plant locations
    """

    def __init__(self):
        self.reservoir_meta = load_reservoir_metadata()
        self.gw_data        = load_groundwater_data()

    def build_map(self, reservoir_status: dict = None,
                  corporate_df: pd.DataFrame = None,
                  save_path: str = "assets/hydrosight_map.html") -> object:
        """
        Builds and saves a Folium map.
        reservoir_status: {reservoir_name: {"storage_pct": float, "risk": str}}
        corporate_df: from WaterRiskScorer — company locations + risk scores
        Returns folium.Map object.
        """
        try:
            import folium
            from folium.plugins import MarkerCluster
        except ImportError:
            raise ImportError("pip install folium")

        # Center on India
        m = folium.Map(
            location=[22.0, 78.0],
            zoom_start=5,
            tiles="CartoDB positron",
        )

        # ── Reservoir markers ──────────────────────────────────────────────
        res_group = folium.FeatureGroup(name="Reservoirs")
        for _, row in self.reservoir_meta.iterrows():
            name    = row["reservoir_name"]
            status  = (reservoir_status or {}).get(name, {})
            pct     = status.get("storage_pct", 65.0)
            risk    = status.get("risk", "Low")
            color   = risk_color(risk).lstrip("#")

            popup_html = f"""
            <b>{name}</b><br>
            State: {row['state']}<br>
            Capacity: {row['capacity_mcm']:,} MCM<br>
            Installed: {row['installed_mw']} MW<br>
            Storage: {pct:.1f}%<br>
            Risk: {risk}
            """
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=max(6, pct / 10),
                color=f"#{color}",
                fill=True,
                fill_color=f"#{color}",
                fill_opacity=0.7,
                popup=folium.Popup(popup_html, max_width=220),
                tooltip=f"{name} — {pct:.1f}%",
            ).add_to(res_group)
        res_group.add_to(m)

        # ── Groundwater stress layer ───────────────────────────────────────
        gw_group  = folium.FeatureGroup(name="Groundwater Stress")
        gw_latest = self.gw_data[
            self.gw_data["year"] == self.gw_data["year"].max()
        ].groupby("district").agg(
            depth=("groundwater_depth_mbgl", "mean"),
            stress=("stress_level", "first"),
            state=("state", "first"),
        ).reset_index()

        # Approximate district centroids (simplified lat/lon lookup)
        district_coords = {
            "Ludhiana": (30.90, 75.85), "Amritsar": (31.63, 74.87),
            "Hisar": (29.15, 75.72),    "Jaipur": (26.91, 75.79),
            "Jodhpur": (26.29, 73.02),  "Ahmedabad": (23.02, 72.57),
            "Pune": (18.52, 73.86),     "Hyderabad": (17.38, 78.49),
            "Bengaluru Rural": (13.09, 77.49), "Madurai": (9.93, 78.12),
            "Coimbatore": (11.02, 76.97), "Bhopal": (23.26, 77.41),
            "Indore": (22.72, 75.86),   "Lucknow": (26.85, 80.95),
            "Agra": (27.18, 78.01),     "Patna": (25.61, 85.14),
            "Nagpur": (21.15, 79.09),   "Nashik": (19.99, 73.79),
            "Aurangabad": (19.88, 75.34), "Warangal": (17.98, 79.59),
        }

        stress_colors = {
            "Critical": "red", "High": "orange",
            "Moderate": "beige", "Low": "green"
        }

        for _, row in gw_latest.iterrows():
            coords = district_coords.get(row["district"])
            if not coords:
                continue
            folium.CircleMarker(
                location=coords,
                radius=8,
                color=stress_colors.get(row["stress"], "gray"),
                fill=True,
                fill_opacity=0.6,
                popup=folium.Popup(
                    f"<b>{row['district']}</b><br>"
                    f"Depth: {row['depth']:.1f} mbgl<br>"
                    f"Stress: {row['stress']}",
                    max_width=180,
                ),
                tooltip=f"GW: {row['district']} — {row['stress']}",
            ).add_to(gw_group)
        gw_group.add_to(m)

        # ── Corporate risk markers ─────────────────────────────────────────
        if corporate_df is not None and not corporate_df.empty:
            corp_group = folium.FeatureGroup(name="Corporate Water Risk")
            mc         = MarkerCluster().add_to(corp_group)

            state_coords = {
                "Gujarat": (22.3, 72.1),    "Rajasthan": (27.0, 74.2),
                "Maharashtra": (19.7, 75.7),"Telangana": (17.4, 78.5),
                "Karnataka": (15.3, 75.7),  "Tamil Nadu": (11.1, 78.7),
                "Punjab": (30.9, 75.9),     "UP": (26.8, 80.9),
                "MP": (23.5, 77.7),         "Odisha": (20.9, 85.1),
            }

            for _, row in corporate_df.iterrows():
                coords = state_coords.get(row.get("state", ""), None)
                if not coords:
                    continue
                # Add small jitter to avoid overlap
                jitter = np.random.uniform(-0.8, 0.8, 2)
                loc    = (coords[0] + jitter[0], coords[1] + jitter[1])
                folium.Marker(
                    location=loc,
                    popup=folium.Popup(
                        f"<b>{row['company_name']}</b><br>"
                        f"Sector: {row['sector']}<br>"
                        f"Risk Score: {row['water_risk_score']:.1f}<br>"
                        f"Category: {row['risk_category']}",
                        max_width=200,
                    ),
                    tooltip=f"{row['company_name']} — {row['risk_category']}",
                    icon=folium.Icon(
                        color={"Critical":"red","High":"orange",
                               "Moderate":"beige","Low":"green",
                               "Minimal":"blue"}.get(row["risk_category"], "gray"),
                        icon="tint",
                        prefix="fa",
                    ),
                ).add_to(mc)
            corp_group.add_to(m)

        folium.LayerControl().add_to(m)

        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        m.save(save_path)
        print(f"  Map saved → {save_path}")
        return m

    def get_reservoir_geodataframe(self):
        """Returns GeoDataFrame of reservoir locations."""
        try:
            import geopandas as gpd
            from shapely.geometry import Point
        except ImportError:
            raise ImportError("pip install geopandas shapely")

        gdf = self.reservoir_meta.copy()
        gdf["geometry"] = gdf.apply(
            lambda r: Point(r["longitude"], r["latitude"]), axis=1
        )
        return gpd.GeoDataFrame(gdf, crs="EPSG:4326")