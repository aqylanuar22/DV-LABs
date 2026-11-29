import altair as alt
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import streamlit as st

from utils import DATA, PALETTE, key_concepts, insights, lab_header, show, style_axes, task_box

lab_header(5, "High-Dimensional Data Visualization Techniques",
           "Create and interpret visualisations for high-dimensional data: mosaic plots, trellis displays, heatmaps, "
           "multivariate scatter plots, parallel coordinates and a grand tour.")

task_box(
    """
**Step 2:** run and explore six techniques on `tips.csv`: mosaic, trellis, heatmap,
multivariate scatter, parallel coordinates, grand tour (3D).

**Step 3 exercises**
- **3.1** Replace `tips.csv` with **another dataset** and note how the output changes.
- **3.2** **Customise** the plots: different x/y variables, colours, sizes, titles, labels and tooltips.
- **3.3** Add a **new chart type** not covered (e.g. box or violin plot).

**Step 4:** explain each visualisation, its purpose and key insights.
""",
    """
- Every chart is written once and driven by a **dataset configuration**, so switching between *tips* and
  *penguins* (exercise 3.1) re-runs all six techniques on the new data.
- The sidebar **customisation panel** (exercise 3.2) changes the x, y, size and colour variables, the colour
  palette and the marker size. Every chart has a descriptive title, axis labels and tooltips.
- **New charts** (exercise 3.3): a box plot and a violin plot (Seaborn), side by side.
- Under every chart: its **purpose** and the **insight** for the selected dataset (step 4).
- Libraries: Plotly (mosaic, parallel coordinates, 3D), Altair (trellis, heatmap, scatter), Seaborn (box / violin).
""",
    [
        ("2.1 Mosaic (Marimekko)", "tab *Mosaic*"),
        ("2.2 Trellis displays", "tab *Trellis*"),
        ("2.3 Heatmap", "tab *Heatmap*"),
        ("2.4 Multivariate scatter", "tab *Multivariate scatter*"),
        ("2.5 Parallel coordinates", "tab *Parallel coordinates*"),
        ("2.6 Grand tour (3D)", "tab *Grand tour (3D)*, press ▶ to rotate"),
        ("3.1 Different dataset", "sidebar *Dataset* → penguins"),
        ("3.2 Customise parameters, titles, tooltips", "sidebar *Customise* panel"),
        ("3.3 New chart type", "tab *New: box & violin*"),
        ("Step 4: purpose and insights per chart", "text under each chart, plus the comparison table at the end"),
    ],
)

CONFIG = {
    "tips": dict(
        file="tips.csv", label="Restaurant tips (Seaborn, 244 bills)",
        cat_a="day", cat_b="sex", value="total_bill", value_label="Total bill ($)",
        facet="day", heat_x="day", heat_y="time", heat_value="total_bill",
        numerics=["total_bill", "tip", "size"], x="total_bill", y="tip", size="size", color="sex", shape="smoker",
        par_color="day", tour=["total_bill", "tip", "size"],
        order={"day": ["Thur", "Fri", "Sat", "Sun"], "time": ["Lunch", "Dinner"]},
        dist_cat="day", dist_value="tip",
    ),
    "penguins": dict(
        file="penguins.csv", label="Palmer penguins (Seaborn, 333 complete records)",
        cat_a="island", cat_b="species", value=None, value_label="Number of penguins",
        facet="island", heat_x="island", heat_y="species", heat_value="body_mass_g",
        numerics=["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"],
        x="flipper_length_mm", y="body_mass_g", size="bill_depth_mm", color="species", shape="sex",
        par_color="species", tour=["bill_length_mm", "flipper_length_mm", "body_mass_g"],
        order={"island": ["Biscoe", "Dream", "Torgersen"], "species": ["Adelie", "Chinstrap", "Gentoo"]},
        dist_cat="species", dist_value="body_mass_g",
    ),
}

INSIGHT = {
    "tips": {
        "mosaic": "Saturday and Sunday make up most of the money spent (column width), and on Sunday men pay about 78% of the bill total. "
                  "Thursday is the only day where women's share is close to half, which suggests lunch-time customers differ from weekend diners.",
        "trellis": "Tip rises with the bill on every day, but the link is weakest on Sunday (r ≈ 0.50) and strongest on Thursday (r ≈ 0.81). "
                   "Friday has very few points, so its pattern is the least reliable.",
        "heatmap": "Dinner bills are higher than lunch bills on every day that has both. Sunday dinner has the highest average ($21.41). "
                   "The empty Saturday and Sunday lunch cells are **missing data, not zero**: the dataset has no weekend lunches.",
        "scatter": "Bills and tips are strongly correlated (r ≈ 0.68), and the median tip is about 15% of the bill. Bigger markers (larger parties) "
                   "sit to the upper right, so party size explains part of the bill size.",
        "parallel": "Lines that stay high on total_bill usually stay high on tip, and party sizes of 2 dominate (156 of 244 bills). "
                    "Colouring by day shows weekend lines spread higher on the bill axis.",
        "tour": "Rotating the cloud shows the data sits in horizontal layers, one per party size, because size is a whole number. "
                "A static 2D view hides this structure.",
        "dist": "Tips have a similar median every day, but Saturday and Sunday have the long upper tails (the biggest tips). "
                "The violin shows most tips cluster between $2 and $4.",
    },
    "penguins": {
        "mosaic": "Each species lives on a different set of islands: Gentoo only on Biscoe, Chinstrap only on Dream, and Adelie on all three. "
                  "The mosaic makes this dependency between two categorical variables visible at a glance, through the empty cells.",
        "trellis": "Body mass rises with flipper length on every island. Biscoe has a separate cluster of heavy, long-flippered birds, "
                   "the Gentoo penguins, which the other islands lack.",
        "heatmap": "Gentoo are about 1,400 g heavier on average (≈ 5,092 g) than Adelie or Chinstrap (≈ 3,700 g). "
                   "Adelie weigh almost the same on every island, so island does not affect mass once species is known.",
        "scatter": "Flipper length and body mass are very strongly correlated (r ≈ 0.87). Colour separates the three species clearly, "
                   "and Gentoo also have smaller markers, meaning shallower bills.",
        "parallel": "Gentoo lines cross the others between bill depth and flipper length: shallow bills but long flippers. Crossing lines between "
                    "two axes signal a negative relationship between them across species.",
        "tour": "In 3D the three species separate into distinct clusters. Chinstrap and Adelie overlap on flipper and mass but split cleanly on bill length.",
        "dist": "Gentoo body mass is higher and more spread out. Adelie and Chinstrap distributions almost overlap, so mass alone cannot tell those two apart.",
    },
}

PURPOSE = {
    "mosaic": "Show how two categorical variables relate. Area = value; column width = share of the first variable; segment height = share of the second within it.",
    "trellis": "Small multiples: the same chart repeated for each subset with shared axes, so subsets can be compared without overlap.",
    "heatmap": "Show a value across two categorical dimensions using colour intensity, so high and low cells stand out.",
    "scatter": "Encode four or five variables in one chart: x and y position plus colour, size and shape.",
    "parallel": "Show many numeric variables at once. Each record is a line crossing one vertical axis per variable.",
    "tour": "Rotate a 3D projection to see structure that no single 2D view reveals (a simple version of a grand tour).",
    "dist": "Compare distributions: the box plot shows median, quartiles and outliers; the violin adds the shape of the density.",
}

# ---------------------------------------------------------------- sidebar controls
st.sidebar.markdown("---")
st.sidebar.header("Lab 5 controls")
ds = st.sidebar.radio("Dataset (exercise 3.1)", list(CONFIG), format_func=lambda k: CONFIG[k]["label"])
cfg = CONFIG[ds]
df = pd.read_csv(DATA / cfg["file"]).dropna().reset_index(drop=True)
cats = list(df.select_dtypes(exclude="number").columns)

with st.sidebar.expander("Customise (exercise 3.2)", expanded=True):
    x = st.selectbox("x variable", cfg["numerics"], index=cfg["numerics"].index(cfg["x"]))
    y = st.selectbox("y variable", cfg["numerics"], index=cfg["numerics"].index(cfg["y"]))
    size_var = st.selectbox("Size variable", cfg["numerics"], index=cfg["numerics"].index(cfg["size"]))
    color_var = st.selectbox("Colour variable", cats, index=cats.index(cfg["color"]))
    scheme = st.selectbox("Colour palette", ["Course palette", "Viridis (sequential)", "Plasma (sequential)"])
    marker = st.slider("Base marker size", 20, 200, 80, step=10)

ORDER = cfg["order"]
for c in cats:
    ORDER.setdefault(c, sorted(df[c].unique()))
colors = PALETTE if scheme == "Course palette" else (px.colors.sequential.Viridis if "Viridis" in scheme else px.colors.sequential.Plasma)


def cat_colors(values):
    vals = list(values)
    if scheme == "Course palette":
        return {v: PALETTE[i] for i, v in enumerate(vals)}
    return {v: px.colors.sample_colorscale(colors, [i / max(1, len(vals) - 1) * 0.85])[0] for i, v in enumerate(vals)}


def nice(col):
    return col.replace("_", " ").replace(" mm", " (mm)").replace(" g", " (g)").capitalize()


def explain(key):
    c1, c2 = st.columns(2)
    c1.markdown(f"**Purpose.** {PURPOSE[key]}")
    c2.markdown(f"**Insight ({ds}).** {INSIGHT[ds][key]}")


st.divider()
st.header(f"Dataset: {cfg['label']}")
with st.expander("Preview the data"):
    st.dataframe(df, hide_index=True)

tabs = st.tabs(["Mosaic", "Trellis", "Heatmap", "Multivariate scatter", "Parallel coordinates",
                "Grand tour (3D)", "New: box & violin"])

# 2.1 Mosaic ----------------------------------------------------------------
with tabs[0]:
    a, b = cfg["cat_a"], cfg["cat_b"]
    if cfg["value"]:
        tab = df.pivot_table(index=a, columns=b, values=cfg["value"], aggfunc="sum", fill_value=0)
    else:
        tab = pd.crosstab(df[a], df[b])
    tab = tab.reindex(index=ORDER[a], columns=ORDER[b], fill_value=0)
    widths = tab.sum(axis=1) / tab.values.sum()
    lefts = widths.cumsum() - widths
    fig = go.Figure()
    cmap = cat_colors(ORDER[b])
    for col in tab.columns:
        share = tab[col] / tab.sum(axis=1)
        fig.add_bar(x=lefts + widths / 2, y=share, width=widths, name=str(col), marker_color=cmap[col],
                    marker_line=dict(color="white", width=2),
                    customdata=np.stack([tab.index, tab[col], share * 100], axis=1),
                    hovertemplate=f"{a}: %{{customdata[0]}}<br>{b}: {col}<br>{cfg['value_label']}: %{{customdata[1]:,.0f}}"
                                  "<br>Share of column: %{customdata[2]:.1f}%<extra></extra>",
                    text=[f"{s:.0%}" if s > 0.06 else "" for s in share], textposition="inside")
    fig.update_layout(barmode="stack", bargap=0, height=430,
                      title=f"Mosaic: {cfg['value_label'].lower()} by {a} (width) and {b} (height)",
                      xaxis=dict(tickvals=lefts + widths / 2, ticktext=[f"{i}<br>{w:.0%}" for i, w in zip(tab.index, widths)],
                                 title=f"{a.capitalize()} (column width = share of total)", range=[0, 1]),
                      yaxis=dict(title=f"Share within {a}", tickformat=".0%"), legend_title=b.capitalize())
    st.plotly_chart(fig)
    explain("mosaic")

# 2.2 Trellis ---------------------------------------------------------------
with tabs[1]:
    f = cfg["facet"]
    trellis = alt.Chart(df).mark_circle(size=marker * 0.6, opacity=0.75).encode(
        x=alt.X(f"{x}:Q", title=nice(x), scale=alt.Scale(zero=False)),
        y=alt.Y(f"{y}:Q", title=nice(y), scale=alt.Scale(zero=False)),
        color=alt.Color(f"{color_var}:N", scale=alt.Scale(domain=ORDER[color_var], range=list(cat_colors(ORDER[color_var]).values())),
                        title=nice(color_var)),
        tooltip=list(df.columns),
    ).properties(width=210, height=210).facet(
        column=alt.Column(f"{f}:N", sort=ORDER[f], title=f"Trellis by {f}")
    ).properties(title=f"{nice(y)} vs {nice(x)}, one panel per {f} (shared axes)")
    st.altair_chart(trellis)
    explain("trellis")

# 2.3 Heatmap ---------------------------------------------------------------
with tabs[2]:
    hx, hy, hv = cfg["heat_x"], cfg["heat_y"], cfg["heat_value"]
    agg = df.groupby([hx, hy])[hv].agg(Average="mean", Records="count").reset_index()
    seq = "blues" if scheme == "Course palette" else ("viridis" if "Viridis" in scheme else "plasma")
    rect = alt.Chart(agg).mark_rect(stroke="white", strokeWidth=2).encode(
        x=alt.X(f"{hx}:N", sort=ORDER[hx], title=hx.capitalize(), axis=alt.Axis(labelAngle=0)),
        y=alt.Y(f"{hy}:N", sort=ORDER[hy], title=hy.capitalize()),
        color=alt.Color("Average:Q", scale=alt.Scale(scheme=seq), title=f"Avg {nice(hv)}"),
        tooltip=[hx, hy, alt.Tooltip("Average:Q", format=",.2f"), "Records"],
    )
    labels = alt.Chart(agg).mark_text(fontSize=14).encode(
        x=alt.X(f"{hx}:N", sort=ORDER[hx]), y=alt.Y(f"{hy}:N", sort=ORDER[hy]),
        text=alt.Text("Average:Q", format=",.1f"),
        color=alt.condition(alt.datum.Average > agg["Average"].mean(), alt.value("white"), alt.value("#191919")),
    )
    st.altair_chart((rect + labels).properties(height=260, title=f"Average {nice(hv).lower()} by {hx} and {hy}"),
                    width="stretch")
    st.caption("Blank cells mean there are no records for that combination, not a value of zero.")
    explain("heatmap")

# 2.4 Multivariate scatter ----------------------------------------------------
with tabs[3]:
    shape_var = cfg["shape"]
    sc = alt.Chart(df).mark_point(filled=True, opacity=0.7).encode(
        x=alt.X(f"{x}:Q", title=nice(x), scale=alt.Scale(zero=False)),
        y=alt.Y(f"{y}:Q", title=nice(y), scale=alt.Scale(zero=False)),
        color=alt.Color(f"{color_var}:N", scale=alt.Scale(domain=ORDER[color_var], range=list(cat_colors(ORDER[color_var]).values())),
                        title=nice(color_var)),
        size=alt.Size(f"{size_var}:Q", scale=alt.Scale(range=[marker * 0.3, marker * 3]), title=nice(size_var)),
        shape=alt.Shape(f"{shape_var}:N", title=nice(shape_var)),
        tooltip=list(df.columns),
    ).properties(height=450, title=f"{nice(y)} vs {nice(x)}: colour = {color_var}, size = {size_var}, shape = {shape_var}").interactive()
    st.altair_chart(sc, width="stretch")
    st.markdown(f"Correlation between {x} and {y}: **r = {df[x].corr(df[y]):.2f}**")
    explain("scatter")

# 2.5 Parallel coordinates ------------------------------------------------------
with tabs[4]:
    pc = cfg["par_color"]
    levels = ORDER[pc]
    d = df.copy()
    d["_code"] = d[pc].map({v: i for i, v in enumerate(levels)})
    dims = [dict(label=nice(c), values=d[c]) for c in cfg["numerics"]]
    dims.append(dict(label=pc.capitalize(), values=d["_code"], tickvals=list(range(len(levels))), ticktext=levels))
    cm = cat_colors(levels)
    n = len(levels)
    scale = []
    for i, v in enumerate(levels):
        scale += [[i / n, cm[v]], [(i + 1) / n, cm[v]]]
    fig = go.Figure(go.Parcoords(line=dict(color=d["_code"], colorscale=scale, cmin=-0.5, cmax=n - 0.5,
                                           showscale=True, colorbar=dict(tickvals=list(range(n)), ticktext=levels, title=pc)),
                                 dimensions=dims))
    fig.update_layout(height=450, title=f"Parallel coordinates: {', '.join(cfg['numerics'])} and {pc} (drag on an axis to filter)",
                      margin=dict(l=60, r=60, t=80, b=30))
    st.plotly_chart(fig)
    explain("parallel")

# 2.6 Grand tour ---------------------------------------------------------------
with tabs[5]:
    t1, t2, t3 = cfg["tour"]
    cm = cat_colors(ORDER[color_var])
    fig = go.Figure()
    for v in ORDER[color_var]:
        sub = df[df[color_var] == v]
        fig.add_scatter3d(x=sub[t1], y=sub[t2], z=sub[t3], mode="markers", name=str(v),
                          marker=dict(size=max(2, marker / 25), color=cm[v], opacity=0.8, line=dict(width=0)))
    angles = np.linspace(0, 2 * np.pi, 48)
    frames = [go.Frame(layout=dict(scene_camera=dict(eye=dict(x=1.9 * np.cos(a), y=1.9 * np.sin(a), z=0.6)))) for a in angles]
    fig.frames = frames
    fig.update_layout(
        height=560, title=f"Grand tour: {t1}, {t2}, {t3} (press ▶ to rotate, or drag)",
        scene=dict(xaxis_title=nice(t1), yaxis_title=nice(t2), zaxis_title=nice(t3),
                   camera=dict(eye=dict(x=1.9, y=0, z=0.6))),
        updatemenus=[dict(type="buttons", x=0.05, y=0.05, buttons=[
            dict(label="▶ Rotate", method="animate",
                 args=[None, dict(frame=dict(duration=80, redraw=True), transition=dict(duration=0), fromcurrent=True, mode="immediate")]),
            dict(label="⏸ Pause", method="animate", args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")]),
        ])],
        legend_title=color_var,
    )
    st.plotly_chart(fig)
    explain("tour")

# 3.3 New chart: box and violin ------------------------------------------------
with tabs[6]:
    dc, dv = cfg["dist_cat"], cfg["dist_value"]
    pal = [cat_colors(ORDER[dc])[v] for v in ORDER[dc]]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    sns.boxplot(data=df, x=dc, y=dv, order=ORDER[dc], hue=dc, hue_order=ORDER[dc], palette=pal, legend=False, ax=axes[0], width=0.55)
    axes[0].set_title(f"Box plot: {nice(dv).lower()} by {dc}")
    sns.violinplot(data=df, x=dc, y=dv, order=ORDER[dc], hue=dc, hue_order=ORDER[dc], palette=pal, legend=False, ax=axes[1],
                   inner="quartile", cut=0)
    axes[1].set_title(f"Violin plot: {nice(dv).lower()} by {dc}")
    for ax in axes:
        ax.set_xlabel(dc.capitalize())
        ax.set_ylabel(nice(dv))
        style_axes(ax)
    show(fig)
    st.dataframe(df.groupby(dc)[dv].describe().reindex(ORDER[dc]).round(2))
    explain("dist")

# ---------------------------------------------------------------- report summary
st.divider()
st.subheader("📝 Step 4: summary of each technique")
summary = pd.DataFrame({
    "Technique": ["Mosaic", "Trellis", "Heatmap", "Multivariate scatter", "Parallel coordinates", "Grand tour (3D)", "Box / violin (new)"],
    "Variables shown": ["2 categorical + 1 value", "2 numeric + 1 facet + colour", "2 categorical + 1 numeric", "2 numeric + colour, size, shape",
                        "3–4 numeric + 1 categorical", "3 numeric + colour", "1 categorical + 1 numeric"],
    "Best for": ["Part-to-whole across two categories", "Comparing subsets without overplotting", "Spotting high and low combinations",
                 "Relationships plus extra attributes", "Many numeric variables at once", "Hidden structure in 3D",
                 "Comparing distributions and outliers"],
    "Weakness": ["Hard to read exact values", "Takes space; few points per panel", "Colour is less precise than position",
                 "Too many encodings overload the reader", "Clutter with many records; axis order matters",
                 "Needs interaction; hard to print", "Box plots hide multi-modal shapes (violins help)"],
})
st.dataframe(summary, hide_index=True)
insights([
    "**How the output changed with the new dataset (3.1):** tips is dominated by one strong relationship (bill vs tip), while penguins is dominated by "
    "**groups** (species). The same charts tell different stories: on penguins, colour and facets do most of the work, whereas on tips the position "
    "channels (x, y) carry the main pattern.",
    "Techniques that separate subsets (trellis, colour, parallel coordinates) were most useful when the data had natural groups. "
    "The 3D tour was most useful for discrete variables such as party size, whose layered structure is invisible in 2D.",
])

key_concepts(
    [
        ("High-dimensional data", "Data with more variables than a flat chart has axes. Each technique here adds dimensions by a different "
         "route: area (mosaic), repetition (trellis), colour (heatmap), extra channels (scatter), extra axes (parallel), or motion (tour)."),
        ("Visual channels", "Position is the most accurate channel, then length, angle and area, then colour intensity. Put the most important variable on position."),
        ("Small multiples", "Tufte's idea: many small charts with the same scales. Comparison happens across panels, not within one crowded chart."),
        ("Overplotting", "Many marks drawn on top of each other hide density. Remedies include transparency, faceting, sampling, or a 2D histogram/heatmap."),
        ("Grand tour", "Asimov's (1985) method: animate a sequence of 2D projections of high-dimensional data so the viewer sees it from many angles. "
         "The rotating 3D plot is a simplified version."),
    ],
    [
        ("Why is a blank heatmap cell not the same as zero?", "Because there are no records there. Showing it as zero would invent data."),
        ("Why do lines cross in a parallel coordinate plot?", "When high values on one axis meet low values on the next, the two variables are negatively related."),
        ("When would you choose a violin over a box plot?", "When the distribution's shape matters, for example two peaks, which a box plot cannot show."),
    ],
)
