"""Shared helpers, constants and styling for the Data Visualization lab portfolio."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import streamlit as st  # noqa: E402

ROOT = Path(__file__).parent
DATA = ROOT / "data" if (ROOT / "data" / "tips.csv").exists() else ROOT
IMAGES = ROOT / "images"

# ---- Student details -------------------------------
STUDENT_NAME = "MUHAMMAD AQIL BIN ANUAR"
STUDENT_ID = "24000198"
PROGRAMME = "Bachelor of Information Technology"
# ---------------------------------------------------------------------------

COURSE = "TFB3133/TEB3133 Data Visualization · Sept 2026"

# One categorical palette used across every lab, always assigned in this order
# so the same position means the same colour on every page.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600",
           "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
BLUE, ORANGE, AQUA, YELLOW, PINK, GREEN, VIOLET, RED = PALETTE
NEUTRAL = "#b8bcc4"
TEXT = "#191919"
MUTED = "#666666"


def style_axes(ax, grid_axis="y"):
    """Recessive styling: no top/right spines, light grid behind the data."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#999999")
    ax.tick_params(colors=MUTED)
    if grid_axis:
        ax.grid(axis=grid_axis, color="#e3e3e3", linewidth=0.7)
        ax.set_axisbelow(True)
    ax.title.set_color(TEXT)
    return ax


def show(fig, narrow=False, tight=True):
    """Render a matplotlib figure and free its memory. narrow=True limits it to ~3/4 of the page width."""
    if tight:
        fig.tight_layout()
    target = st.columns([3, 1])[0] if narrow else st
    target.pyplot(fig, clear_figure=True)
    plt.close(fig)


def lab_header(num, title, objective):
    st.title(f"Lab {num}: {title}")
    st.caption(f"{COURSE} · {STUDENT_NAME} ({STUDENT_ID})")
    st.info(f"**Objective.** {objective}")


def task_box(task_md, approach_md, checklist):
    """Explains the task and the approach, and maps each brief requirement to where it is met."""
    left, right = st.columns(2)
    with left:
        st.subheader("📋 The task")
        st.markdown(task_md)
    with right:
        st.subheader("🛠️ My approach")
        st.markdown(approach_md)
    with st.expander("✅ Brief requirements and where each one is met"):
        for req, where in checklist:
            st.markdown(f"- **{req}**: {where}")


def insights(points):
    st.subheader("💡 Insights")
    for p in points:
        st.markdown(f"- {p}")


def key_concepts(concepts, questions=None):
    """Learning notes: core concepts, plus questions a lecturer might ask with model answers."""
    with st.expander("🧠 Key concepts (study notes)", expanded=False):
        for term, explanation in concepts:
            st.markdown(f"**{term}.** {explanation}")
        if questions:
            st.markdown("---")
            st.markdown("**Questions you could be asked, and how to answer them**")
            for q, a in questions:
                st.markdown(f"*Q: {q}*  \n{a}")


def code_note(text):
    st.caption(f"🔎 {text}")
