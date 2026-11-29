import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from utils import DATA, key_concepts, insights, lab_header, task_box

lab_header(6, "Visualizing Population Distribution using Streamlit",
           "Visualise population distribution across Malaysia's states with GeoPandas and Folium, and see how changes to the data "
           "and the map settings affect the result.")

task_box(
    """
- **Task 1:** run the example: random population per state shown as a Folium choropleth.
- **Task 2:** experiment:
  1. change the **population range** (e.g. 1–10 million);
  2. map a **different dataset** (e.g. **GDP**);
  3. change the **colour scheme** (YlOrRd → BuGn, Blues, Greens…);
  4. **add more states** (or imaginary ones) and see the effect.
- **Task 3:** a short **reflection (~300 words)** on how the changes affected the map.
""",
    """
- Every experiment in Task 2 is a **control** above the map, so the lecturer can try each change live instead of reading about it.
- A **random seed** makes each "random" dataset reproducible, so the map and the written reflection match.
- **Data-joining check.** The boundary file calls Penang *"Pulau Pinang"*, but the brief's data says *"Penang"*.
  Folium leaves an unmatched state **blank, with no error**. I built a join-check table to catch this, and a name mapping to fix it.
- Hover tooltips show each state's name and value, which the brief's version does not have.
- **Extension:** an optional **real** dataset (Census 2020 population) for comparison with the random data.
""",
    [
        ("Task 1: run the example", "default settings = the brief's code (500k–5M, YlOrRd)"),
        ("Task 2.1: change the range", "*Value range* slider (preset button for 1M–10M)"),
        ("Task 2.2: different dataset (GDP)", "*Dataset* → GDP"),
        ("Task 2.3: colour scheme", "*Colour scheme* drop-down"),
        ("Task 2.4: add more states", "*Add imaginary states* control and the explanation below the map"),
        ("Task 3: reflection (~300 words)", "*Reflection* section"),
    ],
)

STATES = ["Johor", "Kedah", "Kelantan", "Melaka", "Negeri Sembilan", "Pahang", "Penang", "Perak", "Perlis",
          "Sabah", "Sarawak", "Selangor", "Terengganu", "Kuala Lumpur", "Labuan", "Putrajaya"]
# Population by state, Census 2020 (Department of Statistics Malaysia), rounded.
CENSUS_2020 = {"Selangor": 6994000, "Johor": 4010000, "Sabah": 3419000, "Perak": 2496000, "Sarawak": 2454000,
               "Kedah": 2131000, "Kuala Lumpur": 1982000, "Kelantan": 1793000, "Penang": 1740000, "Pahang": 1591000,
               "Negeri Sembilan": 1200000, "Terengganu": 1149000, "Melaka": 998000, "Perlis": 285000,
               "Putrajaya": 109000, "Labuan": 95000}
IMAGINARY = ["Pulau Harapan", "Tanah Tinggi Baru", "Bandar Impian"]
NAME_FIX = {"Pulau Pinang": "Penang"}  # boundary-file name -> name used in the data


@st.cache_data
def load_map():
    gdf = gpd.read_file(DATA / "malaysia_states.geojson")
    gdf["file_name"] = gdf["name"]
    return gdf


def generate_population_data(states, low, high, seed):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({"State": states, "Population": rng.integers(low, high, size=len(states))})


def generate_gdp_data(states, low, high, seed):
    rng = np.random.default_rng(seed + 1)
    return pd.DataFrame({"State": states, "GDP": rng.integers(low, high, size=len(states))})


st.divider()
st.header("Malaysia Population Distribution Map")

c1, c2, c3 = st.columns(3)
dataset = c1.selectbox("Dataset (Task 2.2)", ["Population (random)", "GDP per capita, RM (random)", "Population, Census 2020 (real)"])
fill = c2.selectbox("Colour scheme (Task 2.3)", ["YlOrRd", "BuGn", "Blues", "Greens", "PuRd", "YlGnBu"])
seed = c3.number_input("Random seed", 0, 9999, 7, help="Same seed = same random numbers, so results are reproducible.")

d1, d2, d3 = st.columns([2, 1, 1])
st.session_state.setdefault("pop_range", (500_000, 5_000_000))
if dataset.startswith("Population (random)"):
    if d2.button("Preset: 1M–10M (Task 2.1)"):
        st.session_state["pop_range"] = (1_000_000, 10_000_000)
    if d3.button("Reset: 500k–5M (brief)"):
        st.session_state["pop_range"] = (500_000, 5_000_000)
    low, high = d1.slider("Value range (Task 2.1)", 100_000, 10_000_000, step=100_000, format="%d", key="pop_range")
elif dataset.startswith("GDP"):
    low, high = d1.slider("Value range (Task 2.1)", 5_000, 150_000, (10_000, 100_000), step=5_000, format="%d")
else:
    low = high = None
    d1.info("Real data: the range and seed controls do not apply.")

extra = st.multiselect("Add imaginary states (Task 2.4)", IMAGINARY)
fix_names = st.checkbox("Fix the Penang / Pulau Pinang name mismatch", value=True)

states = STATES + extra
if dataset.startswith("Population (random)"):
    data = generate_population_data(states, low, high, seed)
elif dataset.startswith("GDP"):
    data = generate_gdp_data(states, low, high, seed)
else:
    data = pd.DataFrame({"State": STATES, "Population": [CENSUS_2020[s] for s in STATES]})
    if extra:
        rng = np.random.default_rng(seed)
        data = pd.concat([data, pd.DataFrame({"State": extra, "Population": rng.integers(100_000, 8_000_000, len(extra))})])
value_col = data.columns[1]

gdf = load_map().copy()
gdf["name"] = gdf["file_name"].replace(NAME_FIX) if fix_names else gdf["file_name"]
merged = gdf.merge(data, left_on="name", right_on="State", how="left")
merged[value_col] = merged[value_col].astype("float")


def plot_map(malaysia_map, data):
    m = folium.Map(location=[4.2105, 108.9758], zoom_start=6, tiles="OpenStreetMap")
    folium.Choropleth(
        geo_data=malaysia_map.to_json(),
        name="Distribution",
        data=data,
        columns=["State", value_col],
        key_on="feature.properties.name",
        fill_color=fill,
        fill_opacity=0.75,
        line_opacity=0.4,
        nan_fill_color="#ffffff",
        nan_fill_opacity=0.9,
        legend_name=f"{dataset}",
    ).add_to(m)
    folium.GeoJson(
        malaysia_map[["name", value_col, "geometry"]].fillna({value_col: -1}).to_json(),
        style_function=lambda f: {"fillOpacity": 0, "weight": 0},
        tooltip=folium.GeoJsonTooltip(fields=["name", value_col], aliases=["State", value_col], localize=True),
    ).add_to(m)
    return m


left, right = st.columns([3, 2])
with left:
    st_folium(plot_map(merged, data), height=480, width=None, returned_objects=[], key=f"map_{fill}_{value_col}")
    st.caption("Boundaries: Natural Earth Admin-1 (1:10m), simplified. Hover over a state to see its value. "
               "A white state means no data matched it.")
with right:
    st.write(f"**Data for states ({value_col})**")
    st.dataframe(data.sort_values(value_col, ascending=False), hide_index=True, height=300,
                 column_config={value_col: st.column_config.NumberColumn(format="localized")})
    matched = set(gdf["name"]) & set(data["State"])
    no_shape = sorted(set(data["State"]) - set(gdf["name"]))
    no_data = sorted(set(gdf["name"]) - set(data["State"]))
    st.write("**Join check (data ↔ map)**")
    st.markdown(f"- Matched: **{len(matched)} of {len(gdf)}** map states")
    st.markdown(f"- In the data but **no boundary** (not drawn): {', '.join(no_shape) if no_shape else 'none'}")
    st.markdown(f"- On the map but **no data** (blank): {', '.join(no_data) if no_data else 'none'}")

if extra:
    st.warning(f"The imaginary states ({', '.join(extra)}) appear in the table but **not on the map**, because the GeoJSON file has no "
               "shape for them. A choropleth can only colour areas that exist in the boundary file. They still change the "
               "**colour scale**, though: the legend bins are computed from all values, including theirs.")
if not fix_names:
    st.error("Penang is blank: the data says 'Penang' but the boundary file says 'Pulau Pinang', so `key_on` finds no match.")

# ---------------------------------------------------------------- insights and reflection
st.divider()
real = pd.Series(CENSUS_2020).sort_values(ascending=False)
insights([
    "With **random** data the map shows no geographic pattern. Neighbouring states are no more alike than distant ones, which is what to expect from noise.",
    f"With the **real Census 2020** data, a clear pattern appears: **Selangor** ({real['Selangor'] / 1e6:.1f} M) dominates, followed by Johor and Sabah, "
    "and the West Coast urban corridor stands out. Small federal territories such as Kuala Lumpur and Putrajaya are hard to see at this zoom, so a "
    "choropleth of raw totals under-represents dense, small areas.",
    "Large states like Sarawak and Pahang **look** important because of their area, not their values. This is a known bias of choropleth maps; "
    "density (people per km²) or a cartogram would be a fairer view.",
])

st.subheader("📝 Task 3: reflection on the changes")
st.markdown(
    """
**Changing the population range.** Moving from 500,000–5,000,000 to 1,000,000–10,000,000 doubled every value,
but the map looked almost the same. Folium splits the colour scale into bins between the minimum and maximum of
the data, so the colours show **relative** position, not absolute size. Only the legend numbers changed. This
shows why a reader must always check the legend: two maps that look identical can describe very different values.

**Switching to GDP.** The map structure stayed the same, but the legend, units and meaning changed. Since the GDP numbers
were random, the "rich" and "poor" states moved around with no link to the population map. A map always looks
convincing, even when the data behind it is meaningless, so the data source must be stated on the chart.

**Changing the colour scheme.** YlOrRd has strong contrast and reads as "hot = high", which suits population. BuGn,
Blues and Greens are calmer single-hue schemes, but the lightest bins are hard to tell apart against the
white background. All of them are **sequential**, which is correct because population is ordered from low to high. A
diverging or rainbow scheme would suggest a meaningful midpoint that does not exist.

**Adding states.** Imaginary states appeared in the table but not on the map, because the boundary file has no
polygon for them. They still affected the map: when an imaginary state received an extreme value, the legend range
stretched and the real states were squeezed into fewer colours. The same thing happened with Penang. The data
called it "Penang" and the file called it "Pulau Pinang", so it stayed blank without any error until I mapped the
names. In this lab, **the join between data and geometry** mattered as much as the visual design.
"""
)

key_concepts(
    [
        ("Choropleth map", "A map where each area is shaded by a data value. Best for rates and densities; misleading for raw totals, because big areas dominate visually."),
        ("GeoJSON and `key_on`", "GeoJSON stores shapes plus properties. `key_on='feature.properties.name'` tells Folium which property "
         "to match with the data's `State` column. Any mismatch (spelling, language, spacing) leaves the area blank."),
        ("Classification (binning)", "The continuous values are grouped into a few colour classes. Changing the bins changes the map, "
         "so the same data can look very different."),
        ("Sequential colour schemes", "One hue from light to dark, for ordered data with no meaningful midpoint, such as population or GDP."),
        ("Reproducibility", "`np.random.default_rng(seed)` makes 'random' data the same every run, so a chart and its explanation stay consistent."),
    ],
    [
        ("Why did the map look the same when you changed the range?", "Because the colours are assigned relative to the data's min and max. Scaling all "
         "values keeps their relative positions, so only the legend changes."),
        ("Why was Penang blank?", "The join key did not match ('Penang' vs 'Pulau Pinang'). Choropleths fail silently on mismatched keys, so you must check the join."),
        ("What would be a better measure than total population?", "Population density, people per km², because it removes the effect of state size."),
    ],
)
