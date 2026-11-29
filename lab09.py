import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from utils import STUDENT_NAME, key_concepts, insights, lab_header, show, task_box

lab_header(9, "Design Principles and Chartjunk",
           "Apply chart design principles, identify chartjunk, and communicate data without distortion.")

task_box(
    """
1. **Compare the two views**: write down three changes and their effect on the reader; explain how the **shortened axis**
   changes the apparent size of differences (values 96–100).
2. **Improve the chart further**: change branch names or values (state they are fictional); write a title that states the message;
   check that colours and labels are readable; **remove one more unnecessary element** (or justify keeping it).
3. **Apply a design principle**: **add two more categories** and decide if it is still readable; add the source and author note.
4. **Submit**: screenshots of both versions, a **critique of at least five design standards**, and a **150–200 word reflection**.
""",
    """
- A selector shows three versions of the same data: the brief's **Cluttered** and **Improved** charts, plus **My final version**.
- The data is in an **editable table**: change names or values and every chart, title and highlight updates.
- **Truncated-axis demo:** the cluttered and honest charts side by side, with the **lie factor** calculated.
- **My final version:** the message is in the title, the gridlines are removed (value labels make them redundant), the y-axis label is kept, two extra branches
  can be switched on, a **crowding test** switches to sorted horizontal bars when there are many categories, and the source and author note is added.
- The written critique and reflection are at the bottom of the page.
""",
    [
        ("Three changes and their effect", "*1. Compare the two views*"),
        ("Explain the shortened axis", "*Truncated axis* demo with lie factor"),
        ("Change names/values; fictional note", "editable data table + caption"),
        ("Title states the message; readable colours", "*My final version* (dynamic title, one accent colour)"),
        ("Remove one more element", "gridlines removed; reason given"),
        ("Add two more categories; readable?", "*Add Central and Coastal* toggle + crowding test"),
        ("Source and author note", f"on the final chart: “Data: fictional practice values (2026) | Chart: {STUDENT_NAME}”"),
        ("Critique of ≥ 5 standards + reflection", "*Critique* table and *Reflection*"),
    ],
)

st.divider()
st.header("Designing a Clearer Bar Chart")

st.markdown("**Data (editable).** Fictional practice values, units sold.")
base = pd.DataFrame({"Branch": ["North", "South", "East", "West"], "Sales": [96, 99, 98, 100]})
c1, c2 = st.columns([2, 3])
with c1:
    data = st.data_editor(base, hide_index=True, num_rows="fixed", key="lab9_data",
                          column_config={"Sales": st.column_config.NumberColumn(min_value=0, max_value=1000, step=1)})
    add_two = st.checkbox("Add two more branches: Central (97) and Coastal (94)", value=True)
    crowd = st.checkbox("Crowding test: show 12 branches", value=False)
if add_two:
    data = pd.concat([data, pd.DataFrame({"Branch": ["Central", "Coastal"], "Sales": [97, 94]})], ignore_index=True)
if crowd:
    more = pd.DataFrame({"Branch": ["Highland", "Riverside", "Harbour", "Airport", "Uptown", "Lakeside"],
                         "Sales": [95, 101, 93, 99, 96, 98]})
    data = pd.concat([data, more], ignore_index=True)
data = data.dropna()
with c2:
    version = st.radio("Choose a chart", ["Cluttered", "Improved", "My final version"], horizontal=True, index=2)

top_branch = data.loc[data["Sales"].idxmax(), "Branch"]
top_val = data["Sales"].max()
low_val = data["Sales"].min()


def cluttered(d):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    cols = ["#8FB9A8", "#D8B365", "#B2ABD2", "#5E3C99"]
    ax.bar(d["Branch"], d["Sales"], color=[cols[i % 4] for i in range(len(d))])
    ax.set_ylim(95 if d["Sales"].min() >= 95 else d["Sales"].min() - 1, d["Sales"].max() + 1)
    ax.set_facecolor("#E8E8E8")
    ax.grid(True, which="both", color="white", linewidth=2)
    ax.set_title("SALES PERFORMANCE!!!")
    ax.set_ylabel("Sales (units)")
    return fig


def improved(d):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(d["Branch"], d["Sales"], color="#4C78A8")
    for b, bar in zip(d["Branch"], bars):
        if b == top_branch:
            bar.set_color("#E07A3F")
    ax.set_ylim(0, max(105, top_val * 1.05))
    ax.set_yticks(range(0, int(max(101, top_val + 1)), 20))
    ax.bar_label(bars, fmt="%.0f", padding=3)
    ax.set_title(f"{top_branch} branch recorded the highest sales")
    ax.grid(axis="y", color="#DDDDDD", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylabel("Sales (units)")
    return fig


def final(d):
    d = d.copy()
    many = len(d) > 7
    gap = top_val - low_val
    title = (f"All {len(d)} branches sold within {gap:.0f} units of each other; {top_branch} led with {top_val:.0f}")
    if many:
        d = d.sort_values("Sales")
        fig, ax = plt.subplots(figsize=(8, 0.42 * len(d) + 1.6))
        bars = ax.barh(d["Branch"], d["Sales"], color=["#E07A3F" if b == top_branch else "#9DB4CC" for b in d["Branch"]], height=0.65)
        ax.bar_label(bars, fmt="%.0f", padding=3)
        ax.set_xlim(0, top_val * 1.1)
        ax.set_xlabel("Sales (units)")
        ax.spines["bottom"].set_visible(False)
        ax.set_xticks([])
    else:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        bars = ax.bar(d["Branch"], d["Sales"], color=["#E07A3F" if b == top_branch else "#9DB4CC" for b in d["Branch"]], width=0.62)
        ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=11)
        ax.set_ylim(0, max(105, top_val * 1.08))
        ax.set_yticks(range(0, int(max(101, top_val + 1)), 20))
        ax.set_ylabel("Sales (units)")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title(title, fontsize=11.5, loc="left")
    fig.text(0.01, 0.01, f"Data: fictional practice values (2026) | Chart: {STUDENT_NAME}", fontsize=8.5, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return fig


fig = {"Cluttered": cluttered, "Improved": improved, "My final version": final}[version](data)
show(fig, narrow=True, tight=(version != "My final version"))
st.caption("Fictional practice data. The improved and final bar charts start at zero."
           + (" With 12 branches, the final version switches to sorted horizontal bars." if crowd and version == "My final version" else ""))

# ---------------------------------------------------------------- 1. compare
st.subheader("1. Compare the two views")
st.markdown(
    """
| # | Change (Cluttered → Improved) | Effect on the reader |
|---|---|---|
| 1 | Y-axis starts at **0** instead of 95 | Bar length is proportional to the value again, so the reader sees that the branches are almost equal instead of very different. |
| 2 | Four unrelated colours → **one neutral colour + one accent** | Colour now carries meaning (the top branch). The reader's eye goes straight to West instead of decoding a rainbow with no legend. |
| 3 | "SALES PERFORMANCE!!!" → **"West branch recorded the highest sales"** | The title states the finding, so the reader knows what to look for, and the shouting tone is gone. |
| 4 | Grey background and heavy white grid removed; **value labels** added | Less non-data ink to look past. Exact values can be read without tracing gridlines. |
"""
)

st.markdown("**Truncated axis: the same four values, two baselines**")
d4 = base
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
for ax, lo, ttl in [(axes[0], 95, "Axis starts at 95 (cluttered)"), (axes[1], 0, "Axis starts at 0 (honest)")]:
    bars = ax.bar(d4["Branch"], d4["Sales"], color="#9DB4CC")
    ax.set_ylim(lo, 101 if lo else 105)
    ax.bar_label(bars, fmt="%.0f", padding=2)
    ax.set_title(ttl, fontsize=11)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
show(fig)
n, w = 96, 100
vis_ratio = (w - 95) / (n - 95)
real_ratio = w / n
lie = (vis_ratio - 1) / (real_ratio - 1)
st.markdown(
    f"""
West (100) is only **{(real_ratio - 1):.1%}** higher than North (96). With the axis starting at 95, West's bar is **{w - 95} units tall**
and North's is **{n - 95}**, so West *looks* **{vis_ratio:.0f}× taller**. Tufte's **lie factor** = size of effect shown ÷ size of effect in data
= {(vis_ratio - 1):.0%} ÷ {(real_ratio - 1):.1%} ≈ **{lie:.0f}**. A truthful chart has a lie factor near 1. The shortened axis exaggerates the
difference about {lie:.0f}-fold, because a bar's length is read from the baseline, so cutting off the bottom cuts off most of every bar.
"""
)

# ---------------------------------------------------------------- 2/3 improvements
st.subheader("2–3. Further improvements and design decisions")
st.markdown(
    f"""
- **Title states the message, and updates with the data:** *"All branches sold within N units of each other; {top_branch} led…"*. For this data
  the honest message is that the branches are **nearly equal**. "West recorded the highest sales" is true but invites over-reading a 4-unit gap.
- **Removed one more element: the gridlines.** Every bar already has an exact value label, so gridlines add ink without adding information.
  I **kept** the y-axis and its label, because they show the zero baseline and the unit, which are needed to read bar length correctly.
- **Colours:** one muted blue and one orange accent. These stay distinguishable for common colour-vision deficiencies (they differ in lightness
  as well as hue), and the highlighted value is also named in the title, so colour is not the only cue.
- **Two more categories (Central, Coastal):** with 6 bars the chart is still readable. Labels stay horizontal and the gap between bars is clear.
  **Crowding test:** with 12 branches, vertical labels start to collide and comparison becomes slow, so the final version switches to **horizontal
  bars sorted by value**. If there were many more, I would split the view (e.g. by region) or show the top 5 + "others".
- **Source and author note** added at the bottom left of the final chart.
"""
)

# ---------------------------------------------------------------- 4. critique and reflection
st.subheader("📝 Critique: design standards in the two versions")
critique = pd.DataFrame([
    ("Scales", "Hinders: axis starts at 95, exaggerating differences", "Supports: zero baseline, natural increments of 20"),
    ("Data integrity", f"Hinders: lie factor ≈ {lie:.0f}; bars not proportional", "Supports: lengths proportional to values"),
    ("Colour", "Hinders: 4 hues with no meaning or legend", "Supports: one accent marks the key value; neutral elsewhere"),
    ("Text and labels", "Hinders: vague, all-caps title; no value labels", "Supports: descriptive title, unit on the axis, value labels"),
    ("Chartjunk", "Hinders: grey background, heavy white grid", "Supports: top/right borders and background removed"),
    ("Readability", "Neutral: horizontal labels are readable", "Supports: horizontal labels, clear font; horizontal bars when crowded"),
    ("Attribution", "Hinders: no source or author", "Supports (final): data source, year and author note"),
    ("Data density", "Neutral: 4 values is appropriate", "Supports: tested with 6 and 12 categories; layout adapts"),
], columns=["Standard", "Cluttered version", "Improved / final version"])
st.dataframe(critique, hide_index=True)

st.subheader("📝 Reflection")
reflection = """
The change that most improved accuracy was **starting the value axis at zero**. In the cluttered chart, West's bar looked five
times taller than North's, even though the real difference is 4%. Restoring the zero baseline made bar length proportional
to sales again. The other changes, such as the accent colour and the message title, improved speed of reading, but they
could not fix a distorted scale.

Something could still mislead a reader. Highlighting West and saying it "recorded the highest sales" may suggest it clearly
outperformed the others, when a four-unit gap could easily be normal week-to-week variation. Without context such as targets,
previous periods or the size of each branch, the chart cannot show whether the difference matters. This is why my final title
states that all branches are within a few units of each other.

I checked the chart against its data in three ways. I compared every value label with the table, I recalculated the lie factor
from the bar heights, and I edited values in the table to confirm that the highlight and title moved to the correct branch.
"""
st.markdown(reflection)
st.caption(f"Word count: {len(reflection.replace('**', '').split())} words.")

st.divider()
insights([
    "The same four numbers can tell two opposite stories (\"huge differences\" vs \"almost equal\") depending only on the axis baseline.",
    "Good design is mostly **removal**: the improved chart has less ink than the cluttered one but carries more information.",
    "Design decisions depend on the data: value labels made gridlines redundant here, and more categories forced a change of orientation.",
])

key_concepts(
    [
        ("Chartjunk", "Tufte's term for non-data ink that does not help understanding: heavy backgrounds, borders, 3D effects, shadows, decorative icons."),
        ("Data-ink ratio", "Ink used for data ÷ total ink. Maximise it by removing what does not carry information, within reason (keep axes needed to read values)."),
        ("Lie factor", "Size of the effect shown in the graphic ÷ size of the effect in the data. Values far from 1 indicate distortion."),
        ("Zero baseline for bars", "Bars encode value by **length**, so the bar must start at zero. Line charts encode by position, so a non-zero baseline can be acceptable when it is clearly labelled."),
        ("Pre-attentive highlighting", "One accent colour among neutral marks is seen in under 250 ms, before conscious search. Use it for one point only."),
    ],
    [
        ("When is a non-zero axis acceptable?", "For line charts of time series where the variation matters (e.g. body temperature), as long as the scale is clearly shown. Never for bars."),
        ("Why remove gridlines but keep the y-axis?", "The value labels give exact numbers, so gridlines are redundant. The axis shows the baseline and unit, which are needed to interpret length."),
        ("What would you do with 30 branches?", "Sort and use horizontal bars, show the top and bottom few plus an aggregate, or split into small multiples by region."),
    ],
)
