"""Entry point: one Streamlit app that holds all 10 Data Visualization labs."""
import streamlit as st

st.set_page_config(page_title="Data Visualization Labs", page_icon="📊", layout="wide")

pages = {
    "Overview": [st.Page("labs/home.py", title="Home", icon="🏠", default=True)],
    "Labs": [
        st.Page("labs/lab01.py", title="Lab 1: Intro to Streamlit", icon="1️⃣", url_path="lab1"),
        st.Page("labs/lab02.py", title="Lab 2: Charts (Tea Sales)", icon="2️⃣", url_path="lab2"),
        st.Page("labs/lab03.py", title="Lab 3: Linked Views", icon="3️⃣", url_path="lab3"),
        st.Page("labs/lab04.py", title="Lab 4: Exploratory vs Presentation", icon="4️⃣", url_path="lab4"),
        st.Page("labs/lab05.py", title="Lab 5: High-Dimensional Data", icon="5️⃣", url_path="lab5"),
        st.Page("labs/lab06.py", title="Lab 6: Malaysia Population Map", icon="6️⃣", url_path="lab6"),
        st.Page("labs/lab07.py", title="Lab 7: World Map Techniques", icon="7️⃣", url_path="lab7"),
        st.Page("labs/lab08.py", title="Lab 8: Sentiment Analysis", icon="8️⃣", url_path="lab8"),
        st.Page("labs/lab09.py", title="Lab 9: Chartjunk & Design", icon="9️⃣", url_path="lab9"),
        st.Page("labs/lab10.py", title="Lab 10: Framing the Data Story", icon="🔟", url_path="lab10"),
    ],
}

nav = st.navigation(pages, expanded=True)
nav.run()
