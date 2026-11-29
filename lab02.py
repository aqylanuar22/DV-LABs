import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from utils import BLUE, GREEN, NEUTRAL, PALETTE, RED, key_concepts, insights, lab_header, show, style_axes, task_box

lab_header(2, "Charts with Streamlit",
           "Load sales data into Streamlit and analyse it with bar and pie charts, then make the analysis interactive.")

task_box(
    """
1. Use a **new dataset of tea sales** (instead of the coffee data) and **recreate the analysis**:
   the data table, a bar chart with the **best and worst sellers highlighted**, a **pie chart**,
   and the best/worst sale details.
2. **Add interactivity**, such as a **slider to filter by sales** or a **drop-down to select product categories**.
""",
    """
- Built a fictional dataset for *"Teh Time Café"*: 8 tea drinks in 4 categories, with monthly unit sales for January to June 2026.
- Filters (one row, above the charts): a **category drop-down**, a **month drop-down**, and a **minimum-sales slider**.
  Every chart, table and the best/worst summary recompute from the filtered data.
- Bar chart: sorted, with the best seller in **green** and the worst in **red** (as in the brief), and a text label on
  each so the meaning never depends on colour alone.
- Pie chart: share of total sales, with each drink keeping the same colour whatever the filter shows.
""",
    [
        ("New dataset (tea sales)", "*Tea sales data* table below"),
        ("Bar chart with best and worst highlighted", "*Bar chart* tab"),
        ("Pie chart", "*Pie chart* tab"),
        ("Best and worst sale info", "*Best and worst* metric cards and tables"),
        ("Slider to filter by sales", "*Minimum total sales* slider"),
        ("Drop-down for product categories", "*Category* drop-down (plus a *Month* drop-down)"),
    ],
)

# ---------------------------------------------------------------- data
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
raw = {
    "Teh Tarik":        ("Milk tea",  [520, 480, 560, 590, 610, 640]),
    "Thai Milk Tea":    ("Milk tea",  [300, 320, 350, 370, 420, 460]),
    "Teh O Ais Limau":  ("Iced tea",  [410, 390, 450, 520, 580, 630]),
    "Peach Iced Tea":   ("Iced tea",  [180, 170, 200, 230, 260, 280]),
    "Earl Grey":        ("Hot tea",   [210, 200, 190, 170, 160, 150]),
    "Green Tea":        ("Hot tea",   [240, 250, 230, 220, 230, 240]),
    "Chamomile":        ("Herbal",    [90, 95, 85, 80, 75, 70]),
    "Lemongrass Ginger": ("Herbal",   [130, 140, 150, 145, 150, 160]),
}
rows = [{"Tea Type": t, "Category": c, "Month": m, "Sales": s}
        for t, (c, vals) in raw.items() for m, s in zip(months, vals)]
long = pd.DataFrame(rows)
tea_colors = {t: PALETTE[i % len(PALETTE)] for i, t in enumerate(raw)}

st.divider()
st.header("Teh Time Café: Tea Sales Analysis (Jan–Jun 2026)")
st.caption("Fictional practice data. Sales are units sold.")

f1, f2, f3 = st.columns(3)
category = f1.selectbox("Category", ["All categories"] + sorted(long["Category"].unique()))
month = f2.selectbox("Month", ["All months (Jan–Jun)"] + months)
d = long if category == "All categories" else long[long["Category"] == category]
d = d if month.startswith("All") else d[d["Month"] == month]
df = d.groupby(["Tea Type", "Category"], as_index=False)["Sales"].sum()
max_sales = int(df["Sales"].max()) if len(df) else 0
min_sales = f3.slider("Minimum total sales", 0, max_sales, 0, step=10)
df = df[df["Sales"] >= min_sales].sort_values("Sales", ascending=False).reset_index(drop=True)

st.write("### Tea sales data (after filters)")
st.dataframe(df, hide_index=True)

if len(df) == 0:
    st.warning("No tea matches these filters. Lower the minimum sales slider.")
    st.stop()

best_sale = df[df["Sales"] == df["Sales"].max()]
worst_sale = df[df["Sales"] == df["Sales"].min()]

tab_bar, tab_pie, tab_bw = st.tabs(["📊 Bar chart", "🥧 Pie chart", "🏆 Best and worst"])

with tab_bar:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = []
    for t in df["Tea Type"]:
        if len(df) > 1 and t in best_sale["Tea Type"].values:
            colors.append(GREEN)
        elif len(df) > 1 and t in worst_sale["Tea Type"].values:
            colors.append(RED)
        else:
            colors.append(BLUE)
    bars = ax.bar([t.replace(" ", "\n", 1) if len(t) > 9 else t for t in df["Tea Type"]], df["Sales"], color=colors)
    labels = []
    for t, s in zip(df["Tea Type"], df["Sales"]):
        tag = " (best)" if t in best_sale["Tea Type"].values and len(df) > 1 else \
              " (worst)" if t in worst_sale["Tea Type"].values and len(df) > 1 else ""
        labels.append(f"{s:,}{tag}")
    ax.bar_label(bars, labels=labels, padding=3, fontsize=9)
    ax.set_xlabel("Tea type")
    ax.set_ylabel("Sales (units)")
    ax.set_ylim(0, df["Sales"].max() * 1.18)
    ax.set_title(f"{best_sale['Tea Type'].iloc[0]} sold the most; {worst_sale['Tea Type'].iloc[0]} sold the least")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=GREEN, label="Best sale"), Patch(color=RED, label="Worst sale"),
                       Patch(color=BLUE, label="Other")], frameon=False)
    style_axes(ax)
    show(fig, narrow=True)

with tab_pie:
    fig2, ax2 = plt.subplots(figsize=(6, 6))
    ax2.pie(df["Sales"], labels=df["Tea Type"], autopct="%1.1f%%", startangle=90, counterclock=False,
            colors=[tea_colors[t] for t in df["Tea Type"]],
            wedgeprops={"edgecolor": "white", "linewidth": 2}, textprops={"fontsize": 9})
    ax2.axis("equal")
    ax2.set_title("Share of total tea sales")
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        show(fig2)
    st.caption("Slices are ordered from largest to smallest, clockwise from 12 o'clock, so the ranking is easy to read.")

with tab_bw:
    total = df["Sales"].sum()
    m1, m2, m3 = st.columns(3)
    m1.metric("Best sale", best_sale["Tea Type"].iloc[0], f"{best_sale['Sales'].iloc[0]:,} units")
    m2.metric("Worst sale", worst_sale["Tea Type"].iloc[0], f"{worst_sale['Sales'].iloc[0]:,} units", delta_color="inverse")
    m3.metric("Total sales", f"{total:,} units")
    st.write("### Best sale")
    st.dataframe(best_sale, hide_index=True)
    st.write("### Worst sale")
    st.dataframe(worst_sale, hide_index=True)

with st.expander("Reference: the original coffee example from the brief"):
    coffee = pd.DataFrame({"Coffee Type": ["Espresso", "Latte", "Cappuccino", "Americano", "Mocha"],
                           "Sales": [350, 450, 550, 300, 150]})
    fig, ax = plt.subplots(figsize=(7, 3.5))
    cols = [GREEN if s == coffee.Sales.max() else RED if s == coffee.Sales.min() else "skyblue" for s in coffee.Sales]
    ax.bar(coffee["Coffee Type"], coffee["Sales"], color=cols)
    ax.set_title("XYZ Coffee Shop Sales (brief example)")
    style_axes(ax)
    show(fig)

# ---------------------------------------------------------------- insights
full = long.groupby("Tea Type")["Sales"].sum().sort_values(ascending=False)
cat = long.groupby("Category")["Sales"].sum().sort_values(ascending=False)
jan = long[long.Month == "Jan"].groupby("Category")["Sales"].sum()
jun = long[long.Month == "Jun"].groupby("Category")["Sales"].sum()
growth = ((jun - jan) / jan * 100).round(0)
st.divider()
insights([
    f"Over January to June, **{full.index[0]}** is the best seller ({full.iloc[0]:,} units) and **{full.index[-1]}** "
    f"the worst ({full.iloc[-1]:,} units), about {full.iloc[0] / full.iloc[-1]:.0f}× fewer.",
    f"**{cat.index[0]}** is the largest category ({cat.iloc[0] / cat.sum():.0%} of all sales). "
    f"Iced tea grew the fastest from January to June ({growth['Iced tea']:+.0f}%), while hot tea fell "
    f"({growth['Hot tea']:+.0f}%), which fits a shift towards cold drinks as the weather gets hotter.",
    "Recommendation: promote iced and milk teas, and review the herbal range (Chamomile) or reposition it.",
    "The bar chart answers *which drink sells most* precisely. The pie chart only answers *what share of the "
    "total* each takes, and with more than about 5 slices it becomes hard to compare similar slices, so the bar "
    "chart is the better main chart here.",
])

key_concepts(
    [
        ("DataFrame", "A pandas table. `groupby(...).sum()` aggregates the monthly rows into one total per tea, "
         "which is what the charts plot."),
        ("Highlighting", "Colouring only the best and worst bars uses *pre-attentive* processing: the eye finds "
         "the odd colour before reading any numbers."),
        ("Bar vs pie", "Bars compare values by length, which people judge accurately. Pies compare by angle and area, "
         "which people judge poorly, so pies should have few slices and show one part-to-whole message."),
        ("Filtering", "A drop-down and slider subset the DataFrame before plotting. Every chart then reruns on the subset."),
        ("Colour accessibility", "About 1 in 12 men have red–green colour blindness, so the best/worst bars also have "
         "text labels and a legend."),
    ],
    [
        ("Why did you sort the bars?", "Sorted bars make ranking instant, so the reader does not have to compare bars that are far apart."),
        ("When is a pie chart acceptable?", "When there are only a few categories and the message is part-to-whole, such as one item taking about half."),
    ],
)
