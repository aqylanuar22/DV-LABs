import altair as alt
import pandas as pd
import streamlit as st

from utils import key_concepts, insights, lab_header, task_box

lab_header(4, "Exploring Data Visualization with Streamlit and Altair",
           "Use interactive graphics to explore relationships in data and static graphics to present a message, "
           "and link graphics to explore high-dimensional data.")

task_box(
    """
Using the Age / Income / Education / Occupation dataset:
1. **Understand the data structure.**
2. **Interactive scatter plot** of Age vs Income with hover details (exploratory graphic).
3. **Static bar chart** of total income by education (presentation graphic).
4. **Linked highlighting**: hover in one chart to highlight the same group in the other.
5. **Occupation bar chart** with education as a linked variable for context.

Deliverable: a summary of **findings from the interactive and static visualisations** (300–400 words).
Optional: modify the data / add variables, and try other Altair chart types.
""",
    """
- Reproduced all four required visualisations from the brief, updated to the current Altair API
  (`alt.selection(type='single')` is now `alt.selection_point`).
- Made the linked highlighting work **in both directions**, as the brief describes. In the brief's code,
  only the scatter plot reacts to the mouse.
- Treated *Education* as **ordinal** (High School → Bachelors → Masters → PhD), with a light-to-dark blue scale
  and a fixed axis order, rather than random colours in alphabetical order.
- **Extension (optional tasks):** a box plot and a *mean* income chart, which show that the brief's *sum* of income
  gives a misleading picture of PhD earnings.
- Findings are written at the bottom of the page (about 350 words).
""",
    [
        ("Understand the data structure", "*1. The data* table and variable types"),
        ("Interactive scatter (hover details)", "*2. Exploratory graphics*"),
        ("Static bar chart", "*3. Presentation graphics*"),
        ("Linked highlighting", "*4. Linked highlighting* (works both ways)"),
        ("Occupation bar with linked education", "*5. Appropriate graphics*"),
        ("Experiment with other chart types", "*6. Extension*: box plot and mean-income bar"),
        ("Findings (300–400 words)", "*Findings* section"),
    ],
)

data = {
    "Age": [23, 35, 44, 55, 31, 45, 36, 22, 32, 27, 33, 44],
    "Income": [35000, 88000, 60000, 80000, 37000, 75000, 54000, 29000, 82000, 36000, 61000, 63000],
    "Education": ["High School", "Bachelors", "Masters", "PhD", "High School", "Masters",
                  "Bachelors", "High School", "Bachelors", "High School", "Bachelors", "Masters"],
    "Occupation": ["Salesman", "Doctor", "Artist", "Scientist", "Teacher", "Engineer", "Artist", "Clerk",
                   "Doctor", "Teacher", "Engineer", "Scientist"],
}
df = pd.DataFrame(data)
EDU = ["High School", "Bachelors", "Masters", "PhD"]
EDU_SCALE = alt.Scale(domain=EDU, range=["#a9cdf5", "#5fa3ea", "#257de0", "#0f4c99"])
edu_color = alt.Color("Education:O", sort=EDU, scale=EDU_SCALE,
                      legend=alt.Legend(title="Education (ordered)"))

st.divider()
st.header("1. The data")
c1, c2 = st.columns([3, 2])
c1.dataframe(df, hide_index=True)
c2.markdown(
    """
| Variable | Type | Good encodings |
|---|---|---|
| Age | quantitative | position (x / y) |
| Income | quantitative | position, length |
| Education | **ordinal** | ordered axis, light→dark colour |
| Occupation | nominal | category axis, distinct hues |

12 people, 4 variables: 2 numeric + 2 categorical. With 4 variables at once,
we need colour, tooltips or linking to show more than two dimensions.
"""
)

st.header("2. Exploratory graphics: interactive scatter plot")
scatter_chart = alt.Chart(df).mark_circle(size=110, opacity=0.9, stroke="white", strokeWidth=1).encode(
    x=alt.X("Age:Q", scale=alt.Scale(zero=False)),
    y=alt.Y("Income:Q", axis=alt.Axis(format="$,.0f")),
    color=edu_color,
    tooltip=["Age", alt.Tooltip("Income", format="$,.0f"), "Education", "Occupation"],
).properties(height=380).interactive()
st.altair_chart(scatter_chart, width="stretch")
st.write("Hover over a point to see that person's age, income, education and occupation. Scroll to zoom and drag to pan. "
         "This is **exploratory**: the reader asks their own questions of the data.")

st.header("3. Presentation graphics: static bar chart")
bar_chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
    x=alt.X("Education:O", sort=EDU, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("sum(Income):Q", title="Total income", axis=alt.Axis(format="$,.0f")),
    color=alt.Color("Education:O", sort=EDU, scale=EDU_SCALE, legend=None),
).properties(height=320, title="Bachelor's holders earn the largest combined income in this sample")
st.altair_chart(bar_chart, width="stretch")
st.write("No tooltips, zoom or selection: the chart makes **one point** clearly, which suits a report or slide.")

st.header("4. Interactive linked highlighting for high-dimensional data")
highlight = alt.selection_point(name="edu_hover", on="mouseover", fields=["Education"], nearest=True)
cond = alt.condition(highlight, alt.Color("Education:O", sort=EDU, scale=EDU_SCALE, legend=None), alt.value("lightgray"))
scatter_linked = alt.Chart(df).mark_circle(size=110).encode(
    x=alt.X("Age:Q", scale=alt.Scale(zero=False)), y=alt.Y("Income:Q", axis=alt.Axis(format="$,.0f")), color=cond,
    tooltip=["Age", alt.Tooltip("Income", format="$,.0f"), "Education", "Occupation"],
).properties(width=380, height=320, title="Age vs Income")
bar_linked = alt.Chart(df).mark_bar().encode(
    x=alt.X("Education:O", sort=EDU, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("sum(Income):Q", title="Total income", axis=alt.Axis(format="$,.0f")), color=cond,
    tooltip=["Education", alt.Tooltip("sum(Income):Q", format="$,.0f", title="Total income")],
).properties(width=300, height=320, title="Total income by education")
linked = alt.hconcat(scatter_linked, bar_linked).add_params(highlight)
st.altair_chart(linked)
st.write("Hover over a point **or** a bar: the matching education level is highlighted in both charts, "
         "so you can see which people make up each bar.")

st.header("5. Finding appropriate graphics and linking multivariate context")
occupation_bar = alt.Chart(df).mark_bar().encode(
    x=alt.X("Occupation:N", sort="-y", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("count():Q", title="Number of people", axis=alt.Axis(tickMinStep=1)),
    color=edu_color,
    order=alt.Order("Education:O", sort="ascending"),
    tooltip=["Occupation", "Education", alt.Tooltip("count():Q", title="People")],
).properties(height=320).interactive()
st.altair_chart(occupation_bar, width="stretch")
st.write("A **count bar chart** suits a nominal variable like occupation. Stacking by education keeps the second variable in view.")

st.header("6. Extension: comparing sum and mean")
c1, c2 = st.columns(2)
box = alt.Chart(df).mark_boxplot(size=40, extent="min-max").encode(
    x=alt.X("Education:O", sort=EDU, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Income:Q", axis=alt.Axis(format="$,.0f")),
    color=alt.Color("Education:O", sort=EDU, scale=EDU_SCALE, legend=None),
).properties(height=300, title="Income distribution by education")
pts = alt.Chart(df).mark_circle(size=50, color="#191919").encode(
    x=alt.X("Education:O", sort=EDU), y="Income:Q", tooltip=["Occupation", "Age", alt.Tooltip("Income", format="$,.0f")])
c1.altair_chart(box + pts, width="stretch")
means = df.groupby("Education", as_index=False).agg(Average=("Income", "mean"), People=("Income", "size"))
means["label"] = "n = " + means["People"].astype(str)
mean_bar = alt.Chart(means).mark_bar().encode(
    x=alt.X("Education:O", sort=EDU, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Average:Q", title="Average income", axis=alt.Axis(format="$,.0f")),
    color=alt.Color("Education:O", sort=EDU, scale=EDU_SCALE, legend=None),
    tooltip=["Education", alt.Tooltip("Average:Q", format="$,.0f"), "People"],
).properties(height=300, title="PhD has the highest average income, High School the lowest (n = group size)")
text = mean_bar.mark_text(dy=-8, color="#191919").encode(text="label:N", color=alt.value("#191919"))
c2.altair_chart(mean_bar + text, width="stretch")

# ---------------------------------------------------------------- findings
g = df.groupby("Education")["Income"].agg(["sum", "mean", "count"]).reindex(EDU)
r = df["Age"].corr(df["Income"])
st.divider()
insights([
    f"Age and income are positively related (**r = {r:.2f}**): older people in the sample tend to earn more.",
    f"By **total** income, Bachelors leads (${g.loc['Bachelors', 'sum']:,.0f}) and PhD is last (${g.loc['PhD', 'sum']:,.0f}). "
    f"By **average** income, PhD is highest (${g.loc['PhD', 'mean']:,.0f}) and High School lowest (${g.loc['High School', 'mean']:,.0f}).",
    "The two summaries disagree because the groups differ in size: there is only **one** PhD holder but four Bachelors holders.",
])

st.subheader("📝 Findings: interactive vs static visualisations")
st.markdown(f"""
The dataset has twelve people described by two numeric variables (age and income) and two categorical
variables (education, which is ordinal, and occupation, which is nominal). The aim was to compare what
interactive and static graphics reveal about it.

The **interactive scatter plot** was the most useful for exploration. Hovering over each point showed
details that the axes alone cannot hold, such as a 35-year-old doctor earning $88,000. Zooming made it
easy to see that income rises with age (r = {r:.2f}), but the relationship is not perfect: the 32-year-old doctor
earns more than the 55-year-old scientist. Colouring by education added a third dimension and showed that
High School holders form a low-income cluster in their twenties and early thirties.

The **static bar chart** delivers one message quickly, which suits a report, but it is only as good as the
summary it uses. It sums income, so Bachelors appears highest (${g.loc['Bachelors', 'sum']:,.0f}) and PhD lowest
(${g.loc['PhD', 'sum']:,.0f}). That is a statement about group size, not earnings: only one person has a PhD. When I
switched to the **mean**, the order became High School < Masters < Bachelors < PhD, which is closer to the
question a reader would really ask. Interactivity exposed this problem: hovering in the linked view showed that
the PhD bar is a single point.

The **linked highlighting** connected the summary and the individuals. Hovering over a bar highlighted
the people behind it, so the reader can check whether a bar represents many people or one. The
**occupation count chart** showed that most occupations have two people, and stacking by education showed
that the same occupation can mix levels (Artists hold a Bachelors or a Masters).

Overall, interactive graphics are best for **finding** patterns and checking them against the raw data,
while static graphics are best for **communicating** a pattern once it is confirmed. The main limitation is the
sample size: twelve people, with one PhD, is too small to generalise about education and income.
""")

key_concepts(
    [
        ("Exploratory vs presentation graphics", "Exploratory graphics are for the analyst: quick, interactive and many at once, "
         "to find patterns. Presentation graphics are for an audience: polished, static, and built around one message."),
        ("Linked highlighting (brushing)", "Selecting marks in one view highlights the same records in every linked view. "
         "It reveals how a summary (bar) is made up of individuals (points)."),
        ("High-dimensional data", "More variables than a 2D plot has axes. We add dimensions through colour, size, shape, "
         "tooltips, small multiples or linked views."),
        ("Levels of measurement", "Nominal (no order: occupation), ordinal (ordered: education), quantitative (numbers: age, income). "
         "The type decides the right encoding, such as a sequential colour scale for ordinal data."),
        ("Aggregation choice", "Sum, mean, median and count answer different questions. Sum depends on group size, and mean does not."),
    ],
    [
        ("Why is the static bar chart potentially misleading?", "It sums income, so a group's bar reflects how many people it has. "
         "PhD looks lowest only because there is one PhD holder."),
        ("Why use a sequential colour scale for education?", "Education is ordered, so light-to-dark communicates that order. "
         "Unrelated hues would suggest the categories are unordered."),
    ],
)
