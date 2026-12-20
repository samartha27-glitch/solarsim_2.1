import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from solar_sim import calculate_daily_load, calculate_system

st.set_page_config(
    page_title="SolarSim | Rural Healthcare",
    page_icon="☀️",
    layout="wide",
)


# ---------------------------------------------------------------------------
# SolarSim visual theme (presentation only; calculation logic remains unchanged)
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

:root {
    --ss-bg: #05080f;
    --ss-panel: #0b121d;
    --ss-panel-2: #101a29;
    --ss-line: rgba(160, 190, 225, .12);
    --ss-line-strong: rgba(255, 180, 58, .32);
    --ss-text: #e6edf6;
    --ss-muted: #8a9bb0;
    --ss-amber: #ffb43a;
    --ss-orange: #ff7a1a;
    --ss-cyan: #38d6ff;
    --ss-green: #35e0a1;
    --ss-violet: #a78bfa;
}

/* ---------- Base ---------- */
html, body, [class*="css"] {
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}
.stApp {
    background:
      radial-gradient(ellipse 60% 40% at 8% -5%, rgba(255, 150, 30, .13), transparent 60%),
      radial-gradient(ellipse 55% 45% at 100% 0%, rgba(56, 214, 255, .10), transparent 60%),
      radial-gradient(ellipse 50% 40% at 50% 110%, rgba(53, 224, 161, .06), transparent 60%),
      linear-gradient(160deg, #05080f 0%, #080d16 55%, #060a12 100%);
    color: var(--ss-text);
}
.stApp:before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
      linear-gradient(rgba(160,190,225,.035) 1px, transparent 1px),
      linear-gradient(90deg, rgba(160,190,225,.035) 1px, transparent 1px);
    background-size: 46px 46px;
    mask-image: radial-gradient(ellipse at 50% 20%, #000 20%, transparent 75%);
    -webkit-mask-image: radial-gradient(ellipse at 50% 20%, #000 20%, transparent 75%);
    z-index: 0;
}
.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 4rem;
    position: relative;
    z-index: 1;
}
[data-testid="stHeader"] {
    background: rgba(5, 8, 15, .6);
    backdrop-filter: blur(10px);
}
footer, [data-testid="stDecoration"] { visibility: hidden; }
::-webkit-scrollbar { width: 9px; height: 9px; }
::-webkit-scrollbar-track { background: #070b13; }
::-webkit-scrollbar-thumb { background: #1b2a3f; border-radius: 9px; }
::-webkit-scrollbar-thumb:hover { background: #ffb43a; }

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', 'DM Sans', sans-serif !important;
    letter-spacing: -.025em;
    color: #f2f7fd;
}
p, label, .stCaption, [data-testid="stCaptionContainer"] {
    color: #b4c3d6;
}
[data-testid="stCaptionContainer"] { color: #7f90a6; }

/* ---------- Section headings ---------- */
.stApp h2 {
    margin-top: 2.2rem;
    padding: .7rem 1rem;
    font-size: 1.45rem !important;
    border: 1px solid var(--ss-line);
    border-left: 3px solid var(--ss-amber);
    background: linear-gradient(90deg, rgba(255,180,58,.10), rgba(255,180,58,.02) 55%, transparent);
    border-radius: 4px 14px 14px 4px;
    box-shadow: inset 0 1px rgba(255,255,255,.03);
}
.stApp h3 {
    color: #ffd08a !important;
    font-size: 1.12rem !important;
    letter-spacing: .01em;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background:
      radial-gradient(ellipse at 0% 0%, rgba(255,150,30,.10), transparent 45%),
      linear-gradient(180deg, #0a111c 0%, #070c14 100%);
    border-right: 1px solid var(--ss-line);
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .85rem; }
[data-testid="stSidebar"] h2 {
    margin: .6rem 0 .2rem;
    padding: 0 0 .5rem 0;
    font-size: .8rem !important;
    letter-spacing: .22em;
    text-transform: uppercase;
    color: var(--ss-amber) !important;
    border: 0;
    border-bottom: 1px solid var(--ss-line);
    background: none;
    border-radius: 0;
    box-shadow: none;
}
[data-testid="stSidebar"] label p {
    color: #c9d6e6 !important;
    font-weight: 500;
    font-size: .86rem;
}
.ss-brand {
    display: flex;
    align-items: center;
    gap: .75rem;
    padding: .9rem .95rem;
    margin: .2rem 0 .6rem;
    border: 1px solid var(--ss-line-strong);
    border-radius: 16px;
    background: linear-gradient(135deg, rgba(255,180,58,.14), rgba(255,122,26,.05) 60%, rgba(11,18,29,.6));
    box-shadow: 0 10px 30px rgba(255,140,20,.08), inset 0 1px rgba(255,255,255,.05);
}
.ss-brand-logo {
    width: 40px; height: 40px;
    display: grid; place-items: center;
    border-radius: 12px;
    font-size: 1.35rem;
    background: radial-gradient(circle at 35% 30%, #fff1c2, #ffb43a 55%, #ff7a1a);
    box-shadow: 0 0 22px rgba(255,170,40,.45);
}
.ss-brand-name {
    font: 700 1.1rem 'Space Grotesk', sans-serif;
    color: #fff;
    letter-spacing: -.02em;
    line-height: 1.1;
}
.ss-brand-tag {
    font-size: .66rem;
    letter-spacing: .16em;
    text-transform: uppercase;
    color: #9fb1c6;
    margin-top: .2rem;
}
.ss-live {
    display: inline-flex; align-items: center; gap: .45rem;
    font: 600 .66rem 'JetBrains Mono', monospace;
    letter-spacing: .14em;
    color: #35e0a1;
    margin: 0 0 .4rem .2rem;
}
.ss-live:before {
    content: ""; width: 7px; height: 7px; border-radius: 50%;
    background: #35e0a1; box-shadow: 0 0 10px #35e0a1;
    animation: ss-blink 1.8s ease-in-out infinite;
}
@keyframes ss-blink { 50% { opacity: .35; } }

/* ---------- Hero ---------- */
.ss-hero {
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    min-height: 270px;
    padding: 2.4rem 2.6rem;
    margin: .2rem 0 1.8rem 0;
    border: 1px solid var(--ss-line-strong);
    border-radius: 28px;
    background:
      radial-gradient(circle at 82% 40%, rgba(255,170,40,.22), transparent 30%),
      radial-gradient(circle at 96% 95%, rgba(56,214,255,.14), transparent 28%),
      linear-gradient(118deg, #0f1826 0%, #0a121e 55%, #0d1822 100%);
    box-shadow: 0 30px 80px rgba(0,0,0,.45), inset 0 1px rgba(255,255,255,.06);
    animation: ss-rise .7s ease both;
}
.ss-hero:before {
    content: "";
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(255,180,58,.05) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,180,58,.05) 1px, transparent 1px);
    background-size: 38px 38px;
    mask-image: linear-gradient(90deg, transparent 30%, #000 100%);
    -webkit-mask-image: linear-gradient(90deg, transparent 30%, #000 100%);
}
@keyframes ss-rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
.ss-hero-content { position: relative; z-index: 2; max-width: 68%; }
.ss-kicker {
    display: inline-flex; align-items: center; gap: .55rem;
    color: var(--ss-amber);
    font: 600 .72rem 'JetBrains Mono', monospace;
    letter-spacing: .2em;
    text-transform: uppercase;
}
.ss-kicker:before {
    content: ""; width: 8px; height: 8px; border-radius: 50%;
    background: var(--ss-green); box-shadow: 0 0 12px var(--ss-green);
    animation: ss-blink 1.8s ease-in-out infinite;
}
.ss-title {
    margin: .6rem 0 .4rem;
    font: 700 clamp(2.6rem, 5.2vw, 4.4rem) 'Space Grotesk', sans-serif;
    letter-spacing: -.06em;
    line-height: 1;
}
.ss-title span {
    background: linear-gradient(95deg, #ffffff 0%, #ffd9a0 40%, #ffb43a 75%, #ff7a1a 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ss-subtitle { color: #b9c8da; font-size: 1.1rem; max-width: 600px; margin: 0; }
.ss-chips { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: 1.2rem; }
.ss-chip {
    display: inline-block;
    padding: .38rem .8rem;
    border: 1px solid rgba(255,180,58,.28);
    border-radius: 999px;
    background: rgba(255,180,58,.07);
    color: #ffd69a;
    font: 600 .68rem 'JetBrains Mono', monospace;
    letter-spacing: .08em;
}
.ss-chip.cy { border-color: rgba(56,214,255,.3); background: rgba(56,214,255,.07); color: #a6ecff; }
.ss-chip.gr { border-color: rgba(53,224,161,.3); background: rgba(53,224,161,.07); color: #9df3d0; }
.ss-hero-visual {
    position: absolute; right: 5%; top: 50%;
    transform: translateY(-50%);
    width: 280px; height: 230px;
}
.ss-orbit {
    position: absolute; inset: 14px 10px;
    border: 1px solid rgba(255,190,90,.22);
    border-radius: 50%;
    transform: rotate(-22deg);
    animation: ss-spin 40s linear infinite;
}
.ss-orbit:before, .ss-orbit:after {
    content: ""; position: absolute; inset: 20px -12px;
    border: 1px solid rgba(255,190,90,.14); border-radius: 50%;
}
.ss-orbit:after { transform: rotate(58deg); border-color: rgba(56,214,255,.16); }
@keyframes ss-spin { to { transform: rotate(338deg); } }
.ss-sun {
    position: absolute; width: 96px; height: 96px; right: 34px; top: 8px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 32%, #fffbe0, #ffd166 45%, #ff9a2e 80%, #ff7a1a);
    box-shadow: 0 0 40px rgba(255,180,60,.65), 0 0 110px rgba(255,150,30,.30);
    animation: ss-pulse 4s ease-in-out infinite;
}
@keyframes ss-pulse {
    50% { box-shadow: 0 0 56px rgba(255,190,70,.85), 0 0 150px rgba(255,150,30,.42); transform: scale(1.04); }
}
.ss-panel-art {
    position: absolute; left: 8px; bottom: 16px;
    width: 190px; height: 98px;
    transform: skewY(-14deg) rotate(-4deg);
    border: 1px solid rgba(120,210,255,.75);
    border-radius: 6px;
    background:
      linear-gradient(90deg, transparent 24%, rgba(130,220,255,.5) 25%, transparent 26%, transparent 49%, rgba(130,220,255,.5) 50%, transparent 51%, transparent 74%, rgba(130,220,255,.5) 75%, transparent 76%),
      linear-gradient(0deg, transparent 48%, rgba(130,220,255,.5) 49%, transparent 51%),
      linear-gradient(135deg, rgba(30,120,190,.85), rgba(10,40,85,.95));
    box-shadow: 0 18px 40px rgba(0,0,0,.45), 0 0 30px rgba(56,214,255,.15);
}
.ss-panel-art:after {
    content: ""; position: absolute; left: 20px; right: 20px; bottom: -16px; height: 15px;
    border-left: 2px solid rgba(130,220,255,.6); border-right: 2px solid rgba(130,220,255,.6);
}

/* ---------- KPI metrics ---------- */
[data-testid="stMetric"] {
    position: relative; overflow: hidden;
    min-height: 122px;
    padding: 1.1rem 1.2rem;
    border: 1px solid var(--ss-line);
    border-radius: 18px;
    background:
      radial-gradient(circle at 100% 0%, rgba(255,180,58,.10), transparent 45%),
      linear-gradient(150deg, rgba(18,28,43,.95), rgba(10,17,28,.95));
    box-shadow: 0 14px 34px rgba(0,0,0,.28), inset 0 1px rgba(255,255,255,.04);
    transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: var(--ss-line-strong);
    box-shadow: 0 20px 44px rgba(0,0,0,.38), 0 0 26px rgba(255,170,40,.10);
}
[data-testid="stMetric"]:before {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #ffb43a, #ff7a1a 45%, #38d6ff);
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
    color: #8fa2b9 !important;
    font-size: .72rem !important;
    letter-spacing: .12em;
    text-transform: uppercase;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700;
    letter-spacing: -.03em;
    text-shadow: 0 0 24px rgba(255,180,58,.25);
}
[data-testid="stMetricDelta"] { color: #35e0a1 !important; }

/* ---------- Containers ---------- */
[data-testid="stExpander"] {
    border: 1px solid var(--ss-line);
    border-radius: 18px;
    background: linear-gradient(150deg, rgba(16,26,41,.75), rgba(9,15,25,.75));
    overflow: hidden;
}
[data-testid="stExpander"] summary {
    color: #eaf2fb; font-weight: 650; padding: .85rem 1rem;
}
[data-testid="stExpander"] summary:hover { color: var(--ss-amber); }
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--ss-line) !important;
    border-radius: 16px !important;
    background: linear-gradient(150deg, rgba(16,26,41,.7), rgba(9,15,25,.7));
}
[data-testid="stPlotlyChart"] {
    border: 1px solid var(--ss-line);
    border-radius: 20px;
    padding: .6rem;
    background: linear-gradient(150deg, rgba(16,26,41,.8), rgba(8,14,24,.8));
    box-shadow: 0 16px 40px rgba(0,0,0,.3);
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid var(--ss-line);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 12px 32px rgba(0,0,0,.25);
}
iframe[title="st.iframe"], [data-testid="stIFrame"], [data-testid="stCustomComponentV1"] {
    border-radius: 22px;
}

/* ---------- Inputs ---------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
    background: #0d1624 !important;
    border-color: rgba(160,190,225,.16) !important;
    border-radius: 11px !important;
    transition: border-color .15s ease, box-shadow .15s ease;
}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:hover {
    border-color: rgba(255,180,58,.6) !important;
    box-shadow: 0 0 0 3px rgba(255,180,58,.12);
}
.stTextInput input, .stNumberInput input, [data-testid="stNumberInput"] input {
    color: #f2f7fd !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: .92rem;
}
[data-testid="stNumberInput"] button { background: #121d2e !important; color: #ffd08a !important; }
[data-baseweb="slider"] div[role="slider"] {
    background: #ffb43a !important;
    box-shadow: 0 0 0 4px rgba(255,180,58,.22), 0 0 16px rgba(255,170,40,.6) !important;
}
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {
    font-family: 'JetBrains Mono', monospace;
    color: #ffd08a !important;
}

/* ---------- Buttons ---------- */
.stButton > button, .stDownloadButton > button {
    min-height: 2.7rem;
    border: 1px solid rgba(255,180,58,.4);
    border-radius: 12px;
    background: linear-gradient(135deg, rgba(255,180,58,.14), rgba(255,122,26,.08));
    color: #ffe2b4;
    font-weight: 700;
    letter-spacing: .01em;
    box-shadow: 0 8px 22px rgba(255,140,20,.08);
    transition: transform .16s ease, box-shadow .16s ease, background .16s ease, color .16s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #ffb43a;
    color: #1a1204;
    background: linear-gradient(135deg, #ffc65e, #ff8a2a);
    box-shadow: 0 10px 28px rgba(255,150,30,.35);
    transform: translateY(-2px);
}
.stButton > button:active, .stDownloadButton > button:active { transform: translateY(0); }
.stButton > button:focus, .stDownloadButton > button:focus {
    box-shadow: 0 0 0 .2rem rgba(255,180,58,.25);
}
.stDownloadButton > button {
    background: linear-gradient(135deg, #ffc65e, #ff8a2a);
    color: #1a1204;
    border: 0;
    box-shadow: 0 10px 30px rgba(255,150,30,.3);
}

/* ---------- Alerts ---------- */
[data-testid="stAlert"] {
    border-radius: 16px;
    border: 1px solid var(--ss-line);
    backdrop-filter: blur(6px);
}
hr { border-color: rgba(160,190,225,.12); }

/* ---------- Tabs ---------- */
[data-testid="stTabs"] [role="tablist"] { gap: .45rem; border-bottom: 1px solid var(--ss-line); }
[data-testid="stTabs"] button[role="tab"] {
    border: 1px solid transparent; border-radius: 10px 10px 0 0;
    color: #8fa2b9; padding: .55rem .9rem;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #ffe2b4; background: rgba(255,180,58,.10); border-color: rgba(255,180,58,.28);
}

/* ---------- Responsive ---------- */
@media (max-width: 760px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    .ss-hero { min-height: 220px; padding: 1.4rem; }
    .ss-hero-content { max-width: 100%; }
    .ss-hero-visual { opacity: .16; right: -6%; }
    .ss-title { font-size: 2.6rem; }
    [data-testid="stMetric"] { min-height: 96px; }
}
</style>
""", unsafe_allow_html=True)

px.defaults.template = "plotly_dark"

CHART_COLORS = ["#ffb43a", "#38d6ff", "#35e0a1", "#a78bfa"]


def style_fig(fig):
    """Presentation-only chart styling (colours, fonts, grid)."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=CHART_COLORS,
        font=dict(family="DM Sans, sans-serif", color="#b4c3d6", size=13),
        title=dict(font=dict(family="Space Grotesk, sans-serif", size=18, color="#f2f7fd")),
        margin=dict(l=16, r=16, t=64, b=16),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            bgcolor="rgba(0,0,0,0)", title_text="",
        ),
        bargap=0.35,
        hoverlabel=dict(
            bgcolor="#0d1624", bordercolor="#ffb43a",
            font=dict(family="DM Sans, sans-serif", color="#f2f7fd"),
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(160,190,225,.18)", title_font=dict(color="#8fa2b9"))
    fig.update_yaxes(
        gridcolor="rgba(160,190,225,.09)", zerolinecolor="rgba(160,190,225,.18)",
        title_font=dict(color="#8fa2b9"),
    )
    return fig


st.sidebar.markdown("""
<div class="ss-brand">
  <div class="ss-brand-logo">☀</div>
  <div>
    <div class="ss-brand-name">SolarSim</div>
    <div class="ss-brand-tag">Energy design suite</div>
  </div>
</div>
<div class="ss-live">SYSTEM ONLINE</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="ss-hero">
  <div class="ss-hero-content">
    <div class="ss-kicker">RENEWABLE ENERGY DESIGN SUITE&nbsp; / &nbsp;RURAL HEALTHCARE</div>
    <div class="ss-title"><span>☀ SolarSim</span></div>
    <p class="ss-subtitle">Intelligent solar sizing for essential healthcare infrastructure.</p>
    <div class="ss-chips">
      <span class="ss-chip">DESIGN &amp; SIMULATION</span>
      <span class="ss-chip cy">DAILY-ENERGY MODEL</span>
      <span class="ss-chip gr">EDUCATIONAL PROTOTYPE</span>
    </div>
  </div>
  <div class="ss-hero-visual" aria-hidden="true">
    <div class="ss-orbit"></div>
    <div class="ss-sun"></div>
    <div class="ss-panel-art"></div>
  </div>
</div>
""", unsafe_allow_html=True)

def _h(html):
    """Collapse an indented HTML snippet to one line so Markdown renders it as raw HTML."""
    return "".join(line.strip() for line in html.splitlines())


st.markdown("""
<style>
/* ---------- Dashboard components ---------- */
.ss-section {
    display: flex; align-items: center; gap: .8rem;
    margin: .4rem 0 1rem;
    font: 700 .74rem 'JetBrains Mono', monospace;
    letter-spacing: .24em; text-transform: uppercase; color: #ffb43a;
}
.ss-section:after {
    content: ""; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(255,180,58,.45), transparent);
}
.ss-navlabel {
    font: 600 .64rem 'JetBrains Mono', monospace;
    letter-spacing: .24em; color: #6f8198; margin: .9rem 0 .45rem .3rem;
}
.ss-nav { display: flex; flex-direction: column; gap: .25rem; margin: 0 0 1.1rem; }
.ss-nav a {
    display: flex; align-items: center; gap: .75rem;
    padding: .55rem .8rem; border-radius: 12px;
    color: #a9bbd0 !important; text-decoration: none !important;
    font-size: .88rem; font-weight: 500;
    border: 1px solid transparent; transition: all .15s ease;
}
.ss-nav a:hover {
    background: linear-gradient(90deg, rgba(255,180,58,.16), rgba(255,180,58,.03));
    border-color: rgba(255,180,58,.28); color: #fff !important;
    transform: translateX(2px);
}
.ss-nav i {
    font-style: normal; width: 26px; height: 26px; display: grid; place-items: center;
    border-radius: 8px; background: rgba(255,255,255,.05);
    font: 600 .66rem 'JetBrains Mono', monospace; color: #ffb43a;
}
.kpi-card {
    position: relative; overflow: hidden; height: 100%;
    padding: 1.1rem 1.25rem;
    border: 1px solid var(--ss-line); border-radius: 20px;
    background:
      radial-gradient(circle at 100% 0%, rgba(56,214,255,.10), transparent 50%),
      linear-gradient(150deg, rgba(18,28,43,.95), rgba(10,17,28,.95));
    box-shadow: 0 14px 34px rgba(0,0,0,.28), inset 0 1px rgba(255,255,255,.04);
    transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
}
.kpi-card:hover { transform: translateY(-3px); border-color: var(--ss-line-strong); }
.kpi-top { display: flex; justify-content: space-between; align-items: center; }
.kpi-label {
    font: 600 .66rem 'JetBrains Mono', monospace;
    letter-spacing: .15em; text-transform: uppercase; color: #8fa2b9;
}
.kpi-ico {
    width: 34px; height: 34px; display: grid; place-items: center;
    border-radius: 11px; background: rgba(255,180,58,.12); color: #ffb43a; font-size: 1rem;
}
.kpi-val {
    margin-top: .6rem; color: #fff; line-height: 1.1;
    font: 700 2rem 'Space Grotesk', sans-serif; letter-spacing: -.035em;
}
.kpi-val small { font-size: .85rem; color: #8fa2b9; font-weight: 600; margin-left: .35rem; letter-spacing: 0; }
.kpi-sub { margin-top: .35rem; font-size: .78rem; color: #7f90a6; }
.kpi-card.accent {
    background: linear-gradient(135deg, #ffc65e, #ff8a2a);
    border-color: transparent; box-shadow: 0 18px 46px rgba(255,140,30,.30);
}
.kpi-card.accent .kpi-label, .kpi-card.accent .kpi-sub { color: rgba(26,18,4,.72); }
.kpi-card.accent .kpi-val { color: #1a1204; }
.kpi-card.accent .kpi-val small { color: rgba(26,18,4,.65); }
.kpi-card.accent .kpi-ico { background: rgba(26,18,4,.14); color: #1a1204; }
.ss-card-title { font: 700 1.02rem 'Space Grotesk', sans-serif; color: #f2f7fd; margin: 1.1rem 0 .1rem; }
.ss-card-sub { font-size: .78rem; color: #7f90a6; margin: 0 0 .55rem; }
.pm-card {
    padding: 1.15rem 1.25rem; margin-bottom: 1rem;
    border: 1px solid var(--ss-line); border-radius: 20px;
    background: linear-gradient(150deg, rgba(18,28,43,.95), rgba(10,17,28,.95));
    box-shadow: 0 14px 34px rgba(0,0,0,.28), inset 0 1px rgba(255,255,255,.04);
}
.pm-head { display: flex; justify-content: space-between; align-items: center; }
.pm-title { font: 700 1.02rem 'Space Grotesk', sans-serif; color: #f2f7fd; }
.pm-tag {
    padding: .2rem .65rem; border-radius: 999px; font: 600 .62rem 'JetBrains Mono', monospace;
    letter-spacing: .12em; border: 1px solid var(--tc); color: var(--tc);
    background: rgba(255,255,255,.03);
}
.pm-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .6rem; margin-top: .8rem; }
.pm-stat {
    padding: .6rem .8rem; border-radius: 13px;
    background: rgba(255,255,255,.035); border: 1px solid var(--ss-line);
}
.pm-stat small {
    display: block; font: 600 .58rem 'JetBrains Mono', monospace;
    letter-spacing: .15em; color: #8fa2b9; text-transform: uppercase;
}
.pm-stat b { font: 700 1.15rem 'Space Grotesk', sans-serif; color: #fff; letter-spacing: -.02em; }
.pm-stat b span { font-size: .72rem; color: #8fa2b9; font-weight: 600; margin-left: .2rem; }
.cov { display: flex; align-items: center; gap: 1.2rem; }
.cov-ring {
    flex: none; position: relative; width: 98px; height: 98px; border-radius: 50%;
    display: grid; place-items: center;
    background: conic-gradient(#ffb43a var(--p), rgba(255,255,255,.08) 0);
    box-shadow: 0 0 30px rgba(255,170,40,.18);
}
.cov-ring:before { content: ""; position: absolute; inset: 10px; border-radius: 50%; background: #0b121d; }
.cov-ring b { position: relative; font: 700 1.3rem 'Space Grotesk', sans-serif; color: #fff; }
.cov-text small { display: block; color: #8fa2b9; font-size: .78rem; margin-top: .2rem; }
.cov-text strong { font: 700 1.05rem 'Space Grotesk', sans-serif; color: #fff; }
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown(_h("""
<div class="ss-navlabel">NAVIGATION</div>
<div class="ss-nav">
<a href="#ss-overview" target="_self"><i>◈</i>Overview</a>
<a href="#1-define-electrical-loads" target="_self"><i>01</i>Electrical loads</a>
<a href="#2-other-appliances" target="_self"><i>02</i>Appliances</a>
<a href="#3-solar-panel-and-battery-sizing" target="_self"><i>03</i>Panel &amp; battery sizing</a>
<a href="#4-animated-energy-flow-monitor" target="_self"><i>04</i>Energy-flow monitor</a>
<a href="#5-graphs" target="_self"><i>05</i>Graphs</a>
<a href="#6-preliminary-cost-estimate" target="_self"><i>06</i>Cost estimate</a>
<a href="#7-download-results" target="_self"><i>07</i>Download results</a>
</div>
"""), unsafe_allow_html=True)

# Filled in at the very end of the script, once every value has been calculated.
overview = st.container()

st.sidebar.header("System assumptions")
sun_hours = st.sidebar.slider("Peak sun hours per day", 1.0, 7.0, 4.0, 0.5)
performance_ratio = st.sidebar.slider(
    "Overall solar performance factor", 0.50, 0.90, 0.75, 0.05
)
backup_days = st.sidebar.selectbox(
    "Battery backup target (days)", [1, 2, 3], index=1
)
dod = st.sidebar.slider(
    "Permitted battery depth of discharge", 0.40, 0.90, 0.80, 0.05
)
battery_efficiency = st.sidebar.slider(
    "Battery discharge efficiency", 0.80, 0.98, 0.90, 0.01
)
battery_voltage = st.sidebar.selectbox(
    "Nominal battery voltage", [12, 24, 48], index=0
)

st.header("1. Define electrical loads")
st.write(
    "Enter each light and fan separately so that every device can have "
    "its own power rating and daily operating time."
)

def add_device_editor(section, device_number, default_watts, default_hours):
    """Render inputs for one individual appliance."""
    st.markdown(f"**{section} {device_number}**")
    c1, c2 = st.columns(2)
    watts = c1.number_input(
        f"{section} {device_number} power (W)",
        min_value=0.0, max_value=5000.0,
        value=float(default_watts), step=1.0,
        key=f"{section}_{device_number}_watts",
    )
    hours = c2.number_input(
        f"{section} {device_number} use (hours/day)",
        min_value=0.0, max_value=24.0,
        value=float(default_hours), step=0.5,
        key=f"{section}_{device_number}_hours",
    )
    return {
        "name": f"{section} {device_number}",
        "count": 1,
        "watts": watts,
        "hours": hours,
    }

if "led_count" not in st.session_state:
    st.session_state.led_count = 4
if "fan_count" not in st.session_state:
    st.session_state.fan_count = 1

with st.expander("LED lights — individual ratings", expanded=True):
    st.caption("Set a separate wattage and operating time for each LED light.")
    led_cols = st.columns([1, 1, 3])
    if led_cols[0].button("＋ Add LED light", key="add_led"):
        st.session_state.led_count = min(30, st.session_state.led_count + 1)
    if led_cols[1].button("－ Remove last LED", key="remove_led"):
        st.session_state.led_count = max(0, st.session_state.led_count - 1)
    loads = []
    for i in range(1, st.session_state.led_count + 1):
        loads.append(add_device_editor("LED light", i, 5 if i <= 4 else 5, 6))

with st.expander("DC fans — individual ratings", expanded=True):
    st.caption("Set a separate wattage and operating time for each fan.")
    fan_cols = st.columns([1, 1, 3])
    if fan_cols[0].button("＋ Add DC fan", key="add_fan"):
        st.session_state.fan_count = min(20, st.session_state.fan_count + 1)
    if fan_cols[1].button("－ Remove last fan", key="remove_fan"):
        st.session_state.fan_count = max(0, st.session_state.fan_count - 1)
    for i in range(1, st.session_state.fan_count + 1):
        loads.append(add_device_editor("DC fan", i, 15 if i == 1 else 15, 6))

st.header("2. Other appliances")
st.write(
    "Choose equipment commonly found in or considered for a rural healthcare "
    "centre. The suggested wattage is only an editable starting value. "
    "Use the equipment nameplate or manufacturer datasheet for actual ratings."
)

APPLIANCE_PRESETS = {
    "Nebulizer": (100, 0.5),
    "Blood pressure monitor": (10, 0.5),
    "Pulse oximeter": (5, 4),
    "ECG machine": (50, 1),
    "Medical refrigerator": (150, 24),
    "Vaccine refrigerator": (100, 24),
    "Desktop computer": (150, 6),
    "Laptop": (65, 6),
    "Printer": (50, 0.5),
    "Wi-Fi router": (10, 24),
    "Examination light": (10, 4),
    "Emergency light": (5, 8),
    "Water purifier": (25, 1),
    "Water pump": (250, 0.5),
    "Television": (60, 3),
    "Custom appliance": (20, 2),
}

if "other_appliances" not in st.session_state:
    st.session_state.other_appliances = []

selected_appliance = st.selectbox(
    "Select an appliance to add",
    list(APPLIANCE_PRESETS.keys()),
    key="appliance_selector",
)
if st.button("＋ Add selected appliance", key="add_appliance"):
    watts, hours = APPLIANCE_PRESETS[selected_appliance]
    st.session_state.other_appliances.append({
        "name": selected_appliance,
        "watts": float(watts),
        "hours": float(hours),
        "count": 1,
    })

if not st.session_state.other_appliances:
    st.info("No additional appliances selected yet. Choose one above and click Add.")
else:
    for i, appliance in enumerate(st.session_state.other_appliances):
        with st.container(border=True):
            title_col, remove_col = st.columns([5, 1])
            title_col.markdown(f"**{appliance['name']} — item {i + 1}**")
            if remove_col.button("Remove", key=f"remove_appliance_{i}"):
                st.session_state.other_appliances.pop(i)
                st.rerun()

            c1, c2, c3 = st.columns(3)
            appliance["count"] = c1.number_input(
                "Quantity", min_value=1, max_value=100,
                value=int(appliance["count"]), step=1,
                key=f"other_count_{i}",
            )
            appliance["watts"] = c2.number_input(
                "Power per device (W)", min_value=0.0, max_value=10000.0,
                value=float(appliance["watts"]), step=1.0,
                key=f"other_watts_{i}",
            )
            appliance["hours"] = c3.number_input(
                "Hours/day", min_value=0.0, max_value=24.0,
                value=float(appliance["hours"]), step=0.5,
                key=f"other_hours_{i}",
            )

        loads.append({
            "name": appliance["name"],
            "count": appliance["count"],
            "watts": appliance["watts"],
            "hours": appliance["hours"],
        })

daily_load = calculate_daily_load(loads)
load_table = pd.DataFrame([
    {
        "Load": item["name"],
        "Quantity": item["count"],
        "Watts each": item["watts"],
        "Hours/day": item["hours"],
        "Energy (Wh/day)": item["count"] * item["watts"] * item["hours"],
    }
    for item in loads
], columns=["Load", "Quantity", "Watts each", "Hours/day", "Energy (Wh/day)"])
st.subheader("Entered load summary")
st.dataframe(load_table, use_container_width=True, hide_index=True)
st.metric("Total daily energy consumption", f"{daily_load:,.1f} Wh/day")

st.header("3. Solar panel and battery sizing")
c1, c2 = st.columns(2)
with c1:
    panel_choice = st.selectbox(
        "Panel capacity to evaluate",
        [50, 100, 150, 200, 300, 400, 500, 750, 1000, 1500, 2000],
        index=1,
    )
with c2:
    panel_cost_per_w = st.number_input(
        "Panel cost assumption (₹ per W)",
        min_value=0.0, value=40.0, step=5.0,
    )

results = calculate_system(
    daily_load_wh=daily_load,
    peak_sun_hours=sun_hours,
    performance_ratio=performance_ratio,
    backup_days=float(backup_days),
    depth_of_discharge=dod,
    battery_efficiency=battery_efficiency,
    battery_voltage=float(battery_voltage),
    panel_size_w=float(panel_choice),
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Daily energy demand", f"{daily_load:,.1f} Wh")
m2.metric("Estimated required panel size", f"{results.panel_size_w:,.1f} W")
m3.metric("Selected panel generation", f"{results.daily_generation_wh:,.1f} Wh/day")
m4.metric("Battery capacity estimate", f"{results.battery_capacity_ah:,.1f} Ah")

if results.daily_generation_wh >= daily_load:
    st.success("Estimated daily solar generation meets the entered daily load.")
else:
    st.warning(
        "The selected panel's estimated daily generation is below the load. "
        "Consider a larger panel, reduced load or revised assumptions."
    )

st.caption(
    "The battery estimate is a preliminary nominal-capacity calculation. "
    "This model does not simulate hourly battery charging/discharging, "
    "battery ageing, temperature effects or equipment duty cycles."
)


st.header("4. Animated energy-flow monitor")
st.caption("Illustrative operating-point simulation — not live current measurements or an hourly battery model.")
a, b, c = st.columns(3)
sun = a.slider("Instantaneous sunlight (%)", 0, 100, 80)
active = b.slider("Connected load operating (%)", 0, 100, 50)
soc = c.slider("Assumed battery charge (%)", 0, 100, 70)
connected = sum(x["count"] * x["watts"] for x in loads)
pv = panel_choice * performance_ratio * sun / 100
demand = connected * active / 100
floor = (1-dod)*100
charge = max(0, pv-demand) if soc < 100 and results.battery_capacity_wh > 0 else 0
discharge = max(0, demand-pv) if soc > floor and results.battery_capacity_wh > 0 else 0
served = min(demand, pv+discharge)
unused = max(0, pv-served-charge)
status = "Energy deficit" if served < demand-0.001 else "Battery charging" if charge > 0 else "Battery supporting load" if discharge > 0 else "Solar supplying load" if served > 0 else "Standby"

def flow(path, power, color):
    if power <= 0.001:
        return f'<path d="{path}" stroke="#1d2a3d" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 10" fill="none"/>'
    return f'<path d="{path}" stroke="{color}" stroke-opacity=".28" stroke-width="11" stroke-linecap="round" fill="none" filter="url(#glow)"/><path d="{path}" stroke="{color}" stroke-width="4" stroke-linecap="round" stroke-dasharray="8 13" fill="none" class="moving"/><circle r="6" fill="{color}" filter="url(#glow)"><animateMotion dur="2s" repeatCount="indefinite" path="{path}"/></circle>'

import streamlit.components.v1 as components

status_colors = {
    "Energy deficit": "#ff5d5d",
    "Battery charging": "#38d6ff",
    "Battery supporting load": "#ff9a2e",
    "Solar supplying load": "#35e0a1",
    "Standby": "#8a9bb0",
}
status_color = status_colors.get(status, "#8a9bb0")

# Display-only values derived from the numbers computed above
coverage = 100.0 if demand <= 0.001 else min(100.0, served / demand * 100)
bus_amps = abs(charge - discharge) / battery_voltage
ring_c = 2 * 3.14159265 * 38
ring_dash = ring_c * soc / 100

solar_c = "#ffb43a" if sun else "#64748b"
load_c = "#35e0a1" if served > 0.001 else "#64748b"
if charge > 0.001:
    batt_c, batt_state = "#38d6ff", "CHARGING"
elif discharge > 0.001:
    batt_c, batt_state = "#ff9a2e", "DISCHARGING"
else:
    batt_c, batt_state = "#64748b", "IDLE"
unused_c = "#ffd166" if unused > 0.001 else "#64748b"

p_solar = "M 120 136 V 230 Q 120 250 140 250 H 305"
p_load = "M 380 208 V 136"
p_batt_c = "M 455 250 H 620 Q 640 250 640 230 V 136"
p_batt_d = "M 640 136 V 230 Q 640 250 620 250 H 455"
p_unused = "M 380 292 V 368"


def icon_solar(c):
    return (
        f'<circle cx="-15" cy="-17" r="4" fill="{c}"/>'
        f'<path d="M-17 10 L-9 -9 H17 L9 10 Z" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M-13 1 H13 M-3 -9 L-7 10 M6 -9 L2 10" stroke="{c}" stroke-width="1.4" fill="none"/>'
    )


def icon_load(c):
    return (
        f'<path d="M-18 -2 L0 -18 L18 -2 V18 H-18 Z" fill="{c}" fill-opacity=".10" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'
        '<path d="M-6 6 H6 M0 0 V12" stroke="#ff5d5d" stroke-width="4" stroke-linecap="round"/>'
    )


def icon_batt(c):
    fill_w = 26 * soc / 100
    return (
        f'<rect x="-19" y="-11" width="32" height="22" rx="4" fill="none" stroke="{c}" stroke-width="2"/>'
        f'<rect x="13" y="-4" width="4" height="8" rx="1.5" fill="{c}"/>'
        f'<rect x="-16" y="-8" width="{fill_w:.1f}" height="16" rx="2" fill="{c}" fill-opacity=".85"/>'
    )


def icon_bolt(c):
    return f'<path d="M3 -18 L-9 3 H0 L-3 18 L10 -4 H1 Z" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'


def node(cx, cy, r, color, active, icon):
    glow = ' filter="url(#glow)"' if active else ""
    halo = f'<circle cx="{cx}" cy="{cy}" r="{r + 11}" fill="{color}" class="halo"/>' if active else ""
    return (
        halo
        + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#nodefill)" stroke="{color}" stroke-width="2.5"{glow}/>'
        + f'<g transform="translate({cx} {cy})">{icon}</g>'
    )


monitor_css = """
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
<style>
body{margin:0;background:transparent}
.mon{position:relative;overflow:hidden;color:#e6edf6;border:1px solid rgba(120,170,230,.22);border-radius:26px;padding:18px 22px 18px;font-family:'DM Sans',Arial,sans-serif;
background:radial-gradient(ellipse at 50% 0%,rgba(56,150,255,.16),transparent 55%),radial-gradient(ellipse at 100% 100%,rgba(255,150,30,.10),transparent 45%),linear-gradient(160deg,#0c1524,#060a12);
box-shadow:0 26px 64px rgba(0,0,0,.5),inset 0 1px rgba(255,255,255,.05)}
.mon:before{content:"";position:absolute;inset:0;pointer-events:none;background-image:linear-gradient(rgba(140,180,230,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(140,180,230,.04) 1px,transparent 1px);background-size:34px 34px;-webkit-mask-image:radial-gradient(ellipse at 50% 40%,#000 25%,transparent 80%);mask-image:radial-gradient(ellipse at 50% 40%,#000 25%,transparent 80%)}
.top{position:relative;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.brand{font:600 11px 'JetBrains Mono',monospace;letter-spacing:.22em;color:#8fa9c8}
.tab{padding:7px 22px;border-radius:999px;border:1px solid rgba(160,200,255,.25);background:rgba(255,255,255,.05);font:700 13px 'Space Grotesk',sans-serif;letter-spacing:.06em;color:#eaf3ff;box-shadow:0 0 26px rgba(80,160,255,.16)}
.pill{display:inline-flex;align-items:center;gap:8px;padding:6px 14px;border-radius:999px;border:1px solid var(--c);color:var(--c);background:rgba(255,255,255,.03);font:700 13px 'Space Grotesk',sans-serif;box-shadow:0 0 22px color-mix(in srgb,var(--c) 28%,transparent)}
.pill:before{content:"";width:8px;height:8px;border-radius:50%;background:var(--c);box-shadow:0 0 10px var(--c);animation:blink 1.6s ease-in-out infinite}
.stage{position:relative}
.legend{position:relative;display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:6px}
.legend span{display:inline-flex;align-items:center;gap:7px;padding:5px 11px;border-radius:999px;border:1px solid rgba(160,190,225,.14);background:rgba(255,255,255,.03);font:600 12px 'DM Sans',sans-serif;color:#c9d6e6}
.legend i{width:9px;height:9px;border-radius:50%;display:inline-block}
.moving{animation:travel 1s linear infinite}
.halo{opacity:.12;animation:pulse 2.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.spin{animation:spin 18s linear infinite;transform-box:fill-box;transform-origin:center}
@keyframes travel{to{stroke-dashoffset:-42}}
@keyframes blink{50%{opacity:.35}}
@keyframes pulse{50%{opacity:.24;transform:scale(1.1)}}
@keyframes spin{to{transform:rotate(360deg)}}
svg text{font-family:'DM Sans',Arial,sans-serif}
@media(prefers-reduced-motion:reduce){.moving,.pill:before,.halo,.spin{animation:none}}
</style>
"""

svg = monitor_css + f"""
<div class="mon">
<div class="top"><div class="brand">SOLARSIM / ENERGY MONITOR</div><div class="tab">⚡ ENERGY FLOW</div><div class="pill" style="--c:{status_color}">{status}</div></div>
<div class="stage">
<svg viewBox="0 0 760 480" width="100%" style="max-width:880px;display:block;margin:0 auto" role="img" aria-label="Simulated solar, battery and healthcare energy flow">
<defs>
<radialGradient id="nodefill" cx="50%" cy="35%" r="75%"><stop stop-color="#16233a"/><stop offset="1" stop-color="#0a111d"/></radialGradient>
<linearGradient id="hubfill" x2="0" y2="1"><stop stop-color="#14223a"/><stop offset="1" stop-color="#0a1220"/></linearGradient>
<linearGradient id="hubedge" x2="1" y2="1"><stop stop-color="#ffb43a"/><stop offset=".5" stop-color="#6aa8ff"/><stop offset="1" stop-color="#38d6ff"/></linearGradient>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<g stroke="#18263a" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{p_solar}"/><path d="{p_load}"/><path d="{p_batt_c}"/><path d="{p_unused}"/></g>
{flow(p_solar, pv, '#fbbf24')}
{flow(p_load, served, '#34d399')}
{flow(p_batt_c if charge else p_batt_d, charge or discharge, '#38bdf8' if charge else '#fb923c')}
{flow(p_unused, unused, '#fbbf24')}
<g fill="#dbe7f5" stroke="#0a111d" stroke-width="1.5"><circle cx="120" cy="136" r="4.5"/><circle cx="380" cy="136" r="4.5"/><circle cx="640" cy="136" r="4.5"/><circle cx="305" cy="250" r="4.5"/><circle cx="455" cy="250" r="4.5"/><circle cx="380" cy="208" r="4.5"/><circle cx="380" cy="292" r="4.5"/><circle cx="380" cy="368" r="4.5"/></g>

<rect x="295" y="198" width="170" height="104" rx="26" fill="#4aa0ff" class="halo"/>
<rect x="305" y="208" width="150" height="84" rx="20" fill="url(#hubfill)" stroke="url(#hubedge)" stroke-width="2" filter="url(#glow)"/>
<text x="380" y="228" text-anchor="middle" fill="#35e0a1" font-size="10" font-weight="700" style="letter-spacing:.2em">DC BUS · CONTROLLER</text>
<text x="380" y="262" text-anchor="middle" fill="#ffffff" font-size="34" font-weight="700" style="font-family:'Space Grotesk',Arial,sans-serif">{coverage:.0f}%</text>
<text x="380" y="280" text-anchor="middle" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.2em">LOAD COVERED</text>

{node(120, 100, 34, solar_c, sun > 0, icon_solar(solar_c))}
{node(380, 100, 34, load_c, served > 0.001, icon_load(load_c))}
{node(640, 100, 34, batt_c, batt_c != '#64748b', icon_batt(batt_c))}
{node(380, 398, 30, unused_c, unused > 0.001, icon_bolt(unused_c))}

<g text-anchor="middle">
<text x="120" y="30" fill="#ffffff" font-size="20" font-weight="700">{pv:,.1f} W</text><text x="120" y="48" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.18em">SOLAR ARRAY</text>
<text x="380" y="30" fill="#ffffff" font-size="20" font-weight="700">{served:,.1f} / {demand:,.1f} W</text><text x="380" y="48" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.18em">HEALTHCARE CENTRE</text>
<text x="640" y="30" fill="#ffffff" font-size="20" font-weight="700">{charge-discharge:+,.1f} W</text><text x="640" y="48" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.18em">BATTERY · {batt_state}</text>
<text x="380" y="448" fill="#ffffff" font-size="18" font-weight="700">{unused:,.1f} W</text><text x="380" y="466" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.18em">UNUSED SOLAR</text>
</g>

<circle cx="120" cy="385" r="38" fill="none" stroke="#16212f" stroke-width="8"/>
<circle cx="120" cy="385" r="38" fill="none" stroke="#38d6ff" stroke-width="8" stroke-linecap="round" stroke-dasharray="{ring_dash:.1f} {ring_c:.1f}" transform="rotate(-90 120 385)" filter="url(#glow)"/>
<text x="120" y="392" text-anchor="middle" fill="#ffffff" font-size="20" font-weight="700" style="font-family:'Space Grotesk',Arial,sans-serif">{soc}%</text>
<text x="120" y="448" text-anchor="middle" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.18em">BATTERY CHARGE</text>

<rect x="560" y="352" width="160" height="70" rx="16" fill="url(#hubfill)" stroke="rgba(160,200,255,.22)"/>
<text x="640" y="376" text-anchor="middle" fill="#8fa9c8" font-size="10" font-weight="600" style="letter-spacing:.18em">BUS CURRENT</text>
<text x="640" y="404" text-anchor="middle" fill="#ffffff" font-size="22" font-weight="700" style="font-family:'Space Grotesk',Arial,sans-serif">{bus_amps:,.2f} A</text>
</svg>
</div>
<div class="legend"><span><i style="background:#fbbf24"></i>Solar</span><span><i style="background:#34d399"></i>Load supply</span><span><i style="background:#38bdf8"></i>Charging</span><span><i style="background:#fb923c"></i>Discharging</span></div>
</div>
"""
components.html(svg, height=740, scrolling=True)
x1,x2,x3 = st.columns(3)
x1.metric("Unserved load", f"{max(0,demand-served):,.1f} W")
x2.metric("Unused solar power", f"{unused:,.1f} W")
x3.metric("Estimated battery bus current", f"{abs(charge-discharge)/battery_voltage:,.2f} A")
st.caption("Battery charge is manually selected, not tracked over time. Power sharing assumes an ideal DC bus, no controller or battery power limits, and no additional conversion losses. Current is a nominal-voltage bus-side estimate, not measured battery current. AC equipment would require suitable conversion equipment.")

st.header("5. Graphs")
generation_data = pd.DataFrame({
    "Category": ["Daily load", "Solar generation"],
    "Energy (Wh/day)": [daily_load, results.daily_generation_wh],
})
fig1 = px.bar(
    generation_data, x="Category", y="Energy (Wh/day)",
    title="Estimated daily energy: demand versus generation",
    text_auto=".1f",
)
fig1.update_traces(
    marker_color=["#38d6ff", "#ffb43a"],
    marker_line_color="rgba(255,255,255,.25)", marker_line_width=1,
    textfont=dict(color="#f2f7fd", size=14),
)
style_fig(fig1)
st.plotly_chart(fig1, use_container_width=True)

st.markdown("### Scenario comparison")
st.write(
    "Compare the selected panel under lower and higher sunlight conditions. "
    "These are simplified daily-energy scenarios, not weather forecasts."
)
scenarios = []
for scenario_name, hours_factor, load_factor in [
    ("Low sunlight / high load", 0.60, 1.25),
    ("Selected conditions", 1.00, 1.00),
    ("Good sunlight / lower load", 1.20, 0.85),
]:
    scenario_generation = (
        panel_choice * sun_hours * hours_factor * performance_ratio
    )
    scenario_load = daily_load * load_factor
    scenarios.append({
        "Scenario": scenario_name,
        "Generation (Wh/day)": scenario_generation,
        "Demand (Wh/day)": scenario_load,
        "Balance (Wh/day)": scenario_generation - scenario_load,
    })

scenario_df = pd.DataFrame(scenarios)
fig2 = px.bar(
    scenario_df,
    x="Scenario",
    y=["Generation (Wh/day)", "Demand (Wh/day)"],
    barmode="group",
    title="Generation and demand under different scenarios",
)
fig2.update_traces(marker_line_color="rgba(255,255,255,.2)", marker_line_width=1)
style_fig(fig2)
st.plotly_chart(fig2, use_container_width=True)
st.dataframe(scenario_df.round(1), use_container_width=True, hide_index=True)

st.header("6. Preliminary cost estimate")
st.write(
    "Enter indicative prices for planning. Replace these assumptions with "
    "actual supplier quotations before final submission."
)
battery_cost_per_wh = st.number_input(
    "Battery cost assumption (₹ per nominal Wh)",
    min_value=0.0, value=15.0, step=1.0,
)
controller_cost = st.number_input(
    "Charge controller estimate (₹)",
    min_value=0.0, value=700.0, step=100.0,
)
protection_cost = st.number_input(
    "Wires, fuse, switches and mounting (₹)",
    min_value=0.0, value=800.0, step=100.0,
)

panel_cost = panel_choice * panel_cost_per_w
battery_cost = results.battery_capacity_wh * battery_cost_per_wh
total_cost = panel_cost + battery_cost + controller_cost + protection_cost
cost_df = pd.DataFrame({
    "Component": [
        "Solar panel", "Battery (capacity estimate)",
        "Charge controller", "Wiring, protection and mounting",
    ],
    "Estimated cost (₹)": [
        panel_cost, battery_cost, controller_cost, protection_cost,
    ],
})
st.dataframe(cost_df.round(0), use_container_width=True, hide_index=True)
st.metric("Indicative total cost", f"₹{total_cost:,.0f}")

st.header("7. Download results")
summary = pd.DataFrame({
    "Parameter": [
        "Daily energy demand (Wh/day)",
        "Peak sun hours/day",
        "Performance factor",
        "Selected panel (W)",
        "Estimated required panel (W)",
        "Estimated generation (Wh/day)",
        "Backup target (days)",
        "Estimated battery capacity (Wh)",
        "Estimated battery capacity (Ah)",
        "Estimated total cost (₹)",
    ],
    "Value": [
        daily_load, sun_hours, performance_ratio, panel_choice,
        results.panel_size_w, results.daily_generation_wh, backup_days,
        results.battery_capacity_wh, results.battery_capacity_ah, total_cost,
    ],
})
st.dataframe(summary, use_container_width=True, hide_index=True)
st.download_button(
    "Download results as CSV",
    data=summary.to_csv(index=False).encode("utf-8"),
    file_name="solarsim_results.csv",
    mime="text/csv",
)

st.info(
    "Scope note: this is an educational daily-energy sizing model. "
    "Appliance preset wattages are editable examples, not verified ratings. "
    "Medical refrigerators and clinical equipment require nameplate data, "
    "manufacturer specifications and a qualified electrical design review "
    "before real-world use."
)


# ---------------------------------------------------------------------------
# Dashboard overview (presentation only; reuses values calculated above)
# ---------------------------------------------------------------------------
def kpi_card(label, value, unit, sub, icon, accent=False):
    cls = "kpi-card accent" if accent else "kpi-card"
    return _h(f"""
    <div class="{cls}">
      <div class="kpi-top"><span class="kpi-label">{label}</span><span class="kpi-ico">{icon}</span></div>
      <div class="kpi-val">{value}<small>{unit}</small></div>
      <div class="kpi-sub">{sub}</div>
    </div>
    """)


def panel_art(accent):
    """Small perspective solar-panel illustration."""
    lines = ""
    for k in range(1, 6):
        t = k / 6
        lines += f'<path d="M{130 + 160 * t:.1f} 30 L{70 + 160 * t:.1f} 120"/>'
    for k in range(1, 3):
        s = k / 3
        lines += f'<path d="M{130 - 60 * s:.1f} {30 + 90 * s:.1f} H{290 - 60 * s:.1f}"/>'
    return (
        '<svg viewBox="0 0 330 150" width="100%" aria-hidden="true">'
        '<defs><linearGradient id="pmg" x2="1" y2="1"><stop stop-color="#2f8fe0"/><stop offset="1" stop-color="#0c2a52"/></linearGradient>'
        '<radialGradient id="pms"><stop stop-color="#fffbe0"/><stop offset=".6" stop-color="#ffc24a"/><stop offset="1" stop-color="#ff8a2a"/></radialGradient></defs>'
        f'<circle cx="52" cy="40" r="30" fill="{accent}" opacity=".13"/><circle cx="52" cy="40" r="17" fill="url(#pms)"/>'
        '<path d="M70 120 L130 30 H290 L230 120 Z" fill="url(#pmg)" stroke="#7fd3ff" stroke-width="2" stroke-linejoin="round"/>'
        f'<g stroke="#7fd3ff" stroke-opacity=".55" stroke-width="1.2" fill="none">{lines}</g>'
        '<path d="M150 120 V140 M210 120 V140 M135 140 H225" stroke="#5b7391" stroke-width="3" stroke-linecap="round"/>'
        '</svg>'
    )


gen_wh = results.daily_generation_wh
load_wh = daily_load
meets = gen_wh >= load_wh
cov_pct = (gen_wh / load_wh * 100) if load_wh > 0 else 0.0

with overview:
    st.markdown(
        '<div id="ss-overview"></div><div class="ss-section">System overview</div>',
        unsafe_allow_html=True,
    )

    # --- KPI row -----------------------------------------------------------
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi_card("Solar generation", f"{gen_wh:,.0f}", "Wh/day",
                         f"Selected {panel_choice} W panel", "☀", accent=True),
                unsafe_allow_html=True)
    k2.markdown(kpi_card("Daily demand", f"{load_wh:,.0f}", "Wh/day",
                         f"{len(loads)} load item(s) entered", "⚡"),
                unsafe_allow_html=True)
    k3.markdown(kpi_card("Battery capacity", f"{results.battery_capacity_ah:,.0f}", "Ah",
                         f"{battery_voltage} V · {backup_days}-day backup", "🔋"),
                unsafe_allow_html=True)
    k4.markdown(kpi_card("Indicative cost", f"₹{total_cost:,.0f}", "",
                         "Panel, battery, controller, wiring", "₹"),
                unsafe_allow_html=True)

    st.write("")

    # --- Sankey + panel monitoring ----------------------------------------
    col_a, col_b = st.columns([1.9, 1])

    with col_a:
        st.markdown(
            '<div class="ss-card-title" style="margin-top:0">Energy flow</div>'
            '<div class="ss-card-sub">Daily energy balance: solar generation, healthcare load and battery reserve (Wh/day)</div>',
            unsafe_allow_html=True,
        )
        direct = min(gen_wh, load_wh)
        surplus = max(0.0, gen_wh - load_wh)
        deficit = max(0.0, load_wh - gen_wh)
        node_defs = {
            "solar": (f"Solar generation · {gen_wh:,.0f} Wh", "#ffb43a"),
            "load": (f"Healthcare load · {load_wh:,.0f} Wh", "#35e0a1"),
            "surplus": (f"Surplus to battery · {surplus:,.0f} Wh", "#38d6ff"),
            "reserve": (f"Battery reserve · {deficit:,.0f} Wh", "#ff9a2e"),
        }
        link_defs = [
            ("solar", "load", direct, "rgba(255,180,58,.38)"),
            ("solar", "surplus", surplus, "rgba(56,214,255,.34)"),
            ("reserve", "load", deficit, "rgba(255,154,46,.38)"),
        ]
        sk_index, sk_labels, sk_colors = {}, [], []
        sk_src, sk_tgt, sk_val, sk_col = [], [], [], []
        for a_key, b_key, value, color in link_defs:
            if value <= 0:
                continue
            for key in (a_key, b_key):
                if key not in sk_index:
                    sk_index[key] = len(sk_labels)
                    sk_labels.append(node_defs[key][0])
                    sk_colors.append(node_defs[key][1])
            sk_src.append(sk_index[a_key])
            sk_tgt.append(sk_index[b_key])
            sk_val.append(value)
            sk_col.append(color)
        if sk_val:
            fig_sankey = go.Figure(go.Sankey(
                node=dict(label=sk_labels, color=sk_colors, pad=28, thickness=22,
                          line=dict(width=0)),
                link=dict(source=sk_src, target=sk_tgt, value=sk_val, color=sk_col),
                valueformat=",.0f", valuesuffix=" Wh",
            ))
            fig_sankey.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="DM Sans, sans-serif", color="#e6edf6", size=13),
                margin=dict(l=10, r=10, t=10, b=10), height=380,
            )
            st.plotly_chart(fig_sankey, use_container_width=True, key="ov_sankey")
        else:
            st.info("Add loads or choose a panel to see the daily energy flow.")

    with col_b:
        tag_color = "#35e0a1" if meets else "#ff9a2e"
        tag_text = "MEETS LOAD" if meets else "BELOW LOAD"
        ring_p = min(100.0, cov_pct) * 3.6
        st.markdown(_h(f"""
        <div class="pm-card">
          <div class="pm-head"><span class="pm-title">Energy coverage</span><span class="pm-tag" style="--tc:{tag_color}">{tag_text}</span></div>
          <div class="cov" style="margin-top:.9rem">
            <div class="cov-ring" style="--p:{ring_p:.1f}deg"><b>{cov_pct:,.0f}%</b></div>
            <div class="cov-text"><strong>{gen_wh:,.0f} / {load_wh:,.0f} Wh</strong><small>Estimated generation versus daily demand</small></div>
          </div>
        </div>
        <div class="pm-card">
          <div class="pm-head"><span class="pm-title">Solar panel monitoring</span><span class="pm-tag" style="--tc:#ffb43a">{panel_choice} W</span></div>
          {panel_art('#ffb43a')}
          <div class="pm-grid">
            <div class="pm-stat"><small>Required panel</small><b>{results.panel_size_w:,.0f}<span>W</span></b></div>
            <div class="pm-stat"><small>Sun hours</small><b>{sun_hours:g}<span>h/day</span></b></div>
            <div class="pm-stat"><small>Performance</small><b>{performance_ratio * 100:.0f}<span>%</span></b></div>
            <div class="pm-stat"><small>Battery</small><b>{results.battery_capacity_wh:,.0f}<span>Wh</span></b></div>
          </div>
        </div>
        """), unsafe_allow_html=True)

    # --- Analytics row -----------------------------------------------------
    c_load, c_sun, c_cost = st.columns(3)

    with c_load:
        st.markdown(
            '<div class="ss-card-title">Load breakdown</div>'
            '<div class="ss-card-sub">Top consumers by daily energy (Wh/day)</div>',
            unsafe_allow_html=True,
        )
        top_loads = (
            load_table[load_table["Energy (Wh/day)"] > 0]
            .sort_values("Energy (Wh/day)", ascending=False)
            .head(8)
            .iloc[::-1]
        )
        if top_loads.empty:
            st.info("No loads with energy use yet.")
        else:
            fig_loads = px.bar(top_loads, x="Energy (Wh/day)", y="Load",
                               orientation="h", text_auto=".0f")
            fig_loads.update_traces(marker_color="#ffb43a",
                                    textfont=dict(color="#f2f7fd", size=12))
            style_fig(fig_loads)
            fig_loads.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10),
                                    yaxis_title=None)
            st.plotly_chart(fig_loads, use_container_width=True, key="ov_loads")

    with c_sun:
        st.markdown(
            '<div class="ss-card-title">Generation vs sunlight</div>'
            '<div class="ss-card-sub">Selected panel across peak sun hours, against daily demand</div>',
            unsafe_allow_html=True,
        )
        sun_axis = [1 + 0.5 * n for n in range(13)]
        gen_curve = [panel_choice * h * performance_ratio for h in sun_axis]
        fig_sun = go.Figure()
        fig_sun.add_trace(go.Scatter(
            x=sun_axis, y=gen_curve, name="Generation", mode="lines",
            fill="tozeroy", line=dict(color="#ffb43a", width=3),
            fillcolor="rgba(255,180,58,.16)",
        ))
        fig_sun.add_trace(go.Scatter(
            x=sun_axis, y=[load_wh] * len(sun_axis), name="Demand", mode="lines",
            line=dict(color="#38d6ff", width=2.5, dash="dash"),
        ))
        fig_sun.add_trace(go.Scatter(
            x=[sun_hours], y=[panel_choice * sun_hours * performance_ratio],
            name="Selected", mode="markers",
            marker=dict(size=12, color="#ffffff", line=dict(color="#ffb43a", width=3)),
        ))
        style_fig(fig_sun)
        fig_sun.update_layout(height=340, margin=dict(l=10, r=10, t=30, b=10),
                              xaxis_title="Peak sun hours/day", yaxis_title="Wh/day")
        st.plotly_chart(fig_sun, use_container_width=True, key="ov_sun")

    with c_cost:
        st.markdown(
            '<div class="ss-card-title">Cost split</div>'
            '<div class="ss-card-sub">Indicative cost by component (₹)</div>',
            unsafe_allow_html=True,
        )
        if total_cost > 0:
            fig_cost = px.pie(cost_df, names="Component", values="Estimated cost (₹)",
                              hole=0.64, color_discrete_sequence=CHART_COLORS)
            fig_cost.update_traces(textinfo="percent", textfont=dict(color="#0b121d", size=12),
                                   marker=dict(line=dict(color="#0b121d", width=3)))
            style_fig(fig_cost)
            fig_cost.update_layout(
                height=340, margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="h", yanchor="top", y=-0.02, xanchor="center", x=0.5),
                annotations=[dict(text=f"₹{total_cost:,.0f}", x=0.5, y=0.5, showarrow=False,
                                  font=dict(family="Space Grotesk, sans-serif", size=20, color="#ffffff"))],
            )
            st.plotly_chart(fig_cost, use_container_width=True, key="ov_cost")
        else:
            st.info("Enter cost assumptions to see the cost split.")
