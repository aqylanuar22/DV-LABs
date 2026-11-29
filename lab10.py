import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from utils import STUDENT_NAME, key_concepts, insights, lab_header, show, task_box

lab_header(10, "Framing the Data Story",
           "Frame a data story around an audience, explain a chart clearly, and make its key takeaway easy to remember.")

task_box(
    """
1. **Reframe the story**: write down the audience, their decision or question, and the takeaway; then **rewrite the title and
   takeaway for a different audience** (e.g. workshop instructor, department manager) and explain what changed.
2. **Improve the display**: **change one rating** and keep the title and highlight consistent; **add or revise one explanatory label**;
   **remove one detail**; try a **different highlight** (position, shape or text annotation), with one main point only.
3. **Evaluate the story**: show the chart to a classmate; record **one point understood** and **one point unclear**; revise.
4. **Submit**: a short report (audience, purpose, takeaway, one change after feedback) and a **150–200 word reflection**.
""",
    """
- An **audience selector** rewrites the title, takeaway and explanation for three audiences, and a table explains each change.
- A **rating editor** changes any skill's rating. The lowest skill, the highlight and the title are computed from the data, so they can never disagree.
- **Four highlight methods** (colour, text annotation, position, shape) can be switched, one at a time, so there is always one main emphasis.
- **Label revision:** a labelled *"scale midpoint (3)"* reference line is added. **Removed:** the gridlines (each bar has a value label).
- **Before / after feedback** toggle shows the revision made after the classmate's feedback.
""",
    [
        ("Audience, decision, takeaway", "*1. The five questions* and the audience table"),
        ("Rewrite for a different audience", "*Audience* selector + *What changed and why* table"),
        ("Change one rating; consistent title + highlight", "*Change one rating* controls"),
        ("Add/revise one label; remove one detail", "midpoint line added; gridlines removed"),
        ("Different highlight (position/shape/annotation)", "*Highlight method* selector"),
        ("Classmate feedback + revision", "*3. Evaluate the story* + *Before / after feedback* toggle"),
        ("Report + 150–200 word reflection", "*Report* and *Reflection* sections"),
    ],
)

SKILLS = ["Data storytelling", "Python", "Chart selection", "Color and labels", "Data cleaning"]
BASE = [2.4, 3.0, 3.2, 3.7, 4.1]

AUDIENCES = {
    "Students planning the workshop (original)": dict(
        decision="Which skill should the next workshop focus on?",
        title_before="{low} received the lowest average rating",
        title_after="{low} needs the most support, so make it the workshop focus",
        takeaway_before="Takeaway: {low_l} is the main area for support.",
        takeaway_after="Takeaway: make **{low_l}** the focus of the next workshop. At {val:.1f} out of 5, it is the skill students feel "
                       "least confident in, so it is where extra support will help most.",
    ),
    "Workshop instructor": dict(
        decision="What should I teach, and at what level?",
        title_before="{low} is rated lowest: start the workshop there",
        title_after="Students rate {low} lowest ({val:.1f}/5): teach it from the basics",
        takeaway_before="Takeaway: plan the session around {low_l}.",
        takeaway_after="Takeaway: at {val:.1f}/5, most students are near *beginner* in **{low_l}**. Start from the basics and spend less time on "
                       "{high_l}, where they already feel confident ({hval:.1f}/5).",
    ),
    "Department manager": dict(
        decision="Where should training time and budget go?",
        title_before="Training budget should target {low}",
        title_after="Fund {low} training first: it is the largest skills gap ({gap:.1f} points below the top skill)",
        takeaway_before="Takeaway: invest in {low_l} training.",
        takeaway_after="Takeaway: **{low_l}** is the largest gap, {gap:.1f} points below **{high_l}**. One focused workshop on it is likely to "
                       "give the biggest improvement for the training budget.",
    ),
}

st.divider()
st.header("Plan a Workshop Around Students' Needs")

c1, c2, c3 = st.columns(3)
audience = c1.selectbox("Audience", list(AUDIENCES))
highlight = c2.selectbox("Highlight method", ["Colour (orange bar)", "Text annotation", "Position (lowest separated at top)", "Shape (dot plot)"])
stage = c3.radio("Version", ["Before feedback", "After feedback"], index=1, horizontal=True)

with st.expander("✏️ Change one rating (Task 2)", expanded=False):
    e1, e2 = st.columns(2)
    skill_to_change = e1.selectbox("Skill", SKILLS, index=0)
    new_val = e2.slider("New average rating", 1.0, 5.0, BASE[SKILLS.index(skill_to_change)], 0.1)
    st.caption("Try setting Data storytelling to 3.5: the lowest skill becomes Python, and the title, highlight and takeaway all update.")

ratings = BASE.copy()
ratings[SKILLS.index(skill_to_change)] = new_val
df = pd.DataFrame({"Skill": SKILLS, "Average rating": ratings})
low_row = df.loc[df["Average rating"].idxmin()]
high_row = df.loc[df["Average rating"].idxmax()]
low, val = low_row["Skill"], low_row["Average rating"]
fmt = dict(low=low, low_l=low.lower(), val=val, high_l=high_row["Skill"].lower(), hval=high_row["Average rating"],
           gap=high_row["Average rating"] - val)
A = AUDIENCES[audience]
after = stage == "After feedback"
title = (A["title_after"] if after else A["title_before"]).format(**fmt)
takeaway = (A["takeaway_after"] if after else A["takeaway_before"]).format(**fmt)

st.write("**Audience:** " + audience.replace(" (original)", "").lower().capitalize() + ". "
         f"**Their question:** {A['decision']}")
st.markdown(takeaway)

ORANGE, BLUE, GREY = "#E07A3F", "#4C78A8", "#B8C4D2"
d = df.copy()
if highlight.startswith("Position"):
    d = pd.concat([d[d.Skill == low], d[d.Skill != low].sort_values("Average rating")])
fig, ax = plt.subplots(figsize=(8.5, 4.6))
ypos = list(range(len(d)))
if highlight.startswith("Position"):
    ypos = [0] + [i + 0.6 for i in range(1, len(d))]
if highlight.startswith("Shape"):
    for y, (s, v) in zip(ypos, zip(d["Skill"], d["Average rating"])):
        is_low = s == low
        ax.plot([0, v], [y, y], color="#d9dde3", linewidth=2, zorder=1)
        ax.scatter(v, y, s=260 if is_low else 90, marker="D" if is_low else "o",
                   color=BLUE if not is_low else "white", edgecolor=BLUE, linewidth=2.2, zorder=3)
        ax.text(v + 0.14, y, f"{v:.1f}", va="center", fontsize=10, fontweight="bold" if is_low else "normal")
else:
    colors = [ORANGE if (s == low and highlight.startswith("Colour")) else BLUE for s in d["Skill"]]
    if not highlight.startswith("Colour"):
        colors = [BLUE] * len(d)
    bars = ax.barh(ypos, d["Average rating"], color=colors, height=0.62)
    for y, v in zip(ypos, d["Average rating"]):
        ax.text(v + 0.05, y, f"{v:.1f}", va="center", fontsize=10)
    if highlight.startswith("Text"):
        ly = ypos[list(d["Skill"]).index(low)]
        ax.annotate(f"Lowest: {low} ({val:.1f})", xy=(val + 0.32, ly), xytext=(max(val + 0.9, 3.15), ly), va="center",
                    fontsize=10, fontweight="bold", color="#191919",
                    arrowprops=dict(arrowstyle="->", color="#191919", lw=1.2))
ax.set_yticks(ypos)
ax.set_yticklabels(d["Skill"], fontsize=10)
for lab, s in zip(ax.get_yticklabels(), d["Skill"]):
    if s == low:
        lab.set_fontweight("bold")
ax.set_xlim(0, 5)
ax.set_xticks(range(0, 6))
ax.set_xlabel("Average self-rating (1 = beginner, 5 = confident)")
ax.axvline(3, color="#888888", linestyle="--", linewidth=1, zorder=0)
ax.text(3.03, 1.0, "scale midpoint (3)", fontsize=8.5, color="#666666", va="bottom", transform=ax.get_xaxis_transform())
ax.set_title(title, fontsize=12, loc="left", pad=20)
ax.invert_yaxis()
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
fig.text(0.01, 0.01, f"Data: fictional practice values (2026), average self-ratings | Chart: {STUDENT_NAME}", fontsize=8, color="#666666")
fig.tight_layout(rect=(0, 0.04, 1, 1))
show(fig, narrow=True, tight=False)
st.caption("Fictional practice values. Ratings are averages on a 1–5 scale, not individual students' scores.")

# ---------------------------------------------------------------- report
st.subheader("1. The five questions about this graphic")
st.markdown(
    f"""
| Question | Answer |
|---|---|
| What do the axes mean? | Vertical: five data visualization **skills** (categories). Horizontal: **average self-rating**, 1 (beginner) to 5 (confident), with a zero baseline. |
| What do the encodings mean? | Bar length = average rating. The highlighted mark (colour, label, position or shape) = the lowest-rated skill. The dashed line = scale midpoint. |
| What level of detail is shown? | **Averages** per skill from a fictional survey, not individual responses. |
| Which data point should the audience notice? | **{low}** ({val:.1f}), the only skill clearly below the midpoint. |
| What is the key takeaway? | {takeaway.replace('Takeaway: ', '')} |
"""
)

st.subheader("What changed for each audience, and why")
st.dataframe(pd.DataFrame([
    ("Students", "Which skill should the workshop cover?", "Names the skill and links it to the workshop decision.", "Peers planning together, so plain language about 'support'."),
    ("Workshop instructor", "What do I teach, at what level?", "Adds the teaching level ('from the basics') and what to spend less time on.", "An instructor needs a lesson plan, not just a ranking."),
    ("Department manager", "Where should budget go?", "Frames the lowest rating as a 'skills gap' in points, and talks about return on training.", "A manager decides on resources, so the message is about priority and value."),
], columns=["Audience", "Their question", "What changed in the title/takeaway", "Why"]), hide_index=True)

st.subheader("2. Display changes")
st.markdown(
    """
- **Changed one rating:** use the editor above. When Data storytelling rises above 3.0, the lowest skill becomes **Python**, and the title, highlight and
  takeaway switch automatically. Because they are computed from the data, the story cannot drift out of line with the chart.
- **Added one explanatory label:** a dashed **"scale midpoint (3)"** reference line. It gives readers an anchor, so 2.4 reads as *below average
  confidence*, not just "the shortest bar". The bold y-axis label also marks the focus skill.
- **Removed one detail:** the vertical **gridlines**. Each bar has an exact value label, so the gridlines only added visual noise.
- **Alternative highlights:** a *text annotation* (arrow + label) is the most explicit and works in black and white. *Position* separates the focus
  skill from the rest. *Shape* (a larger hollow diamond in a dot plot) works without colour. Only one method is used at a time, so there is a single main point.
"""
)

st.subheader("3. Evaluate the story: classmate feedback")
st.markdown(
    """
> **Classmate Feedback**
>
> My classmate understood that the chart compares students' average self ratings across five data visualization skills and that data
> storytelling received the lowest rating of 2.4 out of 5. They also understood that the orange bar was highlighted to draw attention to the
> skill that requires the most improvement.
>
> However, my classmate mentioned that the chart's purpose could be communicated more clearly through the title, particularly in explaining
> why data storytelling should be prioritised in the upcoming workshop.
"""
)
f1, f2 = st.columns(2)
f1.success("**Understood:** the axes (skills vs average rating), the lowest value (data storytelling, 2.4/5), and why the orange bar is highlighted.")
f2.warning("**Unclear:** *why* data storytelling should be prioritised. The title described the data but did not connect it to the workshop decision.")
st.markdown(
    """
**Revision made:** based on this feedback, I refined the explanatory text to emphasise that data storytelling is the main area where students may
need additional support. I also rewrote the title from *"Data storytelling received the lowest average rating"* (a description) to *"Data
storytelling needs the most support, so make it the workshop focus"* (a message tied to the decision). Switch **Version** above to compare.
"""
)

st.subheader("📝 Report")
st.markdown(
    f"""
- **Audience:** students who completed a self-rating survey on data visualization skills and are planning a workshop.
- **Purpose:** help them decide which skill the next workshop should focus on.
- **Key takeaway:** make **data storytelling** the focus. At 2.4/5 it is the lowest-rated skill and the only one clearly below the scale midpoint.
- **Change after feedback:** the title and takeaway now state *why* the skill matters for the workshop decision, not just that it is lowest.
"""
)

st.subheader("📝 Reflection")
reflection = """
Visual emphasis and explanatory text do different but complementary jobs. The orange bar works pre-attentively: the reader's
eye finds the lowest-rated skill before reading any labels, so the main comparison takes almost no effort. Emphasis alone,
though, only says *where* to look, not *why* it matters. My classmate saw the highlighted bar immediately but was unsure why
data storytelling should be prioritised. The explanatory text and title fill that gap by connecting the data to the
audience's decision.

Retention depends on having one clear message, repeated consistently. The title, highlight and takeaway sentence all point at
the same skill, and I removed details that competed with it, such as the gridlines. Adding the midpoint line gave the number
2.4 a meaning ("below average confidence") that is easier to remember than a value alone.

Reframing the chart for an instructor and a manager showed that the data stays the same while the message changes with the
decision each audience has to make.
"""
st.markdown(reflection)
st.caption(f"Word count: {len(reflection.replace('*', '').split())} words.")

st.divider()
insights([
    "With the original data, **Data storytelling** is the clear outlier: the only skill below the midpoint, "
    "and 1.7 points below the strongest skill (Data cleaning, 4.1).",
    "A descriptive title (*what the data shows*) is weaker than a message title (*what to do about it*). Feedback confirmed this.",
    "Linking the highlight and title to the data in code keeps the story honest when the data changes.",
])

key_concepts(
    [
        ("Audience first", "Before designing, ask who will use the chart and what decision they face. The same data needs different titles for different decisions."),
        ("The five questions", "Axes, encodings, level of detail, which points to notice, and the key takeaway: a checklist for explaining any graphic."),
        ("Pre-attentive attributes", "Colour, position, size, shape and motion are processed in under about 250 ms. Use exactly one to point at the main insight."),
        ("Minimise overload", "Cognitive load theory: working memory is small, so remove details that do not serve the message and keep text next to the chart."),
        ("Maximise retention", "One clear message, repeated in the title, the highlight and the text, and connected to what the audience already knows."),
    ],
    [
        ("Why not highlight several skills?", "Several highlights compete for attention, so none stands out. One emphasis = one message."),
        ("Is a zero baseline correct on a 1–5 scale?", "The course standard is a zero baseline for bars, so lengths stay proportional. Some designers would argue for a dot plot from 1, "
         "which is why the shape option uses dots."),
        ("How did you check understanding?", "I showed the chart to a classmate without reading the takeaway aloud, recorded what they understood and what was unclear, then revised the title."),
    ],
)
