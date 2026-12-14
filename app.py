import json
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

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="NG Advisory Co. | Guma Adolf",
    page_icon="NG2.jpg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CORPORATE DARK SAAS STYLING ---
st.markdown(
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
    """,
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
GITHUB_SLA_STARTHERE7_URL = f"{GITHUB_SLA_RAW_BASE}/starthere7.png"
GITHUB_SLA_SETTING4_URL = f"{GITHUB_SLA_RAW_BASE}/setting4.png"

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

GITHUB_APP_REPO_URL = "https://github.com/gumaadolfda-blip/ng-advisory-co"
FREIGHT_NOTEBOOK_FILENAME = "multi_modal_freight_risk_lead_time_anomaly_engine.ipynb"
GITHUB_FREIGHT_NOTEBOOK_URL = f"{GITHUB_APP_REPO_URL}/blob/main/{quote(FREIGHT_NOTEBOOK_FILENAME)}"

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
    wa_msg = (
        f"Hello Guma, I visited NG Advisory Co. and would like to discuss {default_topic}."
    )
    mail_body = (
        f"Hi Guma,\n\nI reviewed your portfolio at NG Advisory Co. and would like to connect regarding {default_topic}.\n\nBest regards,"
    )
    st.markdown(
        f"""
        <div>
            <a class="cta-link" href="{make_whatsapp_url(wa_msg)}" target="_blank">Message on WhatsApp</a>
            <a class="cta-secondary" href="{make_mailto_url(f'NG Advisory Co. Inquiry: {default_topic.title()}', mail_body)}">Send Email Inquiry</a>
            <a class="cta-secondary" href="{LINKEDIN_URL}" target="_blank">Connect on LinkedIn</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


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

    # Strictly exclude Lead_Time_Days and post-outcome fields from disruption classification features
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
    st.session_state.reviews_list = [
        {
            "name": "Supply Chain Director, Global Logistics",
            "rating": "⭐⭐⭐⭐⭐",
            "comment": "Guma and NG Advisory Co. provided incredible clarity on our freight delay bottlenecks. Highly recommend their dashboard frameworks!",
        },
        {
            "name": "Operations Manager, FCL Freight",
            "rating": "⭐⭐⭐⭐⭐",
            "comment": "The automated data pipelines and risk models built for our inventory workflows completely transformed our daily execution.",
        },
    ]

if "client_logged_in" not in st.session_state:
    st.session_state.client_logged_in = False

if "registered_accounts" not in st.session_state:
    st.session_state.registered_accounts = {"demo.client@ngadvisory.example": "DemoPass123!"}

if "user_email" not in st.session_state:
    st.session_state.user_email = ""

# --- SIDEBAR NAVIGATION & QUICK CONTACT ---
st.sidebar.markdown("### NG Advisory Co.")
st.sidebar.caption("Decision Systems, KPI Templates & 1-on-1 Coaching • UAE")
st.sidebar.markdown("---")

NAV_ITEMS = [
    "Home & Overview",
    "Offerings & Scope Builder",
    "User Guide & Terms",
    "Warehouse & Dispatch Productivity (Excel BI)",
    "Shipment & Delivery SLA Tracker (Excel BI)",
    "Inventory Command Center (Excel BI)",
    "UAE 55-Year Economic Trajectory (1971–2026)",
    "Dubai Traffic & Corridor Risk AI",
    "UAE NetZero Freight AI (Maritime)",
    "Commercial & Apparel Supply Chain BI",
    "Global Freight & Carbon Operations",
    "UAE Logistics & Operations Capabilities",
    "Warehouse & Lead-Time Optimization",
    "Superstore Supply Chain & Profitability",
    "Global Logistics & Risk Intelligence",
    "Global CO2 Emissions Analytics",
    "UAE Energy & Carbon Monoxide Engineering",
    "Remote Case Study: ROA",
    "Tableau Public & Wildlife Analytics",
    "Weather & Lightning Risk Analysis",
    "Foundational BI Suite (Pharmacy & Retail)",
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
        '<div class="hero-eyebrow">NG Advisory Co. • Operational Analytics, KPI Systems & 1-on-1 Coaching</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-title">Turn messy operational data into practical tools teams actually use.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">Most analytics projects stall inside a notebook because nobody connects the model to a daily operational decision. Backed by six years of people and welfare supervision alongside frontline logistics operations in the UAE, NG Advisory Co. delivers structured KPI templates, operational dashboards, predictive & geospatial analytics, and hands-on 1-on-1 coaching sprints.</div>',
        unsafe_allow_html=True,
    )

    render_cta_buttons("a dashboard, KPI template, or 1-on-1 coaching sprint")
    st.markdown("")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-label">Frontline & Ops Foundation</div>
                <div class="metric-value">6 Yrs Welfare</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-label">Logistics Scale Modeled</div>
                <div class="metric-value">AED 36M+</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-label">SOP Governance Benchmark</div>
                <div class="metric-value">92%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-label">Primary Stack</div>
                <div class="metric-value" style="font-size: 1.2rem;">Excel • SQL • Python • BI</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    render_section_header(
        "Core Capabilities",
        "Three Ways NG Advisory Co. Creates Value",
        "Clear scopes, practical deliverables, and direct execution across operations templates, analytics builds, and 1-on-1 coaching.",
    )

    o1, o2, o3 = st.columns(3)
    with o1:
        st.markdown(
            """
            <div class="offer-card">
                <div class="offer-title">1. Plug-and-Play KPI Templates</div>
                <div class="offer-meta">Structured Excel & BI Workbooks</div>
                <p style="color:#cbd5e1; font-size:0.93rem;">Replace scattered manual sheets with clear trackers—including our Warehouse & Dispatch Productivity Tracker, Shipment & Delivery SLA Tracker, and 5-tab Supply Chain & Inventory Command Center.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with o2:
        st.markdown(
            """
            <div class="offer-card">
                <div class="offer-title">2. Operational Audits & Dashboards</div>
                <div class="offer-meta">Custom Diagnostics • SQL, Python & Power BI</div>
                <p style="color:#cbd5e1; font-size:0.93rem;">Audit messy operational logs, pinpoint lead-time and stock bottlenecks, and deliver clean executive dashboards and decision workflows.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with o3:
        st.markdown(
            """
            <div class="offer-card">
                <div class="offer-title">3. 1-on-1 Applied Analytics Coaching</div>
                <div class="offer-meta">Structured Sprints • Portfolio & Skill Mastery</div>
                <p style="color:#cbd5e1; font-size:0.93rem;">Guided 1-on-1 coaching sprints helping logistics professionals and aspiring analysts turn raw domain data into clean analysis, dashboards, and real portfolio projects.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    render_section_header(
        "Featured Flagship Proof",
        "Highlighted Templates, Macroeconomic & ML Systems",
        "Direct proof from Warehouse & Dispatch Productivity Tracker, Shipment & Delivery SLA Tracker, Supply Chain & Inventory Command Center, UAE 55-Year Trajectory, Dubai Traffic Risk AI, and UAE NetZero Freight AI.",
    )

    st.subheader("A0. Warehouse & Dispatch Productivity Command Center (Excel BI)")
    wh_m1, wh_m2, wh_m3, wh_m4 = st.columns(4)
    wh_m1.metric("Total Actual Units", "7,930")
    wh_m2.metric("Overall Productivity (UPH)", "50.0")
    wh_m3.metric("Logged Batches / Hrs", "16 / 158.5 Hrs")
    wh_m4.metric("Total Labor Cost", "4,438 AED")

    col_wh_h1, col_wh_h2 = st.columns(2)
    with col_wh_h1:
        render_image_safe(
            "DASHBOARD10.png",
            "Warehouse & Dispatch Productivity Command Center — KPIs, Activity Breakdown & Chart",
            fallback_path=GITHUB_WH_DASHBOARD10_URL,
        )
    with col_wh_h2:
        render_image_safe(
            "DASHBOARD11.png",
            "Warehouse & Dispatch Productivity Command Center — Activity Totals & Shift Breakdown",
            fallback_path=GITHUB_WH_DASHBOARD11_URL,
        )
    st.markdown(
        f"**Workbook:** `{WH_TEMPLATE_FILENAME}` • [GitHub Repository]({GITHUB_WH_REPO_URL}) • [Direct Workbook Link]({GITHUB_WH_FILE_URL})"
    )

    st.markdown("---")
    st.subheader("A1. Shipment & Delivery SLA Command Center (Excel BI)")
    sla_m1, sla_m2, sla_m3, sla_m4 = st.columns(4)
    sla_m1.metric("Sample Shipments Logged", "16")
    sla_m2.metric("Overall On-Time Delivery", "62.5%")
    sla_m3.metric("Delayed / At-Risk", "6 Shipments (0.8d Avg Delay)")
    sla_m4.metric("Total Freight Spend", "241,350 AED")

    col_sla_h1, col_sla_h2 = st.columns(2)
    with col_sla_h1:
        render_image_safe(
            "dashboard5.png",
            "Shipment & Delivery SLA Command Center — Executive KPIs, Transport Mode & SLA Status",
            fallback_path=GITHUB_SLA_DASHBOARD5_URL,
        )
    with col_sla_h2:
        render_image_safe(
            "dashboard6.png",
            "Shipment & Delivery SLA Command Center — Delay Root Causes & Visual Charts",
            fallback_path=GITHUB_SLA_DASHBOARD6_URL,
        )
    st.markdown(
        f"**Workbook:** `{SLA_TEMPLATE_FILENAME}` • [GitHub Repository]({GITHUB_SLA_REPO_URL}) • [Direct Workbook Link]({GITHUB_SLA_FILE_URL})"
    )

    st.markdown("---")
    st.subheader("A2. Supply Chain & Inventory Command Center (Excel BI)")
    inv_m1, inv_m2, inv_m3, inv_m4 = st.columns(4)
    inv_m1.metric("Sample Inventory Value", "$12,010.00")
    inv_m2.metric("Active SKUs Tracked", "8 SKUs")
    inv_m3.metric("Reorder / Out-of-Stock", "3 Alerts / 1 OOS")
    inv_m4.metric("Recommended Order Units", "122 Units")

    col_inv_h1, col_inv_h2 = st.columns(2)
    with col_inv_h1:
        render_image_safe(
            "dashboard1.png",
            "Supply Chain & Inventory Command Center — Executive KPIs & Category/Status Charts",
        )
    with col_inv_h2:
        render_image_safe(
            "dashboard2.png",
            "Supply Chain & Inventory Command Center — Valuation & Reorder Exposure Breakdown",
        )

    st.markdown("---")
    st.subheader("B. Eid Al Etihad 55: UAE Economic Trajectory (1971–2026)")
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("1971 → 2026 GDP", "USD 1.2B → USD 575.0B+")
    e2.metric("55-Year Expansion", "479.2x")
    e3.metric("Annualized CAGR", "11.88%")
    e4.metric("1971–1980 Peak CAGR", "49.06%")

    col_u55_1, col_u55_2 = st.columns(2)
    with col_u55_1:
        render_image_safe(
            "55_UAE_Data_Story.png",
            "55 Years of Non-Linear Growth: UAE Economic Trajectory (1971–2026)",
            fallback_path=GITHUB_UAE55_CHART_URL,
        )
    with col_u55_2:
        render_image_safe(
            "UAE_55_Executive_Summary.png",
            "UAE 55-Year Economic Trajectory — Executive Summary",
            fallback_path=GITHUB_UAE55_SUMMARY_URL,
        )
    st.markdown(f"[Open UAE 55-Year Economic Trajectory on GitHub]({GITHUB_UAE55_REPO_URL})")

    st.markdown("---")
    st.subheader("C. Flagship ML & Corridor Intelligence Comparison")
    flagship_df = pd.DataFrame(
        {
            "Project": [
                "Dubai Traffic Incidents Analysis",
                "UAE NetZero Freight AI (Maritime)",
            ],
            "Dataset & Scope": [
                "23,472 cleaned Dubai incident records (5.74% severe baseline)",
                "43,020 port-day records across 15 UAE ports (IMF PortWatch, Bayanat.ae, DataCo)",
            ],
            "Core Methods": [
                "K-Means clustering (k=3), feature engineering, Random Forest (RF v2) & threshold tuning",
                "Chronological RandomForestRegressor, Congestion Surge Classifier & JIT idling simulation",
            ],
            "Key Headline Results": [
                "Cluster 2 severe rate: 18.84% (>3x citywide); RF v2 ROC-AUC: 0.6881; threshold 0.55 -> 1,172 alerts & 43.87% recall",
                "Projected annual fuel ROI: AED 6.49M; 9,287 tons CO2 abated; 81.1% surge alert accuracy; MAE: 24,522 tons",
            ],
            "GitHub Repository": [
                GITHUB_TRAFFIC_REPO_URL,
                GITHUB_NETZERO_REPO_URL,
            ],
        }
    )
    st.dataframe(flagship_df, use_container_width=True, hide_index=True)

    col_exec1, col_exec2 = st.columns(2)
    with col_exec1:
        render_image_safe(
            GITHUB_TRAFFIC_SUMMARY_URL,
            "Dubai Traffic Safety Executive Summary (dubai-traffic-incidents-analysis)",
        )
        st.markdown(f"[Open Dubai Traffic Repository on GitHub]({GITHUB_TRAFFIC_REPO_URL})")
    with col_exec2:
        render_image_safe(
            GITHUB_NETZERO_SUMMARY_URL,
            "UAE NetZero Freight Executive Summary (uae-netzero-freight-ai)",
        )
        st.markdown(f"[Open UAE NetZero Freight Repository on GitHub]({GITHUB_NETZERO_REPO_URL})")

    st.markdown("---")
    render_section_header(
        "Featured Dashboard Suite",
        "Supply Chain, Logistics & UAE Operations Dashboards",
        "Four core logistics, freight, and operational performance dashboards demonstrating practical KPI design.",
    )

    col_n1, col_n2 = st.columns(2)
    with col_n1:
        render_image_safe(
            "NG pro1.jpeg",
            "Project 1: Logistics & Supply Chain Performance Dashboard (Jan–Jun 2024)",
        )
        st.markdown(
            """
            **Commercial Revenue, Brand Mix & Fulfillment Performance:**
- Tracks **$77M in total sales** (+2.1% vs. previous period) and **$6.49M in returns** (+1.5% across **4K return records**), led by **Jacket** ($16.6M), **Abaya** ($16.2M), and **Dress** ($10.9M).
- Breaks down brand performance across **Pharaoh Denim ($20.8M)**, **Luxor Co. ($19.2M)**, **Nile Wear ($16.0M)**, **Sphinx Kids ($7.1M)**, **Cairo Style ($6.4M)**, **Alex Trend ($4.8M)**, and **Delta Fashion ($2.6M)**, alongside regional sales led by **North America ($28.7M, +8.2%)** and **Middle East ($19.6M, +4.1%)**.
- Monitors operational execution via **6.2x inventory turnover**, **3.6-day average delivery time**, **96.1% order fulfillment rate**, **5.2% return rate**, **4.6/5 supplier performance**, and **8.7% logistics cost ratio**, with transport spend split across **Road ($45.2M / 58.7%)**, **Sea ($18.6M / 24.1%)**, **Air ($8.9M / 11.6%)**, and **Rail ($4.1M / 5.3%)**.
            """
        )

    with col_n2:
        render_image_safe(
            "NG PRO2.jpeg",
            "Project 2: Logistics & Supply Chain Dashboard (18.4K Shipments & CO₂ Tracking)",
        )
        st.markdown(
            """
            **Global Freight Flow, Route SLAs & Carbon Emissions:**
- Tracks **18.4K total shipments** (+12.5%), **$5.2M total logistics cost** (-8.3%), **92.6% on-time delivery** (+4.8%), **1.8% returns** (-0.6%), and **1,245 tons of CO₂ emissions** (-10.2%) from Jan–Jun 2024.
- Maps regional shipment volumes across **Asia (6.1K)**, **North America (4.8K)**, **Europe (3.9K)**, **South America (1.8K)**, **Africa (1.2K)**, and **Oceania (0.6K)**, paired with end-to-end flow metrics across **Suppliers** (98% on-time), **Warehouses** (96% in-stock), **Transportation** (92% on-time), and **Customers** (94% on-time).
- Evaluates category inventory levels (**Apparel 8.2M**, **Electronics 6.5M**, **Home & Living 5.1M**, **Beauty & Care 3.4M**, **Sports 2.8M**, **Toys 2.1M**), top suppliers such as **Pharaoh Denim** (4,812 orders, 96.4% on-time, 5-day lead time), major shipping corridors (**Shanghai → Los Angeles**, **Hamburg → New York**, **Dubai → London**, **Singapore → Sydney**, **Mumbai → Dubai**), and transport cost share (**Road 40%**, **Sea 28%**, **Air 20%**, **Rail 8%**, **Other 4%**).
            """
        )

    col_n3, col_n4 = st.columns(2)
    with col_n3:
        render_image_safe(
            "NG PRO3.jpeg",
            "Project 3: UAE Logistics & Operations Capabilities Overview (UAE)",
        )
        st.markdown(
            """
            **UAE Regional Operations, Tooling Impact & Automation Diagnostics:**
- Highlights **1,388 total transactions**, **11m average delivery lead time**, **96% on-time delivery rate**, and **98.5% inventory accuracy** with interactive filters for **Sector**, **Emirate**, and **KPI Type**.
- Compares 12-month operational transaction growth against process accuracy trends and benchmarks delivery performance across **Fujairah, Dubai, Abu Dhabi, and Sharjah**.
- Summarizes measurable portfolio outcomes—**Fujairah Port Fuel Analytics** (15% lead time reduction via Python), **Logistics Cost Optimization** (12% cost savings via SQL), and **Warehouse Automation** (20% efficiency increase via Power BI)—alongside tool adoption (**Python 22%**, **SQL 22%**, **Power BI 15%**, **Excel 12%**) and manual vs. automated workflow bottlenecks.
            """
        )

    with col_n4:
        render_image_safe(
            "NG PRO4.jpeg",
            "Project 4: Logistics Supply Chain Optimization Trend (12-Month Trajectory)",
        )
        st.markdown(
            """
            **12-Month Stock Accuracy vs. Turnaround Time Compression:**
- Tracks **stock accuracy climbing steadily from 88% in Month 1 to 98.5% by Month 12** (reaching 98% around Month 4 and 99% around Month 11) while **delivery turnaround time decreases from 5 days to 1.9 days (optimized)**.
- Illustrates how tighter inventory controls and faster dispatch/turnaround cycles compound over a 12-month horizon.
- Anchors four core operational outcomes: **increased stock visibility**, **reduced order cycle time**, **enhanced data-driven decision making**, and **improved customer satisfaction**.
            """
        )

    st.markdown("---")
    render_section_header(
        "Brand & Workspace Showcase",
        "NG Advisory Co. Identity & Analytical Setup",
        "Visual highlights from NG Advisory Co., analytical review workspaces, and leadership profile.",
    )

    col_p1, col_p2 = st.columns(2)
    with col_p1:
        render_image_safe(
            "NG.jpeg",
            "NG Advisory Co. Portfolio & Operational Analytics Showcase",
        )
        st.markdown(
            '<div class="caption-note"><strong>Analytical & Operational Focus:</strong> Translating supply chain movement data, KPI tracking, and structured reporting into clear operational visibility.</div>',
            unsafe_allow_html=True,
        )

    with col_p2:
        render_image_safe(
            "office.jpeg",
            "NG Advisory Co. Consultation & Analytical Review Setup",
        )
        st.markdown(
            '<div class="caption-note"><strong>Structured Advisory & Coaching:</strong> Focused environment for walkthroughs, dashboard reviews, and practical data problem-solving.</div>',
            unsafe_allow_html=True,
        )

    col_p3, col_p4 = st.columns(2)
    with col_p3:
        render_image_safe(
            "MULT.jpeg",
            "NG Advisory Co. Multi-Project Analytics & Reporting Workspace",
        )
        st.markdown(
            '<div class="caption-note"><strong>Cross-Tool Execution:</strong> Combining Python, SQL, Excel, and BI reporting to streamline workflows and reduce manual effort.</div>',
            unsafe_allow_html=True,
        )

    with col_p4:
        render_image_safe(
            "Corporate headshot.png",
            "Guma Adolf | Founder & Lead Data Architect, NG Advisory Co.",
        )
        st.markdown(
            '<div class="caption-note"><strong>Leadership & Craft:</strong> Google Data Analytics Professional Certificate graduate and ongoing data science & ML learner building practical analytical systems.</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    render_faq_block()
    st.markdown("---")
    st.subheader("Ready to Start a Project or Coaching Sprint?")
    render_cta_buttons("starting a new analytics project or 1-on-1 coaching sprint")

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
                "Logistics, mobility, or sustainability teams needing risk/delay forecasting",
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
    track_choice = b3.selectbox(
        "Select Engagement Track",
        offers_df["Engagement Track"].tolist(),
    )

    t1, t2 = st.columns(2)
    primary_tool = t1.selectbox(
        "Preferred Tooling",
        ["Excel", "Power BI", "Python & SQL", "Streamlit App", "Flexible / Recommend Best Fit"],
    )
    urgency_choice = t2.selectbox(
        "Target Timeline",
        ["Immediate (This Week)", "Within 2–3 Weeks", "Flexible / Exploring"],
    )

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
    st.markdown(
        f"""
        <div>
            <a class="cta-link" href="{make_whatsapp_url(brief_text)}" target="_blank">Send Scope Brief on WhatsApp</a>
            <a class="cta-secondary" href="{make_mailto_url(f'Scope Inquiry: {track_choice}', brief_text)}">Send Scope Brief via Email</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
        st.subheader("How to Use This Application (4-Step Guide)")
        st.markdown(
            """
1. **Start at Home & Overview:** Review core capabilities, headline metrics, featured case studies, and dashboard visuals to see how NG Advisory Co. connects analytics to daily operations.
2. **Explore Case Studies & Interactive Simulators:** Open any project section (including **Warehouse & Dispatch Productivity (Excel BI)**, **Shipment & Delivery SLA Tracker (Excel BI)**, and **Inventory Command Center (Excel BI)**) or **Data Products & Risk Simulation** to inspect metrics, filter scenarios, and test decision thresholds.
3. **Build Your Scope Brief:** Go to **Offerings & Scope Builder**, choose your track (**KPI Templates**, **Operational Audits & Dashboards**, **Predictive/Geospatial Analytics**, or **1-on-1 Coaching**), and generate a ready-to-send inquiry summary.
4. **Connect Directly:** Send your scope brief or question via **WhatsApp**, **Email**, or **LinkedIn** using the contact buttons or sidebar details.
            """
        )

        st.markdown("---")
        st.subheader("Quick Navigation Map by Visitor Goal")
        nav_guide_df = pd.DataFrame(
            {
                "If You Are Looking For...": [
                    "A fast overview & proof of work",
                    "Warehouse UPH, shift output, zones & labor cost (AED)",
                    "Shipment SLA, delay & freight cost tracking (AED)",
                    "Ready-to-use Excel inventory tracking",
                    "ML, traffic risk, maritime or macro case studies",
                    "A project scope brief or coaching inquiry",
                ],
                "Go To Section": [
                    "Home & Overview",
                    "Warehouse & Dispatch Productivity (Excel BI)",
                    "Shipment & Delivery SLA Tracker (Excel BI)",
                    "Inventory Command Center (Excel BI)",
                    "UAE 55-Year Economic Trajectory / Dubai Traffic / UAE NetZero Freight AI",
                    "Offerings & Scope Builder",
                ],
            }
        )
        st.dataframe(nav_guide_df, use_container_width=True, hide_index=True)

    with terms_tab:
        st.subheader("Terms & Conditions of Use")
        st.caption("Effective Year: 2026 • Entity: NG Advisory Co. (Founded & Led by Guma Adolf)")
        st.markdown(
            """
1. **Purpose of Application:** This Streamlit application serves as the portfolio, interactive showcase, and client/coaching inquiry hub for **NG Advisory Co.** Sample datasets, interactive calculators, and demo portal views are provided for demonstration, evaluation, and illustrative purposes.
2. **Scope of Advisory, Templates & Coaching:** Specific deliverables, timelines, revision boundaries, and commercial terms for custom templates, operational audits, dashboards, or 1-on-1 coaching sprints are governed by the agreed scope or engagement terms confirmed prior to work commencement. Coaching and analytics guidance support practical skill development and decision support; final operational and business decisions remain the responsibility of the client or organization.
3. **Intellectual Property:** All original layouts, custom dashboards, code structures, documentation, and NG Advisory Co. branding presented in this application belong to **NG Advisory Co.** or their respective rightful owners where third-party public data sources or platforms are referenced. Unauthorized commercial resale or redistribution of proprietary templates or materials outside agreed licensing terms is prohibited.
4. **Confidentiality & Data Responsibility:** NG Advisory Co. respects the confidentiality of information shared during project scoping, advisory work, and 1-on-1 coaching sessions. Users must not submit confidential production credentials, passwords, or sensitive personal/financial records into public demo inputs or unencrypted channels.
5. **No Warranties / Limitation of Liability:** Interactive simulations and illustrative metrics are provided "as is" for informational and planning support. To the fullest extent permitted by applicable law, NG Advisory Co. is not liable for indirect, incidental, or consequential losses arising from reliance on demo simulations or general informational content prior to formal scope verification.
6. **Updates & Contact:** NG Advisory Co. may update features, case studies, or these terms periodically. For formal inquiries, licensing, or coaching requests, contact **Guma Adolf** at **`guma.adolf.da@gmail.com`** or **`+971 56 123 3978`**.
            """
        )

    st.markdown("---")
    render_cta_buttons("reviewing terms or starting a scoped engagement")

# ==============================================================================
# 3A. WAREHOUSE & DISPATCH PRODUCTIVITY (EXCEL BI)
# ==============================================================================
elif section == "Warehouse & Dispatch Productivity (Excel BI)":
    render_section_header(
        "Excel BI & Floor Execution",
        "Warehouse & Dispatch Productivity Command Center",
        f"5-tab Excel workbook (`{WH_TEMPLATE_FILENAME}`) built for up to 500 shift/batch entries across Dashboard, Start_Here, Task_&_Shift_Log, Zones_&_Teams, and Settings_&_Targets.",
    )

    st.markdown(f"[Open Repository on GitHub]({GITHUB_WH_REPO_URL}) • [View `{WH_TEMPLATE_FILENAME}` on GitHub]({GITHUB_WH_FILE_URL})")

    w_k1, w_k2, w_k3, w_k4 = st.columns(4)
    w_k1.metric("Total Actual Units", "7,930 (16 Batches)")
    w_k2.metric("Overall Productivity (UPH)", "50.0 (158.5 Hrs)")
    w_k3.metric("Error Rate Across Shifts", "1.1% (Morning 0.8% / Evening 1.6%)")
    w_k4.metric("Total Labor Cost", "4,438 AED")

    st.markdown("---")
    st.subheader("Executive Dashboard Views & Visual Chart")
    col_wh_v1, col_wh_v2 = st.columns(2)
    with col_wh_v1:
        render_image_safe(
            "DASHBOARD10.png",
            "Dashboard Top View — KPI Cards, Activity Breakdown & Throughput Chart",
            fallback_path=GITHUB_WH_DASHBOARD10_URL,
        )
    with col_wh_v2:
        render_image_safe(
            "DASHBOARD11.png",
            "Dashboard Full Breakdown — Activity Totals & Shift Performance Table",
            fallback_path=GITHUB_WH_DASHBOARD11_URL,
        )

    st.markdown("---")
    st.subheader("Activity & Shift Performance Summary (Sample Log)")
    act_wh_df = pd.DataFrame(
        {
            "Activity Type": [
                "Receiving",
                "Put-Away",
                "Order Picking",
                "Packing",
                "Dispatch Loading",
                "Cycle Count",
                "Total / Overall",
            ],
            "Batches": [2, 1, 4, 4, 4, 1, 16],
            "Actual Units": [900, 510, 2150, 2350, 1695, 325, 7930],
            "Actual Hrs": [19.7, 9.8, 40.8, 39.8, 40.6, 7.8, 158.5],
            "Actual UPH": [45.7, 52.0, 52.7, 59.0, 41.7, 41.7, 50.0],
            "Labor Cost (AED)": ["552", "274", "1,142", "1,114", "1,137", "218", "4,438"],
        }
    )
    shift_wh_df = pd.DataFrame(
        {
            "Shift": ["Morning Shift", "Evening Shift", "Night Shift"],
            "Batches": [7, 7, 2],
            "Actual Units": [3560, 3735, 635],
            "Error Rate": ["0.8%", "1.6%", "0.9%"],
            "Labor Cost (AED)": ["1,968", "1,985", "484"],
        }
    )

    w_t1, w_t2 = st.columns(2)
    with w_t1:
        st.markdown("**Performance by Activity Type**")
        st.dataframe(act_wh_df, use_container_width=True, hide_index=True)
    with w_t2:
        st.markdown("**Performance by Shift**")
        st.dataframe(shift_wh_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Zones, Docks & Team Lead Rollup View")
    col_zn_v1, col_zn_v2 = st.columns([1.35, 1])
    with col_zn_v1:
        render_image_safe(
            "ZONES.png",
            "Zones_&_Teams Tab — Zone/Dock Assignments, Team Leads & Rollups",
            fallback_path=GITHUB_WH_ZONES_URL,
        )
    with col_zn_v2:
        st.markdown(
            """
            ### Workbook Structure & Guardrails
- **5 Integrated Tabs:** `Dashboard`, `Start_Here`, `Task_&_Shift_Log` (pre-wired across `Rows 6–505`), `Zones_&_Teams`, and `Settings_&_Targets`.
- **Activity Coverage:** Tracks `Receiving`, `Put-Away`, `Order Picking`, `Packing`, `Dispatch Loading`, and `Cycle Count` across `Morning Shift`, `Evening Shift`, and `Night Shift`.
- **Safe Editing Rules:** Light-blue cells capture manual entries and settings; formula columns calculate `Actual UPH`, `Labor Cost (AED)`, and status badges automatically.
            """
        )

    st.markdown("---")
    render_cta_buttons("customizing or licensing the Warehouse & Dispatch Productivity Tracker")

# ==============================================================================
# 3B. SHIPMENT & DELIVERY SLA TRACKER (EXCEL BI)
# ==============================================================================
elif section == "Shipment & Delivery SLA Tracker (Excel BI)":
    render_section_header(
        "Excel BI & SLA Governance",
        "Shipment & Delivery SLA Tracker Command Center",
        f"5-tab Excel workbook (`{SLA_TEMPLATE_FILENAME}`) built for up to 500 shipments across Dashboard, Start_Here, Shipments_Log, Carriers_&_Routes, and Settings_&_KPIs.",
    )

    st.markdown(f"[Open Repository on GitHub]({GITHUB_SLA_REPO_URL}) • [View `{SLA_TEMPLATE_FILENAME}` on GitHub]({GITHUB_SLA_FILE_URL})")

    s_k1, s_k2, s_k3, s_k4 = st.columns(4)
    s_k1.metric("Total Shipments Logged", "16")
    s_k2.metric("On-Time Delivery (OTD %)", "62.5% (Target: 92.0%)")
    s_k3.metric("Delayed / At-Risk", "6 Shipments (0.8d Avg Delay)")
    s_k4.metric("Total Freight Spend", "241,350 AED")

    st.markdown("---")
    st.subheader("Executive Dashboard KPIs, Tables & Visual Analytics")
    col_sl_v1, col_sl_v2 = st.columns(2)
    with col_sl_v1:
        render_image_safe(
            "dashboard5.png",
            "Dashboard Top View — Executive KPIs, Transport Mode & SLA Status Breakdown",
            fallback_path=GITHUB_SLA_DASHBOARD5_URL,
        )
    with col_sl_v2:
        render_image_safe(
            "dashboard6.png",
            "Dashboard Bottom View — Delay Root Cause Breakdown & Column Charts",
            fallback_path=GITHUB_SLA_DASHBOARD6_URL,
        )

    st.markdown("---")
    st.subheader("Transport Mode & SLA Status Performance (Sample Log)")
    mode_sla_df = pd.DataFrame(
        {
            "Transport Mode": ["Road", "Sea", "Air", "Rail", "Total / Overall"],
            "Shipments": [6, 5, 3, 2, 16],
            "On-Time %": ["83.3%", "40.0%", "100.0%", "0.0%", "62.5%"],
            "Avg Delay (d)": [0.2, 1.6, 0.0, 2.0, 0.8],
            "Freight Cost (AED)": ["44,250", "120,000", "59,400", "17,700", "241,350"],
        }
    )
    status_sla_df = pd.DataFrame(
        {
            "SLA Status": ["ON TIME", "AT RISK", "DELAYED", "CANCELLED", "Total"],
            "Count": [10, 3, 3, 0, 16],
            "Share (%)": ["62.5%", "18.8%", "18.8%", "0.0%", "100.0%"],
            "Freight Cost (AED)": ["157,300", "28,050", "56,000", "0", "241,350"],
        }
    )

    t_m1, t_m2 = st.columns(2)
    with t_m1:
        st.markdown("**Performance by Transport Mode**")
        st.dataframe(mode_sla_df, use_container_width=True, hide_index=True)
    with t_m2:
        st.markdown("**Performance by SLA Status**")
        st.dataframe(status_sla_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Delay Root Cause Breakdown (6 Delayed / At-Risk Shipments)")
    root_cause_df = pd.DataFrame(
        {
            "Delay Root Cause": [
                "Port / Terminal Congestion",
                "Customs & Clearance",
                "Weather / Route Disruption",
                "Carrier / Fleet Delay",
                "Documentation / Dispatch",
            ],
            "Shipments": [2, 1, 1, 1, 1],
            "Total Delay (d)": [7, 1, 3, 1, 0],
            "Freight Affected (AED)": ["40,400", "14,200", "15,600", "4,750", "11,200"],
        }
    )
    st.dataframe(root_cause_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("User Guide (`Start_Here`) & SLA Settings (`Settings_&_KPIs`)")
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        render_image_safe(
            "starthere7.png",
            "Start_Here Tab — Color-Coding Rules & 5-Tab Workbook Directory",
            fallback_path=GITHUB_SLA_STARTHERE7_URL,
        )
    with col_g2:
        render_image_safe(
            "setting4.png",
            "Settings_&_KPIs Tab — Grace Buffer, At-Risk Window, Target SLA & Dropdown Lists",
            fallback_path=GITHUB_SLA_SETTING4_URL,
        )

    st.markdown(
        """
        ### Workbook Structure & Guardrails
- **5 Integrated Tabs:** `Dashboard`, `Start_Here`, `Shipments_Log` (pre-wired for `Rows 6–505`), `Carriers_&_Routes`, and `Settings_&_KPIs`.
- **Safe Editing Rules:** Blue shaded cells with blue text capture manual inputs; formula columns calculate transit days, ETA variance, delay days, and SLA status automatically without overwriting with static text.
- **Configurable Thresholds:** Defaults to `0` days on-time grace buffer, `1` day at-risk warning window, `92.0%` target OTD SLA, `500` row capacity, and `AED` reporting currency.
        """
    )

    st.markdown("---")
    render_cta_buttons("customizing or licensing the Shipment & Delivery SLA Tracker Template")

# ==============================================================================
# 4. INVENTORY COMMAND CENTER (EXCEL BI)
# ==============================================================================
elif section == "Inventory Command Center (Excel BI)":
    render_section_header(
        "Excel BI & Stock Control",
        "Supply Chain & Inventory Command Center",
        "5-tab Excel workbook (Start_Here, Dashboard, Inventory_Master, Stock_Movements, Suppliers_&_Settings) designed for up to 500 SKUs and 500 movement logs.",
    )

    ic1, ic2, ic3, ic4 = st.columns(4)
    ic1.metric("Total Inventory Value", "$12,010.00")
    ic2.metric("Active SKUs Tracked", "8")
    ic3.metric("Reorder Alerts", "3 (37.5%)")
    ic4.metric("Out of Stock SKUs", "1 (12.5%)")

    st.markdown("---")
    st.subheader("Dashboard KPIs, Charts & Reorder Exposure")
    col_ic_v1, col_ic_v2 = st.columns(2)
    with col_ic_v1:
        render_image_safe(
            "dashboard1.png",
            "Dashboard Top View — KPI Summary, Category Valuation & Stock Health Charts",
        )
    with col_ic_v2:
        render_image_safe(
            "dashboard2.png",
            "Dashboard Bottom View — Valuation by Category & Reorder Exposure Table",
        )

    st.markdown("---")
    st.subheader("Category Valuation & Stock Health Reference Table")
    cat_summary_df = pd.DataFrame(
        {
            "Category": ["Raw Materials", "Packaging", "Safety Gear", "Spare Parts", "Finished Goods", "Total Inventory"],
            "SKU Count": [1, 3, 2, 2, 0, 8],
            "Total Value": ["$360.00", "$5,040.00", "$1,900.00", "$4,710.00", "$0.00", "$12,010.00"],
        }
    )
    st.dataframe(cat_summary_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Suppliers & Master Settings Configuration")
    col_sup_v1, col_sup_v2 = st.columns([1.35, 1])
    with col_sup_v1:
        render_image_safe(
            "supplier.png",
            "Suppliers_&_Settings Tab — Supplier Directory, Movement Types & Category Lists",
        )
    with col_sup_v2:
        st.markdown(
            """
            ### Workbook Architecture & Guardrails
- **5 Integrated Tabs:** `Start_Here`, `Dashboard`, `Inventory_Master`, `Stock_Movements`, and `Suppliers_&_Settings`.
- **Safe Editing Rules:** Soft blue cells capture user inputs; formula cells calculate stock balances, `HEALTHY` / `REORDER NOW` / `OUT OF STOCK` status badges, valuation, and recommended order units (`122` total units in sample data).
- **Dropdown Validation:** Supplier IDs (`SUP-01` to `SUP-05`), categories, and movement types (`Inbound`, `Outbound`, `Adjustment`) stay consistent across sheets.
            """
        )

    st.markdown("---")
    render_cta_buttons("customizing or licensing the Supply Chain & Inventory Command Center template")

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
    k1.markdown(
        f'<div class="metric-card"><div class="metric-label">Selected Nominal GDP</div><div class="metric-value">USD {win_end_gdp:,.1f}B</div></div>',
        unsafe_allow_html=True,
    )
    k2.markdown(
        f'<div class="metric-card"><div class="metric-label">Selected Expansion Multiple</div><div class="metric-value">{win_multiple:,.1f}x</div></div>',
        unsafe_allow_html=True,
    )
    k3.markdown(
        f'<div class="metric-card"><div class="metric-label">Selected Annualized CAGR</div><div class="metric-value">{win_cagr:.2f}%</div></div>',
        unsafe_allow_html=True,
    )
    k4.markdown(
        '<div class="metric-card"><div class="metric-label">55-Yr Full Benchmark (1971–2026)</div><div class="metric-value">479.2x | 11.88%</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.subheader("Filtered Macroeconomic Phase Table")
    st.dataframe(filtered_gdp_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Project Visual Assets (300-DPI Chart & Executive Summary)")
    v_col1, v_col2 = st.columns(2)
    with v_col1:
        render_image_safe(
            "55_UAE_Data_Story.png",
            "55 Years of Non-Linear Growth: UAE Economic Trajectory (1971–2026)",
            fallback_path=GITHUB_UAE55_CHART_URL,
        )
    with v_col2:
        render_image_safe(
            "UAE_55_Executive_Summary.png",
            "UAE 55-Year Economic Trajectory — Executive Summary",
            fallback_path=GITHUB_UAE55_SUMMARY_URL,
        )

    st.markdown(
        f"* **Sources:** World Bank & UAE Federal Competitiveness and Statistics Centre (FCSC) | **Notebook:** `uae_55_economic_trajectory.ipynb` | [GitHub Repository]({GITHUB_UAE55_REPO_URL})"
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

    if selected_zone == "All Zones":
        filtered_zones_df = traffic_zones_df
    else:
        filtered_zones_df = traffic_zones_df[traffic_zones_df["Spatial Zone"] == selected_zone]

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
        GITHUB_TRAFFIC_SUMMARY_URL,
        "Dubai Traffic Safety Executive Summary — Hotspot Clusters & Hourly Demand",
    )

    st.markdown("---")
    st.markdown("### Key Findings & Source Repository")
    st.markdown("* **Model & Threshold Optimization:** Domain feature engineering lifted **Random Forest (`RF v2`) ROC-AUC from `0.5861` to `0.6881`**. Tuning the threshold from `0.50` to **`0.55`** improved severe-class **F1 to `0.1638`** and cut flagged alerts from **2,443 to 1,172** (`-52%`) while maintaining **43.87%** severe recall.")
    st.markdown(f"* **Full Code, Notebook & Reproducibility Guide:** [View on GitHub (`gumaadolfda-blip/dubai-traffic-incidents-analysis`)]({GITHUB_TRAFFIC_REPO_URL})")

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
        GITHUB_NETZERO_SUMMARY_URL,
        "UAE NetZero Freight Executive Summary — Port Congestion & Scope 3 Carbon Intelligence",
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
    st.markdown("### Executive Architecture & Source Repository")
    st.markdown("* **Data Integration:** Merged **IMF PortWatch** daily vessel calls, **Bayanat.ae** monthly UAE trade figures, and **DataCo** delay risk benchmarks across **43,020 records**.")
    st.markdown("* **Machine Learning & Explainability:** Chronological `RandomForestRegressor` paired with an `81.1%` accurate Congestion Surge Classifier.")
    st.markdown(f"* **Full Code & Jupyter Notebook:** [View on GitHub (`gumaadolfda-blip/uae-netzero-freight-ai`)]({GITHUB_NETZERO_REPO_URL})")

# ==============================================================================
# 8–11. FEATURED LOGISTICS & SUPPLY CHAIN DASHBOARDS
# ==============================================================================
elif section == "Commercial & Apparel Supply Chain BI":
    render_section_header(
        "Commercial BI",
        "Commercial & Apparel Supply Chain Performance (Jan–Jun 2024)",
        "Revenue, return rates, brand contribution, fulfillment KPIs, and multi-modal freight spend.",
    )
    render_image_safe(
        "NG pro1.jpeg",
        "Logistics & Supply Chain Performance Dashboard — Commercial & Fulfillment View",
    )
    st.markdown(
        """
        ### In-Depth Project Breakdown
- **Revenue & Returns Scale:** Tracks **$77M in total sales** (+2.1% MoM) and **$6.49M in returns** (+1.5% MoM across **4K returns**), with **Jacket** ($16.6M), **Abaya** ($16.2M), and **Dress** ($10.9M) leading sub-categories.
- **Brand & Regional Performance:** Highlights top brands including **Pharaoh Denim** ($20.8M), **Luxor Co.** ($19.2M), and **Nile Wear** ($16.0M), with strongest regional revenue in **North America** ($28.7M, +8.2%) and the **Middle East** ($19.6M, +4.1%).
- **Fulfillment & Transport Mix:** Delivers **6.2x inventory turnover**, **3.6-day average delivery time**, **96.1% order fulfillment rate**, **5.2% return rate**, **4.6/5 supplier performance**, and **8.7% logistics cost share**, across **Road ($45.2M)**, **Sea ($18.6M)**, **Air ($8.9M)**, and **Rail ($4.1M)**.
        """
    )

elif section == "Global Freight & Carbon Operations":
    render_section_header(
        "Global Freight & Carbon",
        "Global Freight Volume, Route SLA & CO₂ Emissions Dashboard",
        "Shipment volumes, end-to-end supply chain reliability, trade corridors, and carbon tracking.",
    )
    render_image_safe(
        "NG PRO2.jpeg",
        "Logistics & Supply Chain Dashboard — Shipments, Routes & Emissions View",
    )
    st.markdown(
        """
        ### In-Depth Project Breakdown
- **Core Metrics:** Covers **18.4K shipments** (+12.5%), **$5.2M logistics cost** (-8.3%), **92.6% on-time delivery** (+4.8%), **1.8% returns** (-0.6%), and **1,245 tons of CO₂ emissions** (-10.2%).
- **Supply Chain Flow & Status:** Connects **Suppliers** (98% on-time supply), **Warehouses** (96% in-stock rate), **Transportation** (92% on-time transit), and **Customers** (94% on-time delivery), with **72.3% delivered**, **18.1% in transit**, **5.4% pending**, **2.9% delayed**, and **1.3% cancelled**.
- **Regions, Inventory & Corridors:** Shows shipment volume across **Asia (6.1K)**, **North America (4.8K)**, and **Europe (3.9K)**, inventory levels led by **Apparel (8.2M)** and **Electronics (6.5M)**, major trade lanes such as **Shanghai → Los Angeles** and **Mumbai → Dubai**, and transport cost shares led by **Road (40%)** and **Sea (28%)**.
        """
    )

elif section == "UAE Logistics & Operations Capabilities":
    render_section_header(
        "UAE Operations Analytics",
        "UAE Logistics & Operations Capabilities Overview",
        "Transaction volume, delivery lead times, inventory accuracy, and analytical tooling impact across UAE hubs.",
    )
    render_image_safe(
        "NG PRO3.jpeg",
        "Guma Adolf — UAE Logistics & Operations Capabilities Dashboard (UAE)",
    )
    st.markdown(
        """
        ### In-Depth Project Breakdown
- **Operational KPIs:** Captures **1,388 total transactions**, **11m average delivery lead time**, **96% on-time delivery rate**, and **98.5% inventory accuracy**, with filters for **Sector**, **Emirate**, and **KPI Type**.
- **Trends & Emirate Comparison:** Tracks 12-month operational transaction growth alongside process accuracy and compares delivery performance across **Fujairah, Dubai, Abu Dhabi, and Sharjah**.
- **Portfolio Impact & Automation:** Details outcomes across **Fujairah Port Fuel Analytics** (15% lead time reduction via Python), **Logistics Cost Optimization** (12% cost savings via SQL), and **Warehouse Automation** (20% efficiency increase via Power BI), alongside tool adoption (**Python 22%**, **SQL 22%**, **Power BI 15%**, **Excel 12%**) and workflow bottleneck diagnostics.
        """
    )

elif section == "Warehouse & Lead-Time Optimization":
    render_section_header(
        "Cycle Time & Accuracy",
        "12-Month Stock Accuracy & Delivery Turnaround Optimization",
        "Tracking how stock accuracy improvements align with faster delivery turnaround cycles over 12 months.",
    )
    render_image_safe(
        "NG PRO4.jpeg",
        "Logistics Supply Chain Optimization Trend — 12-Month Performance Trajectory",
    )
    st.markdown(
        """
        ### In-Depth Project Breakdown
- **Accuracy vs. Turnaround Curve:** Tracks **stock accuracy rising from 88% in Month 1 to 98.5% by Month 12** (reaching 98% around Month 4 and 99% around Month 11) while **delivery turnaround time compresses from 5 days to 1.9 days (optimized)**.
- **Operational Takeaways:** Demonstrates how continuous stock accuracy gains and streamlined dispatch/turnaround cycles reinforce one another across a full 12-month cycle.
- **Key Outcomes:** Highlights **increased stock visibility**, **reduced order cycle time**, **enhanced data-driven decision making**, and **improved customer satisfaction**.
        """
    )

# ==============================================================================
# 12–19. COMMERCIAL BI, LOGISTICS, ENVIRONMENTAL & FOUNDATIONAL CASE STUDIES
# ==============================================================================
elif section == "Superstore Supply Chain & Profitability":
    render_section_header(
        "Commercial BI",
        "Superstore Supply Chain & Profitability Optimization",
        "Enterprise Power BI Commercial & Profit Margin Analysis across product categories, customer segments, regions, and shipping modes.",
    )

    col_sup1, col_sup2 = st.columns(2)
    with col_sup1:
        render_image_safe(
            "Screenshot 2026-07-01 095504.png",
            "Superstore Executive View | Sales Revenue & Segment Margins",
        )
    with col_sup2:
        render_image_safe(
            "Screenshot 2026-07-01 095527.png",
            "Average Days to Ship by Ship Mode",
        )

    st.markdown("---")
    st.subheader("Product Performance Breakdown")
    render_image_safe(
        "Screenshot 2026-02-27 071707.png",
        "Sum of Price, Total Revenue, and Units by Product Category",
    )

elif section == "Global Logistics & Risk Intelligence":
    render_section_header(
        "Fulfillment Risk Analytics",
        "Global Logistics & Supply Chain Analysis Dashboard (2026)",
        "Multi-region tracking suite modeling AED 36M+ in sales volume, late delivery risk thresholds, shipping mode distributions, and global order mapping.",
    )

    col_log1, col_log2 = st.columns(2)
    with col_log1:
        render_image_safe(
            "Screenshot 2026-03-12 221148.png",
            "Global Supply Chain Dashboard with Risk Slider & Mapping",
        )
    with col_log2:
        render_image_safe(
            "Screenshot 2026-02-28 091817.png",
            "Shipment Performance Dashboard | Geospatial Risk & Route Analysis",
        )

    st.markdown("---")
    st.subheader("Foundational Logistics Views & Route Mapping")
    col_lsub1, col_lsub2 = st.columns(2)
    with col_lsub1:
        render_image_safe(
            "logistics .png",
            "Logistics Performance Overview (Feb 2026)",
        )
    with col_lsub2:
        render_image_safe(
            "Screenshot 2026-02-28 093719.png",
            "Detailed Freight Cost & Status Breakdown",
        )

elif section == "Global CO2 Emissions Analytics":
    render_section_header(
        "Environmental BI",
        "Global CO2 Emissions & Per Capita Intelligence Dashboard",
        "Cross-country evaluation of historical total CO2 emissions alongside per capita emission rates, featuring dynamic country code filters.",
    )
    render_image_safe(
        "Screenshot 2026-06-05 210806.png",
        "CO2 Emissions Executive Overview | Top Historical Countries & Per Capita Rankings",
    )

elif section == "UAE Energy & Carbon Monoxide Engineering":
    render_section_header(
        "Energy & Air Quality Engineering",
        "Energy Commodities & Carbon Monoxide Analytics",
        "Python Data Engineering & Power BI Executive Dashboard Suite examining energy commodities and historical Carbon Monoxide (CO) concentration trends.",
    )
    st.subheader("1. Power BI Executive Dashboards")
    col_e1, col_e2 = st.columns(2)
    with col_e1:
        render_image_safe(
            "Screenshot proje1.png",
            "Energy Commodities Dashboard - Executive Overview",
        )
    with col_e2:
        render_image_safe(
            "Screenshot proje2.png",
            "Energy Sector Commodity Deep Dive & Geographic Mapping",
        )

    st.markdown("---")
    st.subheader("2. Python Jupyter Notebook Analysis (CO Concentrations)")
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        render_image_safe(
            "chart.png",
            "Average CO Concentration Trend (2006–2016)",
        )
        render_image_safe(
            "plot.png",
            "Annual Average Carbon Monoxide Trends",
        )
    with col_c2:
        render_image_safe(
            "final.png",
            "Average CO Concentration by Location Type",
        )
        render_image_safe(
            "plot2.png",
            "Statistical Summary Table: CO by Location Type",
        )

elif section == "Remote Case Study: ROA":
    render_section_header(
        "Statistical Case Study",
        "Case Study: Repair Our Air (ROA)",
        "Analytical & statistical evaluation using EPA Air Quality Index (AQI) data to examine regional air quality differences and distributions.",
    )

    st.subheader("Exploratory Data Analysis: State-Level AQI Distribution")
    render_image_safe(
        "California .png",
        "Seaborn Boxplot Analysis | State-Level AQI Distribution & Outlier Detection",
    )
    st.write(
        "Executed statistical evaluations using Python and SciPy (`scipy.stats.ttest_ind`) with Welch's t-test adjustments (`equal_var = False`) to account for unequal variances across regional populations (alpha = 0.05)."
    )

elif section == "Tableau Public & Wildlife Analytics":
    render_section_header(
        "Tableau Public & Spatial Analytics",
        "Tableau Public Portfolio & Wildlife Incident Analytics",
        "Cloud-published interactive vizzes (`GUMA_ADOLF_TABLEAU_PROJECT`, `CO2 VIZ`) alongside multi-year US bird strikes and wildlife incident density mapping.",
    )

    render_image_safe(
        "WhatsApp Image 2026-09-12 at 8.55.09 AM.jpeg",
        "Tableau Public Creator Profile | Published Vizzes Showcase",
    )

    st.markdown("---")
    st.subheader("US Wildlife & Bird Strikes Analytics Suite")
    col_wld1, col_wld2 = st.columns(2)
    with col_wld1:
        render_image_safe(
            "WhatsApp Image 2026-09-07 at 10.58.27 AM.jpeg",
            "Wildlife Strike Frequency Bins (Tableau)",
        )
        render_image_safe(
            "WhatsApp Image 2026-09-07.jpeg",
            "Sum of Number of Strikes Trend Line (2016–2018)",
        )
    with col_wld2:
        render_image_safe(
            "WhatsApp Image 2026-09-07 at 10.58.29AM.jpeg",
            "US Spatial Density Incident Mapping",
        )
        render_image_safe(
            "09-10 at 10.36.28 AM.jpeg",
            "Seoul Bike Rentals Time-Series Analysis",
        )

elif section == "Weather & Lightning Risk Analysis":
    render_section_header(
        "Time-Series & Volatility",
        "Environmental Risk: Weather & Lightning Strike Analytics",
        "Exploratory time-series & statistical distribution analysis examining weekday distributions and seasonal percentage concentrations of lightning strikes.",
    )

    col_ltg1, col_ltg2 = st.columns(2)
    with col_ltg1:
        render_image_safe(
            "Screenshot 2026-08-23 081053[1].png",
            "Lightning Distribution per Weekday (2018)",
        )
    with col_ltg2:
        render_image_safe(
            "Screenshot 2026-08-23 081139[2].png",
            "Monthly Percentage Concentration of Lightning Strikes (2016–2018)",
        )

elif section == "Foundational BI Suite (Pharmacy & Retail)":
    render_section_header(
        "Foundational BI Suite",
        "Foundational Business Intelligence Suite",
        "Commercial, pharmacy, retail, and logistics reporting built during early BI exploration and project development.",
    )

    tab_f1, tab_f2, tab_f3 = st.tabs(
        ["Pharmacy Sales BI", "Retail Sales BI", "Logistics Milestones"]
    )

    with tab_f1:
        st.subheader("Pharmacy Sales Analysis")
        render_image_safe(
            "feb.png",
            "Geographic Mapping & Product Profitability",
        )
        render_image_safe(
            "Screenshot 2026-02-27 073605.png",
            "Pharmacy Sales Dashboard Detailed View",
        )

    with tab_f2:
        st.subheader("Retail Sales Dashboard")
        render_image_safe(
            "my.png",
            "AED 456K Total Sales, Category Breakdown & Demographic Slicers",
        )
        render_image_safe(
            "WhatsApp Image 2026-09-07 at 10.58.22AM.jpeg",
            "Retail Sales Distribution & Date Filtering",
        )

    with tab_f3:
        st.subheader("Early Logistics & Transport Reports")
        render_image_safe(
            "WhatsApp Image 2026-09-07 at 10.58.10AM.jpeg",
            "Logistics Performance Overview Map & Weights",
        )

# ==============================================================================
# 20–22. DATA PRODUCTS, CLIENT PORTAL & ADVISORY FRAMEWORK / CONTACT
# ==============================================================================
elif section == "Data Products & Risk Simulation":
    render_section_header(
        "Multi-Modal Freight Risk, Lead-Time & Anomaly Engine",
        "NG Advisory Co. — Freight Risk, Lead-Time & Anomaly Engine",
        "End-to-end modeling on global_supply_chain_risk_2026.csv (5,000 shipments, 2024-01-01 to 2025-12-31): lead-time regression, disruption threshold tuning, IsolationForest P1/P2/P3 escalation, econometric checks, and out-of-time XGBClassifier validation.",
    )

    st.markdown(
        f"**Source Notebook:** `{FREIGHT_NOTEBOOK_FILENAME}` • [View Notebook on GitHub]({GITHUB_FREIGHT_NOTEBOOK_URL})"
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        '<div class="metric-card"><div class="metric-label">Shipments & Baseline Rate</div><div class="metric-value">5,000 | 61.26%</div></div>',
        unsafe_allow_html=True,
    )
    k2.markdown(
        '<div class="metric-card"><div class="metric-label">RF (Depth=18, Leaf=3)</div><div class="metric-value">1.16d MAE | 0.9953 R²</div></div>',
        unsafe_allow_html=True,
    )
    k3.markdown(
        '<div class="metric-card"><div class="metric-label">IsolationForest (c=0.08)</div><div class="metric-value">400 Anomalies (P1: 1,776)</div></div>',
        unsafe_allow_html=True,
    )
    k4.markdown(
        '<div class="metric-card"><div class="metric-label">Out-of-Time XGBoost</div><div class="metric-value">0.8041 AUC | 0.8840 PR</div></div>',
        unsafe_allow_html=True,
    )

    scored_df, queue_df, memo_text, bench_data = load_freight_risk_artifacts()
    reg_pipe, clf_pipe, freight_cols = fit_freight_what_if_models()

    sim_tab1, sim_tab2, sim_tab3, sim_tab4 = st.tabs([
        "Scored Shipments & Tiers",
        "What-If Scenario Simulator",
        "Model & Econometric Benchmarks",
        "Quick Threshold Check",
    ])

    with sim_tab1:
        st.subheader("Multi-Signal Escalation Tiers (5,000 Shipments)")
        tier_summary_df = pd.DataFrame(
            {
                "Escalation Tier": ["High-Risk Escalation (P1)", "Watchlist (P2)", "Normal (P3)"],
                "Shipments": ["1,776 (35.52%)", "949 (18.98%)", "2,275 (45.50%)"],
                "Mean Actual Lead Time": ["40.2049 d", "11.1697 d", "6.4936 d"],
                "Mean Pred Lead Time": ["40.1066 d", "11.1708 d", "6.5295 d"],
                "Mean Pred Disruption Prob": ["0.8991", "0.4865", "0.2837"],
                "Mean Anomaly Score": ["0.4072", "0.3973", "0.3600"],
                "Actual Disruption Rate": ["0.9285", "0.5901", "0.3754"],
            }
        )
        st.dataframe(tier_summary_df, use_container_width=True, hide_index=True)

        st.markdown("---")
        if scored_df.empty:
            st.info(
                "`freight_risk_engine/artifacts/scored_shipments.csv` was not found in the current working directory. "
                "Use **What-If Scenario Simulator** to score custom shipments live."
            )
        else:
            st.subheader("Scored Shipments Artifact (`scored_shipments.csv`)")
            st.dataframe(scored_df.head(200), use_container_width=True, hide_index=True)

            if not queue_df.empty:
                st.subheader("High-Risk Triage Queue (`high_risk_triage_queue.csv`)")
                st.dataframe(queue_df.head(100), use_container_width=True, hide_index=True)

    with sim_tab2:
        st.subheader("Interactive What-If Scenario Simulator")
        if not SKLEARN_AVAILABLE:
            st.warning(
                "`scikit-learn` is not installed in this environment. Add `scikit-learn` to `requirements.txt` and reboot the app to enable live scenario scoring."
            )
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

            if est_prob >= w_thresh and est_lead >= p75_cut:
                est_tier = "High-Risk Escalation (P1)"
            elif est_prob >= w_thresh or est_lead >= p75_cut:
                est_tier = "Watchlist (P2)"
            else:
                est_tier = "Normal (P3)"

            m1, m2, m3 = st.columns(3)
            m1.metric("Forecast Lead Time", f"{est_lead:.2f} days")
            m2.metric("Disruption Probability", f"{est_prob:.1%}")
            m3.metric("Escalation Tier", est_tier)

    with sim_tab3:
        st.subheader("Track 1 — Lead_Time_Days Regression Variants (111 Features)")
        rf_bench_df = pd.DataFrame(
            {
                "Model Variant": [
                    "RF Baseline (unconstrained)",
                    "RF Leaf=3",
                    "RF Leaf=5",
                    "RF Depth=18, Leaf=3",
                ],
                "Train MAE": [0.3954, 0.5467, 0.7518, 0.5467],
                "Test MAE": [1.1584, 1.1604, 1.2325, 1.1600],
                "Train RMSE": [0.7510, 1.0619, 1.4876, 1.0623],
                "Test RMSE": [2.1694, 2.1701, 2.3313, 2.1696],
                "RMSE Gap": [1.4184, 1.1082, 0.8437, 1.1073],
                "Train R²": [0.9994, 0.9989, 0.9977, 0.9989],
                "Test R²": [0.9953, 0.9953, 0.9946, 0.9953],
            }
        )
        st.dataframe(rf_bench_df, use_container_width=True, hide_index=True)

        st.subheader("Track 2 — Disruption Threshold Audit (0.50 Benchmark vs. 0.40 Operating Point)")
        clf_bench_df = pd.DataFrame(
            {
                "Model": [
                    "LogisticRegression (@ 0.50)",
                    "LogisticRegression (@ 0.40)",
                    "GradientBoosting (@ 0.50)",
                    "GradientBoosting (@ 0.40)",
                    "RandomForestClassifier (@ 0.50)",
                ],
                "ROC-AUC": ["0.8291", "0.8291", "0.8243", "0.8243", "0.8121"],
                "Precision": ["0.8731", "0.7323", "0.7803", "0.7248", "0.8159"],
                "Recall": ["0.6623", "0.8613", "0.7765", "0.8809", "0.7015"],
                "F1": ["0.7532", "0.7916", "0.7784", "0.7953", "0.7544"],
            }
        )
        st.dataframe(clf_bench_df, use_container_width=True, hide_index=True)

        st.markdown(
            """
- **Econometric & Out-of-Time Checks:** Non-hurricane `Logit` (`n = 4,010`, Pseudo R² = `0.1550`) confirms `Storm` odds ratio `8.0268`, `Fog` `1.6088`, `Geopolitical_Risk_Score` `1.2634`, and `Carrier_Reliability_Score` `0.2267` (all `p < 0.0001`). Out-of-time `XGBClassifier` (`2025-08-12` to `2025-12-31`, `best_iteration = 136`) achieves `0.8041` ROC-AUC, `0.8840` PR-AUC, `71.10%` accuracy, and `0.7664` F1.
            """
        )

        if bench_data:
            st.subheader("Saved Benchmarks (`model_benchmarks.json`)")
            st.json(bench_data)
        if memo_text:
            st.subheader("Executive Briefing (`executive_briefing.md`)")
            st.markdown(memo_text)

    with sim_tab4:
        risk_slider = st.slider(
            "Select Late Delivery Risk Threshold Factor",
            min_value=0.0,
            max_value=1.0,
            value=0.25,
            step=0.05,
        )
        if risk_slider > 0.5:
            st.error(
                f"⚠️ High Risk Threshold ({risk_slider:.2f}): Rerouting logistics bottlenecks and triggering automated exception alerts."
            )
        else:
            st.success(
                f"✅ Optimal Risk Threshold ({risk_slider:.2f}): Fulfillment operations running smoothly within target thresholds."
            )

    st.markdown("---")
    render_cta_buttons("building a custom risk simulation or KPI tracker")

elif section == "Client Portal & Feedback":
    render_section_header(
        "Portal & Resources",
        "NG Advisory Co. | Client Portal, Resource Center & Feedback",
        "Preview the demo portal workspace, download starter templates/checklists, read session feedback, or reach out directly.",
    )

    tab_portal1, tab_portal2, tab_portal3, tab_portal4 = st.tabs([
        "Demo Portal Access",
        "Downloadable Assets",
        "Reviews & Testimonials",
        "Direct Contact",
    ])

    with tab_portal1:
        st.subheader("Interactive Demo Portal Preview")
        st.caption("Demo portal interface for testing sample client views and session state.")
        auth_mode = st.radio("Select Action", ["Log In to Demo Account", "Create Demo Account"], horizontal=True)

        if auth_mode == "Log In to Demo Account":
            if not st.session_state.client_logged_in:
                with st.form("login_form"):
                    login_email = st.text_input("Email Address")
                    login_pass = st.text_input("Passcode", type="password")
                    submit_login = st.form_submit_button("Log In")

                    if submit_login:
                        if login_email in st.session_state.registered_accounts and st.session_state.registered_accounts[login_email] == login_pass:
                            st.session_state.client_logged_in = True
                            st.session_state.user_email = login_email
                            st.success("Successfully authenticated! Welcome back to the demo portal preview.")
                            st.rerun()
                        else:
                            st.error("Invalid email or passcode. Please check your credentials or create a demo account.")
            else:
                st.success(f"🟢 Logged in as: **{st.session_state.user_email}**")
                st.info("🔓 **Demo Workspace Active:** Sample analytics templates and coaching resources are available under Downloadable Assets.")
                if st.button("Log Out"):
                    st.session_state.client_logged_in = False
                    st.session_state.user_email = ""
                    st.rerun()
        else:
            st.subheader("Create a Demo Portal Account")
            with st.form("signup_form"):
                new_email = st.text_input("Enter Email Address")
                new_pass = st.text_input("Create Passcode", type="password")
                confirm_pass = st.text_input("Confirm Passcode", type="password")
                submit_signup = st.form_submit_button("Create Demo Account")

                if submit_signup:
                    if not new_email or not new_pass:
                        st.warning("Please fill out all fields.")
                    elif new_email in st.session_state.registered_accounts:
                        st.error("An account with this email already exists. Please log in.")
                    elif new_pass != confirm_pass:
                        st.error("Passcodes do not match. Please re-enter.")
                    else:
                        st.session_state.registered_accounts[new_email] = new_pass
                        st.session_state.client_logged_in = True
                        st.session_state.user_email = new_email
                        st.success("Demo account created successfully! You are now logged in.")
                        st.rerun()

    with tab_portal2:
        st.subheader("Sample Analytics Checklists, Templates & Notes")
        st.write("Download starter checklists and study notes prepared for analytics workflows and coaching sessions, or open the Excel tracker templates on GitHub.")

        st.markdown(
            f"- **Warehouse Productivity Workbook:** `{WH_TEMPLATE_FILENAME}` — [Open on GitHub]({GITHUB_WH_FILE_URL}) ([Repository]({GITHUB_WH_REPO_URL}))\n"
            f"- **Shipment SLA Workbook:** `{SLA_TEMPLATE_FILENAME}` — [Open on GitHub]({GITHUB_SLA_FILE_URL}) ([Repository]({GITHUB_SLA_REPO_URL}))"
        )

        sample_csv = "Metric,Target,Status\nInventory Accuracy,>85%,Optimal\nSOP Compliance,92%,Compliant\nLate Delivery Risk,<5%,Controlled"
        st.download_button(
            label="Download Logistics Audit Checklist (CSV)",
            data=sample_csv,
            file_name="NG_Advisory_Logistics_Audit_Template.csv",
            mime="text/csv",
        )

        sample_whitepaper = "NG Advisory Co. Analytics Note:\nBridging Raw Data and Operational Visibility through Python, SQL, Excel & BI.\nAuthor: Guma Adolf, Founder & Lead Data Architect."
        st.download_button(
            label="Download Analytics Methodology Note (TXT)",
            data=sample_whitepaper,
            file_name="NG_Advisory_Analytics_Note.txt",
            mime="text/plain",
        )

    with tab_portal3:
        st.subheader("Feedback & Testimonials")
        st.write("Feedback shared by collaborators and trainees, plus an interactive form to post new notes during a session.")

        for rev in st.session_state.reviews_list:
            st.markdown(f"> **{rev['name']}**  \n> {rev['rating']}  \n> *\"{rev['comment']}\"*")
            st.markdown("---")

        st.subheader("Add Feedback")
        with st.form("review_form"):
            reviewer_name = st.text_input("Your Name / Role")
            reviewer_rating = st.selectbox("Rating", ["⭐⭐⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐", "⭐⭐", "⭐"])
            reviewer_comment = st.text_area("Your Feedback or Session Takeaway")
            submit_review = st.form_submit_button("Submit Feedback")

            if submit_review:
                if reviewer_name and reviewer_comment:
                    new_rev = {"name": reviewer_name, "rating": reviewer_rating, "comment": reviewer_comment}
                    st.session_state.reviews_list.append(new_rev)
                    st.success("Thank you! Your feedback has been added to the session view.")
                    st.rerun()
                else:
                    st.warning("Please fill in both your name and feedback comment before submitting.")

    with tab_portal4:
        st.subheader("Direct Contact & 1-on-1 Analytics Coaching")
        st.write("Reach out for analytics portfolio inquiries, dashboard walkthroughs, or 1-on-1 data & logistics coaching:")
        st.markdown(
            f"""
- **Founder & Lead Data Architect:** {CONTACT_NAME}
- **Location:** UAE
- **Direct Mobile / WhatsApp:** {CONTACT_PHONE_DISPLAY}
- **Email:** {CONTACT_EMAIL}
- **LinkedIn:** [linkedin.com/in/gumadolf]({LINKEDIN_URL})
            """
        )
        render_cta_buttons("1-on-1 analytics coaching or a project walkthrough")
        st.info("Typically responds within 24 hours.")

elif section == "Advisory Framework & Contact":
    render_section_header(
        "Methodology & Contact",
        "Practical Systems & Analytical Control",
        "How NG Advisory Co. turns messy operational data into repeatable reporting, decision tools, and guided coaching.",
    )
    st.markdown(
        """
- **Diagnostic Analytics & Bottleneck Identification:** Uncovering friction points in stock tracking, reporting delays, and operational workflows.
- **Experimental Design & Validation:** Applying structured hypothesis testing, variance checks, and SciPy statistical validation (`ttest_ind`, Welch's adjustment) rather than guesswork.
- **Automation & Control Dashboards:** Building repeatable Excel, SQL, Python, and BI views that reduce manual spreadsheet errors and improve decision speed.
- **Frontline-First Design:** Grounded in six years of welfare supervision and frontline logistics context in the UAE so tools work for real operators under pressure.
        """
    )
    st.markdown("---")
    st.subheader("Start a Conversation")
    st.markdown(
        f"""
- **Founder & Lead Data Architect:** {CONTACT_NAME}
- **Email:** {CONTACT_EMAIL}
- **Phone / WhatsApp:** {CONTACT_PHONE_DISPLAY}
- **LinkedIn:** [linkedin.com/in/gumadolf]({LINKEDIN_URL})
        """
    )
    render_cta_buttons("a new project, template, or 1-on-1 coaching session")

# --- FOOTER ---
st.markdown("---")
st.markdown(
    f"<div style='text-align: center; color: #6b7280; font-size: 0.85rem;'>© 2026 NG Advisory Co. | {CONTACT_NAME} | UAE | {CONTACT_PHONE_DISPLAY} | {CONTACT_EMAIL}</div>",
    unsafe_allow_html=True,
)
