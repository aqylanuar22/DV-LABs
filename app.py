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
h1, h2, h3 { font-family: 'Playfair Display', Georgia, serif !important; }
h1 { color: #8C1C3A !important; letter-spacing: -0.5px; }
h1::after { content: ""; display: block; width: 72px; height: 4px; margin-top: 10px;
            border-radius: 2px; background: linear-gradient(90deg, #8C1C3A, #D9A05B); }
h2, h3 { color: #5A1026 !important; }
[data-testid="stSidebar"] { border-right: 3px solid #D9A05B; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(242, 193, 78, 0.18); }
[data-testid="stExpander"] details { background: #FFFFFF; border: 1px solid #E6D3D8; border-radius: 10px; }
[data-testid="stExpander"] summary:hover { color: #8C1C3A; }
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E6D3D8; border-left: 5px solid #8C1C3A;
                           border-radius: 10px; padding: 12px 16px; }
[data-testid="stTabs"] button[aria-selected="true"] p { color: #8C1C3A; font-weight: 700; }
[data-testid="stAlert"] { border-left: 5px solid #8C1C3A; }
hr { border-color: #E6D3D8 !important; }
.dv-badge { color: #FBEFF2; font-size: 0.82rem; line-height: 1.45; padding: 10px 12px; border-radius: 10px;
            background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(242, 193, 78, 0.45); }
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
