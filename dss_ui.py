"""TrafficWise visual system — navy, blue and clean analytical surfaces."""
import streamlit as st

CSS = r"""
<style>
:root { --navy:#102b50; --navy2:#173d6b; --blue:#2864c8; --cyan:#27a9bd; --ink:#172b45; --muted:#68788d; --line:#e3eaf2; }
.stApp { background:#f3f6fb; color:var(--ink); }
[data-testid="stHeader"] { background:rgba(243,246,251,.92); }
.block-container { max-width:1600px; padding-top:1.15rem; padding-bottom:2.5rem; }
section[data-testid="stSidebar"] { background:linear-gradient(180deg,#102b50 0%,#173e6d 100%); border-right:0; }
section[data-testid="stSidebar"] * { color:#f4f7fc; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label p { font-size:.91rem; font-weight:550; }
section[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap:.3rem; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:.55rem .7rem; border-radius:9px; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.10); }
.brand { text-align:center; padding:1.2rem .4rem 1.5rem; margin-bottom:1.1rem; border-bottom:1px solid rgba(255,255,255,.15); }
.brand-mark { font-size:2.4rem; line-height:1.2; }
.brand-name { font-size:1.35rem; font-weight:850; letter-spacing:.02em; }
.brand-sub { font-size:.62rem; letter-spacing:.18em; opacity:.72; margin-top:.2rem; }
.sidebar-foot { margin-top:2rem; padding:1.2rem .6rem; text-align:center; border-radius:12px; background:rgba(255,255,255,.08); font-size:.78rem; line-height:1.7; letter-spacing:.08em; }
.top-header { display:flex; justify-content:space-between; align-items:center; gap:1rem; background:linear-gradient(110deg,#fff 0%,#edf4ff 100%); border:1px solid #e0e9f5; border-radius:16px; padding:1.15rem 1.45rem; margin-bottom:1.15rem; box-shadow:0 4px 18px rgba(20,50,90,.045); }
.top-header h1 { color:#132e51; font-size:1.55rem; line-height:1.25; margin:.15rem 0 .25rem; font-weight:820; }
.top-header p { color:#62748a; margin:0; font-size:.9rem; }
.eyebrow { color:#3973c5; font-size:.66rem; letter-spacing:.16em; font-weight:800; }
.header-status { white-space:nowrap; color:#3d6a9e; font-size:.68rem; font-weight:750; letter-spacing:.1em; background:#e6f0ff; border-radius:30px; padding:.55rem .8rem; }
.status-dot { display:inline-block; width:7px; height:7px; border-radius:50%; background:#25aa79; margin-right:.45rem; }
.metric-card { min-height:82px; display:flex; align-items:center; gap:13px; background:#fff; border:1px solid #e2e9f2; border-radius:13px; padding:14px 15px; box-shadow:0 3px 12px rgba(20,50,90,.035); }
.metric-icon { display:grid; place-items:center; width:43px; height:43px; border-radius:50%; background:#eaf1ff; color:#2864c8; font-size:1.35rem; flex-shrink:0; }
.metric-icon.violet { background:#f0edff; color:#7656c8; } .metric-icon.green { background:#e6f7ef; color:#23976a; } .metric-icon.cyan { background:#e5f7fa; color:#168fa4; }
.metric-value { color:#173457; font-size:1.05rem; font-weight:850; line-height:1.25; }
.metric-label { color:#78879a; font-size:.65rem; font-weight:750; letter-spacing:.07em; margin-top:3px; }
.section-heading { display:flex; align-items:center; gap:.65rem; color:#17385f; font-weight:850; font-size:1.05rem; margin:1.55rem 0 .75rem; }
.section-heading span { display:grid; place-items:center; width:27px; height:27px; border-radius:8px; background:#e2edff; color:#2864c8; font-size:.72rem; }
.panel-title { background:linear-gradient(100deg,#153b68,#24558c); color:#fff; padding:.7rem .9rem; border-radius:10px 10px 0 0; font-weight:800; font-size:.86rem; margin-bottom:.35rem; }
.recommendation { display:flex; align-items:center; gap:1rem; padding:1.1rem 1.2rem; border:1px solid #cfe2f7; border-radius:14px; background:linear-gradient(100deg,#fff 0%,#edf6ff 100%); box-shadow:0 4px 15px rgba(25,70,120,.04); }
.recommendation-icon { font-size:2rem; }
.recommendation-label { color:#4776ad; font-size:.65rem; font-weight:850; letter-spacing:.12em; }
.recommendation-title { color:#15385f; font-size:1.2rem; font-weight:850; margin:.15rem 0; }
.recommendation-copy { color:#5e7086; font-size:.84rem; }
.recommendation-score { margin-left:auto; text-align:center; min-width:105px; padding:.65rem; background:#fff; border:1px solid #dce8f5; border-radius:10px; }
.recommendation-score strong { display:block; color:#1f62b5; font-size:1.4rem; }
.recommendation-score span { color:#75859a; font-size:.65rem; }
[data-testid="stMetric"] { background:#fff; border:1px solid #e4eaf2; padding:12px 14px; border-radius:11px; }
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] { background:#fff; border:1px solid #e5ebf3; border-radius:10px; padding:4px; }
[data-testid="stTabs"] button { font-weight:700; }
.stButton button { border-radius:9px; font-weight:700; }
[data-testid="stAlert"] { border-radius:10px; }
.hero { background:linear-gradient(120deg,#0B3D91 0%,#1F6FEB 60%,#2FA4E7 100%); color:#fff; padding:22px 26px; border-radius:14px; margin-bottom:14px; }
.hero h1 { color:#fff; margin:0; font-size:1.7rem; line-height:1.25; }
.hero p { margin:4px 0 0; opacity:.92; font-size:.98rem; }
.badge { display:inline-block; padding:2px 10px; border-radius:999px; font-size:.78rem; font-weight:600; }
.b-cost { background:#FDE8E4; color:#B42318; } .b-ben,.b-ok { background:#E1F6EA; color:#0B6B3A; }
.b-bad { background:#FDE8E4; color:#B42318; } .b-info { background:#E6EEFB; color:#0B3D91; }
.reco { border:2px solid #1F6FEB; background:#F2F7FF; border-radius:14px; padding:18px 22px; margin:6px 0 14px; }
.reco .lbl { font-size:.8rem; letter-spacing:.06em; text-transform:uppercase; color:#0B3D91; font-weight:700; }
.reco .big { font-size:1.7rem; font-weight:800; color:#0B3D91; margin:2px 0 6px; }
.card-t { font-weight:700; font-size:1.05rem; }
table.crit { width:100%; border-collapse:collapse; font-size:.92rem; }
table.crit th { background:#F2F5FA; text-align:left; padding:8px; border-bottom:2px solid #D7DEE9; }
table.crit td { padding:8px; border-bottom:1px solid #E6EAF1; vertical-align:top; }
.small { font-size:.85rem; color:#5B6675; }
@media(max-width:800px) { .top-header { align-items:flex-start; flex-direction:column; } .top-header h1 { font-size:1.2rem; } .recommendation { align-items:flex-start; flex-wrap:wrap; } .recommendation-score { margin-left:0; } }

/* --- Contrast fixes: widgets and sidebar result cards --- */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
.stSelectbox label,
.stSlider label,
.stNumberInput label,
.stTextInput label,
.stCaption,
.stMarkdown p,
.stMarkdown li { color:#172b45; }

/* Selectbox closed state and dropdown menu: readable dark text on white */
div[data-baseweb="select"] > div {
    background:#ffffff !important;
    border:1px solid #cbd6e4 !important;
    color:#172b45 !important;
}
div[data-baseweb="select"] input,
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
ul[role="listbox"],
li[role="option"] {
    color:#172b45 !important;
}
ul[role="listbox"] {
    background:#ffffff !important;
    border:1px solid #d8e1ec !important;
}
li[role="option"]:hover,
li[role="option"][aria-selected="true"] {
    background:#eaf1fb !important;
    color:#102b50 !important;
}

/* Pairwise comparison selectboxes — force readable dark text on light controls.
   Streamlit/BaseWeb nests the visible value several levels below data-baseweb. */
div[data-baseweb="select"] [role="combobox"],
div[data-baseweb="select"] [role="combobox"] > div,
div[data-baseweb="select"] [role="combobox"] div,
div[data-baseweb="select"] [role="combobox"] input {
    background-color:#ffffff !important;
    color:#172b45 !important;
    -webkit-text-fill-color:#172b45 !important;
    opacity:1 !important;
}
div[data-baseweb="select"] [role="combobox"] {
    border:1px solid #cbd6e4 !important;
    border-radius:8px !important;
}
div[data-baseweb="select"] [role="combobox"] span,
div[data-baseweb="select"] [role="combobox"] div,
div[data-baseweb="select"] [role="combobox"] input {
    color:#172b45 !important;
    -webkit-text-fill-color:#172b45 !important;
}
div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li,
div[data-baseweb="popover"] li div,
ul[role="listbox"],
li[role="option"] {
    background-color:#ffffff !important;
    color:#172b45 !important;
    -webkit-text-fill-color:#172b45 !important;
}
div[data-baseweb="popover"] li:hover,
li[role="option"][aria-selected="true"] {
    background-color:#eaf1fb !important;
    color:#102b50 !important;
}

/* Sidebar has a dark background, but white metric cards need dark typography */
section[data-testid="stSidebar"] [data-testid="stMetric"] {
    background:#ffffff !important;
    border:1px solid #dce5ef !important;
    border-radius:10px !important;
}
section[data-testid="stSidebar"] [data-testid="stMetric"] *,
section[data-testid="stSidebar"] [data-testid="stMetric"] label,
section[data-testid="stSidebar"] [data-testid="stMetricLabel"],
section[data-testid="stSidebar"] [data-testid="stMetricValue"],
section[data-testid="stSidebar"] [data-testid="stMetricDelta"] {
    color:#172b45 !important;
}
section[data-testid="stSidebar"] [data-testid="stMetric"] svg {
    fill:#172b45 !important;
}

/* FORCE AHP pairwise selectbox contrast across Streamlit/BaseWeb versions */
html body .stApp [data-testid="stSelectbox"] div[role="combobox"],
html body .stApp [data-testid="stSelectbox"] div[role="combobox"] *,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"],
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] *,
html body .stApp [data-testid="stSelectbox"] input,
html body .stApp [data-testid="stSelectbox"] span {
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
    opacity: 1 !important;
    text-shadow: none !important;
}
html body .stApp [data-testid="stSelectbox"] div[role="combobox"],
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
html body .stApp [data-testid="stSelectbox"] select {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 1px solid #cbd6e4 !important;
    border-radius: 8px !important;
}
html body .stApp [data-testid="stSelectbox"] div[role="combobox"] > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div {
    background: transparent !important;
    background-color: transparent !important;
}
/* The opened option list is white with dark readable labels. */
html body .stApp [data-baseweb="popover"],
html body .stApp [data-baseweb="popover"] *,
html body .stApp ul[role="listbox"],
html body .stApp li[role="option"],
html body .stApp li[role="option"] * {
    background-color: #ffffff !important;
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
}
html body .stApp li[role="option"][aria-selected="true"],
html body .stApp li[role="option"]:hover,
html body .stApp li[role="option"][aria-selected="true"] * {
    background-color: #eaf1fb !important;
    color: #102b50 !important;
    -webkit-text-fill-color: #102b50 !important;
}
/* AHP Pairwise Selectbox - Strong CSS Override */

/* Closed selectbox */
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    color: #172B4D !important;
}

/* Selected value and text */
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
div[data-baseweb="select"] input {
    color: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
}

/* Dropdown arrow */
div[data-baseweb="select"] svg {
    fill: #172B4D !important;
    color: #172B4D !important;
}

/* Open dropdown menu */
div[data-baseweb="popover"],
div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li,
ul[role="listbox"] {
    background-color: #FFFFFF !important;
}

/* Dropdown options */
li[role="option"],
div[role="option"] {
    color: #172B4D !important;
    -webkit-text-fill-color: #172B4D !important;
    background-color: #FFFFFF !important;
}

/* Hover */
li[role="option"]:hover,
div[role="option"]:hover {
    background-color: #E6EEFB !important;
}

</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def badge(text, kind):
    return f'<span class="badge {kind}">{text}</span>'


def type_badge(t):
    return badge("Cost ↓ minimize" if t == "Cost" else "Benefit ↑ maximize", "b-cost" if t == "Cost" else "b-ben")
