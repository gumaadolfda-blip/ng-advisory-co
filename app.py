import io
import json
import textwrap
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd
import streamlit as st

try:
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import GradientBoostingClassifier, RandomForestRegressor
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    SKLEARN_AVAILABLE = True
except ModuleNotFoundError:
    ColumnTransformer = None  # type: ignore[assignment]
    GradientBoostingClassifier = None  # type: ignore[assignment]
    RandomForestRegressor = None  # type: ignore[assignment]
    SimpleImputer = None  # type: ignore[assignment]
    Pipeline = None  # type: ignore[assignment]
    OneHotEncoder = None  # type: ignore[assignment]
    StandardScaler = None  # type: ignore[assignment]
    SKLEARN_AVAILABLE = False

try:
    import pydeck as pdk

    PYDECK_AVAILABLE = True
except ModuleNotFoundError:
    pdk = None  # type: ignore[assignment]
    PYDECK_AVAILABLE = False

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="NG Advisory Co. | Operational Intelligence & AI",
    page_icon="NG2.jpg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CORPORATE DARK SAAS STYLING (NAVY + SKY + AMBER CREDENTIAL ACCENT) ---
st.markdown(
    textwrap.dedent(
        """
        <style>
        .stApp {
            background-color: #0b0f19;
            color: #f3f4f6;
        }
        .hero-eyebrow {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: #38bdf8;
            margin-bottom: 8px;
        }
        .hero-title {
            font-size: 2.5rem;
            font-weight: 800;
            color: #ffffff;
            line-height: 1.16;
            margin-bottom: 14px;
        }
        .hero-subtitle {
            font-size: 1.05rem;
            color: #cbd5e1;
            line-height: 1.62;
            margin-bottom: 20px;
            max-width: 960px;
        }
        .section-tag {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #38bdf8;
            background-color: rgba(56, 189, 248, 0.1);
            border: 1px solid rgba(56, 189, 248, 0.25);
            padding: 4px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .metric-card {
            background-color: #111827;
            border: 1px solid #1f2937;
            padding: 18px 20px;
            border-radius: 12px;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25);
            height: 100%;
        }
        .metric-value {
            font-size: 1.6rem;
            font-weight: 700;
            color: #38bdf8;
            line-height: 1.25;
            margin-top: 4px;
        }
        .metric-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: #9ca3af;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }
        .offer-card {
            background-color: #111827;
            border: 1px solid #1f2937;
            border-top: 3px solid #38bdf8;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 12px;
            height: 100%;
        }
        .offer-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 6px;
        }
        .offer-meta {
            font-size: 0.85rem;
            color: #38bdf8;
            font-weight: 600;
            margin-bottom: 10px;
        }
        .caption-note {
            font-size: 0.92rem;
            color: #cbd5e1;
            margin-top: 6px;
            line-height: 1.5;
        }
        .cred-card {
            background: linear-gradient(160deg, #111827 0%, #0f172a 100%);
            border: 1px solid #1f2937;
            border-left: 4px solid #38bdf8;
            border-top: 2px solid rgba(245, 158, 11, 0.45);
            border-radius: 12px;
            padding: 22px 24px;
            height: 100%;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.3);
        }
        .cred-eyebrow {
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #f59e0b;
            margin-bottom: 6px;
        }
        .cred-group-label {
            font-size: 0.8rem;
            font-weight: 700;
            color: #38bdf8;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 6px;
        }
        .cred-chip {
            display: inline-block;
            background: rgba(56, 189, 248, 0.12);
            border: 1px solid rgba(56, 189, 248, 0.35);
            color: #e0f2fe;
            padding: 5px 10px;
            border-radius: 999px;
            font-size: 0.8rem;
        }
        .cred-chip-gold {
            display: inline-block;
            background: rgba(245, 158, 11, 0.14);
            border: 1px solid rgba(245, 158, 11, 0.42);
            color: #fef3c7;
            padding: 5px 10px;
            border-radius: 999px;
            font-size: 0.8rem;
        }
        .cta-link {
            display: inline-block;
            background-color: #0284c7;
            color: #ffffff !important;
            text-decoration: none !important;
            font-weight: 600;
            padding: 10px 16px;
            border-radius: 8px;
            margin-right: 10px;
            margin-bottom: 8px;
            font-size: 0.92rem;
        }
        .cta-secondary {
            display: inline-block;
            background-color: #111827;
            color: #e2e8f0 !important;
            border: 1px solid #334155;
            text-decoration: none !important;
            font-weight: 600;
            padding: 10px 16px;
            border-radius: 8px;
            margin-right: 10px;
            margin-bottom: 8px;
            font-size: 0.92rem;
        }
        </style>
        """
    ).strip(),
    unsafe_allow_html=True,
)

# --- CORPORATE CONTACT & REPOSITORY CONSTANTS ---
CONTACT_NAME = "Guma Adolf"
CONTACT_ROLE = "Founder & Lead Data Architect, NG Advisory Co."
CONTACT_EMAIL = "guma.adolf.da@gmail.com"
CONTACT_PHONE_DISPLAY = "+971 56 123 3978"
CONTACT_PHONE_WA = "971561233978"
LINKEDIN_URL = "https://www.linkedin.com/in/gumadolf"

SLA_TEMPLATE_FILENAME = "Shipment_Delivery_SLA_Tracker_Template.xlsx"
GITHUB_SLA_REPO_URL = "https://github.com/gumaadolfda-blip/shipment-delivery-sla-tracker"
GITHUB_SLA_RAW_BASE = "https://raw.githubusercontent.com/gumaadolfda-blip/shipment-delivery-sla-tracker/main"
GITHUB_SLA_FILE_URL = f"{GITHUB_SLA_REPO_URL}/blob/main/{quote(SLA_TEMPLATE_FILENAME)}"
GITHUB_SLA_DASHBOARD5_URL = f"{GITHUB_SLA_RAW_BASE}/dashboard5.png"
GITHUB_SLA_DASHBOARD6_URL = f"{GITHUB_SLA_RAW_BASE}/dashboard6.png"

WH_TEMPLATE_FILENAME = "Warehouse_Dispatch_Productivity_Tracker_Template.xlsx"
GITHUB_WH_REPO_URL = "https://github.com/gumaadolfda-blip/warehouse-dispatch-productivity-tracker"
GITHUB_WH_RAW_BASE = "https://raw.githubusercontent.com/gumaadolfda-blip/warehouse-dispatch-productivity-tracker/main"
GITHUB_WH_FILE_URL = f"{GITHUB_WH_REPO_URL}/blob/main/{quote(WH_TEMPLATE_FILENAME)}"
GITHUB_WH_DASHBOARD10_URL = f"{GITHUB_WH_RAW_BASE}/DASHBOARD10.png"
GITHUB_WH_ZONES_URL = f"{GITHUB_WH_RAW_BASE}/ZONES.png"
GITHUB_WH_DASHBOARD11_URL = f"{GITHUB_WH_RAW_BASE}/DASHBOARD11.png"

GITHUB_TRAFFIC_SUMMARY_URL = (
    "https://raw.githubusercontent.com/gumaadolfda-blip/dubai-traffic-incidents-analysis/main/"
    "Dubai_Traffic_Incident_Executive_Summary.jpeg"
)
GITHUB_NETZERO_SUMMARY_URL = (
    "https://raw.githubusercontent.com/gumaadolfda-blip/uae-netzero-freight-ai/main/"
    "UAE_NetZero_Executive_Summary_Report.jpg"
)
GITHUB_TRAFFIC_REPO_URL = "https://github.com/gumaadolfda-blip/dubai-traffic-incidents-analysis"
GITHUB_NETZERO_REPO_URL = "https://github.com/gumaadolfda-blip/uae-netzero-freight-ai"
GITHUB_UAE55_REPO_URL = "https://github.com/gumaadolfda-blip/uae-55-economic-trajectory"
GITHUB_UAE55_CHART_URL = (
    "https://raw.githubusercontent.com/gumaadolfda-blip/uae-55-economic-trajectory/main/"
    "55_UAE_Data_Story.png"
)
GITHUB_UAE55_SUMMARY_URL = (
    "https://raw.githubusercontent.com/gumaadolfda-blip/uae-55-economic-trajectory/main/"
    "UAE_55_Executive_Summary.png"
)

GITHUB_FLEET_NETZERO_REPO_URL = "https://github.com/gumaadolfda-blip/uae-fleet-netzero-optimizer"
GITHUB_FLEET_NETZERO_RAW_BASE = (
    "https://raw.githubusercontent.com/gumaadolfda-blip/uae-fleet-netzero-optimizer/main"
)
GITHUB_P1_BASELINE_CHART_URL = f"{GITHUB_FLEET_NETZERO_RAW_BASE}/p1_corridor_baseline_co2e.png"
GITHUB_P1_PRIORITY_CHART_URL = f"{GITHUB_FLEET_NETZERO_RAW_BASE}/p1_priority_ranking.png"
GITHUB_P1_SCENARIO_CO2_URL = f"{GITHUB_FLEET_NETZERO_RAW_BASE}/p1_scenario_emissions_co2e.png"
GITHUB_P1_SCENARIO_AED_URL = f"{GITHUB_FLEET_NETZERO_RAW_BASE}/p1_scenario_diesel_savings_aed.png"

GITHUB_APP_REPO_URL = "https://github.com/gumaadolfda-blip/ng-advisory-co"
FREIGHT_NOTEBOOK_FILENAME = "multi_modal_freight_risk_lead_time_anomaly_engine.ipynb"
GITHUB_FREIGHT_NOTEBOOK_URL = f"{GITHUB_APP_REPO_URL}/blob/main/{quote(FREIGHT_NOTEBOOK_FILENAME)}"
GITHUB_P2_REPO_URL = "https://github.com/gumaadolfda-blip/workforce-welfare-attrition-analysis"

# --- VERIFIED DEFRA 2026, PROJECT 1 & PROJECT 2 DATA ---
DEFRA_2026 = {
    "mineral_diesel_kg_per_t": 3203.91,
    "bio_blend_kg_per_t": 3104.16,
    "hgv_avg_kg_per_km": 0.89743,
    "rigid_avg_kg_per_km": 0.84606,
    "diesel_aed_per_t_baseline": 1123.25,
}

P1_CORRIDORS_DF = pd.DataFrame(
    {
        "Corridor": [
            "Dubai (Al Quoz) -> Fujairah Port",
            "Sharjah Industrial -> Ras Al Khaimah",
            "Jebel Ali (JAFZA) -> Khalifa Port",
            "Jebel Ali (JAFZA) -> Sharjah Industrial",
            "Khalifa Port -> Mussafah Industrial",
        ],
        "Distance_km": [128, 95, 88, 62, 38],
        "Baseline_CO2e_t": [2583.11, 1956.11, 1781.97, 1258.48, 766.76],
        "Baseline_Diesel_AED": [2901478.28, 2197200.62, 2001597.81, 1413587.66, 860894.46],
        "Priority_Score": [0.867, 0.525, 0.491, 0.417, 0.000],
        "Sector_Fit": [
            "Logistics & Energy",
            "Manufacturing & Retail",
            "Ports & Gas",
            "Distribution & Real Estate",
            "Industrial & Healthcare",
        ],
    }
)

P2_THRESH_DF = pd.DataFrame(
    [
        {"Threshold": 0.10, "Precision": 0.313, "Recall": 0.766, "F1": 0.444, "Flagged": 115, "Caught": 36, "Missed": 11},
        {"Threshold": 0.15, "Precision": 0.367, "Recall": 0.702, "F1": 0.482, "Flagged": 90, "Caught": 33, "Missed": 14},
        {"Threshold": 0.20, "Precision": 0.429, "Recall": 0.638, "F1": 0.513, "Flagged": 70, "Caught": 30, "Missed": 17},
        {"Threshold": 0.25, "Precision": 0.484, "Recall": 0.638, "F1": 0.550, "Flagged": 62, "Caught": 30, "Missed": 17},
        {"Threshold": 0.30, "Precision": 0.500, "Recall": 0.511, "F1": 0.505, "Flagged": 48, "Caught": 24, "Missed": 23},
        {"Threshold": 0.35, "Precision": 0.537, "Recall": 0.468, "F1": 0.500, "Flagged": 41, "Caught": 22, "Missed": 25},
        {"Threshold": 0.40, "Precision": 0.645, "Recall": 0.426, "F1": 0.513, "Flagged": 31, "Caught": 20, "Missed": 27},
        {"Threshold": 0.45, "Precision": 0.655, "Recall": 0.404, "F1": 0.500, "Flagged": 29, "Caught": 19, "Missed": 28},
        {"Threshold": 0.50, "Precision": 0.640, "Recall": 0.340, "F1": 0.444, "Flagged": 25, "Caught": 16, "Missed": 31},
        {"Threshold": 0.55, "Precision": 0.682, "Recall": 0.319, "F1": 0.435, "Flagged": 22, "Caught": 15, "Missed": 32},
        {"Threshold": 0.60, "Precision": 0.812, "Recall": 0.277, "F1": 0.413, "Flagged": 16, "Caught": 13, "Missed": 34},
    ]
)

P2_DRIVERS_DF = pd.DataFrame(
    [
        {"Feature": "JobRole_Sales Representative", "Odds_Ratio": "15.26x", "p_value": "0.0283", "Direction": "Risk"},
        {"Feature": "JobRole_Laboratory Technician", "Odds_Ratio": "8.03x", "p_value": "0.0003", "Direction": "Risk"},
        {"Feature": "BusinessTravel_Travel_Frequently", "Odds_Ratio": "7.75x", "p_value": "< 0.0001", "Direction": "Risk"},
        {"Feature": "OverTime_Yes", "Odds_Ratio": "7.08x", "p_value": "< 0.0001", "Direction": "Risk"},
        {"Feature": "YearsSinceLastPromotion", "Odds_Ratio": "1.73x", "p_value": "0.0004", "Direction": "Risk"},
        {"Feature": "NumCompaniesWorked", "Odds_Ratio": "1.65x", "p_value": "< 0.0001", "Direction": "Risk"},
        {"Feature": "DistanceFromHome", "Odds_Ratio": "1.50x", "p_value": "< 0.0001", "Direction": "Risk"},
        {"Feature": "TotalWorkingYears", "Odds_Ratio": "0.55x", "p_value": "0.0254", "Direction": "Protective"},
        {"Feature": "EnvironmentSatisfaction", "Odds_Ratio": "0.61x", "p_value": "< 0.0001", "Direction": "Protective"},
        {"Feature": "JobSatisfaction", "Odds_Ratio": "0.65x", "p_value": "< 0.0001", "Direction": "Protective"},
        {"Feature": "Age", "Odds_Ratio": "0.66x", "p_value": "0.0059", "Direction": "Protective"},
        {"Feature": "JobInvolvement", "Odds_Ratio": "0.69x", "p_value": "0.0002", "Direction": "Protective"},
        {"Feature": "WorkLifeBalance", "Odds_Ratio": "0.73x", "p_value": "0.0019", "Direction": "Protective"},
        {"Feature": "RelationshipSatisfaction", "Odds_Ratio": "0.74x", "p_value": "0.0034", "Direction": "Protective"},
    ]
)

GLOBAL_HUBS_DF = pd.DataFrame(
    [
        {
            "Hub": "NG Advisory Co. HQ — Fujairah (Al Hail Industrial)",
            "Region": "UAE (Primary Hub)",
            "Role": "HQ & Port/Industrial Operations Base",
            "lat": 25.1288,
            "lon": 56.3265,
            "radius": 90000,
            "color": [56, 189, 248, 220],
            "Focus": "Fleet NetZero, Port/Warehouse Analytics, Welfare & Attrition Advisory",
        },
        {
            "Hub": "Dubai & Jebel Ali (JAFZA)",
            "Region": "UAE (Commercial Corridor)",
            "Role": "Freight, Traffic Risk AI & Enterprise Clients",
            "lat": 25.0086,
            "lon": 55.0610,
            "radius": 75000,
            "color": [245, 158, 11, 200],
            "Focus": "Corridor Safety, SLA Governance, Executive Dashboards",
        },
        {
            "Hub": "Abu Dhabi & Khalifa Port",
            "Region": "UAE (Energy & Policy)",
            "Role": "Decarbonization & Industrial Corridor",
            "lat": 24.4539,
            "lon": 54.3773,
            "radius": 75000,
            "color": [245, 158, 11, 200],
            "Focus": "Scope 3 Reporting, Macro Planning, Industrial Freight",
        },
        {
            "Hub": "Riyadh & KSA Terminals",
            "Region": "GCC Expansion",
            "Role": "Container Steering & Supply Chain Modeling",
            "lat": 24.7136,
            "lon": 46.6753,
            "radius": 95000,
            "color": [16, 185, 129, 190],
            "Focus": "Terminal Modeling, ABC-XYZ Segmentation, Qlik Advisory",
        },
        {
            "Hub": "Kampala & Nansana",
            "Region": "East Africa",
            "Role": "Regional Advisory & Venture Planning",
            "lat": 0.3476,
            "lon": 32.5825,
            "radius": 95000,
            "color": [16, 185, 129, 190],
            "Focus": "Cross-Border Coaching, Applied Analytics, Local Ventures",
        },
        {
            "Hub": "Rotterdam",
            "Region": "Europe (Trade Lane)",
            "Role": "Maritime Corridor Benchmark",
            "lat": 51.9244,
            "lon": 4.4777,
            "radius": 90000,
            "color": [129, 140, 248, 185],
            "Focus": "Global Freight Risk Simulation & Lead-Time Benchmarking",
        },
    ]
)

CATALOG_DF = pd.DataFrame(
    {
        "Solution": [
            "UAE Fleet Fuel & NetZero Optimizer (P1)",
            "Workforce Welfare & Attrition Prediction (P2)",
            "Warehouse & Dispatch Productivity (Excel BI)",
            "Shipment & Delivery SLA Tracker (Excel BI)",
            "Inventory Command Center (Excel BI)",
            "Freight Risk, Lead-Time & Anomaly Engine",
            "UAE NetZero Freight AI (Maritime)",
            "Dubai Traffic & Corridor Risk AI",
            "UAE 55-Year Economic Trajectory (1971-2026)",
        ],
        "Navigation_Target": [
            "UAE Fleet Fuel & NetZero Optimizer (P1)",
            "Workforce Welfare & Attrition (P2)",
            "Warehouse & Dispatch Productivity (Excel BI)",
            "Shipment & Delivery SLA Tracker (Excel BI)",
            "Inventory Command Center (Excel BI)",
            "Data Products & Risk Simulation",
            "UAE NetZero Freight AI (Maritime)",
            "Dubai Traffic & Corridor Risk AI",
            "UAE 55-Year Economic Trajectory (1971–2026)",
        ],
        "Sectors": [
            "Logistics, Energy, Gas, Environment",
            "HR, Welfare, Operations, Manufacturing",
            "Logistics, Retail, Manufacturing",
            "Logistics, Healthcare, Retail, Gas",
            "Retail, Healthcare, Manufacturing, Real Estate",
            "Logistics, Energy, Retail, Gas",
            "Ports, Energy, Environment, Logistics",
            "Real Estate, Logistics, Environment",
            "Macro, Real Estate, Energy, Policy",
        ],
        "Stack": [
            "Python, DEFRA 2026, Simulator",
            "scikit-learn, statsmodels, Threshold Tuning",
            "Excel BI, UPH, Labor AED",
            "Excel BI, OTD SLA, Cost AED",
            "Excel BI, Reorder, Valuation",
            "scikit-learn, XGBoost, IsolationForest",
            "ML, PortWatch, JIT Carbon",
            "K-Means, RF v2, Thresholds",
            "Python, SciPy, CAGR",
        ],
        "Readiness": [
            "Client-Ready Pilot",
            "Client-Ready Pilot",
            "Template Ready",
            "Template Ready",
            "Template Ready",
            "ML Sandbox + CSV Test",
            "ML Simulator Ready",
            "ML Simulator Ready",
            "Executive Brief Ready",
        ],
    }
)

# --- FREIGHT RISK ENGINE CONSTANTS ---
FREIGHT_ARTIFACTS_DIR = Path("freight_risk_engine/artifacts")
FREIGHT_DATA_PATH = Path("global_supply_chain_risk_2026.csv")

FREIGHT_WEATHER_SEVERITY = {
    "Clear": 0.0,
    "Rain": 1.0,
    "Fog": 1.5,
    "Storm": 2.5,
    "Hurricane": 4.0,
}


def make_whatsapp_url(message: str) -> str:
    return f"https://wa.me/{CONTACT_PHONE_WA}?text={quote(message)}"


def make_mailto_url(subject: str, body: str) -> str:
    return f"mailto:{CONTACT_EMAIL}?subject={quote(subject)}&body={quote(body)}"


def render_cta_buttons(default_topic: str = "analytics & dashboard support"):
    wa_msg = f"Hello Guma, I visited NG Advisory Co. and would like to discuss {default_topic}."
    mail_body = (
        f"Hi Guma,\n\nI reviewed your portfolio at NG Advisory Co. and would like to connect regarding {default_topic}.\n\nBest regards,"
    )
    cta_html = textwrap.dedent(
        f"""
        <div>
            <a class="cta-link" href="{make_whatsapp_url(wa_msg)}" target="_blank">Message on WhatsApp</a>
            <a class="cta-secondary" href="{make_mailto_url(f'NG Advisory Co. Inquiry: {default_topic.title()}', mail_body)}">Send Email Inquiry</a>
            <a class="cta-secondary" href="{LINKEDIN_URL}" target="_blank">Connect on LinkedIn</a>
        </div>
        """
    ).strip()
    st.markdown(cta_html, unsafe_allow_html=True)


def _is_valid_image_target(target: str | None) -> bool:
    if not target:
        return False
    if target.startswith(("http://", "https://")):
        return True
    return Path(target).is_file()


def render_image_safe(path: str, caption: str, fallback_path: str | None = None):
    """Render an image cleanly without crashing if a local or remote asset is missing."""
    for candidate in (path, fallback_path):
        if _is_valid_image_target(candidate):
            try:
                st.image(candidate, use_container_width=True, caption=caption)
                return
            except Exception:
                continue
    st.info(f"Preview visual queued (`{path}`) — upload or verify file path in the repo.")


def render_section_header(tag: str, title: str, subtitle: str | None = None):
    """Render a consistent corporate section header."""
    st.markdown(f'<div class="section-tag">{tag}</div>', unsafe_allow_html=True)
    st.header(title)
    if subtitle:
        st.markdown(f'<div class="hero-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def render_global_commercial_map(key_prefix: str = "global_map"):
    """Interactive commercial footprint map centered on Al Hail Industrial, Fujairah, UAE."""
    st.subheader("Global Commercial Footprint & Advisory Hubs")
    st.caption(
        "Primary base: **Al Hail Industrial, Fujairah, UAE** — serving UAE corridors, GCC terminals, East Africa, and global trade lanes."
    )

    regions = st.multiselect(
        "Filter Advisory Regions",
        options=GLOBAL_HUBS_DF["Region"].unique().tolist(),
        default=GLOBAL_HUBS_DF["Region"].unique().tolist(),
        key=f"{key_prefix}_regions",
    )
    hubs_view = GLOBAL_HUBS_DF[GLOBAL_HUBS_DF["Region"].isin(regions)] if regions else GLOBAL_HUBS_DF

    if PYDECK_AVAILABLE:
        layer = pdk.Layer(
            "ScatterplotLayer",
            data=hubs_view,
            get_position=["lon", "lat"],
            get_radius="radius",
            get_fill_color="color",
            pickable=True,
            stroked=True,
            filled=True,
            line_width_min_pixels=2,
            get_line_color=[255, 255, 255, 200],
        )
        view_state = pdk.ViewState(latitude=24.8, longitude=46.0, zoom=2.1, pitch=25)
        deck = pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
            tooltip={
                "html": "<b>{Hub}</b><br/>{Region}<br/><i>{Role}</i><br/>{Focus}",
                "style": {"backgroundColor": "#0f172a", "color": "#f8fafc", "border": "1px solid #38bdf8"},
            },
        )
        st.pydeck_chart(deck, use_container_width=True)
    else:
        st.map(hubs_view[["lat", "lon"]], zoom=2)

    st.dataframe(
        hubs_view[["Hub", "Region", "Role", "Focus"]],
        use_container_width=True,
        hide_index=True,
    )


def render_faq_block():
    """Render common client & coaching questions cleanly."""
    st.subheader("Frequently Asked Questions (FAQ)")
    with st.expander("How do I start a dashboard, KPI template, or 1-on-1 coaching engagement?"):
        st.write(
            "Open **Offerings & Scope Builder**, choose your engagement track, fill in your goals or timeline, and send the generated brief directly via WhatsApp or Email. We confirm scope and deliverables before any work begins."
        )
    with st.expander("What is included in 1-on-1 Applied Analytics Coaching?"):
        st.write(
            "Coaching sessions focus on practical problem-solving: structuring messy operational or logistics data, writing clean SQL/Python logic, designing clear Excel or BI views, and turning real analysis into strong portfolio case studies."
        )
    with st.expander("Can you tailor templates or dashboards to our existing spreadsheets and workflows?"):
        st.write(
            "Yes. Ready-to-use templates such as the **Shipment & Delivery SLA Tracker Template**, **Supply Chain & Inventory Command Center**, and **Warehouse & Dispatch Productivity Tracker** can be adapted to your logs, shifts, zones, carriers, and reporting cadence."
        )
    with st.expander("How is client information or sample data handled?"):
        st.write(
            "Client discussions and shared sample files are treated with strict confidentiality and used solely to scope, build, or coach on the agreed work. Please avoid sharing live passwords or sensitive personal/financial IDs in public demos."
        )


def run_data_contract_audit(df: pd.DataFrame, strict_leakage_check: bool = True) -> pd.DataFrame:
    """Execute real data-architecture & leakage checks on any uploaded or sample DataFrame."""
    checks = []
    row_count, col_count = df.shape
    checks.append({
        "Check_ID": "DQ-01",
        "Category": "Schema & Volume",
        "Status": "PASS" if row_count > 0 and col_count >= 2 else "FAIL",
        "Detail": f"{row_count:,} rows x {col_count} columns detected",
    })

    null_rate = float(df.isna().mean().mean()) if row_count > 0 else 1.0
    checks.append({
        "Check_ID": "DQ-02",
        "Category": "Completeness",
        "Status": "PASS" if null_rate < 0.05 else ("WARN" if null_rate < 0.20 else "FAIL"),
        "Detail": f"Mean missingness: {null_rate:.2%} (threshold < 5.0%)",
    })

    dup_count = int(df.duplicated().sum())
    checks.append({
        "Check_ID": "DQ-03",
        "Category": "Uniqueness",
        "Status": "PASS" if dup_count == 0 else "WARN",
        "Detail": f"{dup_count:,} exact duplicate rows",
    })

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    neg_hits = 0
    for c in num_cols:
        if any(tok in c.lower() for tok in ("cost", "spend", "distance", "weight", "price", "units", "hours", "lead_time")):
            neg_hits += int((pd.to_numeric(df[c], errors="coerce") < 0).sum())
    checks.append({
        "Check_ID": "DQ-04",
        "Category": "Domain Bounds",
        "Status": "PASS" if neg_hits == 0 else "FAIL",
        "Detail": f"{neg_hits} negative operational values across {len(num_cols)} numeric columns",
    })

    if strict_leakage_check:
        forbidden = {"lead_time_days", "actual_delay_days", "disruption_occurred", "delivered_late"}
        leaked = [c for c in df.columns if c.lower() in forbidden]
        checks.append({
            "Check_ID": "ML-05",
            "Category": "Pre-Transit Leakage Guard",
            "Status": "PASS" if not leaked else "WARN",
            "Detail": "No post-outcome leakage columns" if not leaked else f"Found outcome fields: {', '.join(leaked)}",
        })

    return pd.DataFrame(checks)


# --- FREIGHT RISK ENGINE HELPERS (SELF-CONTAINED PREPROCESSOR + ARTIFACTS) ---
@st.cache_data
def load_freight_risk_artifacts():
    scored_p = FREIGHT_ARTIFACTS_DIR / "scored_shipments.csv"
    queue_p = FREIGHT_ARTIFACTS_DIR / "high_risk_triage_queue.csv"
    memo_p = FREIGHT_ARTIFACTS_DIR / "executive_briefing.md"
    bench_p = FREIGHT_ARTIFACTS_DIR / "model_benchmarks.json"

    scored = pd.read_csv(scored_p) if scored_p.exists() else pd.DataFrame()
    queue = pd.read_csv(queue_p) if queue_p.exists() else pd.DataFrame()
    memo = memo_p.read_text(encoding="utf-8") if memo_p.exists() else ""
    try:
        bench = json.loads(bench_p.read_text(encoding="utf-8")) if bench_p.exists() else {}
    except Exception:
        bench = {}
    return scored, queue, memo, bench


def engineer_freight_pre_transit_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "Date" in out.columns:
        dt = pd.to_datetime(out["Date"], errors="coerce")
        out["month"] = dt.dt.month.fillna(1).astype(int)
        out["day_of_week"] = dt.dt.dayofweek.fillna(0).astype(int)
    else:
        out["month"] = 1
        out["day_of_week"] = 0

    weather_s = out.get("Weather_Condition", pd.Series("Clear", index=out.index))
    out["weather_severity"] = weather_s.map(FREIGHT_WEATHER_SEVERITY).fillna(1.0)

    fuel = pd.to_numeric(out.get("Fuel_Price_Index", 100.0), errors="coerce").fillna(100.0)
    geo = pd.to_numeric(out.get("Geopolitical_Risk_Score", 5.0), errors="coerce").fillna(5.0)
    rel = pd.to_numeric(out.get("Carrier_Reliability_Score", 0.75), errors="coerce").fillna(0.75).clip(0.05, 1.0)
    dist = pd.to_numeric(out.get("Distance_km", 1000.0), errors="coerce").fillna(1000.0)
    wt = pd.to_numeric(out.get("Weight_MT", 10.0), errors="coerce").fillna(10.0)

    out["compound_external_risk"] = out["weather_severity"] * (1.0 + geo / 10.0) * (fuel / 100.0)
    out["risk_vulnerability_ratio"] = (geo * (1.0 + out["weather_severity"])) / rel
    out["log_distance"] = np.log1p(np.maximum(dist, 0.0))
    out["log_weight"] = np.log1p(np.maximum(wt, 0.0))
    return out


def build_freight_preprocessor(num_cols: list[str], cat_cols: list[str]):
    if not SKLEARN_AVAILABLE:
        return None
    return ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline([
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                ]),
                num_cols,
            ),
            (
                "cat",
                Pipeline([
                    ("imputer", SimpleImputer(strategy="most_frequent")),
                    ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
                ]),
                cat_cols,
            ),
        ]
    )


@st.cache_resource
def fit_freight_what_if_models():
    if not SKLEARN_AVAILABLE or not FREIGHT_DATA_PATH.exists():
        return None, None, []

    raw = pd.read_csv(FREIGHT_DATA_PATH)
    feat = engineer_freight_pre_transit_features(raw)

    feature_cols = [
        c for c in feat.columns
        if c not in {"Shipment_ID", "Date", "Lead_Time_Days", "Disruption_Occurred"}
    ]
    cat_cols = [c for c in feature_cols if feat[c].dtype == "object" or str(feat[c].dtype) == "category"]
    num_cols = [c for c in feature_cols if c not in cat_cols]

    X = feat[feature_cols]

    reg_pipe = Pipeline([
        ("prep", build_freight_preprocessor(num_cols, cat_cols)),
        ("model", RandomForestRegressor(n_estimators=150, max_depth=18, min_samples_leaf=3, random_state=42, n_jobs=-1)),
    ])
    reg_pipe.fit(X, pd.to_numeric(feat["Lead_Time_Days"], errors="coerce"))

    clf_pipe = Pipeline([
        ("prep", build_freight_preprocessor(num_cols, cat_cols)),
        ("model", GradientBoostingClassifier(random_state=42)),
    ])
    clf_pipe.fit(X, pd.to_numeric(feat["Disruption_Occurred"], errors="coerce").astype(int))

    return reg_pipe, clf_pipe, feature_cols


# --- SESSION STATE INITIALIZATION ---
if "reviews_list" not in st.session_state:
    # Start empty: only display feedback that has been genuinely submitted and approved.
    st.session_state.reviews_list = []

# --- SIDEBAR NAVIGATION & QUICK CONTACT ---
st.sidebar.markdown("### NG Advisory Co.")
st.sidebar.caption("Operational Intelligence • AI Decision Systems • Analytics Products | UAE & Global")
st.sidebar.markdown("---")

NAV_ITEMS = [
    "Home & Overview",
    "Services, Products & Pricing",
    "Products & Marketplace",
    "Offerings & Scope Builder",
    "User Guide & Terms",
    "Warehouse & Dispatch Productivity (Excel BI)",
    "Shipment & Delivery SLA Tracker (Excel BI)",
    "Inventory Command Center (Excel BI)",
    "UAE Fleet Fuel & NetZero Optimizer (P1)",
    "Workforce Welfare & Attrition (P2)",
    "UAE 55-Year Economic Trajectory (1971–2026)",
    "Dubai Traffic & Corridor Risk AI",
    "UAE NetZero Freight AI (Maritime)",
    "Data Products & Risk Simulation",
    "Client Portal & Feedback",
    "Advisory Framework & Contact",
]

section = st.sidebar.radio("Navigation", NAV_ITEMS)

st.sidebar.markdown("---")
st.sidebar.subheader("Direct Contact")
st.sidebar.markdown(f"**{CONTACT_NAME}**")
st.sidebar.caption(CONTACT_ROLE)
st.sidebar.markdown(f"📧 `{CONTACT_EMAIL}`")
st.sidebar.markdown(f"📱 `{CONTACT_PHONE_DISPLAY}`")
st.sidebar.markdown(
    f"[WhatsApp Direct]({make_whatsapp_url('Hi Guma, I came across NG Advisory Co. and would like to connect.')}) • [LinkedIn]({LINKEDIN_URL})"
)

# ==============================================================================
# 1. HOME & OVERVIEW
# ==============================================================================
if section == "Home & Overview":
    render_image_safe(
        "app banner.jpeg",
        "NG Advisory Co. | Guma Adolf — From Messy Operational Data to Automated Decisions",
    )
    st.markdown(
        '<div class="hero-eyebrow">NG Advisory Co. • Operational Intelligence & AI Decision Systems</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-title">Make better operational decisions with the data you already have.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">NG Advisory Co. helps logistics, distribution and operationally intensive businesses replace fragmented spreadsheets and reactive reporting with practical KPI systems, predictive analytics and AI-assisted decision workflows. From inventory visibility and delivery performance to fleet efficiency and workforce risk, every engagement is designed around a clear business decision.</div>',
        unsafe_allow_html=True,
    )

    render_cta_buttons("a dashboard, KPI template, or 1-on-1 coaching sprint")
    st.markdown("")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown('<div class="metric-card"><div class="metric-label">Frontline & Ops Foundation</div><div class="metric-value">6 Yrs Welfare</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card"><div class="metric-label">Logistics Scale Modeled</div><div class="metric-value">AED 36M+</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card"><div class="metric-label">SOP Governance Benchmark</div><div class="metric-value">92%</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="metric-card"><div class="metric-label">Primary Stack</div><div class="metric-value" style="font-size: 1.2rem;">Excel • SQL • Python • BI</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    render_global_commercial_map(key_prefix="home_map")

    st.markdown("---")
    st.markdown("### Built around operational decisions — not dashboards for their own sake")
    st.markdown("NG Advisory Co. helps operations teams understand performance, identify risk earlier and turn fragmented spreadsheets into repeatable management routines. Engagements can start with a focused diagnostic and expand into dashboards, predictive models or ongoing decision support.")

    render_section_header(
        "Interactive Solution Finder",
        "Filter Systems by Sector, Stack & Readiness",
        "Built for managers and decision-makers across Logistics, Energy, Gas, Healthcare, Retail, Real Estate, and Environment.",
    )
    f_sec1, f_sec2, f_sec3 = st.columns([1.4, 1.3, 1.3])
    sector_filter = f_sec1.selectbox(
        "Target Sector",
        ["All Sectors", "Logistics", "HR", "Welfare", "Energy", "Gas", "Healthcare", "Retail", "Real Estate", "Environment", "Manufacturing"],
    )
    readiness_filter = f_sec2.selectbox(
        "Engagement Type",
        ["All", "Client-Ready Pilot", "Template Ready", "ML Sandbox + CSV Test", "ML Simulator Ready", "Executive Brief Ready"],
    )
    search_q = f_sec3.text_input("Search Keyword", placeholder="e.g., DEFRA, SLA, Attrition, XGBoost")

    cat_view = CATALOG_DF.copy()
    if sector_filter != "All Sectors":
        cat_view = cat_view[cat_view["Sectors"].str.contains(sector_filter, case=False, na=False)]
    if readiness_filter != "All":
        cat_view = cat_view[cat_view["Readiness"] == readiness_filter]
    if search_q.strip():
        mask = (
            cat_view["Solution"].str.contains(search_q, case=False, na=False)
            | cat_view["Stack"].str.contains(search_q, case=False, na=False)
        )
        cat_view = cat_view[mask]

    st.dataframe(cat_view[["Solution", "Sectors", "Stack", "Readiness"]], use_container_width=True, hide_index=True)
    st.download_button(
        "Export Filtered Solution Matrix (CSV)",
        data=cat_view.to_csv(index=False).encode("utf-8"),
        file_name="NG_Advisory_Solution_Matrix.csv",
        mime="text/csv",
    )

    st.markdown("---")
    render_section_header(
        "Core Capabilities",
        "Four Ways NG Advisory Co. Creates Value",
        "A connected offer: operational analytics, predictive intelligence, decision automation and applied capability building.",
    )

    o1, o2, o3 = st.columns(3)
    with o1:
        st.markdown('<div class="offer-card"><div class="offer-title">1. Plug-and-Play KPI Templates</div><div class="offer-meta">Structured Excel & BI Workbooks</div><p style="color:#cbd5e1; font-size:0.93rem;">Replace scattered manual sheets with clear trackers—including our Warehouse & Dispatch Productivity Tracker, Shipment & Delivery SLA Tracker, and 5-tab Supply Chain & Inventory Command Center.</p></div>', unsafe_allow_html=True)
    with o2:
        st.markdown('<div class="offer-card"><div class="offer-title">2. Operational Audits & Dashboards</div><div class="offer-meta">Custom Diagnostics • SQL, Python & Power BI</div><p style="color:#cbd5e1; font-size:0.93rem;">Audit messy operational logs, pinpoint lead-time and stock bottlenecks, and deliver clean executive dashboards and decision workflows.</p></div>', unsafe_allow_html=True)
    with o3:
        st.markdown('<div class="offer-card"><div class="offer-title">3. Predictive & AI Decision Systems</div><div class="offer-meta">Forecasting • Risk Signals • Automation</div><p style="color:#cbd5e1; font-size:0.93rem;">Use predictive models, anomaly detection and AI-assisted workflows to surface operational risk earlier and support consistent decisions.</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="offer-card"><div class="offer-title">4. Applied Analytics Training</div><div class="offer-meta">Corporate Workshops • 1-on-1 Coaching</div><p style="color:#cbd5e1; font-size:0.93rem;">Build practical capability in Excel, SQL, Python, Power BI and operational analytics using real-world business problems.</p></div>', unsafe_allow_html=True)

    st.markdown("---")
    render_section_header(
        "Featured Flagship Proof",
        "Highlighted Templates, Fleet & Welfare Systems, Macroeconomic & ML Models",
        "Direct proof from Project 2 (Workforce Welfare & Attrition), Excel BI Command Centers, Fleet NetZero (P1), UAE 55-Year Trajectory, Dubai Traffic Risk AI, and UAE NetZero Freight AI.",
    )

    st.subheader("A0. Workforce Welfare & Attrition Prediction (Project 2)")
    p2_h1, p2_h2, p2_h3, p2_h4 = st.columns(4)
    p2_h1.metric("Holdout ROC-AUC", "0.8102")
    p2_h2.metric("Optimal Threshold", "t = 0.25")
    p2_h3.metric("Recall @ 0.25", "0.638 (30/47)")
    p2_h4.metric("OverTime Odds", "7.08x (p < 0.0001)")
    render_image_safe("threshold.png", "Project 2 — Leave (1) Metrics vs. Decision Threshold (Holdout Set)")
    st.markdown(f"[Open `workforce-welfare-attrition-analysis` on GitHub]({GITHUB_P2_REPO_URL})")

    st.markdown("---")
    st.subheader("A1. Warehouse & Dispatch Productivity Command Center (Excel BI)")
    wh_m1, wh_m2, wh_m3, wh_m4 = st.columns(4)
    wh_m1.metric("Total Actual Units", "7,930")
    wh_m2.metric("Overall Productivity (UPH)", "50.0")
    wh_m3.metric("Logged Batches / Hrs", "16 / 158.5 Hrs")
    wh_m4.metric("Total Labor Cost", "4,438 AED")

    col_wh_h1, col_wh_h2 = st.columns(2)
    with col_wh_h1:
        render_image_safe("DASHBOARD10.png", "Warehouse & Dispatch Productivity Command Center — KPIs, Activity Breakdown & Chart", fallback_path=GITHUB_WH_DASHBOARD10_URL)
    with col_wh_h2:
        render_image_safe("DASHBOARD11.png", "Warehouse & Dispatch Productivity Command Center — Activity Totals & Shift Breakdown", fallback_path=GITHUB_WH_DASHBOARD11_URL)
    st.markdown(f"**Workbook:** `{WH_TEMPLATE_FILENAME}` • [GitHub Repository]({GITHUB_WH_REPO_URL}) • [Direct Workbook Link]({GITHUB_WH_FILE_URL})")

    st.markdown("---")
    st.subheader("A2. Shipment & Delivery SLA Command Center (Excel BI)")
    sla_m1, sla_m2, sla_m3, sla_m4 = st.columns(4)
    sla_m1.metric("Sample Shipments Logged", "16")
    sla_m2.metric("Overall On-Time Delivery", "62.5%")
    sla_m3.metric("Delayed / At-Risk", "6 Shipments (0.8d Avg Delay)")
    sla_m4.metric("Total Freight Spend", "241,350 AED")

    col_sla_h1, col_sla_h2 = st.columns(2)
    with col_sla_h1:
        render_image_safe("dashboard5.png", "Shipment & Delivery SLA Command Center — Executive KPIs, Transport Mode & SLA Status", fallback_path=GITHUB_SLA_DASHBOARD5_URL)
    with col_sla_h2:
        render_image_safe("dashboard6.png", "Shipment & Delivery SLA Command Center — Delay Root Causes & Visual Charts", fallback_path=GITHUB_SLA_DASHBOARD6_URL)
    st.markdown(f"**Workbook:** `{SLA_TEMPLATE_FILENAME}` • [GitHub Repository]({GITHUB_SLA_REPO_URL}) • [Direct Workbook Link]({GITHUB_SLA_FILE_URL})")

    st.markdown("---")
    st.subheader("A3. Supply Chain & Inventory Command Center (Excel BI)")
    inv_m1, inv_m2, inv_m3, inv_m4 = st.columns(4)
    inv_m1.metric("Sample Inventory Value", "$12,010.00")
    inv_m2.metric("Active SKUs Tracked", "8 SKUs")
    inv_m3.metric("Reorder / Out-of-Stock", "3 Alerts / 1 OOS")
    inv_m4.metric("Recommended Order Units", "122 Units")

    col_inv_h1, col_inv_h2 = st.columns(2)
    with col_inv_h1:
        render_image_safe("dashboard1.png", "Supply Chain & Inventory Command Center — Executive KPIs & Category/Status Charts")
    with col_inv_h2:
        render_image_safe("dashboard2.png", "Supply Chain & Inventory Command Center — Valuation & Reorder Exposure Breakdown")

    st.markdown("---")
    st.subheader("A4. UAE Fleet Fuel & NetZero Carbon Cost Optimizer (P1)")
    p1_m1, p1_m2, p1_m3, p1_m4 = st.columns(4)
    p1_m1.metric("Baseline Emissions", "8,346.42 t CO2e")
    p1_m2.metric("Baseline Diesel Spend", "9.37M AED")
    p1_m3.metric("S3 CO2e Reduction", "-15.30%", delta="-1,276.80 t")
    p1_m4.metric("S3 Fuel Savings", "1.18M AED", delta="359.38K @ +10%")

    col_p1_h1, col_p1_h2 = st.columns(2)
    with col_p1_h1:
        render_image_safe("p1_scenario_emissions_co2e.png", "UAE Fleet Emissions by Scenario (DEFRA 2026)", fallback_path=GITHUB_P1_SCENARIO_CO2_URL)
    with col_p1_h2:
        render_image_safe("p1_scenario_diesel_savings_aed.png", "Estimated Diesel Cost Savings vs. Baseline (M AED)", fallback_path=GITHUB_P1_SCENARIO_AED_URL)
    st.markdown(f"[Open `uae-fleet-netzero-optimizer` on GitHub]({GITHUB_FLEET_NETZERO_REPO_URL})")

    st.markdown("---")
    st.subheader("B. Eid Al Etihad 55: UAE Economic Trajectory (1971–2026)")
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("1971 → 2026 GDP", "USD 1.2B → USD 575.0B+")
    e2.metric("55-Year Expansion", "479.2x")
    e3.metric("Annualized CAGR", "11.88%")
    e4.metric("1971–1980 Peak CAGR", "49.06%")

    col_u55_1, col_u55_2 = st.columns(2)
    with col_u55_1:
        render_image_safe("55_UAE_Data_Story.png", "55 Years of Non-Linear Growth: UAE Economic Trajectory (1971–2026)", fallback_path=GITHUB_UAE55_CHART_URL)
    with col_u55_2:
        render_image_safe("UAE_55_Executive_Summary.png", "UAE 55-Year Economic Trajectory — Executive Summary", fallback_path=GITHUB_UAE55_SUMMARY_URL)
    st.markdown(f"[Open UAE 55-Year Economic Trajectory on GitHub]({GITHUB_UAE55_REPO_URL})")

    st.markdown("---")
    st.subheader("C. Flagship ML & Corridor Intelligence Comparison")
    flagship_df = pd.DataFrame(
        {
            "Project": ["Dubai Traffic Incidents Analysis", "UAE NetZero Freight AI (Maritime)"],
            "Dataset & Scope": ["23,472 cleaned Dubai incident records (5.74% severe baseline)", "43,020 port-day records across 15 UAE ports (IMF PortWatch, Bayanat.ae, DataCo)"],
            "Core Methods": ["K-Means clustering (k=3), feature engineering, Random Forest (RF v2) & threshold tuning", "Chronological RandomForestRegressor, Congestion Surge Classifier & JIT idling simulation"],
            "Key Headline Results": ["Cluster 2 severe rate: 18.84% (>3x citywide); RF v2 ROC-AUC: 0.6881; threshold 0.55 -> 1,172 alerts & 43.87% recall", "Projected annual fuel ROI: AED 6.49M; 9,287 tons CO2 abated; 81.1% surge alert accuracy; MAE: 24,522 tons"],
            "GitHub Repository": [GITHUB_TRAFFIC_REPO_URL, GITHUB_NETZERO_REPO_URL],
        }
    )
    st.dataframe(flagship_df, use_container_width=True, hide_index=True)

    col_exec1, col_exec2 = st.columns(2)
    with col_exec1:
        render_image_safe("Dubai_Traffic_Incident_Executive_Summary.jpeg", "Dubai Traffic Safety Executive Summary (dubai-traffic-incidents-analysis)", fallback_path=GITHUB_TRAFFIC_SUMMARY_URL)
        st.markdown(f"[Open Dubai Traffic Repository on GitHub]({GITHUB_TRAFFIC_REPO_URL})")
    with col_exec2:
        render_image_safe("UAE_NetZero_Executive_Summary_Report.jpg", "UAE NetZero Freight Executive Summary (uae-netzero-freight-ai)", fallback_path=GITHUB_NETZERO_SUMMARY_URL)
        st.markdown(f"[Open UAE NetZero Freight Repository on GitHub]({GITHUB_NETZERO_REPO_URL})")

    st.markdown("---")
    render_section_header(
        "Brand & Workspace Showcase",
        "NG Advisory Co. Identity & Analytical Setup",
        "Visual highlights from NG Advisory Co., consultation workspaces, and founder credentials.",
    )

    col_p1, col_p2 = st.columns(2)
    with col_p1:
        render_image_safe("NG.jpeg", "NG Advisory Co. Portfolio & Operational Analytics Showcase")
        st.markdown('<div class="caption-note"><strong>Analytical & Operational Focus:</strong> Translating supply chain movement data, KPI tracking, and structured reporting into clear operational visibility.</div>', unsafe_allow_html=True)
    with col_p2:
        render_image_safe("office.jpeg", "NG Advisory Co. Consultation & Analytical Review Setup")
        st.markdown('<div class="caption-note"><strong>Structured Advisory & Coaching:</strong> Focused environment for walkthroughs, dashboard reviews, and practical data problem-solving.</div>', unsafe_allow_html=True)

    col_p3, col_cred = st.columns([1, 1.35])
    with col_p3:
        render_image_safe("Corporate headshot.png", "Guma Adolf — Founder & Lead Data Architect, NG Advisory Co.")
        st.markdown(
            '<div class="caption-note"><strong>Leadership &amp; Craft:</strong> Grounded in data science, supply chain &amp; operations analytics, KPI templates &amp; 1-on-1 coaching, turning messy operational data into ready-to-use practical &amp; MLOps tools.</div>',
            unsafe_allow_html=True,
        )
    with col_cred:
        cred_html = textwrap.dedent(
            """
            <div class="cred-card">
                <div class="cred-eyebrow">Verified Credentials &amp; Data Science Profile</div>
                <h3 style="margin-top:0; margin-bottom:14px; color:#ffffff; font-size:1.35rem;">Guma Adolf — Founder &amp; Lead Data Architect</h3>
                <div class="cred-group-label">Education</div>
                <ul style="color:#e2e8f0; font-size:0.93rem; line-height:1.55; margin-top:0; margin-bottom:14px; padding-left:18px;">
                    <li><strong>Bachelor of Science in Data Science &amp; Analytics</strong> — Uganda Christian University (UCU), Jun 2021 – July 28, 2023</li>
                    <li><strong>High School Diploma, Physics</strong> — Kampala International School Uganda (KISU), Feb 2019 – Nov 2020 · <em>Class I (Distinction), CGPA 4.40–5.00</em></li>
                </ul>
                <div class="cred-group-label">Google Certifications</div>
                <ul style="color:#e2e8f0; font-size:0.93rem; line-height:1.55; margin-top:0; margin-bottom:16px; padding-left:18px;">
                    <li><strong>Google AI Essentials Specialization</strong> · Issued Nov 2026 · <code>ID: UVAYQHKHSS6E</code></li>
                    <li><strong>Google Advanced Data Analytics Professional Certificate</strong> · Issued Nov 2026 · <code>ID: DS9SU6X0PCRS</code></li>
                    <li><strong>Google Data Analytics Professional Certificate</strong> · Issued May 2026</li>
                </ul>
                <div class="cred-group-label">Applied Data Science &amp; AI Focus</div>
                <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:14px;">
                    <span class="cred-chip">Python &amp; EDA</span>
                    <span class="cred-chip">Predictive ML &amp; XGBoost</span>
                    <span class="cred-chip">Anomaly Detection (IsolationForest)</span>
                    <span class="cred-chip">Geospatial &amp; K-Means Clustering</span>
                    <span class="cred-chip">SQL, Excel BI &amp; Power BI</span>
                    <span class="cred-chip-gold">Pre-Transit Leakage Guards</span>
                </div>
                <div style="font-size:0.88rem; color:#cbd5e1; line-height:1.5; border-top:1px solid #1f2937; padding-top:12px;">
                    <strong>Why Clients &amp; Managers Work With Me:</strong> Every model, dashboard, and Excel workbook is built around a real operational decision—data-contract checks first, honest metrics, and clear ROI or SLA thresholds.
                </div>
            </div>
            """
        ).strip()
        st.markdown(cred_html, unsafe_allow_html=True)

    st.markdown("---")
    render_faq_block()
    st.markdown("---")
    st.subheader("Ready to Start a Project or Coaching Sprint?")
    render_cta_buttons("starting a new analytics project or 1-on-1 coaching sprint")

# ==============================================================================
# 2. SERVICES, PRODUCTS & PRICING
# ==============================================================================
elif section == "Services, Products & Pricing":
    render_section_header(
        "Work With NG Advisory Co.",
        "Operational Intelligence, Delivered as Practical Solutions",
        "Start with a defined business problem. Choose a focused diagnostic, a reusable analytics product, or a custom decision-support engagement.",
    )
    st.markdown(
        """
        NG Advisory Co. is positioned as a **hybrid consultancy and analytics products business**.
        The consultancy solves higher-complexity operational problems; reusable products make
        proven KPI and reporting workflows accessible to smaller teams.
        """
    )

    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown('<div class="offer-card"><div class="offer-title">Operations KPI Starter</div><div class="offer-meta">Indicative starting range: AED 750–1,500</div><p style="color:#cbd5e1">A focused Excel KPI workbook, metric definitions, quick-start guide and handover session for one workflow.</p></div>', unsafe_allow_html=True)
    with p2:
        st.markdown('<div class="offer-card"><div class="offer-title">Operations Intelligence Build</div><div class="offer-meta">Indicative starting range: AED 2,500–5,000</div><p style="color:#cbd5e1">A scoped data review, operational dashboard, KPI logic and management handover for one business area.</p></div>', unsafe_allow_html=True)
    with p3:
        st.markdown('<div class="offer-card"><div class="offer-title">Predictive / AI Pilot</div><div class="offer-meta">Indicative starting range: AED 3,500–8,000</div><p style="color:#cbd5e1">A feasibility review, baseline model or rules-based risk engine, evaluation notes and pilot recommendations.</p></div>', unsafe_allow_html=True)

    st.markdown('<div class="offer-card"><div class="offer-title">Ongoing KPI & Decision Support</div><div class="offer-meta">Indicative monthly range: AED 750–2,000</div><p style="color:#cbd5e1">Monthly dashboard review, KPI commentary, exception analysis and a scheduled management check-in. Final cadence and data access are agreed in the scope.</p></div>', unsafe_allow_html=True)

    st.caption("Pricing is indicative, not a binding quotation. Final fees depend on data readiness, integrations, scope, delivery timeline and support requirements. Software, hosting, licensing and applicable taxes are quoted separately where relevant.")
    st.markdown("---")
    render_section_header(
        "Product Lines",
        "Start With the Operational Problem",
        "Existing portfolio assets can be configured into repeatable offers after client requirements and data fit are confirmed.",
    )
    product_rows = [
        ("Inventory & Stock Control", "Inventory Command Center", "Stock visibility, reorder exposure, valuation and supplier control."),
        ("Warehouse Productivity", "Warehouse & Dispatch Tracker", "Units per hour, labor cost, shift and activity performance."),
        ("Delivery & SLA Performance", "Shipment & Delivery SLA Tracker", "On-time delivery, delay exposure, freight spend and exception follow-up."),
        ("Fleet & Sustainability", "Fleet Fuel & NetZero Optimizer", "Fuel-cost scenarios, emissions estimates and corridor-level opportunities."),
        ("Workforce Intelligence", "Welfare & Attrition Analytics", "Workforce risk exploration and evidence-led retention prioritization."),
        ("Freight Risk Intelligence", "Lead-Time & Anomaly Engine", "Pre-transit risk indicators, lead-time estimates and anomaly review."),
    ]
    for start in range(0, len(product_rows), 2):
        left, right = st.columns(2)
        for col, item in zip((left, right), product_rows[start:start + 2]):
            with col:
                st.markdown(f"**{item[0]}**")
                st.markdown(f"{item[1]}")
                st.caption(item[2])

    st.markdown("---")
    st.subheader("Request a Project Discussion")
    st.write("Share enough context for an initial conversation. Do not upload confidential, personal or commercially sensitive data through this form.")
    with st.form("commercial_enquiry_form"):
        e1, e2 = st.columns(2)
        lead_name = e1.text_input("Name", placeholder="Your name")
        lead_company = e2.text_input("Company", placeholder="Company or organization")
        lead_email = st.text_input("Business email", placeholder="name@company.com")
        lead_market = st.selectbox("Market", ["UAE", "GCC", "East Africa", "Europe", "Other / International"])
        lead_need = st.selectbox("What do you need help with?", [
            "Inventory / warehouse performance", "Delivery / logistics performance", "Fleet / fuel / sustainability",
            "Predictive analytics / AI pilot", "Executive KPI reporting", "Analytics training / coaching", "Not sure yet"
        ])
        lead_budget = st.selectbox("Indicative budget", ["Under AED 1,500", "AED 1,500–3,500", "AED 3,500–8,000", "AED 8,000+", "Need guidance"])
        lead_problem = st.text_area("What problem are you trying to solve?", placeholder="Describe the current process, what is difficult, and what a better outcome would look like.")
        submitted = st.form_submit_button("Prepare Enquiry", type="primary")
    if submitted:
        if not lead_name.strip() or not lead_email.strip() or "@" not in lead_email:
            st.error("Please enter your name and a valid email address.")
        else:
            enquiry = (
                f"NG Advisory Co. project enquiry\nName: {lead_name}\nCompany: {lead_company or 'Not provided'}\n"
                f"Email: {lead_email}\nMarket: {lead_market}\nNeed: {lead_need}\nBudget: {lead_budget}\n"
                f"Problem: {lead_problem or 'To be discussed'}"
            )
            st.success("Your enquiry summary is ready. Choose a contact route below to send it.")
            st.code(enquiry, language="text")
            st.markdown(
                f'<a class="cta-link" href="{make_whatsapp_url(enquiry)}" target="_blank" rel="noopener noreferrer">Continue via WhatsApp</a>'
                f'<a class="cta-secondary" href="{make_mailto_url('Project Enquiry — NG Advisory Co.', enquiry)}">Continue via Email</a>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.subheader("How Engagements Work")
    st.markdown("1. **Discovery:** clarify the business decision, users, data sources and constraints.\n2. **Scope:** agree deliverables, assumptions, timeline, fees and acceptance criteria.\n3. **Build:** profile data, define KPIs, develop the solution and validate outputs.\n4. **Handover:** provide documentation, walkthrough and optional ongoing support.")
    render_cta_buttons("discussing an operational analytics or AI decision-support project")

# ==============================================================================
# 2. OFFERINGS & SCOPE BUILDER
# ==============================================================================
elif section == "Offerings & Scope Builder":
    render_section_header(
        "Services & Engagement",
        "NG Advisory Co. Offerings & Interactive Scope Builder",
        "Choose an engagement track, generate a structured scope summary, and send it directly via WhatsApp or Email.",
    )

    offers_df = pd.DataFrame(
        {
            "Engagement Track": [
                "Ready-to-Use Excel KPI Templates",
                "Operational Bottleneck Audit & KPI Dashboard",
                "Custom Predictive / Geospatial Analytics",
                "1-on-1 Applied Analytics Coaching Sprint",
            ],
            "Ideal For": [
                "Small/mid-size ops teams needing fast warehouse, SLA, shipment, stock & reorder tracking",
                "Teams losing hours to manual spreadsheets, stockouts, or slow reporting",
                "Logistics, mobility, workforce retention, or sustainability teams needing risk forecasting",
                "Analysts, ops staff & learners building real-world portfolios & SQL/Python/BI skills",
            ],
            "Core Deliverables": [
                "Structured Excel workbook, automated formulas, status alerts & quick-start guide",
                "Data audit findings, KPI definitions, clean Power BI / Excel / Streamlit view",
                "Exploratory analysis, ML/clustering/time-series model, risk simulator & summary brief",
                "Structured session plan, hands-on code/dashboard reviews, project feedback & study notes",
            ],
        }
    )
    st.dataframe(offers_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Interactive Scope Brief Generator")
    b1, b2, b3 = st.columns(3)
    client_name = b1.text_input("Your Name", placeholder="e.g., Tariq / Operations Lead")
    company_or_goal = b2.text_input("Company or Personal Goal", placeholder="e.g., Warehouse UPH / Shipment SLA")
    track_choice = b3.selectbox("Select Engagement Track", offers_df["Engagement Track"].tolist())

    t1, t2 = st.columns(2)
    primary_tool = t1.selectbox("Preferred Tooling", ["Excel", "Power BI", "Python & SQL", "Streamlit App", "Flexible / Recommend Best Fit"])
    urgency_choice = t2.selectbox("Target Timeline", ["Immediate (This Week)", "Within 2–3 Weeks", "Flexible / Exploring"])

    problem_notes = st.text_area(
        "What operational problem, dataset, or skill milestone are you focusing on?",
        placeholder="Example: We track shift picking/packing/dispatch and delivery ETAs in manual sheets and want clear UPH, SLA status, and AED labor/freight cost visibility...",
    )

    brief_text = (
        f"Hi Guma,\n"
        f"Name: {client_name or 'Visitor'}\n"
        f"Organization / Goal: {company_or_goal or 'Not specified'}\n"
        f"Track: {track_choice}\n"
        f"Preferred Tooling: {primary_tool}\n"
        f"Timeline: {urgency_choice}\n"
        f"Details: {problem_notes or 'Would like to discuss next steps.'}"
    )

    st.code(brief_text, language="text")
    brief_cta = textwrap.dedent(
        f"""
        <div>
            <a class="cta-link" href="{make_whatsapp_url(brief_text)}" target="_blank">Send Scope Brief on WhatsApp</a>
            <a class="cta-secondary" href="{make_mailto_url(f'Scope Inquiry: {track_choice}', brief_text)}">Send Scope Brief via Email</a>
        </div>
        """
    ).strip()
    st.markdown(brief_cta, unsafe_allow_html=True)

    st.markdown("---")
    render_faq_block()

# ==============================================================================
# 3. USER GUIDE & TERMS AND CONDITIONS
# ==============================================================================
elif section == "User Guide & Terms":
    render_section_header(
        "Corporate Documentation",
        "NG Advisory Co. — User Guide & Terms and Conditions",
        "How to navigate this application effectively, alongside clear corporate terms governing portfolio previews, templates, advisory services, and coaching.",
    )
    guide_tab, terms_tab = st.tabs(["User Guide", "Terms & Conditions"])
    with guide_tab:
        st.markdown(
            """
1. **Filter by Sector on Home:** Narrow templates, ML engines, and pilots to your industry before testing.
2. **Run Live Stress Tests:** Use **UAE Fleet Fuel & NetZero Optimizer (P1)**, **Workforce Welfare & Attrition (P2)**, and **Data Products & Risk Simulation** to simulate thresholds and audit CSV data contracts.
3. **Generate a Scope Brief:** Open **Offerings & Scope Builder** to export a structured brief for WhatsApp or Email.
            """
        )
    with terms_tab:
        st.caption("Effective Year: 2026 • Entity: NG Advisory Co. (Founded & Led by Guma Adolf)")
        st.markdown(
            f"Scoped engagements, regional expansions (GCC, East Africa, Global Trade Lanes), and coaching terms are confirmed prior to delivery. Contact **{CONTACT_NAME}** at `{CONTACT_EMAIL}` or `{CONTACT_PHONE_DISPLAY}`."
        )
    render_cta_buttons("reviewing terms or starting a scoped engagement")

# ==============================================================================
# 3A. WAREHOUSE & DISPATCH PRODUCTIVITY (EXCEL BI)
# ==============================================================================
elif section == "Warehouse & Dispatch Productivity (Excel BI)":
    render_section_header("Excel BI & Floor Execution", "Warehouse & Dispatch Productivity Command Center", f"5-tab Excel workbook (`{WH_TEMPLATE_FILENAME}`).")
    st.markdown(f"[Open Repository on GitHub]({GITHUB_WH_REPO_URL}) • [View `{WH_TEMPLATE_FILENAME}` on GitHub]({GITHUB_WH_FILE_URL})")
    w_k1, w_k2, w_k3, w_k4 = st.columns(4)
    w_k1.metric("Total Actual Units", "7,930 (16 Batches)")
    w_k2.metric("Overall Productivity (UPH)", "50.0 (158.5 Hrs)")
    w_k3.metric("Error Rate Across Shifts", "1.1%")
    w_k4.metric("Total Labor Cost", "4,438 AED")
    col_wh_v1, col_wh_v2 = st.columns(2)
    with col_wh_v1:
        render_image_safe("DASHBOARD10.png", "Dashboard Top View", fallback_path=GITHUB_WH_DASHBOARD10_URL)
    with col_wh_v2:
        render_image_safe("DASHBOARD11.png", "Dashboard Full Breakdown", fallback_path=GITHUB_WH_DASHBOARD11_URL)
    render_image_safe("ZONES.png", "Zones_&_Teams Tab", fallback_path=GITHUB_WH_ZONES_URL)
    render_cta_buttons("customizing or licensing the Warehouse & Dispatch Productivity Tracker")

# ==============================================================================
# 3B. SHIPMENT & DELIVERY SLA TRACKER (EXCEL BI)
# ==============================================================================
elif section == "Shipment & Delivery SLA Tracker (Excel BI)":
    render_section_header("Excel BI & SLA Governance", "Shipment & Delivery SLA Tracker Command Center", f"5-tab Excel workbook (`{SLA_TEMPLATE_FILENAME}`).")
    st.markdown(f"[Open Repository on GitHub]({GITHUB_SLA_REPO_URL}) • [View `{SLA_TEMPLATE_FILENAME}` on GitHub]({GITHUB_SLA_FILE_URL})")
    s_k1, s_k2, s_k3, s_k4 = st.columns(4)
    s_k1.metric("Total Shipments Logged", "16")
    s_k2.metric("On-Time Delivery (OTD %)", "62.5%")
    s_k3.metric("Delayed / At-Risk", "6 Shipments")
    s_k4.metric("Total Freight Spend", "241,350 AED")
    col_sl_v1, col_sl_v2 = st.columns(2)
    with col_sl_v1:
        render_image_safe("dashboard5.png", "Dashboard Top View", fallback_path=GITHUB_SLA_DASHBOARD5_URL)
    with col_sl_v2:
        render_image_safe("dashboard6.png", "Dashboard Bottom View", fallback_path=GITHUB_SLA_DASHBOARD6_URL)
    render_cta_buttons("customizing or licensing the Shipment & Delivery SLA Tracker Template")

# ==============================================================================
# 4. INVENTORY COMMAND CENTER (EXCEL BI)
# ==============================================================================
elif section == "Inventory Command Center (Excel BI)":
    render_section_header("Excel BI & Stock Control", "Supply Chain & Inventory Command Center", "5-tab Excel workbook for SKU & reorder control.")
    ic1, ic2, ic3, ic4 = st.columns(4)
    ic1.metric("Total Inventory Value", "$12,010.00")
    ic2.metric("Active SKUs Tracked", "8")
    ic3.metric("Reorder Alerts", "3 (37.5%)")
    ic4.metric("Out of Stock SKUs", "1 (12.5%)")
    col_ic_v1, col_ic_v2 = st.columns(2)
    with col_ic_v1:
        render_image_safe("dashboard1.png", "Dashboard Top View")
    with col_ic_v2:
        render_image_safe("dashboard2.png", "Dashboard Bottom View")
    render_image_safe("supplier.png", "Suppliers_&_Settings Tab")
    render_cta_buttons("customizing or licensing the Supply Chain & Inventory Command Center template")

# ==============================================================================
# 4B. UAE FLEET FUEL & NETZERO OPTIMIZER (P1) — INTERACTIVE CLIENT TEST LAB
# ==============================================================================
elif section == "UAE Fleet Fuel & NetZero Optimizer (P1)":
    render_section_header(
        "Corridor Decarbonization & Cost Modeling",
        "UAE Fleet Fuel & NetZero Carbon Cost Optimizer (Project 1)",
        "Two-notebook architecture (01_p1_fleet_netzero_plan_analyze.ipynb & 02_p1_fleet_netzero_construct_simulator.ipynb) across 113,097 logistics records and DEFRA 2026 conversion factors.",
    )
    st.markdown(f"[Open Repository on GitHub (`uae-fleet-netzero-optimizer`)]({GITHUB_FLEET_NETZERO_REPO_URL})")

    p1_k1, p1_k2, p1_k3, p1_k4 = st.columns(4)
    p1_k1.metric("Baseline Emissions", "8,346.42 t CO2e")
    p1_k2.metric("Baseline Diesel Spend", "9.37M AED")
    p1_k3.metric("S3 CO2e Cut", "-15.30%", delta="-1,276.80 t")
    p1_k4.metric("S3 Net Savings", "1.18M AED", delta="359.38K @ +10%")

    st.markdown("---")
    st.subheader("Interactive Corridor Filter & Client Stress-Test Simulator")
    c_sel = st.multiselect(
        "Select Corridors to Include in Pilot",
        options=P1_CORRIDORS_DF["Corridor"].tolist(),
        default=P1_CORRIDORS_DF["Corridor"].tolist(),
    )
    sim_df = P1_CORRIDORS_DF[P1_CORRIDORS_DF["Corridor"].isin(c_sel)].copy()
    if sim_df.empty:
        sim_df = P1_CORRIDORS_DF.copy()

    l1, l2, l3, l4 = st.columns(4)
    rigid_share = l1.slider("HGV -> Rigid Right-Sizing (%)", 0, 60, 50, 5)
    bio_share = l2.slider("Bio-Blend Adoption (%)", 0, 100, 100, 10)
    km_cut = l3.slider("Route Consolidation KM Cut (%)", 0, 20, 10, 1)
    bio_premium_pct = l4.slider("Bio-Blend Price Premium (%)", 0, 20, 10, 1)

    base_t = float(sim_df["Baseline_CO2e_t"].sum())
    base_aed = float(sim_df["Baseline_Diesel_AED"].sum())

    mode_factor = 1.0 - (rigid_share / 100.0) * (
        1.0 - DEFRA_2026["rigid_avg_kg_per_km"] / DEFRA_2026["hgv_avg_kg_per_km"]
    )
    bio_factor = 1.0 - (bio_share / 100.0) * (
        1.0 - DEFRA_2026["bio_blend_kg_per_t"] / DEFRA_2026["mineral_diesel_kg_per_t"]
    )
    km_factor = 1.0 - km_cut / 100.0

    opt_t = base_t * mode_factor * bio_factor * km_factor
    saved_t = base_t - opt_t
    cut_pct = (saved_t / base_t * 100.0) if base_t else 0.0

    diesel_opt_aed = base_aed * mode_factor * km_factor
    bio_uplift_aed = diesel_opt_aed * (bio_share / 100.0) * (bio_premium_pct / 100.0)
    net_saved_aed = (base_aed - diesel_opt_aed) - bio_uplift_aed

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Pilot Baseline CO2e", f"{base_t:,.2f} t")
    r2.metric("Simulated CO2e Cut", f"-{cut_pct:.2f}%", delta=f"-{saved_t:,.2f} t")
    r3.metric("Bio Price Uplift", f"{bio_uplift_aed:,.0f} AED")
    r4.metric("Net Savings vs. Base", f"{net_saved_aed:,.0f} AED")

    sim_df["Simulated_CO2e_t"] = (sim_df["Baseline_CO2e_t"] * mode_factor * bio_factor * km_factor).round(2)
    sim_df["CO2e_Saved_t"] = (sim_df["Baseline_CO2e_t"] - sim_df["Simulated_CO2e_t"]).round(2)
    st.dataframe(sim_df, use_container_width=True, hide_index=True)
    st.download_button(
        "Download Corridor Pilot Simulation (CSV)",
        data=sim_df.to_csv(index=False).encode("utf-8"),
        file_name="p1_corridor_pilot_simulation.csv",
        mime="text/csv",
    )

    st.markdown("---")
    st.subheader("Baseline Corridors & Priority Ranking (Notebook 1)")
    col_p1_b1, col_p1_b2 = st.columns(2)
    with col_p1_b1:
        render_image_safe("p1_corridor_baseline_co2e.png", "Corridor Baseline Emissions (t CO2e)", fallback_path=GITHUB_P1_BASELINE_CHART_URL)
    with col_p1_b2:
        render_image_safe("p1_priority_ranking.png", "Corridor Priority Ranking (Carbon 45% | Fuel 35% | Risk 20%)", fallback_path=GITHUB_P1_PRIORITY_CHART_URL)

    st.markdown("---")
    st.subheader("Scenario Charts (Notebook 2)")
    col_p1_s1, col_p1_s2 = st.columns(2)
    with col_p1_s1:
        render_image_safe("p1_scenario_emissions_co2e.png", "UAE Fleet Emissions by Scenario (DEFRA 2026)", fallback_path=GITHUB_P1_SCENARIO_CO2_URL)
    with col_p1_s2:
        render_image_safe("p1_scenario_diesel_savings_aed.png", "Estimated Diesel Cost Savings vs. Baseline (M AED)", fallback_path=GITHUB_P1_SCENARIO_AED_URL)

    st.markdown("---")
    render_cta_buttons("scoping a fleet NetZero corridor pilot under NG Advisory Co.")

# ==============================================================================
# 4C. WORKFORCE WELFARE & ATTRITION PREDICTION (P2)
# ==============================================================================
elif section == "Workforce Welfare & Attrition (P2)":
    render_section_header(
        "People Analytics & Retention Modeling",
        "Workforce Welfare & Attrition Prediction (Project 2)",
        "Baseline LogisticRegression pipeline (01_p2_workforce_welfare_plan_analyze.ipynb) with decision-threshold tuning and odds-ratio statistical drivers.",
    )
    st.markdown(f"[Open Repository on GitHub (`workforce-welfare-attrition-analysis`)]({GITHUB_P2_REPO_URL})")

    p2_k1, p2_k2, p2_k3, p2_k4 = st.columns(4)
    p2_k1.metric("Holdout ROC-AUC", "0.8102")
    p2_k2.metric("Holdout PR-AUC", "0.5927")
    p2_k3.metric("5-Fold CV ROC-AUC", "0.8311 ± 0.0219")
    p2_k4.metric("Recommended Cutoff", "t = 0.25")

    st.markdown("---")
    st.subheader("Interactive Decision Threshold Explorer (Holdout n = 294, 47 Actual Leavers)")
    selected_t = st.select_slider(
        "Decision Threshold (Default = 0.50 | Optimal F1 = 0.25)",
        options=P2_THRESH_DF["Threshold"].tolist(),
        value=0.25,
    )
    t_row = P2_THRESH_DF[P2_THRESH_DF["Threshold"] == selected_t].iloc[0]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Recall (Leavers Caught)", f"{t_row['Recall']:.3f}", f"{int(t_row['Caught'])} / 47 caught")
    m2.metric("Precision", f"{t_row['Precision']:.3f}")
    m3.metric("F1-Score", f"{t_row['F1']:.3f}")
    m4.metric("Missed Leavers", f"{int(t_row['Missed'])}", f"{int(t_row['Flagged'])} flagged")

    col_p2_v1, col_p2_v2 = st.columns([1.25, 1])
    with col_p2_v1:
        render_image_safe("threshold.png", "Leave (1) Metrics vs. Decision Threshold — Holdout Set")
    with col_p2_v2:
        st.dataframe(P2_THRESH_DF, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Statistically Significant Attrition Drivers (p < 0.05)")
    dir_filter = st.radio("Filter Drivers", ["All", "Risk", "Protective"], horizontal=True)
    drv_view = P2_DRIVERS_DF if dir_filter == "All" else P2_DRIVERS_DF[P2_DRIVERS_DF["Direction"] == dir_filter]
    st.dataframe(drv_view, use_container_width=True, hide_index=True)

    render_image_safe("output3.png", "Supporting Operational Safety Context — Top 8 OSHA Severe Injury Event Types (2015–2025)")

    st.markdown("---")
    st.markdown(
        """
**3-Point Workforce Welfare Action Plan**
1. **Cap & Monitor Chronic Overtime:** Flag repeated overtime paired with low `WorkLifeBalance` or `EnvironmentSatisfaction` for workload rebalancing and compensatory rest.
2. **Targeted Check-Ins for High-Risk Roles:** Run quarterly stay-interviews and fatigue reviews for **Sales Representatives**, **Laboratory Technicians**, and frequent travelers flagged above `t = 0.25`.
3. **Break Promotion Stagnation:** Establish clear progression milestones and internal mobility reviews for employees with rising `YearsSinceLastPromotion`.
        """
    )
    render_cta_buttons("deploying a workforce retention & welfare risk workflow")

# ==============================================================================
# 5. UAE 55-YEAR ECONOMIC TRAJECTORY
# ==============================================================================
elif section == "UAE 55-Year Economic Trajectory (1971–2026)":
    render_section_header(
        "Macroeconomic Modeling",
        "55 Years of Non-Linear Growth: UAE Economic Trajectory (1971–2026)",
        "Eid Al Etihad 55 macroeconomic modeling, CAGR benchmarking & innovation milestones | Python (pandas, numpy, scipy) & NG Advisory Co.",
    )

    gdp_df = pd.DataFrame(
        {
            "Phase": [
                "Phase 1: Union & Early Infrastructure",
                "Phase 2: Consolidation & Diversification",
                "Phase 3: Global Hub & Infrastructure Scaling",
                "Phase 4: Knowledge, Space & AI Pivot",
                "Phase 5: AI-Driven Year 55 Trajectory",
            ],
            "Start Year": [1971, 1980, 1990, 2008, 2020],
            "End Year": [1980, 1990, 2008, 2020, 2026],
            "Start GDP (USD B)": [1.2, 43.6, 50.0, 315.5, 349.5],
            "End GDP (USD B)": [43.6, 50.0, 315.5, 349.5, 575.0],
            "Interval CAGR (%)": [49.06, 1.38, 10.78, 0.85, 8.65],
            "Key Milestone": [
                "1971: 7 Emirates Unified (~USD 1.2B)",
                "1990: Regional & Trade Consolidation",
                "2000s: Infrastructure & Global Hub Scaling",
                "2017: World's First Minister of AI | 2021: Hope Mars Probe",
                "2026 (Year 55): ~USD 575B+ AI-Driven Economy",
            ],
        }
    )

    st.subheader("Interactive Phase & Horizon Slicers")
    s_col1, s_col2 = st.columns(2)
    selected_phases = s_col1.multiselect(
        "Filter Economic Phases",
        options=gdp_df["Phase"].tolist(),
        default=gdp_df["Phase"].tolist(),
    )
    year_range = s_col2.slider(
        "Select Year Window",
        min_value=1971,
        max_value=2026,
        value=(1971, 2026),
        step=1,
    )

    filtered_gdp_df = gdp_df[
        gdp_df["Phase"].isin(selected_phases)
        & (gdp_df["End Year"] >= year_range[0])
        & (gdp_df["Start Year"] <= year_range[1])
    ]

    if not filtered_gdp_df.empty:
        win_start_gdp = float(filtered_gdp_df["Start GDP (USD B)"].iloc[0])
        win_end_gdp = float(filtered_gdp_df["End GDP (USD B)"].iloc[-1])
        win_start_yr = int(filtered_gdp_df["Start Year"].iloc[0])
        win_end_yr = int(filtered_gdp_df["End Year"].iloc[-1])
        span_years = max(1, win_end_yr - win_start_yr)
        win_multiple = win_end_gdp / win_start_gdp
        win_cagr = ((win_end_gdp / win_start_gdp) ** (1.0 / span_years) - 1.0) * 100.0
    else:
        win_start_gdp, win_end_gdp = 1.2, 575.0
        win_multiple, win_cagr = 479.17, 11.88

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="metric-card"><div class="metric-label">Selected Nominal GDP</div><div class="metric-value">USD {win_end_gdp:,.1f}B</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="metric-card"><div class="metric-label">Selected Expansion Multiple</div><div class="metric-value">{win_multiple:,.1f}x</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="metric-card"><div class="metric-label">Selected Annualized CAGR</div><div class="metric-value">{win_cagr:.2f}%</div></div>', unsafe_allow_html=True)
    k4.markdown('<div class="metric-card"><div class="metric-label">55-Yr Full Benchmark (1971–2026)</div><div class="metric-value">479.2x | 11.88%</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Filtered Macroeconomic Phase Table")
    st.dataframe(filtered_gdp_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Project Visual Assets (300-DPI Chart & Executive Summary)")
    v_col1, v_col2 = st.columns(2)
    with v_col1:
        render_image_safe("55_UAE_Data_Story.png", "55 Years of Non-Linear Growth: UAE Economic Trajectory (1971–2026)", fallback_path=GITHUB_UAE55_CHART_URL)
    with v_col2:
        render_image_safe("UAE_55_Executive_Summary.png", "UAE 55-Year Economic Trajectory — Executive Summary", fallback_path=GITHUB_UAE55_SUMMARY_URL)

    st.markdown("---")
    st.markdown("### Why This Matters for Planning & CapEx")
    st.markdown(
        "* **Regime Shifts Beat Straight Lines:** Compounding rates shifted sharply across eras, so 3-year budgets built on a single historical average misprice risk.\n"
        "* **Capacity Sizing:** Use the window slicer to benchmark demand growth against regional port, real-estate, and energy expansion.\n"
        f"* **Sources & Code:** World Bank & UAE FCSC • [View `uae_55_economic_trajectory.ipynb` on GitHub]({GITHUB_UAE55_REPO_URL})"
    )

# ==============================================================================
# 6. DUBAI TRAFFIC & CORRIDOR RISK AI
# ==============================================================================
elif section == "Dubai Traffic & Corridor Risk AI":
    render_section_header(
        "Mobility & Geospatial ML",
        "Dubai Traffic Safety: Geospatial Hotspot & Severity Risk Intelligence",
        "Interactive Corridor Explorer & Threshold Simulator across 23,472 Cleaned Dubai Traffic Incidents | Smart Mobility & Emergency Dispatch Triage.",
    )

    tc1, tc2, tc3, tc4 = st.columns(4)
    tc1.markdown('<div class="metric-card"><div class="metric-label">Incidents Analyzed</div><div class="metric-value">23,472</div></div>', unsafe_allow_html=True)
    tc2.markdown('<div class="metric-card"><div class="metric-label">Cluster 2 Severe Rate</div><div class="metric-value">18.84%</div></div>', unsafe_allow_html=True)
    tc3.markdown('<div class="metric-card"><div class="metric-label">RF v2 ROC-AUC</div><div class="metric-value">0.6881</div></div>', unsafe_allow_html=True)
    tc4.markdown('<div class="metric-card"><div class="metric-label">Alert Reduction (0.55)</div><div class="metric-value">-52%</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Interactive Corridor & Temporal Risk Filter")

    traffic_zones_df = pd.DataFrame(
        {
            "Spatial Zone": [
                "Cluster 0 — Northern & Central Urban Core",
                "Cluster 1 — Southern & Western Metro Corridor",
                "Cluster 2 — Eastern Outlying / Hatta Highway Corridor",
            ],
            "Centroid Coordinates": [
                "~25.22°N, 55.35°E",
                "~25.06°N, 55.18°E",
                "~24.83°N, 55.92°E",
            ],
            "Corridor Profile": [
                "Deira, Bur Dubai, Downtown & adjacent interchanges",
                "Southwest arterial routes toward Dubai Marina & Jebel Ali",
                "High-speed inter-emirate corridor toward Hatta & southern Al Ain",
            ],
            "Severe Rate (%)": [5.97, 5.12, 18.84],
            "Relative vs. 5.74% Baseline": [
                "~1.04x (Baseline)",
                "~0.89x (Below Baseline)",
                "~3.28x (>3x Citywide)",
            ],
        }
    )

    f_col1, f_col2 = st.columns(2)
    selected_zone = f_col1.selectbox(
        "Filter by K-Means Spatial Zone (k = 3)",
        ["All Zones"] + traffic_zones_df["Spatial Zone"].tolist(),
    )
    selected_window = f_col2.selectbox(
        "Filter by Temporal Operational Window",
        [
            "All Hours (2019 UAE Dataset)",
            "Evening Rush Peak (18:00)",
            "Peak Weekly Day (Thursday)",
            "Overnight Low Volume (02:00–05:00)",
        ],
    )

    filtered_zones_df = (
        traffic_zones_df
        if selected_zone == "All Zones"
        else traffic_zones_df[traffic_zones_df["Spatial Zone"] == selected_zone]
    )
    st.dataframe(filtered_zones_df, use_container_width=True, hide_index=True)

    window_notes = {
        "All Hours (2019 UAE Dataset)": "Full dataset spans **23,472** cleaned records with a **5.74%** citywide severe incident baseline.",
        "Evening Rush Peak (18:00)": "Incident volume rises through afternoon traffic and peaks at **18:00** during evening commute congestion.",
        "Peak Weekly Day (Thursday)": "**Thursday** logs the highest weekly incident count ahead of the weekend, while **Friday** sees the lowest.",
        "Overnight Low Volume (02:00–05:00)": "Overnight hours (**02:00–05:00**) record the lowest overall incident frequency across the network.",
    }
    st.info(window_notes[selected_window])

    st.markdown("---")
    st.subheader("Interactive Dispatch Alert Threshold Simulator (RF v2)")
    sim_threshold = st.slider(
        "Probability Decision Threshold (Tuned Operating Point = 0.55)",
        min_value=0.50,
        max_value=0.65,
        value=0.55,
        step=0.01,
    )

    if abs(sim_threshold - 0.55) < 1e-6:
        est_alerts = 1172
        est_recall = "43.87%"
        est_f1 = "0.1638"
    else:
        est_alerts = max(420, int(round(2443 - ((sim_threshold - 0.50) / 0.05) * (2443 - 1172))))
        est_recall = "~43.87% (Calibrated at 0.55)" if sim_threshold < 0.55 else "Lower recall (stricter filter)"
        est_f1 = "0.1638 (Peak tuned F1 at 0.55)" if sim_threshold > 0.50 else "0.1323 (Baseline)"

    m1, m2, m3 = st.columns(3)
    m1.metric("Flagged Severe Alerts (Test Split)", f"{est_alerts:,}")
    m2.metric("Severe Recall Benchmark", est_recall)
    m3.metric("Severe F1 Benchmark", est_f1)

    st.markdown("---")
    st.subheader("Executive Summary Visual (GitHub Asset)")
    render_image_safe(
        "Dubai_Traffic_Incident_Executive_Summary.jpeg",
        "Dubai Traffic Safety Executive Summary — Hotspot Clusters & Hourly Demand",
        fallback_path=GITHUB_TRAFFIC_SUMMARY_URL,
    )

    st.markdown("---")
    st.markdown("### How Managers Use This in Operations")
    st.markdown(
        "* **Pre-Positioning Over Blanket Alerts:** Route extra recovery units toward outer high-speed links before raising citywide sirens—keeping dispatcher fatigue down.\n"
        "* **Shift & Contract Reviews:** Separate urban fender-benders from highway severity spikes when negotiating carrier SLAs and insurance deductibles.\n"
        "* **Trade-Off Tuning:** Use the `0.55` operating point when staffing is tight, and lower it only for hazmat or time-critical corridors.\n"
        f"* **Reproducibility:** [Inspect notebook & feature logic on GitHub]({GITHUB_TRAFFIC_REPO_URL})"
    )

# ==============================================================================
# 7. UAE NETZERO FREIGHT AI (MARITIME)
# ==============================================================================
elif section == "UAE NetZero Freight AI (Maritime)":
    render_section_header(
        "Maritime & Carbon AI",
        "UAE NetZero Freight: Maritime Decarbonization & Supply Chain AI",
        "Multi-Source Machine Learning & Generative AI Engine across 15 UAE Ports (43,020 Port-Day Records) | Aligned with UAE Net Zero 2050 & Federal Decree-Law No. 11/2023.",
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown('<div class="metric-card"><div class="metric-label">Projected Annual Fuel ROI</div><div class="metric-value">AED 6.49M</div></div>', unsafe_allow_html=True)
    c2.markdown('<div class="metric-card"><div class="metric-label">Annual CO₂ Abated</div><div class="metric-value">9,287 Tons</div></div>', unsafe_allow_html=True)
    c3.markdown('<div class="metric-card"><div class="metric-label">Surge Alert Accuracy</div><div class="metric-value">81.1%</div></div>', unsafe_allow_html=True)
    c4.markdown('<div class="metric-card"><div class="metric-label">National Forecast MAE</div><div class="metric-value">24,522 Tons</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Executive Summary Visual (GitHub Asset)")
    render_image_safe(
        "UAE_NetZero_Executive_Summary_Report.jpg",
        "UAE NetZero Freight Executive Summary — Port Congestion & Scope 3 Carbon Intelligence",
        fallback_path=GITHUB_NETZERO_SUMMARY_URL,
    )

    st.markdown("---")
    st.subheader("Interactive UAE Port Decarbonization Simulator")
    sim_col1, sim_col2 = st.columns(2)
    jit_reduction_pct = sim_col1.slider("AI Just-in-Time Anchorage Idling Reduction (%)", 5, 35, 15, 1)
    fuel_price_aed = sim_col2.number_input("Marine VLSFO Fuel Price (AED / Metric Ton)", 1500, 3500, 2200, 50)

    sim_co2_annual = (1190.67 * (jit_reduction_pct / 100.0)) * 52
    sim_fuel_annual = sim_co2_annual / 3.15
    sim_aed_annual = sim_fuel_annual * fuel_price_aed

    res1, res2, res3 = st.columns(3)
    res1.metric("Simulated Annual CO₂ Reduced", f"{sim_co2_annual:,.0f} Metric Tons")
    res2.metric("Simulated Marine Fuel Saved", f"{sim_fuel_annual:,.0f} Metric Tons")
    res3.metric("Simulated Annual Savings (AED)", f"AED {sim_aed_annual:,.0f}")

    st.markdown("---")
    st.subheader("Top UAE Maritime Carbon & Throughput Hotspots (7-Day Horizon)")
    port_df = pd.DataFrame(
        {
            "UAE Port": ["Port of Fujairah", "Jebel Ali (Dubai)", "Khalifa Port (Abu Dhabi)", "Khor Fakkan", "Sharjah"],
            "Primary Traffic Profile": ["Energy Tankers & Bunkering", "Container Mega-Hub", "Industrial & Container", "Transshipment Container", "General Cargo & Regional"],
            "Predicted Daily Tonnage": ["216,053 tons/day", "59,012 tons/day", "28,450 tons/day", "24,180 tons/day", "15,920 tons/day"],
            "7-Day CO₂ Saved (15% JIT)": ["55.9 tons", "43.7 tons", "14.2 tons", "13.9 tons", "9.4 tons"],
        }
    )
    st.dataframe(port_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Commercial & Scope 3 Takeaways")
    st.markdown(
        "* **Bunkering First:** Small arrival-window adjustments at high-volume hubs move fuel spend far faster than uniform fleet mandates.\n"
        "* **Audit-Ready Reporting:** Pairs chronological tonnage forecasts with surge flags so sustainability teams can defend Scope 3 estimates.\n"
        "* **Pilot Scope:** Start with berth-slot alerts on two recurring lanes before rolling out across charterers.\n"
        f"* **Repository:** [View pipeline & notebook on GitHub]({GITHUB_NETZERO_REPO_URL})"
    )

# ==============================================================================
# 8. DATA PRODUCTS & RISK SIMULATION (WITH LIVE ARCHITECTURE & CSV CONTRACT TEST)
# ==============================================================================
elif section == "Data Products & Risk Simulation":
    render_section_header(
        "Multi-Modal Freight Risk, Lead-Time & Anomaly Engine",
        "NG Advisory Co. — Data Architecture Lab & Risk Simulator",
        "Test pipeline lineage, run automated data-contract & leakage audits on your own CSV, and simulate pre-transit freight disruption risk.",
    )

    st.markdown(f"**Source Notebook:** `{FREIGHT_NOTEBOOK_FILENAME}` • [View Notebook on GitHub]({GITHUB_FREIGHT_NOTEBOOK_URL})")

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown('<div class="metric-card"><div class="metric-label">Shipments & Baseline Rate</div><div class="metric-value">5,000 | 61.26%</div></div>', unsafe_allow_html=True)
    k2.markdown('<div class="metric-card"><div class="metric-label">RF (Depth=18, Leaf=3)</div><div class="metric-value">1.16d MAE | 0.9953 R²</div></div>', unsafe_allow_html=True)
    k3.markdown('<div class="metric-card"><div class="metric-label">IsolationForest (c=0.08)</div><div class="metric-value">400 Anomalies (P1: 1,776)</div></div>', unsafe_allow_html=True)
    k4.markdown('<div class="metric-card"><div class="metric-label">Out-of-Time XGBoost</div><div class="metric-value">0.8041 AUC | 0.8840 PR</div></div>', unsafe_allow_html=True)

    scored_df, queue_df, memo_text, bench_data = load_freight_risk_artifacts()
    reg_pipe, clf_pipe, freight_cols = fit_freight_what_if_models()

    sim_tab1, sim_tab2, sim_tab3, sim_tab4 = st.tabs([
        "Data Contract & CSV Tester",
        "What-If Scenario Simulator",
        "Model & Econometric Benchmarks",
        "Architecture Lineage & Tiers",
    ])

    with sim_tab1:
        st.subheader("Live Data Architecture & Leakage Audit (Test With Your CSV)")
        uploaded_csv = st.file_uploader("Upload a client CSV (Logistics, Healthcare, Retail, Energy, Real Estate, or Gas)", type=["csv"])
        strict_leak = st.checkbox("Enforce Pre-Transit ML Leakage Guard", value=True)

        if uploaded_csv is not None:
            test_df = pd.read_csv(uploaded_csv)
            source_label = uploaded_csv.name
        elif FREIGHT_DATA_PATH.exists():
            test_df = pd.read_csv(FREIGHT_DATA_PATH)
            source_label = f"{FREIGHT_DATA_PATH.name} (Sample)"
        else:
            test_df = P1_CORRIDORS_DF.copy()
            source_label = "P1_CORRIDORS_DF (Built-in Fallback)"

        audit_df = run_data_contract_audit(test_df, strict_leakage_check=strict_leak)
        st.caption(f"Auditing source: **{source_label}**")
        st.dataframe(audit_df, use_container_width=True, hide_index=True)

        buf = io.StringIO()
        audit_df.to_csv(buf, index=False)
        st.download_button("Download Audit Report (CSV)", buf.getvalue(), file_name="data_contract_audit.csv", mime="text/csv")

    with sim_tab2:
        st.subheader("Interactive What-If Scenario Simulator")
        if not SKLEARN_AVAILABLE:
            st.warning("`scikit-learn` is not installed in this environment.")
        elif reg_pipe is None or clf_pipe is None:
            st.warning("`global_supply_chain_risk_2026.csv` was not found in the current working directory.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                w_mode = st.selectbox("Transport Mode", ["Sea", "Air", "Rail", "Road"], key="fr_mode")
                w_weather = st.selectbox("Weather Condition", ["Clear", "Rain", "Fog", "Storm", "Hurricane"], key="fr_weather")
                w_cat = st.text_input("Product Category", value="Industrial Equipment", key="fr_cat")
            with c2:
                w_origin = st.text_input("Origin Port", value="Jebel Ali", key="fr_origin")
                w_dest = st.text_input("Destination Port", value="Rotterdam", key="fr_dest")
                w_dist = st.number_input("Distance (km)", min_value=50.0, max_value=25000.0, value=6500.0, step=100.0, key="fr_dist")
            with c3:
                w_wt = st.number_input("Weight (MT)", min_value=0.1, max_value=500.0, value=25.0, step=1.0, key="fr_wt")
                w_fuel = st.slider("Fuel Price Index", 50.0, 200.0, 115.0, 1.0, key="fr_fuel")
                w_geo = st.slider("Geopolitical Risk Score", 0.0, 10.0, 6.0, 0.1, key="fr_geo")
                w_rel = st.slider("Carrier Reliability Score", 0.1, 1.0, 0.75, 0.01, key="fr_rel")
                w_thresh = st.slider("Disruption Threshold", 0.35, 0.60, 0.40, 0.05, key="fr_thresh")

            row_df = pd.DataFrame([{
                "Date": "2025-11-15",
                "Origin_Port": w_origin,
                "Destination_Port": w_dest,
                "Transport_Mode": w_mode,
                "Product_Category": w_cat,
                "Distance_km": w_dist,
                "Weight_MT": w_wt,
                "Fuel_Price_Index": w_fuel,
                "Geopolitical_Risk_Score": w_geo,
                "Weather_Condition": w_weather,
                "Carrier_Reliability_Score": w_rel,
            }])
            feat_row = engineer_freight_pre_transit_features(row_df)
            for col in freight_cols:
                if col not in feat_row.columns:
                    feat_row[col] = np.nan

            est_lead = float(reg_pipe.predict(feat_row[freight_cols])[0])
            est_prob = float(clf_pipe.predict_proba(feat_row[freight_cols])[0, 1])
            p75_cut = (
                float(scored_df["pred_lead_time_days"].quantile(0.75))
                if (not scored_df.empty and "pred_lead_time_days" in scored_df.columns)
                else 21.07
            )
            est_tier = (
                "High-Risk Escalation (P1)"
                if (est_prob >= w_thresh and est_lead >= p75_cut)
                else ("Watchlist (P2)" if (est_prob >= w_thresh or est_lead >= p75_cut) else "Normal (P3)")
            )
            m1, m2, m3 = st.columns(3)
            m1.metric("Forecast Lead Time", f"{est_lead:.2f} days")
            m2.metric("Disruption Probability", f"{est_prob:.1%}")
            m3.metric("Escalation Tier", est_tier)

    with sim_tab3:
        rf_bench_df = pd.DataFrame(
            {
                "Model Variant": ["RF Baseline", "RF Leaf=3", "RF Leaf=5", "RF Depth=18, Leaf=3"],
                "Test MAE": [1.1584, 1.1604, 1.2325, 1.1600],
                "Test RMSE": [2.1694, 2.1701, 2.3313, 2.1696],
                "Test R²": [0.9953, 0.9953, 0.9946, 0.9953],
            }
        )
        st.dataframe(rf_bench_df, use_container_width=True, hide_index=True)
        if bench_data:
            st.json(bench_data)
        if memo_text:
            st.markdown(memo_text)

    with sim_tab4:
        st.code(
            """
[Raw Operational Feeds] -> [Bronze: Contract & Leakage Gate] -> [Silver: Feature Store (DEFRA 2026 / Pre-Transit)] -> [Gold: RF / XGBoost / IsolationForest] -> [Executive Decision Views & CSV/Brief Exports]
            """,
            language="text",
        )
        tier_summary_df = pd.DataFrame(
            {
                "Escalation Tier": ["High-Risk Escalation (P1)", "Watchlist (P2)", "Normal (P3)"],
                "Shipments": ["1,776 (35.52%)", "949 (18.98%)", "2,275 (45.50%)"],
                "Mean Pred Disruption Prob": ["0.8991", "0.4865", "0.2837"],
                "Actual Disruption Rate": ["0.9285", "0.5901", "0.3754"],
            }
        )
        st.dataframe(tier_summary_df, use_container_width=True, hide_index=True)
        if not queue_df.empty:
            st.dataframe(queue_df.head(100), use_container_width=True, hide_index=True)

    render_cta_buttons("building a custom risk simulation or KPI tracker")

# ==============================================================================
# 9. PRODUCTS & MARKETPLACE
# ==============================================================================
elif section == "Products & Marketplace":
    render_section_header(
        "NG Advisory Co. | Digital Products",
        "Practical tools for better operational decisions",
        "Browse ready-to-use analytics workbooks and request tailored intelligence systems. Product prices are indicative starting prices; final scope is confirmed before payment."
    )

    st.markdown(
        """
        <div class="cred-card">
          <div class="cred-eyebrow">Operational Intelligence Marketplace</div>
          <div class="hero-title" style="font-size:1.9rem;">Start with a clear view of performance. Scale into smarter decisions.</div>
          <div class="hero-subtitle">Templates for teams that need better visibility today, and tailored analytics for businesses ready to improve their operating model.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    product_catalog = [
        {
            "name": "Shipment & Delivery SLA Tracker",
            "category": "Excel BI Template",
            "price": "AED 149–299",
            "problem": "Late deliveries and unclear carrier performance make service levels difficult to manage.",
            "deliverables": "Shipment register, delivery status tracking, SLA and on-time performance views, and exception review.",
            "buyer": "Freight forwarders, distributors, retailers and delivery teams.",
            "repo": GITHUB_SLA_REPO_URL,
            "cta": "Request the shipment tracker",
        },
        {
            "name": "Warehouse & Dispatch Productivity Tracker",
            "category": "Excel BI Template",
            "price": "AED 199–399",
            "problem": "Warehouse teams lack a consistent view of throughput, labor productivity and dispatch bottlenecks.",
            "deliverables": "Productivity tracking, shift and zone analysis, dispatch indicators and management views.",
            "buyer": "Warehouses, 3PL providers and distribution centres.",
            "repo": GITHUB_WH_REPO_URL,
            "cta": "Request the warehouse tracker",
        },
        {
            "name": "Inventory Command Center",
            "category": "Excel BI / Custom Analytics",
            "price": "AED 199–499",
            "problem": "Excess stock, stockouts and weak reorder visibility tie up working capital.",
            "deliverables": "Inventory health indicators, stock movement review, reorder analysis and tailored KPI views.",
            "buyer": "Wholesalers, retailers, healthcare suppliers and manufacturers.",
            "repo": "https://github.com/gumaadolfda-blip/supply-chain-inventory-command-center",
            "cta": "Request an inventory demo",
        },
        {
            "name": "Fleet Fuel & NetZero Optimizer",
            "category": "Custom Analytics Engagement",
            "price": "From AED 3,000",
            "problem": "Fleet operators need a clearer view of fuel cost, corridor performance and emissions scenarios.",
            "deliverables": "Fleet and corridor baseline, scenario analysis, fuel and emissions indicators, and recommendations.",
            "buyer": "Fleet operators, logistics providers and industrial transport teams.",
            "repo": GITHUB_FLEET_NETZERO_REPO_URL,
            "cta": "Discuss fleet optimization",
        },
        {
            "name": "Workforce Welfare & Attrition Analytics",
            "category": "Predictive Analytics Engagement",
            "price": "From AED 2,500",
            "problem": "People teams need responsible ways to understand workforce patterns and retention risks.",
            "deliverables": "Aggregated workforce analysis, model assessment, risk-driver review and practical intervention options.",
            "buyer": "HR, operations and workforce planning teams.",
            "repo": GITHUB_P2_REPO_URL,
            "cta": "Discuss workforce analytics",
        },
        {
            "name": "Freight Risk & Lead-Time Intelligence",
            "category": "Custom Predictive Analytics",
            "price": "From AED 3,500",
            "problem": "Supply chain teams struggle to spot disruption signals and anticipate lead-time variability.",
            "deliverables": "Data quality review, pre-transit feature design, scenario analysis and risk decision views.",
            "buyer": "Importers, freight forwarders and supply chain teams.",
            "repo": GITHUB_APP_REPO_URL,
            "cta": "Request a freight risk demo",
        },
    ]

    st.markdown("### Explore products and solutions")
    category_filter = st.selectbox(
        "Filter by offer type",
        ["All offers", "Excel BI Template", "Custom Analytics Engagement", "Predictive Analytics Engagement", "Custom Predictive Analytics"],
        key="marketplace_category_filter",
    )
    visible_products = [
        item for item in product_catalog
        if category_filter == "All offers" or item["category"] == category_filter
    ]
    for start in range(0, len(visible_products), 2):
        row = st.columns(2)
        for col, item in zip(row, visible_products[start:start + 2]):
            with col:
                with st.container(border=True):
                    st.markdown(f"#### {item['name']}")
                    st.caption(f"{item['category']} • {item['price']}")
                    st.write(item["problem"])
                    with st.expander("What is included"):
                        st.write(item["deliverables"])
                        st.caption(f"Ideal customers: {item['buyer']}")
                    st.link_button("View project / product proof", item["repo"], use_container_width=True)
                    if st.button(item["cta"], key=f"market_{item['name']}", use_container_width=True, type="primary"):
                        st.session_state["marketplace_selected_product"] = item["name"]

    selected_product = st.session_state.get("marketplace_selected_product", "")
    st.markdown("---")
    st.markdown("### Request a product, demo or tailored quotation")
    st.write("Tell us what you need. This form prepares an enquiry for you to send; it does not collect payment or store your details.")
    with st.form("marketplace_enquiry_form", clear_on_submit=False):
        buyer_name = st.text_input("Your name", key="market_buyer_name")
        buyer_email = st.text_input("Business email", key="market_buyer_email")
        buyer_company = st.text_input("Company", key="market_buyer_company")
        product_options = [item["name"] for item in product_catalog]
        default_index = product_options.index(selected_product) if selected_product in product_options else 0
        buyer_product = st.selectbox("Product or service", product_options, index=default_index, key="market_buyer_product")
        buyer_need = st.selectbox("What would you like?", ["Purchase a ready-made template", "Request a live demonstration", "Customize a product for my business", "Discuss a consulting project", "Ask about monthly support"])
        buyer_message = st.text_area("Business problem or requirements", max_chars=1500, placeholder="Describe the problem you want to solve. Do not include confidential or personal data.")
        buyer_consent = st.checkbox("I agree that NG Advisory Co. may use these details to respond to my enquiry.")
        buyer_submit = st.form_submit_button("Prepare product enquiry", type="primary", use_container_width=True)

    if buyer_submit:
        if not buyer_name.strip() or "@" not in buyer_email or not buyer_message.strip():
            st.error("Please enter your name, a valid business email and a short description.")
        elif not buyer_consent:
            st.error("Please confirm consent before preparing your enquiry.")
        else:
            enquiry = (
                "Hello NG Advisory Co.,\n\nI am interested in: " + buyer_product + "\n"
                + "Request type: " + buyer_need + "\n"
                + "Name: " + buyer_name.strip() + "\n"
                + "Email: " + buyer_email.strip() + "\n"
                + "Company: " + (buyer_company.strip() or "Not provided") + "\n\n"
                + "Requirements: " + buyer_message.strip()
            )
            st.success("Your enquiry is ready. Choose how to send it below.")
            st.link_button("Send by email", make_mailto_url("NG Advisory Co. — Product Enquiry", enquiry), use_container_width=True)
            st.link_button("Continue on WhatsApp", make_whatsapp_url(enquiry), use_container_width=True)

    st.info("Payments and instant downloads are not enabled yet. Do not treat the indicative prices above as checkout prices. Confirm product version, license, deliverables and final quotation directly with NG Advisory Co.")
    render_cta_buttons("a digital product, tailored analytics solution, or product demonstration")


# ==============================================================================
# 10. CLIENT PORTAL & FEEDBACK
# ==============================================================================
elif section == "Client Portal & Feedback":
    render_section_header(
        "Resources & Feedback",
        "NG Advisory Co. | Resource Centre",
        "Explore practical operations resources, request a tailored tool, or share feedback on the portfolio.",
    )

    # Public resources are available without creating an account. Private client workspaces
    # should only be enabled after a real authentication and storage provider is configured.
    st.info(
        "Public resource library: no account is required. A secure, private client workspace "
        "is planned for a later release; please do not submit confidential business data here."
    )

    res_tab1, res_tab2, res_tab3, res_tab4 = st.tabs([
        "Resource Library",
        "Request a Custom Resource",
        "Feedback",
        "Contact & Client Access",
    ])

    with res_tab1:
        st.markdown("### Practical tools for better operational decisions")
        st.caption("Browse sample resources and portfolio workbooks. Some files open in the public GitHub repositories.")

        resource_cols = st.columns(2)
        with resource_cols[0]:
            st.markdown("#### Warehouse & Dispatch Productivity")
            st.write("Track throughput, labor productivity, dispatch performance and operational bottlenecks.")
            st.caption(f"Workbook: {WH_TEMPLATE_FILENAME}")
            st.link_button("View warehouse workbook on GitHub", GITHUB_WH_FILE_URL, use_container_width=True)
        with resource_cols[1]:
            st.markdown("#### Shipment & Delivery SLA Tracker")
            st.write("Monitor on-time delivery, SLA exceptions, late orders and service performance.")
            st.caption(f"Workbook: {SLA_TEMPLATE_FILENAME}")
            st.link_button("View shipment SLA workbook on GitHub", GITHUB_SLA_FILE_URL, use_container_width=True)

        resource_cols2 = st.columns(2)
        with resource_cols2[0]:
            st.markdown("#### UAE Fleet Fuel & NetZero Optimizer")
            st.write("Explore fleet fuel performance, emissions indicators and operational scenarios.")
            st.link_button("Explore fleet & NetZero project", GITHUB_NETZERO_REPO_URL, use_container_width=True)
        with resource_cols2[1]:
            st.markdown("#### Workforce Welfare & Attrition Analytics")
            st.write("See how workforce indicators can support earlier retention and wellbeing interventions.")
            st.link_button("Explore workforce analytics repository", GITHUB_P2_REPO_URL, use_container_width=True)

        st.markdown("---")
        st.markdown("#### Free download: Logistics Operations Health Check")
        st.write("A starter checklist for reviewing inventory, warehouse execution, delivery reliability and reporting discipline.")
        checklist = pd.DataFrame([
            {"Area": "Inventory", "Check": "Inventory accuracy is measured", "Suggested KPI": "Inventory accuracy %", "Review cadence": "Weekly"},
            {"Area": "Inventory", "Check": "Slow-moving and obsolete stock is reviewed", "Suggested KPI": "Aged inventory value", "Review cadence": "Monthly"},
            {"Area": "Warehouse", "Check": "Orders picked per labor hour are tracked", "Suggested KPI": "Picks per labor hour", "Review cadence": "Daily"},
            {"Area": "Warehouse", "Check": "Dispatch cut-off adherence is measured", "Suggested KPI": "Dispatch adherence %", "Review cadence": "Daily"},
            {"Area": "Delivery", "Check": "On-time delivery is reviewed by route or carrier", "Suggested KPI": "On-time delivery %", "Review cadence": "Weekly"},
            {"Area": "Delivery", "Check": "Late deliveries have a recorded reason", "Suggested KPI": "Late delivery reason coverage %", "Review cadence": "Weekly"},
            {"Area": "Management", "Check": "Each KPI has an owner and action threshold", "Suggested KPI": "KPI ownership coverage %", "Review cadence": "Monthly"},
        ])
        st.download_button(
            "Download free operations health-check (CSV)",
            data=checklist.to_csv(index=False).encode("utf-8-sig"),
            file_name="NG_Advisory_Operations_Health_Check.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.caption("The checklist is an illustrative starting point. Adapt KPI definitions and targets to your operation.")

    with res_tab2:
        st.markdown("### Request a resource or tailored demonstration")
        st.write("Tell us what operational decision you are trying to improve. We will use this information to scope a suitable next step.")
        with st.form("resource_request_form", clear_on_submit=False):
            req_name = st.text_input("Your name")
            req_email = st.text_input("Business email")
            req_company = st.text_input("Company (optional)")
            req_area = st.selectbox(
                "Area of interest",
                ["Inventory & warehouse", "Shipment & delivery SLA", "Fleet & fuel optimization", "Workforce analytics", "Freight risk & forecasting", "Executive KPI dashboard", "Applied analytics training", "Other"],
            )
            req_type = st.selectbox("What would help most?", ["A product demonstration", "A ready-made template", "A custom analytics project", "A short discovery call", "Training or coaching"])
            req_problem = st.text_area("What problem are you trying to solve?", placeholder="Describe the business problem at a high level. Do not include confidential data.", max_chars=1200)
            req_timing = st.selectbox("Expected timing", ["Exploring options", "Within 30 days", "Within 1–3 months", "More than 3 months"])
            req_consent = st.checkbox("I agree that NG Advisory Co. may use these details to respond to this enquiry.")
            request_submitted = st.form_submit_button("Prepare my enquiry", type="primary", use_container_width=True)

        if request_submitted:
            if not req_name.strip() or not req_email.strip() or "@" not in req_email or not req_problem.strip():
                st.error("Please provide your name, a valid email address and a short description of the problem.")
            elif not req_consent:
                st.error("Please confirm consent before preparing your enquiry.")
            else:
                request_body = (
                    f"Hello NG Advisory Co.,\n\nI would like to discuss a potential engagement.\n\n"
                    f"Name: {req_name.strip()}\nEmail: {req_email.strip()}\nCompany: {req_company.strip() or 'Not provided'}\n"
                    f"Area: {req_area}\nRequested next step: {req_type}\nTiming: {req_timing}\n\n"
                    f"Business problem: {req_problem.strip()}\n\nPlease contact me to discuss the next steps."
                )
                st.success("Your enquiry is ready. Choose email or WhatsApp below to send it; this demo does not store or transmit the form automatically.")
                st.link_button("Open prepared email", make_mailto_url("NG Advisory Co. — Project Enquiry", request_body), use_container_width=True)
                st.link_button("Continue via WhatsApp", make_whatsapp_url(request_body), use_container_width=True)

    with res_tab3:
        st.markdown("### Help us improve the resource library")
        st.write("Share feedback about the website, a demonstration or a resource. Feedback is not published as a testimonial automatically.")
        with st.form("resource_feedback_form", clear_on_submit=False):
            feedback_name = st.text_input("Name (optional)")
            feedback_topic = st.selectbox("What is your feedback about?", ["Website experience", "A dashboard or template", "A project demonstration", "Training or coaching", "Other"])
            feedback_rating = st.select_slider("How useful was it?", options=["Not useful", "Slightly useful", "Useful", "Very useful", "Excellent"])
            feedback_text = st.text_area("Your feedback", max_chars=1500, placeholder="What worked well? What should be clearer or improved?")
            feedback_permission = st.checkbox("I am happy for NG Advisory Co. to contact me about this feedback (optional).")
            feedback_submitted = st.form_submit_button("Prepare feedback", use_container_width=True)
        if feedback_submitted:
            if not feedback_text.strip():
                st.error("Please add a short comment before preparing feedback.")
            else:
                feedback_body = (
                    f"Feedback for NG Advisory Co.\n\nName: {feedback_name.strip() or 'Not provided'}\n"
                    f"Topic: {feedback_topic}\nUsefulness: {feedback_rating}\n"
                    f"Permission to follow up: {'Yes' if feedback_permission else 'No'}\n\n"
                    f"Comments: {feedback_text.strip()}"
                )
                st.success("Thank you. Your feedback is ready to send. It will not appear publicly unless separately approved and authorized.")
                st.link_button("Send feedback by email", make_mailto_url("NG Advisory Co. — Website Feedback", feedback_body), use_container_width=True)

    with res_tab4:
        st.markdown("### Direct contact")
        contact_a, contact_b = st.columns(2)
        with contact_a:
            st.markdown(f"**{CONTACT_NAME}**  \n{CONTACT_ROLE}")
            st.write(f"Email: {CONTACT_EMAIL}")
            st.write(f"Phone / WhatsApp: {CONTACT_PHONE_DISPLAY}")
            st.link_button("Connect on LinkedIn", LINKEDIN_URL, use_container_width=True)
        with contact_b:
            st.markdown("#### Private client workspace")
            st.write("A secure client workspace for private deliverables, project updates and shared documents is planned. This public resource centre does not provide account login or private file storage yet.")
            st.caption("Do not send passwords, personal identity documents, payment details or confidential operational datasets through this page.")
            st.link_button("Discuss a client workspace", make_mailto_url("NG Advisory Co. — Client Workspace Enquiry", "Hello, I would like to discuss secure access to project deliverables."), use_container_width=True)
        st.markdown("---")
        render_cta_buttons("a project discovery call, analytics demonstration, or resource request")

# ==============================================================================
# 10. ADVISORY FRAMEWORK & CONTACT
# ==============================================================================
elif section == "Advisory Framework & Contact":
    render_section_header("Methodology & Contact", "Practical Systems & Analytical Control", "Bronze/Silver/Gold data contracts, pre-transit leakage guards, and executive ROI simulation.")
    render_global_commercial_map(key_prefix="contact_map")
    st.markdown("---")
    st.markdown(
        f"""
- **Data Contracts First:** Schema, null-rate, uniqueness, domain-bound, and leakage gates run before training or reporting.
- **Decision-Grade Outputs:** Every model maps to an operating threshold, SLA tier, or exportable CSV/scope brief.
- **Direct Contact:** {CONTACT_NAME} • `{CONTACT_EMAIL}` • `{CONTACT_PHONE_DISPLAY}` • [LinkedIn]({LINKEDIN_URL})
        """
    )
    render_cta_buttons("a new project, template, or 1-on-1 coaching session")

# --- FOOTER ---
st.markdown("---")
st.markdown(
    f"<div style='text-align: center; color: #6b7280; font-size: 0.85rem;'>© 2026 NG Advisory Co. | {CONTACT_NAME} | Al Hail Industrial, Fujairah, UAE | {CONTACT_PHONE_DISPLAY} | {CONTACT_EMAIL}</div>",
    unsafe_allow_html=True,
)
