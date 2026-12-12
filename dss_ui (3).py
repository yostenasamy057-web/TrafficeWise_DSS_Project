"""TrafficWise DSS visual system.

Drop-in replacement for the redesigned project's dss_ui.py.
Keeps the existing helper API (inject_css, badge, type_badge) and applies
high-contrast styling to Streamlit/BaseWeb widgets, especially selectboxes.
"""
import streamlit as st

CSS = r"""
<style>
:root {
  --tw-navy: #102b50;
  --tw-navy-2: #173d6b;
  --tw-blue: #2864c8;
  --tw-ink: #172b45;
  --tw-muted: #586b82;
  --tw-line: #d8e2ee;
  --tw-surface: #ffffff;
  --tw-page: #f3f6fb;
}

/* App canvas and default readable typography */
.stApp, [data-testid="stAppViewContainer"] {
  background: var(--tw-page) !important;
  color: var(--tw-ink) !important;
}
.stApp, .stApp p, .stApp label, .stApp li, .stApp small,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
  color: var(--tw-ink);
}
[data-testid="stHeader"] { background: rgba(243,246,251,.96) !important; }
.block-container { max-width: 1600px; padding-top: 1.15rem; padding-bottom: 2.5rem; }

/* Sidebar */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg,#102b50 0%,#173e6d 100%) !important;
  border-right: 0;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #f4f7fc !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label p { color:#f4f7fc !important; font-size:.91rem; font-weight:550; }
section[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap:.3rem; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:.55rem .7rem; border-radius:9px; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.10); }
.brand { text-align:center; padding:1.2rem .4rem 1.5rem; margin-bottom:1.1rem; border-bottom:1px solid rgba(255,255,255,.15); }
.brand-mark { font-size:2.4rem; line-height:1.2; }
.brand-name { font-size:1.35rem; font-weight:850; letter-spacing:.02em; color:#fff !important; }
.brand-sub { font-size:.62rem; letter-spacing:.18em; opacity:.82; margin-top:.2rem; color:#e8eff9 !important; }
.sidebar-foot { margin-top:2rem; padding:1.2rem .6rem; text-align:center; border-radius:12px; background:rgba(255,255,255,.08); color:#f4f7fc !important; font-size:.78rem; line-height:1.7; letter-spacing:.08em; }

/* Header and dashboard components */
.top-header { display:flex; justify-content:space-between; align-items:center; gap:1rem; background:linear-gradient(110deg,#fff 0%,#edf4ff 100%); border:1px solid #e0e9f5; border-radius:16px; padding:1.15rem 1.45rem; margin-bottom:1.15rem; box-shadow:0 4px 18px rgba(20,50,90,.045); }
.top-header h1 { color:#132e51 !important; font-size:1.55rem; line-height:1.25; margin:.15rem 0 .25rem; font-weight:820; }
.top-header p { color:#526982 !important; margin:0; font-size:.9rem; }
.eyebrow { color:#2864ad !important; font-size:.66rem; letter-spacing:.16em; font-weight:800; }
.header-status { white-space:nowrap; color:#315d91 !important; font-size:.68rem; font-weight:750; letter-spacing:.1em; background:#e6f0ff; border-radius:30px; padding:.55rem .8rem; }
.status-dot { display:inline-block; width:7px; height:7px; border-radius:50%; background:#25aa79; margin-right:.45rem; }
.metric-card { min-height:82px; display:flex; align-items:center; gap:13px; background:#fff; border:1px solid #e2e9f2; border-radius:13px; padding:14px 15px; box-shadow:0 3px 12px rgba(20,50,90,.035); }
.metric-icon { display:grid; place-items:center; width:43px; height:43px; border-radius:50%; background:#eaf1ff; color:#2864c8; font-size:1.35rem; flex-shrink:0; }
.metric-icon.violet { background:#f0edff; color:#7656c8; }
.metric-icon.green { background:#e6f7ef; color:#23976a; }
.metric-icon.cyan { background:#e5f7fa; color:#168fa4; }
.metric-value { color:#173457 !important; font-size:1.05rem; font-weight:850; line-height:1.25; }
.metric-label { color:#64758b !important; font-size:.65rem; font-weight:750; letter-spacing:.07em; margin-top:3px; }
.section-heading { display:flex; align-items:center; gap:.65rem; color:#17385f !important; font-weight:850; font-size:1.05rem; margin:1.55rem 0 .75rem; }
.section-heading span { display:grid; place-items:center; width:27px; height:27px; border-radius:8px; background:#e2edff; color:#2864c8 !important; font-size:.72rem; }
.panel-title { background:linear-gradient(100deg,#153b68,#24558c); color:#fff !important; padding:.7rem .9rem; border-radius:10px 10px 0 0; font-weight:800; font-size:.86rem; margin-bottom:.35rem; }
.recommendation { display:flex; align-items:center; gap:1rem; padding:1.1rem 1.2rem; border:1px solid #cfe2f7; border-radius:14px; background:linear-gradient(100deg,#fff 0%,#edf6ff 100%); box-shadow:0 4px 15px rgba(25,70,120,.04); }
.recommendation-icon { font-size:2rem; }
.recommendation-label { color:#4776ad !important; font-size:.65rem; font-weight:850; letter-spacing:.12em; }
.recommendation-title { color:#15385f !important; font-size:1.2rem; font-weight:850; margin:.15rem 0; }
.recommendation-copy { color:#4f647c !important; font-size:.84rem; }
.recommendation-score { margin-left:auto; text-align:center; min-width:105px; padding:.65rem; background:#fff; border:1px solid #dce8f5; border-radius:10px; }
.recommendation-score strong { display:block; color:#1f62b5 !important; font-size:1.4rem; }
.recommendation-score span { color:#61758d !important; font-size:.65rem; }

/* CRITICAL: Streamlit selectbox / BaseWeb select control text and surface.
   The dropdown control in the reference screenshot had dark text on a dark
   surface. Force a white control with navy text, including the selected value. */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
  background-color:#ffffff !important;
  border:1px solid #c7d4e3 !important;
  color:#172b45 !important;
  box-shadow:none !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] *,
div[data-testid="stMultiSelect"] div[data-baseweb="select"] * {
  color:#172b45 !important;
  -webkit-text-fill-color:#172b45 !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] svg,
div[data-testid="stMultiSelect"] div[data-baseweb="select"] svg {
  fill:#405873 !important;
  color:#405873 !important;
}
/* Open dropdown is rendered in a portal outside the widget container. */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
ul[role="listbox"] {
  background:#ffffff !important;
  color:#172b45 !important;
  border-color:#d5dfeb !important;
}
li[role="option"],
li[role="option"] *,
div[role="option"],
div[role="option"] * {
  background-color:#ffffff !important;
  color:#172b45 !important;
  -webkit-text-fill-color:#172b45 !important;
}
li[role="option"]:hover,
div[role="option"]:hover {
  background-color:#eaf2ff !important;
}
li[role="option"][aria-selected="true"],
div[role="option"][aria-selected="true"] {
  background-color:#dceaff !important;
  color:#102b50 !important;
}

/* Text inputs, number inputs, sliders and form labels */
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input,
div[data-testid="stTextArea"] textarea {
  background:#fff !important;
  color:#172b45 !important;
  -webkit-text-fill-color:#172b45 !important;
  border-color:#c7d4e3 !important;
}
div[data-testid="stTextInput"] label,
div[data-testid="stNumberInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stMultiSelect"] label,
div[data-testid="stDateInput"] label,
div[data-testid="stTextArea"] label,
div[data-testid="stSlider"] label {
  color:#243b57 !important;
}

/* Metric cards: dark, legible values and labels on white surfaces. */
[data-testid="stMetric"] {
  background:#fff !important;
  border:1px solid #e4eaf2;
  padding:12px 14px;
  border-radius:11px;
}
[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricLabel"],
[data-testid="stMetric"] [data-testid="stMetricLabel"] *,
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricValue"] *,
[data-testid="stMetric"] [data-testid="stMetricDelta"],
[data-testid="stMetric"] [data-testid="stMetricDelta"] * {
  color:#172b45 !important;
  -webkit-text-fill-color:#172b45 !important;
}
/* Sidebar metrics are also white cards, so override the sidebar's white text. */
section[data-testid="stSidebar"] [data-testid="stMetric"],
section[data-testid="stSidebar"] [data-testid="stMetric"] * {
  color:#172b45 !important;
  -webkit-text-fill-color:#172b45 !important;
}
section[data-testid="stSidebar"] [data-testid="stMetric"] {
  background:#ffffff !important;
}

/* Tables, dataframe, charts, tabs and buttons */
[data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stPlotlyChart"] {
  background:#fff !important;
  color:#172b45 !important;
  border:1px solid #e5ebf3;
  border-radius:10px;
  padding:4px;
}
[data-testid="stTabs"] button { color:#294765 !important; font-weight:700; }
.stButton button {
  border-radius:9px;
  font-weight:700;
  color:#17385f !important;
  border-color:#c7d4e3 !important;
}
[data-testid="stAlert"] { border-radius:10px; }

.hero { background:linear-gradient(120deg,#0B3D91 0%,#1F6FEB 60%,#2FA4E7 100%); color:#fff; padding:22px 26px; border-radius:14px; margin-bottom:14px; }
.hero h1 { color:#fff !important; margin:0; font-size:1.7rem; line-height:1.25; }
.hero p { color:#fff !important; margin:4px 0 0; opacity:.95; font-size:.98rem; }
.badge { display:inline-block; padding:2px 10px; border-radius:999px; font-size:.78rem; font-weight:600; }
.b-cost { background:#FDE8E4; color:#B42318; }
.b-ben,.b-ok { background:#E1F6EA; color:#0B6B3A; }
.b-bad { background:#FDE8E4; color:#B42318; }
.b-info { background:#E6EEFB; color:#0B3D91; }
.reco { border:2px solid #1F6FEB; background:#F2F7FF; border-radius:14px; padding:18px 22px; margin:6px 0 14px; }
.reco .lbl { font-size:.8rem; letter-spacing:.06em; text-transform:uppercase; color:#0B3D91 !important; font-weight:700; }
.reco .big { font-size:1.7rem; font-weight:800; color:#0B3D91 !important; margin:2px 0 6px; }
.card-t { font-weight:700; font-size:1.05rem; color:#172b45 !important; }
table.crit { width:100%; border-collapse:collapse; font-size:.92rem; color:#172b45; }
table.crit th { background:#F2F5FA; color:#172b45 !important; text-align:left; padding:8px; border-bottom:2px solid #D7DEE9; }
table.crit td { color:#172b45 !important; padding:8px; border-bottom:1px solid #E6EAF1; vertical-align:top; }
.small { font-size:.85rem; color:#52657b !important; }
@media(max-width:800px) {
  .top-header { align-items:flex-start; flex-direction:column; }
  .top-header h1 { font-size:1.2rem; }
  .recommendation { align-items:flex-start; flex-wrap:wrap; }
  .recommendation-score { margin-left:0; }
}
</style>
"""


def inject_css():
    """Inject the TrafficWise theme before rendering Streamlit widgets."""
    st.markdown(CSS, unsafe_allow_html=True)


def badge(text, kind):
    return f'<span class="badge {kind}">{text}</span>'


def type_badge(t):
    return badge(
        "Cost ↓ minimize" if t == "Cost" else "Benefit ↑ maximize",
        "b-cost" if t == "Cost" else "b-ben",
    )
