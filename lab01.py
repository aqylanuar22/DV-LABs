import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from utils import BLUE, NEUTRAL, ORANGE, PALETTE, key_concepts, insights, lab_header, show, style_axes, task_box

lab_header(1, "Introduction to Data Visualization with Streamlit",
           "Build a first Streamlit app with a side menu, and use buttons to display an image and a graph.")

task_box(
    """
Create a Streamlit app that:
- has a **side menu with at least 3 options**;
- **displays an image** when a button is clicked;
- **displays a graph** (bar or line) when another button is clicked.

**Bonus:** add interactivity (sliders or checkboxes) that changes the data in the graph.
""",
    """
- The **Lab 1 menu** is in the sidebar (under the lab list) with three pages:
  *Introduction*, *Picture Display* and *Data Visualization*.
- Buttons store their state in `st.session_state`, so the picture or chart stays
  visible after another widget changes (a plain `st.button` is only `True` for one rerun).
- The graph page has a bar chart button and a line chart button. **Sliders** edit the
  quantities, and **checkboxes** sort the bars, show value labels and highlight the top seller.
""",
    [
        ("Side menu with ≥ 3 options", "sidebar selectbox *Lab 1 menu* (3 pages)"),
        ("Image on button click", "*Picture Display* page, **Show Picture** button"),
        ("Graph on another button click", "*Data Visualization* page, **Show Bar Chart** and **Show Line Chart** buttons"),
        ("Bonus: sliders / checkboxes", "quantity sliders, plus sort / labels / highlight checkboxes"),
    ],
)

st.divider()
st.sidebar.markdown("---")
st.sidebar.title("Lab 1 menu")
page = st.sidebar.selectbox("Choose a page", ["Introduction", "Picture Display", "Data Visualization"])

for key in ("show_pic", "show_bar", "show_line"):
    st.session_state.setdefault(key, False)

if page == "Introduction":
    st.header("Welcome to the Data Visualization Module")
    st.write("Use the **Lab 1 menu** in the sidebar to explore the picture and graph pages.")
    st.markdown(
        """
**What is data visualization?** The graphical representation of data: charts, graphs and maps
that make patterns, trends and outliers easier to see than in a table of numbers.

**Why it matters**
- *Better understanding*: complex data becomes easier to grasp.
- *Pattern recognition*: trends that are hidden in raw numbers become visible.
- *Communication*: a good chart tells the story of the data quickly.

**Common chart types**
| Chart | Best for |
|---|---|
| Bar chart | comparing categories |
| Line chart | change over time |
| Pie chart | parts of a whole (few categories) |
| Scatter plot | relationship between two numeric variables |
"""
    )

elif page == "Picture Display":
    st.header("Picture Display")
    c1, c2 = st.columns([1, 5])
    if c1.button("Show Picture", type="primary"):
        st.session_state.show_pic = True
    if c2.button("Hide Picture"):
        st.session_state.show_pic = False
    if st.session_state.show_pic:
        st.image(
            "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRJRyDf8ScrOBo--_v10MWvvATZli1A59hRnA&s",
            caption="Roti Canai (image URL from the Lab 1 brief)",
            width=400,
        )
    else:
        st.write("Click **Show Picture** to display the image.")

else:
    st.header("Graph Display: Weekly Fruit Stall Sales")
    st.caption("Fictional practice data.")

    fruits = ["Durian", "Rambutan", "Mangosteen", "Banana", "Papaya"]
    defaults = [12, 30, 18, 25, 9]
    with st.expander("🎚️ Adjust this week's quantities (bonus interactivity)", expanded=True):
        cols = st.columns(len(fruits))
        qty = [cols[i].slider(f, 0, 50, defaults[i], key=f"qty_{f}") for i, f in enumerate(fruits)]
    df = pd.DataFrame({"Fruit": fruits, "Quantity": qty})

    b1, b2, b3 = st.columns([1, 1, 4])
    if b1.button("Show Bar Chart", type="primary"):
        st.session_state.show_bar, st.session_state.show_line = True, False
    if b2.button("Show Line Chart", type="primary"):
        st.session_state.show_bar, st.session_state.show_line = False, True
    if b3.button("Clear"):
        st.session_state.show_bar = st.session_state.show_line = False

    if st.session_state.show_bar:
        o1, o2, o3 = st.columns(3)
        sort = o1.checkbox("Sort from highest to lowest", value=True)
        labels = o2.checkbox("Show value labels", value=True)
        highlight = o3.checkbox("Highlight the top seller", value=True)
        d = df.sort_values("Quantity", ascending=False) if sort else df
        top = d["Quantity"].max()
        colors = [ORANGE if (highlight and q == top) else (NEUTRAL if highlight else BLUE) for q in d["Quantity"]]
        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.bar(d["Fruit"], d["Quantity"], color=colors)
        if labels:
            ax.bar_label(bars, padding=3)
        ax.set_ylim(0, max(55, top * 1.15))
        ax.set_ylabel("Quantity sold (units)")
        top_fruit = d.loc[d["Quantity"].idxmax(), "Fruit"]
        ax.set_title(f"{top_fruit} was the best seller this week" if top > 0 else "No sales this week")
        style_axes(ax)
        show(fig, narrow=True)

    if st.session_state.show_line:
        weeks = st.slider("Number of weeks to show", 4, 12, 8)
        rng = np.random.default_rng(1)
        hist = pd.DataFrame({"Week": np.arange(1, weeks + 1)})
        chosen = st.multiselect("Fruits to plot", fruits, default=fruits[:3])
        fig, ax = plt.subplots(figsize=(8, 4))
        for i, f in enumerate(fruits):
            if f not in chosen:
                continue
            base = df.loc[df["Fruit"] == f, "Quantity"].item()
            series = np.clip(base + rng.normal(0, 4, weeks).cumsum() - np.linspace(0, 0, weeks), 0, None)
            series[-1] = base  # the last week equals the slider value
            ax.plot(hist["Week"], series, color=PALETTE[i], linewidth=2, marker="o", markersize=4)
            ax.annotate(f, (weeks, series[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", color=PALETTE[i], fontsize=9)
        ax.set_xlabel("Week")
        ax.set_ylabel("Quantity sold (units)")
        ax.set_ylim(bottom=0)
        ax.set_xlim(1, weeks + 1.2)
        ax.set_title("Weekly sales trend (final week = slider values)")
        style_axes(ax)
        show(fig, narrow=True)

    if not (st.session_state.show_bar or st.session_state.show_line):
        st.write("Click a button above to display a graph.")

st.divider()
insights([
    "Buttons in Streamlit return `True` only for the rerun right after the click. Saving the click in "
    "`st.session_state` keeps the output on screen while the user changes the sliders.",
    "A **bar chart** suits this week's quantities because the fruits are separate categories. A **line chart** "
    "suits the weekly history because the x-axis is ordered time.",
    "Sorting the bars and colouring only the top seller turns the chart from a list of numbers into a message. "
    "The title states that message directly.",
])

key_concepts(
    [
        ("Streamlit's execution model", "The whole script reruns from top to bottom every time a widget changes. "
         "This is why state that must survive a rerun goes in `st.session_state`."),
        ("Widgets", "`st.button`, `st.slider`, `st.checkbox` and `st.selectbox` return values that the script uses "
         "directly, so interactivity is just Python `if` statements."),
        ("Side menu", "Anything called on `st.sidebar` is drawn in the left panel. A selectbox there acts as a page switcher."),
        ("Chart choice", "Categories → bar; time → line; parts of a whole → pie; two numeric variables → scatter."),
    ],
    [
        ("Why does the chart disappear after moving a slider if you only use `st.button`?",
         "Because the slider causes a rerun, and on that rerun the button is no longer pressed, so it returns `False`. "
         "Storing the click in `st.session_state` fixes it."),
        ("Why does the bar chart start at zero?",
         "Bar length encodes the value, so a non-zero baseline would make differences look bigger than they are."),
    ],
)
