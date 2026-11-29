import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from utils import DATA, key_concepts, insights, lab_header, show, task_box

lab_header(7, "Interactive Map Visualization Examples",
           "Create and customise world maps in Streamlit: map cosmetics, visual hierarchy, choropleth maps and geographic projections.")

task_box(
    """
Using the Natural Earth **Admin-0 countries** dataset, build a sidebar-driven app with four map types:
1. **Map cosmetics**: styled colours, borders and background.
2. **Map visual hierarchy**: highlight chosen countries.
3. **Choropleth map**: population density with a colour-scheme choice and a **log transformation** option.
4. **Geo projection**: re-project the map and compare projections.
""",
    """
- Followed the brief's structure (sidebar radio → four map types) using GeoPandas + Matplotlib.
- Used the dataset's **real population estimates** (`POP_EST`, mostly 2019). The brief's code only generates random
  numbers if that column is missing, and in this file it exists in upper case.
- **Corrected the density calculation.** The brief divides by `geometry.area` in degrees², and a degree covers less ground
  near the poles, so northern countries get inflated densities. I compute area in km² in an **equal-area projection** (EPSG:6933).
  A toggle shows the brief's version for comparison.
- The brief uses `projection_options` without defining it. I defined six projections with their EPSG/ESRI codes and the property each one keeps.
- Added user controls for every map: colours, line width, highlight style and Antarctica on/off.
""",
    [
        ("Sidebar map-type selection", "sidebar *Select Map Type*"),
        ("1. Map cosmetics", "*Map Cosmetics*: colour pickers and line width"),
        ("2. Visual hierarchy (highlight countries)", "*Map Visual Hierarchy*: multiselect, brief style vs improved style"),
        ("3. Choropleth with colour scheme + log", "*Choropleth Map*"),
        ("4. Geo projections", "*Geo Projection*: 6 projections"),
    ],
)


@st.cache_data
def load_data():
    gdf = gpd.read_file(DATA / "ne_countries.geojson")
    gdf = gdf.rename(columns={"POP_EST": "pop_est", "NAME": "name"})
    if "pop_est" not in gdf.columns:  # brief's fallback, kept for completeness
        np.random.seed(0)
        gdf["pop_est"] = np.random.randint(1e6, 1e9, size=len(gdf))
    gdf["area_km2"] = gdf.to_crs("EPSG:6933").area / 1e6
    gdf["area_deg2"] = gdf.geometry.area
    gdf["density_km2"] = gdf["pop_est"] / gdf["area_km2"]
    gdf["density_deg2"] = gdf["pop_est"] / gdf["area_deg2"]
    return gdf[["name", "CONTINENT", "pop_est", "POP_YEAR", "area_km2", "area_deg2", "density_km2", "density_deg2", "geometry"]]


projection_options = {
    "Plate Carrée / WGS 84 (EPSG:4326)": "EPSG:4326",
    "Web Mercator (EPSG:3857)": "EPSG:3857",
    "Mollweide (ESRI:54009)": "ESRI:54009",
    "Robinson (ESRI:54030)": "ESRI:54030",
    "Equal Earth (EPSG:8857)": "EPSG:8857",
    "Winkel Tripel (ESRI:54042)": "ESRI:54042",
}
PROJ_NOTES = {
    "EPSG:4326": "Treats longitude and latitude as x and y. Simple, but it stretches shapes and areas away from the equator.",
    "EPSG:3857": "Conformal: it keeps local **angles and shapes**, which is why web maps use it for navigation, but it hugely inflates areas near the poles "
                 "(Greenland looks as big as Africa, though Africa is about 14 times larger).",
    "ESRI:54009": "**Equal-area**: country sizes are true, so it suits choropleths and density maps. Shapes are squashed near the edges.",
    "ESRI:54030": "A **compromise**: neither equal-area nor conformal, but balances distortion. National Geographic used it for years.",
    "EPSG:8857": "**Equal-area** and modern (2018). It keeps true sizes with a familiar look, which makes it a good default for thematic world maps.",
    "ESRI:54042": "A compromise projection with low overall distortion. National Geographic's current standard.",
}

gdf = load_data()

st.sidebar.markdown("---")
st.sidebar.header("Choose a Map Type")
map_type = st.sidebar.radio("Select Map Type", ["Map Cosmetics", "Map Visual Hierarchy", "Choropleth Map", "Geo Projection"])
st.divider()
st.header(map_type)

if map_type == "Map Cosmetics":
    c1, c2, c3, c4 = st.columns(4)
    land = c1.color_picker("Land colour", "#87CEEB")
    ocean = c2.color_picker("Background (ocean)", "#D3D3D3")
    edge = c3.color_picker("Border colour", "#000000")
    lw = c4.slider("Border width", 0.0, 2.0, 0.5, 0.1)
    fig, ax = plt.subplots(figsize=(11, 6))
    gdf.plot(ax=ax, color=land, edgecolor=edge, linewidth=lw)
    ax.set_title("Styled Map Example", fontsize=15, fontweight="bold")
    ax.set_facecolor(ocean)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    show(fig)
    st.markdown("**Default settings = the brief:** sky-blue land, black 0.5 px borders, light grey background. Cosmetics carry no data, "
                "but they decide whether the map is readable: high land/ocean contrast separates the figure from the ground, and thin borders "
                "keep small countries visible without heavy outlines.")

elif map_type == "Map Visual Hierarchy":
    highlighted = st.multiselect("Select countries to highlight", sorted(gdf["name"].unique()),
                                 default=["Brazil", "India", "China", "Australia", "South Africa", "Russia"])
    style = st.radio("Style", ["Brief style (red on sky blue)", "Improved hierarchy (accent on grey)"], horizontal=True)
    if style.startswith("Brief"):
        hi, lo, edge = "red", "skyblue", "black"
    else:
        hi, lo, edge = "#e5532d", "#e4e6ea", "white"
    colors = gdf["name"].apply(lambda x: hi if x in highlighted else lo)
    fig, ax = plt.subplots(figsize=(11, 6))
    gdf.plot(color=colors, edgecolor=edge, linewidth=0.5, ax=ax)
    for _, r in gdf[gdf["name"].isin(highlighted)].iterrows():
        p = r.geometry.representative_point()
        ax.annotate(r["name"], (p.x, p.y), ha="center", fontsize=8, color="#191919",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
    ax.set_title(f"Map Visual Hierarchy: {len(highlighted)} countries highlighted", fontsize=13)
    ax.set_axis_off()
    show(fig)
    st.markdown("**Visual hierarchy** means the most important features stand out first and the rest recede into the background. In the brief style, "
                "the sky-blue background countries still compete for attention. In the improved style, the background is a quiet grey, so only the "
                "highlighted countries draw the eye, and labels name them so the meaning does not rely on colour alone.")

elif map_type == "Choropleth Map":
    c1, c2, c3 = st.columns(3)
    color_choice = c1.selectbox("Choose Color Scheme", ["OrRd", "YlGn", "Blues", "Purples", "Greens"], index=0)
    use_log_scale = c2.checkbox("Use Log Transformation", value=True)
    brief_area = c3.checkbox("Use brief's area in degrees² (distorted)", value=False)
    col = "density_deg2" if brief_area else "density_km2"
    gdf["pop_density"] = np.log1p(gdf[col]) if use_log_scale else gdf[col]
    fig, ax = plt.subplots(figsize=(11, 6))
    gdf.plot(column="pop_density", cmap=color_choice, edgecolor="black", linewidth=0.3, legend=True, ax=ax,
             legend_kwds={"label": ("log(1 + density)" if use_log_scale else "Density") + (" per degree²" if brief_area else " per km²"),
                          "shrink": 0.6})
    ax.set_title(f"Population Density by Country (Color Scheme: {color_choice})")
    ax.set_axis_off()
    show(fig)
    st.caption("Data: Natural Earth Admin-0 Countries 1:110m, POP_EST (mostly 2019).")
    top = gdf.sort_values("density_km2", ascending=False)[["name", "pop_est", "area_km2", "density_km2"]].head(8)
    c1, c2 = st.columns(2)
    c1.write("**Most densely populated (per km²)**")
    c1.dataframe(top.round(0), hide_index=True)
    c2.markdown(
        f"""
**Why the log transform matters.** Densities range from about **{gdf.density_km2.min():.1f}** to **{gdf.density_km2.max():,.0f}**
people per km². On a linear scale, a few very dense countries (like Bangladesh) take the darkest colour and
almost every other country falls into the lightest class. `log1p` compresses that range, so differences
between ordinary countries become visible. The legend is then in log units, which readers must be told.

**Why degrees² is wrong.** One degree of longitude is about 111 km wide at the equator but only about 30 km at 75°N,
so dividing by degree² understates the area of high-latitude countries and inflates their density. Tick the box to compare.
"""
    )

else:
    c1, c2, c3, c4 = st.columns(4)
    proj_choice = c1.selectbox("Select a Projection", list(projection_options.keys()))
    color_choice = c2.selectbox("Choose Color Scheme", ["OrRd", "YlGn", "Blues", "Purples", "Greens"], index=0)
    use_log_scale = c3.checkbox("Use Log Transformation for Population Density", value=True)
    drop_ant = c4.checkbox("Hide Antarctica", value=projection_options[proj_choice] == "EPSG:3857")
    g = gdf[gdf["name"] != "Antarctica"] if drop_ant else gdf
    g = g.copy()
    g["pop_density"] = np.log1p(g["density_km2"]) if use_log_scale else g["density_km2"]
    gdf_proj = g.to_crs(projection_options[proj_choice])
    fig, ax = plt.subplots(figsize=(11, 6))
    gdf_proj.plot(column="pop_density", cmap=color_choice, edgecolor="black", linewidth=0.3, legend=True, ax=ax,
                  legend_kwds={"label": "log(1 + people per km²)" if use_log_scale else "People per km²", "shrink": 0.6})
    ax.set_title(f"Map in {proj_choice.split(' (')[0]} Projection")
    ax.set_axis_off()
    show(fig)
    st.info(PROJ_NOTES[projection_options[proj_choice]])
    if projection_options[proj_choice] == "EPSG:3857" and not drop_ant:
        st.warning("Mercator cannot show the poles (they are infinitely far away), so Antarctica becomes a huge band at the bottom. Hide it to see the rest.")

st.divider()
insights([
    "The most densely populated countries in this dataset are Bangladesh (about 1,200 people per km²), Palestine, Taiwan and Lebanon, while Greenland, "
    "Mongolia, Namibia and Australia are the sparsest (Antarctica aside). Without the log transform, only a handful of countries are distinguishable.",
    "Choice of **projection changes the message**: on Mercator, Russia, Canada and Greenland dominate the map visually, even though their density is low. "
    "For a choropleth, an equal-area projection (Mollweide, Equal Earth) is the honest choice, because coloured area should not be distorted.",
    "Visual hierarchy is created by **contrast**: one saturated accent against neutral grey works better than two equally strong colours.",
])

key_concepts(
    [
        ("Map projection", "A mathematical way to flatten the globe onto a plane. Every projection distorts at least one of area, shape, distance or direction."),
        ("Conformal vs equal-area", "Conformal (Mercator) keeps local angles and shapes; equal-area (Mollweide, Equal Earth) keeps relative sizes. No projection does both."),
        ("CRS", "Coordinate Reference System. `gdf.to_crs('EPSG:8857')` re-projects the geometries. Area must be measured in a projected, equal-area CRS, never in degrees."),
        ("Log transformation", "For heavily skewed data, `log1p(x)` spreads out the many small values and compresses the few large ones, so colour classes are used evenly."),
        ("Visual hierarchy", "Arrange visual weight so the most important information is seen first: strong colour, labels and contrast for the focus; muted tones for context."),
    ],
    [
        ("Which projection is best for a choropleth and why?", "An equal-area projection, because the reader judges colour by the amount of area. Distorted areas would misweight countries."),
        ("Why compute area in EPSG:6933 instead of using geometry.area?", "The data is in latitude/longitude, so geometry.area returns degrees², which are not equal "
         "in size across the globe. An equal-area CRS returns true m²."),
    ],
)
