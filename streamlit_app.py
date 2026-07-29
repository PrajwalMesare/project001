"""
SafeRoute Nagpur — Streamlit App
==================================
Smart Women Safety Platform: dynamic area risk visualization and safest-route
recommendation for Nagpur, built on a Random Forest model's output.

Run locally:
    pip install -r requirements.txt
    streamlit run streamlit_app.py

Deploy: push this repo to GitHub, then deploy on https://share.streamlit.io
(Streamlit Community Cloud) pointing at streamlit_app.py.
"""

import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone

import logic

# ------------------------------------------------------------------
# Page config — must be the first Streamlit call
# ------------------------------------------------------------------
st.set_page_config(
    page_title="SafeRoute Nagpur",
    page_icon="🛡️",
    layout="wide",
)

RISK_COLOR = {"Low": "#10b981", "Medium": "#f59e0b", "High": "#ef4444"}


@st.cache_data
def get_area_data():
    return logic.load_area_data()


AREA_DATA = get_area_data()
AREA_NAMES = sorted(AREA_DATA.keys())

# ------------------------------------------------------------------
# Session state
# ------------------------------------------------------------------
if "routes" not in st.session_state:
    st.session_state.routes = []
if "sos_confirmation" not in st.session_state:
    st.session_state.sos_confirmation = None

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.markdown(
    "## 🛡️ SafeRoute Nagpur — Smart Women Safety Navigation",
)
st.caption(
    "Route suggestions weighted by area safety, not just distance — "
    f"based on a Random Forest model trained on {sum(a['total_crimes'] for a in AREA_DATA.values())} incident records across {len(AREA_DATA)} Nagpur zones."
)

# ------------------------------------------------------------------
# Always-visible SOS row (kept outside the tabs so it's reachable
# no matter which tab the person is on)
# ------------------------------------------------------------------
sos_col1, sos_col2, sos_col3, sos_col4 = st.columns([1.1, 1.6, 1.6, 1.2])

with sos_col1:
    if st.button("🚨 SOS", type="primary", use_container_width=True):
        # Use the currently selected source area as a location proxy —
        # pure Streamlit has no built-in browser geolocation API.
        ref_area = st.session_state.get("source_area") or AREA_NAMES[0]
        ref = AREA_DATA[ref_area]
        nearest = logic.nearest_police(ref["lat"], ref["lng"], AREA_DATA, limit=1)[0]
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "reference_area": ref_area,
            "lat": ref["lat"],
            "lng": ref["lng"],
            "nearest_police": nearest,
        }
        logic.append_sos_log(entry)
        st.session_state.sos_confirmation = nearest

with sos_col2:
    st.markdown(
        f"**Emergency**  \n📞 Police [100](tel:100) · Women Helpline [1091](tel:1091)"
    )
with sos_col3:
    st.markdown(f"**Ambulance**  \n📞 [108](tel:108)")
with sos_col4:
    default_ps = AREA_DATA[AREA_NAMES[0]]["police_station"]
    st.markdown(f"**Nearest police (default)**  \n{default_ps['name']}")

if st.session_state.sos_confirmation:
    n = st.session_state.sos_confirmation
    st.success(
        f"SOS logged. Nearest police: **{n['name']}** ({n['distance_km']} km) — {n['phone']}. "
        f"Emergency contacts would be notified with your location in a full deployment."
    )

st.divider()

# ------------------------------------------------------------------
# Tabs
# ------------------------------------------------------------------
tab_map, tab_analytics, tab_about = st.tabs(["🗺️ Map & Routes", "📊 Analytics", "ℹ️ About"])

# ==================================================================
# TAB 1 — Map & Routes
# ==================================================================
with tab_map:
    col_controls, col_map = st.columns([1, 2.2])

    with col_controls:
        st.markdown("#### Find safest route")
        source_area = st.selectbox("From", AREA_NAMES, key="source_area", index=0)

        # Guard: if the previously chosen destination now equals the newly
        # chosen source, it won't be a valid option below — clear it before
        # the widget renders, or Streamlit raises a StreamlitAPIException.
        if st.session_state.get("dest_area") == source_area:
            del st.session_state["dest_area"]

        dest_options = [a for a in AREA_NAMES if a != source_area]
        dest_area = st.selectbox("To", dest_options, key="dest_area", index=0)

        if st.button("🛡️ Find safest route", type="primary", use_container_width=True):
            st.session_state.routes = logic.find_routes(source_area, dest_area, AREA_DATA)
            if not st.session_state.routes:
                st.warning("No route found between these areas.")

        if st.session_state.routes:
            st.markdown("#### Route options")
            for i, route in enumerate(st.session_state.routes):
                level = logic.risk_level_for_score(route["safety_score"])
                color = RISK_COLOR[level]
                tag = " · **SAFEST**" if i == 0 else ""
                st.markdown(
                    f"<div style='border-left:4px solid {color};padding:8px 12px;"
                    f"margin-bottom:8px;background:rgba(255,255,255,0.04);border-radius:6px;'>"
                    f"<b>Route {i+1}</b>{tag}<br>"
                    f"{' → '.join(route['path'])}<br>"
                    f"<span style='color:#94a3b8;font-size:0.85em;'>"
                    f"{route['hops']} hops · safety score {route['safety_score']}/100 ({level} risk)</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

        st.markdown("#### Legend")
        st.markdown(
            "🟢 Low risk (safer) &nbsp;&nbsp; 🟠 Medium risk &nbsp;&nbsp; 🔴 High risk",
        )

    with col_map:
        center = [21.145, 79.090]
        m = folium.Map(location=center, zoom_start=12, tiles="CartoDB dark_matter")

        # Draw area risk circles + police markers
        for name, info in AREA_DATA.items():
            color = RISK_COLOR[info["risk_level"]]
            folium.Circle(
                location=[info["lat"], info["lng"]],
                radius=700,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.20,
                weight=2,
                popup=folium.Popup(
                    f"<b>{name}</b><br>"
                    f"Risk level: {info['risk_level']}<br>"
                    f"Safety score: {info['safety_score']}/100<br>"
                    f"Total incidents: {info['total_crimes']}<br>"
                    f"Street lighting: {info['avg_lighting']}/10<br>"
                    f"{info['police_station']['name']}: {info['police_station']['phone']}",
                    max_width=250,
                ),
                tooltip=f"{name} — {info['risk_level']} risk",
            ).add_to(m)
            folium.CircleMarker(
                location=[info["lat"], info["lng"]],
                radius=6,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.95,
            ).add_to(m)
            folium.Marker(
                location=[info["police_station"]["lat"], info["police_station"]["lng"]],
                icon=folium.Icon(color="blue", icon="shield", prefix="fa"),
                popup=info["police_station"]["name"],
            ).add_to(m)

        # Draw route(s) if computed
        route_colors = ["#22c55e", "#3b82f6", "#a855f7", "#f97316"]
        for i, route in enumerate(st.session_state.routes):
            coords = [[AREA_DATA[a]["lat"], AREA_DATA[a]["lng"]] for a in route["path"]]
            folium.PolyLine(
                coords,
                color=route_colors[i % len(route_colors)],
                weight=6 if i == 0 else 3,
                opacity=1.0 if i == 0 else 0.55,
                tooltip=f"Route {i+1}: {' → '.join(route['path'])} (safety {route['safety_score']})",
            ).add_to(m)

        st_folium(m, height=600, returned_objects=[])

# ==================================================================
# TAB 2 — Analytics
# ==================================================================
with tab_analytics:
    stats = logic.dashboard_stats(AREA_DATA)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total records", f"{stats['total_records']:,}")
    c2.metric("High-risk areas", stats["high_risk_areas"])
    c3.metric("Avg night crime %", f"{stats['avg_night_crime_pct']}%")
    c4.metric("Safest area", stats["safest_area"])

    df = pd.DataFrame([
        {"Area": name, **info} for name, info in AREA_DATA.items()
    ])

    fig_safety = px.bar(
        df.sort_values("safety_score"), x="safety_score", y="Area", orientation="h",
        color="risk_level", color_discrete_map=RISK_COLOR,
        title="Safety score by area (0-100, higher = safer)",
    )
    st.plotly_chart(fig_safety, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        fig_crime = px.pie(
            names=list(logic.CRIME_DATA.keys()), values=list(logic.CRIME_DATA.values()),
            title="Crime type distribution",
        )
        st.plotly_chart(fig_crime, use_container_width=True)
    with col_b:
        fig_time = px.bar(
            x=list(logic.TIME_DATA.keys()), y=list(logic.TIME_DATA.values()),
            title="Incidents by time slot", labels={"x": "Time slot", "y": "Incidents"},
        )
        st.plotly_chart(fig_time, use_container_width=True)

    st.markdown("#### Area risk summary")
    display_df = df[[
        "Area", "total_crimes", "avg_risk_score", "safety_score",
        "avg_lighting", "risk_level",
    ]].rename(columns={
        "total_crimes": "Total crimes", "avg_risk_score": "Avg risk score",
        "safety_score": "Safety score", "avg_lighting": "Avg lighting",
        "risk_level": "Risk level",
    }).sort_values("Safety score", ascending=False)
    st.dataframe(display_df, use_container_width=True, hide_index=True)

# ==================================================================
# TAB 3 — About
# ==================================================================
with tab_about:
    st.markdown("## Smart Women Safety Platform")
    st.caption("Final Year Project — Nagpur Women Safety Navigation System")

    a1, a2 = st.columns(2)
    with a1:
        st.markdown("#### 🎯 Problem statement")
        st.write(
            "Women often face safety concerns while traveling, especially at night or in "
            "unfamiliar areas. Existing navigation platforms recommend the shortest or fastest "
            "route but ignore safety factors such as crime rates, street lighting, crowd "
            "density, and emergency service proximity."
        )
        st.markdown("#### 🛣️ Route recommendation")
        st.write(
            "Given a source and destination, the system generates multiple route options "
            "through Nagpur areas. Each route is scored by averaging the safety scores of the "
            "areas it passes through. The safest route is highlighted and recommended first."
        )
    with a2:
        st.markdown("#### ⚙️ Our approach")
        st.write(
            "A Random Forest model trained on 1,434 crime records from 10 Nagpur zones computes "
            "a weighted safety score per area using crime frequency, street lighting, crowd "
            "density, and proximity to police stations and hospitals."
        )
        st.markdown("#### 🗄️ Dataset")
        st.write(
            "1,434 synthetic crime records for Nagpur (2025) covering 10 zones: Dharampeth, "
            "Sadar, Sitabuldi, Kotwali, Ganeshpeth, Lakadganj, Jaripatka, Nandanvan, Ajni, and "
            "Pratap Nagar."
        )

    st.markdown("#### 🔄 System workflow")
    st.markdown(
        "1. **Data collection** — 1,434 crime records, Nagpur 2025 → "
        "2. **Feature engineering** — crime frequency, lighting, crowd, distance → "
        "3. **Model training** — Random Forest → "
        "4. **Safety scoring** — weighted danger score per area → "
        "5. **Route recommendation** — safest path on the Nagpur map"
    )

    st.markdown("#### 📚 References")
    st.markdown(
        "1. S. Sohrabi et al., \"Safe Route-Finding: A Review of Literature and Future "
        "Directions,\" *Accident Analysis & Prevention*, vol. 177, 2022.\n"
        "2. S. Levy et al., \"SafeRoute: Learning to Navigate Streets Safely in an Urban "
        "Environment,\" *ACM TIST*, vol. 11, no. 6, 2020.\n"
        "3. K. Agrawal et al., \"SafeRoutes: A Holistic Approach to Women's Safety through "
        "Advanced Clustering and GPS Integration,\" *IEEE Access*, vol. 12, 2024.\n"
        "4. \"Women Safety Platform with Safe Route Prediction Using Crime Data,\" *IEEE "
        "IDCIoT*, 2025.\n"
        "5. S. Sohrabi et al., \"Navigating to Safety: Necessity, Requirements and "
        "Barriers,\" *Transportation Research Part C*, 2022."
    )

st.divider()
st.caption(
    "Prototype for academic use. Risk scores are derived from a synthetic dataset and are "
    "illustrative, not an operational safety guarantee."
)
