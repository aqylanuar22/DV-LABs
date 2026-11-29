"""Entry point: one Streamlit app that holds all 10 Data Visualization labs."""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent


def page_file(name):
    """Find a page whether it sits in labs/ or directly next to app.py (e.g. after a flat GitHub upload)."""
    for candidate in (ROOT / "labs" / name, ROOT / name):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"Cannot find {name}. Upload it to the repository next to app.py or inside a labs/ folder.")


st.set_page_config(page_title="Data Visualization Labs", page_icon="📊", layout="wide")

# ---- Burgundy look ---------------------------------------------------------
# Colours for the app frame live in .streamlit/config.toml. This block adds the finishing touches,
# and makes Matplotlib figures sit on the same warm background instead of white boxes.
import matplotlib as mpl

mpl.rcParams.update({
    "figure.facecolor": "#FBF7F5", "axes.facecolor": "#FBF7F5", "savefig.facecolor": "#FBF7F5",
    "text.color": "#2B1A20", "axes.labelcolor": "#2B1A20", "axes.titleweight": "bold",
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "xtick.color": "#5C4650", "ytick.color": "#5C4650",
})

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&display=swap');

/* ---------- Fonts: Arial for text, Playfair Display for titles ---------- */
.stApp, .stApp p, .stApp li, .stApp label, .stApp td, .stApp th, .stApp input, .stApp button,
.stApp textarea, .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"] {
    font-family: Arial, Helvetica, sans-serif !important; }
.stApp h1, .stApp h2, .stApp h3 { font-family: 'Playfair Display', Georgia, serif !important; }

/* ---------- Main area ---------- */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background-color: #FBF7F5; }
.stApp { color: #2B1A20; }
.stApp h1 { color: #8C1C3A !important; letter-spacing: -0.5px; }
.stApp h1::after { content: ""; display: block; width: 72px; height: 4px; margin-top: 10px;
                   border-radius: 2px; background: linear-gradient(90deg, #8C1C3A, #D9A05B); }
.stApp h2, .stApp h3 { color: #5A1026 !important; }
.stApp a { color: #8C1C3A; }
[data-testid="stExpander"] details { background: #FFFFFF; border: 1px solid #E6D3D8; border-radius: 10px; }
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E6D3D8; border-left: 5px solid #8C1C3A;
                           border-radius: 10px; padding: 12px 16px; }
[data-testid="stTabs"] button[aria-selected="true"] p { color: #8C1C3A; font-weight: 700; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
    background-color: #F4E9EC !important; border-left: 5px solid #8C1C3A; }
[data-testid="stAlertContentInfo"], [data-testid="stAlertContentInfo"] p { color: #5A1026 !important; }
hr { border-color: #E6D3D8 !important; }

/* ---------- Sidebar: burgundy with light text ---------- */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child { background-color: #5A1026 !important; }
[data-testid="stSidebar"] { border-right: 3px solid #D9A05B; }
[data-testid="stSidebarNav"] a span, [data-testid="stSidebarNav"] a p,
[data-testid="stSidebarNavSeparator"], [data-testid="stNavSectionHeader"], [data-testid="stNavSectionHeader"] * ,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stExpander"] summary p,
[data-testid="stSidebar"] [role="radiogroup"] p,
[data-testid="stSidebar"] [data-testid="stCheckbox"] p,
[data-testid="stSidebarCollapseButton"] span { color: #FBEFF2 !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255, 255, 255, 0.10) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(242, 193, 78, 0.22) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #FFFFFF !important; font-weight: 700; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #F2C14E !important; }
[data-testid="stSidebar"] h1::after { background: #F2C14E; }
[data-testid="stSidebar"] hr { border-color: rgba(255, 255, 255, 0.25) !important; }
[data-testid="stSidebar"] [data-testid="stExpander"] details { background: rgba(255, 255, 255, 0.06);
                                                               border-color: rgba(255, 255, 255, 0.25); }
[data-testid="stSidebar"] [data-testid="stExpander"] summary { background: transparent !important; }
[data-testid="stSidebar"] [data-testid="stExpander"] summary svg { fill: #FBEFF2; color: #FBEFF2; }
/* inputs keep a light box with dark text so they stay readable */
[data-testid="stSidebar"] [data-baseweb="select"] > div, [data-testid="stSidebar"] input {
    background-color: #FFFFFF !important; color: #2B1A20 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #2B1A20; }
[data-testid="stSidebar"] [data-baseweb="tag"] { background-color: #8C1C3A !important; }
[data-testid="stSidebar"] [data-baseweb="tag"] * { color: #FFFFFF !important; }

/* ---------- Name card ---------- */
.dv-badge { font-family: Arial, Helvetica, sans-serif; color: #FBEFF2; font-size: 0.82rem; line-height: 1.5;
            padding: 10px 12px; border-radius: 10px; background: #6E1A33; border: 1px solid #D9A05B; }
.dv-badge b { color: #F2C14E; }
</style>
""")

pages = {
    "Overview": [st.Page(page_file("home.py"), title="Home", icon="🏠", default=True)],
    "Labs": [
        st.Page(page_file("lab01.py"), title="Lab 1: Intro to Streamlit", icon="1️⃣", url_path="lab1"),
        st.Page(page_file("lab02.py"), title="Lab 2: Charts (Tea Sales)", icon="2️⃣", url_path="lab2"),
        st.Page(page_file("lab03.py"), title="Lab 3: Linked Views", icon="3️⃣", url_path="lab3"),
        st.Page(page_file("lab04.py"), title="Lab 4: Explore vs Present", icon="4️⃣", url_path="lab4"),
        st.Page(page_file("lab05.py"), title="Lab 5: High-Dimensional Data", icon="5️⃣", url_path="lab5"),
        st.Page(page_file("lab06.py"), title="Lab 6: Malaysia Map", icon="6️⃣", url_path="lab6"),
        st.Page(page_file("lab07.py"), title="Lab 7: World Map Techniques", icon="7️⃣", url_path="lab7"),
        st.Page(page_file("lab08.py"), title="Lab 8: Sentiment Analysis", icon="8️⃣", url_path="lab8"),
        st.Page(page_file("lab09.py"), title="Lab 9: Chartjunk & Design", icon="9️⃣", url_path="lab9"),
        st.Page(page_file("lab10.py"), title="Lab 10: Framing the Data Story", icon="🔟", url_path="lab10"),
    ],
}

nav = st.navigation(pages, expanded=True)
st.sidebar.html("""<div class="dv-badge"><b>MUHAMMAD AQIL BIN ANUAR</b><br>24000198 · Bachelor of IT<br>
TFB3133/TEB3133 Data Visualization</div>""")
nav.run()
