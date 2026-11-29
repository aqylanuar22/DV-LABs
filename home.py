import streamlit as st

from utils import COURSE, PROGRAMME, STUDENT_ID, STUDENT_NAME

st.title("📊 Data Visualization Lab Portfolio")
st.caption(COURSE)
st.markdown(f"**Student:** {STUDENT_NAME}  \n**Student ID:** {STUDENT_ID}  \n**Programme:** {PROGRAMME}")

st.markdown(
    """
This app holds all ten lab assignments in one place. Pick a lab from the sidebar.
Every lab page follows the same layout, so each one is quick to review:

1. **Objective**: what the lab is meant to teach.
2. **The task and my approach**: what the brief asks for and how I tackled it,
   with a checklist that maps each requirement to the part of the page that meets it.
3. **Visualisations**: the working, interactive charts.
4. **Insights**: what the charts show, and the written answers the brief asks for.
5. **Key concepts**: the ideas behind the lab, in short notes.
"""
)

st.subheader("Lab index")
labs = [
    ("1", "Intro to Streamlit", "Side menu, image button, chart button, slider + checkbox bonus", "Streamlit, Matplotlib"),
    ("2", "Charts with Streamlit", "Tea sales analysis: highlighted bar chart, pie chart, slider and dropdown filters", "Matplotlib"),
    ("3", "Linked Views", "Bar + Scatter, Line + Histogram, Pie + Bar, Map + Scatter, plus a click-to-filter view", "Altair"),
    ("4", "Exploratory vs Presentation", "Interactive scatter, static bar, linked highlighting, occupation counts, findings", "Altair"),
    ("5", "High-Dimensional Data", "Mosaic, trellis, heatmap, multivariate scatter, parallel coordinates, 3D, box/violin", "Plotly, Altair, Seaborn"),
    ("6", "Malaysia Population Map", "Folium choropleth of population and GDP, ranges, colour schemes, extra states", "GeoPandas, Folium"),
    ("7", "World Map Techniques", "Map cosmetics, visual hierarchy, choropleth with log scale, map projections", "GeoPandas, Matplotlib"),
    ("8", "Sentiment Analysis", "VADER labels, word cloud, stop words, label audit, negation test, topics", "VADER, WordCloud"),
    ("9", "Design Principles & Chartjunk", "Cluttered vs improved chart, truncated axis, crowding test, critique", "Matplotlib"),
    ("10", "Framing the Data Story", "Audience-focused chart, reframing, alternative highlights, feedback", "Matplotlib"),
]
st.dataframe(
    {"Lab": [l[0] for l in labs], "Topic": [l[1] for l in labs],
     "What's inside": [l[2] for l in labs], "Main libraries": [l[3] for l in labs]},
    hide_index=True,
)

st.subheader("Data used")
st.markdown(
    """
- **Labs 1–4, 6, 8–10:** the sample data given in each lab brief, or fictional data generated in code
  (with a fixed random seed so the charts and the insight text always match).
- **Lab 5:** the Seaborn *tips* dataset (as the brief specifies) and the Seaborn *penguins* dataset as the replacement dataset.
- **Lab 6:** Malaysia state boundaries from Natural Earth (Admin-1, 1:10m), saved as `data/malaysia_states.geojson`.
- **Lab 7:** Natural Earth *Admin-0 Countries* (1:110m), saved as `data/ne_countries.geojson`, including its real population estimates.
"""
)
st.caption("Built with Streamlit. Source code is in the GitHub repository linked to this app.")
