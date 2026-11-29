"""Entry point: one Streamlit app that holds all 10 Data Visualization labs."""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent


def page_file(name):
    for candidate in (ROOT / "labs" / name, ROOT / name):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"Cannot find {name}.")


st.set_page_config(page_title="Data Visualization Labs", page_icon="📊", layout="wide")

pages = {
    "Overview": [st.Page(page_file("home.py"), title="Home", icon="🏠", default=True)],
    "Labs": [
        st.Page(page_file("lab01.py"), title="Lab 1: Intro to Streamlit", icon="1️⃣", url_path="lab1"),
        st.Page(page_file("lab02.py"), title="Lab 2: Charts (Tea Sales)", icon="2️⃣", url_path="lab2"),
        st.Page(page_file("lab03.py"), title="Lab 3: Linked Views", icon="3️⃣", url_path="lab3"),
        st.Page(page_file("lab04.py"), title="Lab 4: Exploratory vs Presentation", icon="4️⃣", url_path="lab4"),
        st.Page(page_file("lab05.py"), title="Lab 5: High-Dimensional Data", icon="5️⃣", url_path="lab5"),
        st.Page(page_file("lab06.py"), title="Lab 6: Malaysia Population Map", icon="6️⃣", url_path="lab6"),
        st.Page(page_file("lab07.py"), title="Lab 7: World Map Techniques", icon="7️⃣", url_path="lab7"),
        st.Page(page_file("lab08.py"), title="Lab 8: Sentiment Analysis", icon="8️⃣", url_path="lab8"),
        st.Page(page_file("lab09.py"), title="Lab 9: Chartjunk & Design", icon="9️⃣", url_path="lab9"),
        st.Page(page_file("lab10.py"), title="Lab 10: Framing the Data Story", icon="🔟", url_path="lab10"),
    ],
}

nav = st.navigation(pages, expanded=True)
nav.run()
