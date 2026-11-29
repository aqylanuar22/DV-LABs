import altair as alt
import geopandas as gpd
import numpy as np
import pandas as pd
import streamlit as st

from utils import DATA, PALETTE, key_concepts, insights, lab_header, task_box

lab_header(3, "Linked Views with Streamlit and Altair",
           "Build interactive linked views, where a choice in one view changes what another view shows.")

task_box(
    """
Run and explore four linked-view examples, chosen from a sidebar menu:
1. **Bar + Scatter**: pick a category to filter a Price vs Quantity scatter plot.
2. **Line + Histogram**: price across records and the distribution of quantity.
3. **Pie + Bar**: sales share by category, and sales by country for a chosen category.
4. **Map + Scatter**: a geographic view of sales, and Sales vs Quantity for a chosen country.
""",
    """
- Kept the brief's four examples and its 200-row generated dataset, with a **fixed random seed** so the insight text always matches the charts.
- **Fixed the map coordinates.** The brief generates latitude 35–55 and longitude −120 to 0, which places
  "Malaysia" and "Thailand" in North America and the Atlantic. Each record is now placed near its real country,
  on a Southeast Asia basemap.
- In each example, the selected category or country is **highlighted in the overview chart** too, so the link between the two views is visible.
- **Extension:** a fifth example uses Altair's own selection, so clicking a bar filters the scatter
  directly, with no drop-down.
""",
    [
        ("Sidebar navigation of examples", "sidebar *Choose an Example*"),
        ("Bar + Scatter", "example 1"),
        ("Line + Histogram", "example 2"),
        ("Pie + Bar", "example 3"),
        ("Map + Scatter", "example 4 (with corrected coordinates)"),
        ("Explore interaction between charts", "example 5: click-to-filter linked views"),
    ],
)

# ---------------------------------------------------------------- data
CATS = ["Appliances", "Furniture", "Clothing", "Games", "Phones"]
CENTRES = {"Malaysia": (3.8, 102.0), "Singapore": (1.35, 103.82), "Indonesia": (-2.5, 113.0),
           "Thailand": (15.0, 101.0), "Brunei": (4.5, 114.7)}
SPREAD = {"Malaysia": 0.7, "Singapore": 0.08, "Indonesia": 3.0, "Thailand": 2.0, "Brunei": 0.2}


@st.cache_data
def make_data(seed=42, n=200):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        "Product Category": rng.choice(CATS, size=n),
        "Sales": rng.integers(50, 500, size=n),
        "Price": rng.integers(5, 100, size=n),
        "Quantity": rng.integers(1, 20, size=n),
        "Country": rng.choice(list(CENTRES), size=n),
    })
    d["Latitude"] = [CENTRES[c][0] + rng.normal(0, SPREAD[c]) for c in d["Country"]]
    d["Longitude"] = [CENTRES[c][1] + rng.normal(0, SPREAD[c]) for c in d["Country"]]
    return d.reset_index().rename(columns={"index": "Index"})


data = make_data()
cat_color = alt.Color("Product Category:N", scale=alt.Scale(domain=CATS, range=PALETTE[:5]))

st.divider()
st.sidebar.markdown("---")
example = st.sidebar.selectbox("Choose an Example", ["Bar + Scatter", "Line + Histogram", "Pie + Bar",
                                                     "Map + Scatter", "Bonus: Click-to-filter"])
st.header(f"Example: {example}")

with st.expander("View the generated data (200 rows)"):
    st.dataframe(data, hide_index=True)

if example == "Bar + Scatter":
    selected = st.selectbox("Select Product Category", CATS)
    bar = alt.Chart(data).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Product Category:N", sort=CATS),
        y=alt.Y("sum(Sales):Q", title="Total sales"),
        color=alt.condition(alt.datum["Product Category"] == selected, cat_color, alt.value("#d5d8dd")),
        tooltip=["Product Category", alt.Tooltip("sum(Sales):Q", title="Total sales")],
    ).properties(title="Total sales by category (selected category highlighted)")
    f = data[data["Product Category"] == selected]
    scatter = alt.Chart(f).mark_circle(size=70, opacity=0.8).encode(
        x="Price:Q", y="Quantity:Q", color=cat_color,
        tooltip=["Product Category", "Price", "Quantity", "Country"],
    ).properties(title=f"Price vs Quantity: {selected} ({len(f)} records)").interactive()
    c1, c2 = st.columns(2)
    c1.altair_chart(bar, width="stretch")
    c2.altair_chart(scatter, width="stretch")
    r = f["Price"].corr(f["Quantity"])
    st.markdown(f"**Reading:** for {selected}, the correlation between price and quantity is **r = {r:.2f}**, "
                "so in this random data price does not predict how many units are bought.")

elif example == "Line + Histogram":
    selected = st.selectbox("Select Product Category for Line Chart", CATS)
    f = data[data["Product Category"] == selected]
    line = alt.Chart(f).mark_line(point=True, strokeWidth=2).encode(
        x=alt.X("Index:Q", title="Record index (order of transactions)"), y="Price:Q", color=cat_color,
        tooltip=["Index", "Price", "Quantity"],
    ).properties(title=f"Price across {selected} records").interactive()
    hist = alt.Chart(f).mark_bar().encode(
        x=alt.X("Quantity:Q", bin=alt.Bin(maxbins=10)), y=alt.Y("count():Q", title="Number of records"),
        color=cat_color, tooltip=[alt.Tooltip("count():Q", title="Records")],
    ).properties(title=f"Distribution of quantity: {selected}")
    c1, c2 = st.columns(2)
    c1.altair_chart(line, width="stretch")
    c2.altair_chart(hist, width="stretch")
    st.markdown(f"**Reading:** {selected} prices range from {f.Price.min()} to {f.Price.max()} (median {f.Price.median():.0f}). "
                "The histogram is roughly flat, which is what uniform random data looks like. Real sales data would usually be skewed.")

elif example == "Pie + Bar":
    category_sales = data.groupby("Product Category", as_index=False)["Sales"].sum()
    selected = st.selectbox("Select Product Category for Bar Chart", CATS)
    pie = alt.Chart(category_sales).mark_arc(innerRadius=0, stroke="white", strokeWidth=2).encode(
        theta="Sales:Q", color=cat_color,
        opacity=alt.condition(alt.datum["Product Category"] == selected, alt.value(1), alt.value(0.35)),
        tooltip=["Product Category", "Sales"],
    ).properties(title="Share of sales by category (selected slice in full colour)")
    f = data[data["Product Category"] == selected]
    bar = alt.Chart(f).mark_bar().encode(
        x=alt.X("Country:N", sort="-y"), y=alt.Y("sum(Sales):Q", title="Total sales"),
        color=alt.value(PALETTE[CATS.index(selected)]), tooltip=["Country", alt.Tooltip("sum(Sales):Q", title="Sales")],
    ).properties(title=f"{selected} sales by country")
    c1, c2 = st.columns(2)
    c1.altair_chart(pie, width="stretch")
    c2.altair_chart(bar, width="stretch")
    top = f.groupby("Country")["Sales"].sum().idxmax()
    share = category_sales.set_index("Product Category").loc[selected, "Sales"] / category_sales.Sales.sum()
    st.markdown(f"**Reading:** {selected} makes up **{share:.0%}** of all sales, and sells most in **{top}**.")

elif example == "Map + Scatter":
    world = gpd.read_file(DATA / "ne_countries.geojson")
    sea = world[world["NAME"].isin(["Malaysia", "Singapore", "Indonesia", "Thailand", "Brunei", "Vietnam",
                                     "Cambodia", "Laos", "Myanmar", "Philippines", "Timor-Leste", "Papua New Guinea"])][["NAME", "geometry"]]
    selected = st.selectbox("Select Country", list(CENTRES))
    proj = dict(type="mercator", center=[108, 5], scale=620)
    base = alt.Chart(alt.Data(values=sea.__geo_interface__["features"])).mark_geoshape(fill="#eef0f3", stroke="#9aa1ab", strokeWidth=0.6).project(**proj)
    points = alt.Chart(data).mark_circle(size=45, opacity=0.85, stroke="white", strokeWidth=0.5).encode(
        latitude="Latitude:Q", longitude="Longitude:Q",
        color=alt.condition(alt.datum.Country == selected, cat_color, alt.value("#c4c8ce")),
        tooltip=["Country", "Product Category", "Sales"],
    ).project(**proj)
    map_view = (base + points).properties(height=420, title=f"Sales records across Southeast Asia ({selected} highlighted)")
    f = data[data["Country"] == selected]
    scatter = alt.Chart(f).mark_circle(size=70, opacity=0.8).encode(
        x="Sales:Q", y="Quantity:Q", color=cat_color, tooltip=["Product Category", "Sales", "Quantity"],
    ).properties(height=420, title=f"Sales vs Quantity in {selected} ({len(f)} records)").interactive()
    c1, c2 = st.columns([3, 2])
    c1.altair_chart(map_view, width="stretch")
    c2.altair_chart(scatter, width="stretch")
    st.markdown(f"**Reading:** {selected} has {len(f)} of the 200 records and total sales of {f.Sales.sum():,}. "
                "The map answers *where*; the scatter answers *what happens there*.")

else:
    st.markdown("**Click a bar** to filter the scatter plot. Shift-click to select several. Click empty space to reset. "
                "This is a *true* linked view: the selection lives inside the chart, not in a separate widget.")
    pick = alt.selection_point(fields=["Product Category"], name="pick")
    bar = alt.Chart(data).mark_bar().encode(
        x=alt.X("Product Category:N", sort=CATS), y=alt.Y("sum(Sales):Q", title="Total sales"),
        color=alt.condition(pick, cat_color, alt.value("#d5d8dd")),
        tooltip=["Product Category", alt.Tooltip("sum(Sales):Q", title="Total sales")],
    ).add_params(pick).properties(width=300, height=320, title="Click a category")
    scatter = alt.Chart(data).mark_circle(size=60, opacity=0.8).encode(
        x="Price:Q", y="Quantity:Q", color=cat_color, tooltip=["Product Category", "Price", "Quantity", "Country"],
    ).transform_filter(pick).properties(width=420, height=320, title="Price vs Quantity (filtered by the bar chart)")
    st.altair_chart(bar | scatter)

st.divider()
cat_tot = data.groupby("Product Category")["Sales"].sum().sort_values(ascending=False)
insights([
    f"**{cat_tot.index[0]}** has the highest total sales ({cat_tot.iloc[0]:,}) and **{cat_tot.index[-1]}** the lowest "
    f"({cat_tot.iloc[-1]:,}). Because the data is uniformly random, the gap between categories reflects chance, not real demand.",
    "Linked views let you move from an **overview** (bar, pie, map) to **detail** (scatter, histogram) without losing context. "
    "This is Shneiderman's mantra: *overview first, zoom and filter, then details on demand*.",
    "Highlighting the chosen category in the overview chart matters: without it, the reader cannot see which part of the overview the detail chart belongs to.",
    "Checking that data is plausible is part of visualising it. The original map coordinates would have shown Southeast Asian sales in North America, "
    "and the chart would have looked fine while being wrong.",
])

key_concepts(
    [
        ("Linked views", "Two or more charts of the same data, where an action in one (select, filter, hover) updates the others."),
        ("Widget-linked vs chart-linked", "Examples 1–4 link through a Streamlit widget (the script reruns with filtered data). "
         "Example 5 links inside Altair with `selection_point` + `transform_filter`, so it updates instantly in the browser."),
        ("Brushing and linking", "Selecting marks in one view (brushing) and highlighting the same records elsewhere (linking)."),
        ("Grammar of graphics", "Altair describes a chart as data + mark (bar, circle, arc, line) + encodings (x, y, color, theta)."),
        ("`.interactive()`", "Adds pan and zoom on scales. It is not the same as linking."),
    ],
    [
        ("What is the advantage of linked views over one big chart?",
         "Each view stays simple and uses the best chart for its question, and the link keeps them connected to the same records."),
        ("Why did you change the latitude and longitude?",
         "The brief's random coordinates did not match the country labels. A map that puts data in the wrong place misleads, so I placed each record near its real country."),
    ],
)
