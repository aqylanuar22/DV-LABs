import altair as alt
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from wordcloud import STOPWORDS, WordCloud

from utils import BLUE, NEUTRAL, ORANGE, key_concepts, insights, lab_header, show, task_box

lab_header(8, "Qualitative Data and Sentiment Analysis",
           "Prepare short written feedback, classify its sentiment, visualise it, and understand the limits of an automated label.")

task_box(
    """
1. **Run and describe**: verify the 18 comments and their labels; describe the largest sentiment group and one recurring
   word-cloud theme; find a **mixed-tone** comment and explain what one label leaves out.
2. **Improve the qualitative view**: **remove** one frequent but uninformative term, **retain** one useful term, and add a
   caption explaining word size and its limits.
3. **Audit sentiment labels**: manually review **six** comments (2 positive, 2 neutral, 2 negative); note borderline or
   wrong results; **test negation** with *"The bottle is not easy to clean."*
4. **Compare and communicate**: add a **main topic** to each comment and compare sentiment by topic (or explain why the
   sample is too small); write a **150–200 word summary** for a product team (one finding, one limitation, one recommendation).
""",
    """
- Kept the brief's 18 comments, VADER analyser and ±0.05 thresholds, so the labels match the brief exactly.
- Word-cloud stop words are **editable controls**. The defaults apply my two choices (remove *"day"*, retain *"not"*), and the caption explains word size.
- **Audit:** a table compares VADER's label with my manual label and reason for six comments, and flags every disagreement among all 18.
- **Negation test:** a live text box (pre-filled with the brief's sentence) scores any sentence, shown next to the original *"easy to clean"* wording.
- **Topics:** each comment is tagged with one main topic. A chart compares sentiment by topic, with the counts shown so the small sample size is obvious.
""",
    [
        ("Verify 18 comments + labels", "*1. Run and describe*: count check and full table"),
        ("Largest group, word-cloud theme, mixed-tone comment", "*1. Run and describe*"),
        ("Remove one term / retain one term / caption", "*2. Improve the qualitative view*"),
        ("Manual review of 6 comments (2/2/2)", "*3. Audit*: audit table"),
        ("Borderline / incorrect results; negation test", "*3. Audit*: disagreements + negation tester"),
        ("Topic per comment; sentiment by topic", "*4. Compare*: topic chart and table"),
        ("150–200 word product-team summary", "*Summary for the product team*"),
    ],
)

reviews = [
    "The bottle keeps my water cold all day.",
    "Great size and easy to carry to class.",
    "I love the simple design and sturdy lid.",
    "It leaks in my bag. Very disappointing.",
    "The cap is hard to open and the bottle feels heavy.",
    "Good value, but cleaning the narrow opening is difficult.",
    "Keeps drinks cold, though the paint scratches easily.",
    "The bottle is fine. Nothing special either way.",
    "I expected better insulation for this price.",
    "Lightweight, useful, and easy to wash.",
    "Not bad, but I would prefer a larger capacity.",
    "Excellent bottle. I use it every day.",
    "The lid broke after one week. Poor quality.",
    "It works as described and arrived on time.",
    "Nice color, but it does not keep drinks cold.",
    "Affordable and practical for carrying water.",
    "The bottle is okay; the handle is uncomfortable.",
    "Very happy with the purchase and the quality.",
]
TOPICS = ["Insulation", "Size & portability", "Lid & design", "Durability", "Lid & design", "Cleaning", "Insulation",
          "General", "Insulation", "Size & portability", "Size & portability", "General", "Durability", "Delivery",
          "Insulation", "Price", "Lid & design", "General"]
df = pd.DataFrame({"id": [f"R{i:02}" for i in range(1, 19)], "text": reviews, "topic": TOPICS})
analyzer = SentimentIntensityAnalyzer()


def label_sentiment(text):
    score = analyzer.polarity_scores(text)["compound"]
    if score >= 0.05:
        return "Positive", score
    if score <= -0.05:
        return "Negative", score
    return "Neutral", score


df[["sentiment", "compound"]] = df["text"].apply(lambda t: pd.Series(label_sentiment(t)))
ORDER = ["Positive", "Neutral", "Negative"]
SENT_COLORS = alt.Scale(domain=ORDER, range=[BLUE, NEUTRAL, ORANGE])
counts = df["sentiment"].value_counts().reindex(ORDER, fill_value=0)

# Human review: my own reading of each comment, used for the audit.
HUMAN = {
    "R01": ("Positive", "Praises the main function (keeps water cold), but has no 'sentiment words', so VADER scores 0."),
    "R02": ("Positive", "Clear praise: 'great', 'easy'. Label is reasonable."),
    "R07": ("Mixed", "Praise for insulation plus a complaint about the paint. One label hides the complaint."),
    "R08": ("Neutral", "'Fine… nothing special' is neutral; VADER reads 'nothing special' as negative. Borderline."),
    "R09": ("Negative", "A complaint (insulation below expectations). VADER sees 'better' and labels it positive. Incorrect."),
    "R11": ("Mixed", "'Not bad' is mild praise, followed by a request for more capacity."),
    "R13": ("Negative", "'Broke… poor quality'. Label is reasonable."),
    "R14": ("Positive", "Satisfied with delivery and function, but in neutral words. Neutral is defensible."),
    "R15": ("Negative", "Nice colour, but the core function fails. VADER weights 'nice' and labels it positive. Incorrect."),
    "R17": ("Negative", "'Okay' plus 'uncomfortable'. Mildly negative. Label is reasonable."),
}

st.divider()
st.header("Product Feedback: A Text Summary")
st.caption("Practice data only. Automated labels need human review.")

st.subheader("1. Run and describe")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Comments loaded", len(df), "✓ matches the brief (18)" if len(df) == 18 else "✗ expected 18")
for col, s in zip((m2, m3, m4), ORDER):
    col.metric(s, int(counts[s]), f"{counts[s] / len(df):.0%} of comments", delta_color="off")

st.sidebar.markdown("---")
st.sidebar.header("Lab 8: word cloud settings")
extra_stop = st.sidebar.multiselect("Extra stop words (remove)", ["day", "keep", "water", "one", "use", "lid", "quality"], default=["day"])
keep_words = st.sidebar.multiselect("Retain these default stop words", ["not", "very", "but", "bottle"], default=["not"])

left, right = st.columns(2)
with left:
    st.markdown("**Comment counts by sentiment**")
    bar = alt.Chart(counts.rename_axis("Sentiment").reset_index(name="Comments")).mark_bar(cornerRadiusEnd=3).encode(
        y=alt.Y("Sentiment:N", sort=ORDER, title=None),
        x=alt.X("Comments:Q", title="Number of comments", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("Sentiment:N", scale=SENT_COLORS, legend=None),
        tooltip=["Sentiment", "Comments"],
    ).properties(height=220)
    txt = bar.mark_text(align="left", dx=4, color="#191919").encode(text="Comments:Q")
    st.altair_chart(bar + txt, width="stretch")
with right:
    st.markdown("**Words used in the comments**")
    stop_words = (set(STOPWORDS) | {"bottle", "drinks", "drink"} | set(extra_stop)) - set(keep_words)
    cloud = WordCloud(width=900, height=500, background_color="white", colormap="viridis", stopwords=stop_words,
                      collocations=False, random_state=3).generate(" ".join(df["text"]))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.imshow(cloud, interpolation="bilinear")
    ax.axis("off")
    show(fig)
    st.caption("Word size = how often a word appears after stop words are removed (most frequent word appears 3 times). "
               "Position and colour mean nothing, and a word is shown without its context: 'cold' appears in both praise and complaints.")

st.markdown(
    f"""
- **Largest group:** **Positive**, with {counts['Positive']} of 18 comments ({counts['Positive'] / 18:.0%}), then Negative ({counts['Negative']}) and Neutral ({counts['Neutral']}).
- **Recurring theme:** *cold* and *keep* are the largest words, so **insulation (keeping drinks cold)** is what customers talk about most.
  The cloud cannot show that this theme appears in both praise (R01, R07) and complaints (R09, R15).
- **Mixed-tone comment:** R07 *"Keeps drinks cold, though the paint scratches easily."* is labelled **Positive** (0.34). The single label
  drops the durability complaint, which is the actionable part for a product team. R06 and R15 are mixed in the same way.
"""
)

st.markdown("**Review the original comments**")
st.dataframe(df[["id", "text", "topic", "sentiment", "compound"]], hide_index=True,
             column_config={"compound": st.column_config.ProgressColumn("compound", min_value=-1, max_value=1, format="%.2f")})
st.caption("A compound score is a model output, not a confidence rating.")

st.subheader("2. Improve the qualitative view")
st.markdown(
    """
- **Removed "day".** It appears twice ("all day", "every day") but says nothing about the product. It took space from words that
  describe a feature. *(Use the sidebar to try other words.)*
- **Retained "not".** WordCloud's default list removes "not", which hides that several comments are negated ("does **not** keep drinks
  cold", "**Not** bad"). Keeping it tells the reader that some praise words in the cloud may be negated. Its limit is that, out of
  context, "not" cannot say *what* is negated, and "Not bad" is actually positive.
- **Caption added** under the cloud explaining what word size means and what it does not.
"""
)

st.subheader("3. Audit sentiment labels")
audit_ids = ["R02", "R09", "R01", "R14", "R13", "R08"]
audit = df.set_index("id").loc[audit_ids, ["text", "sentiment", "compound"]].reset_index()
audit["my label"] = [HUMAN[i][0] for i in audit_ids]
audit["reasonable?"] = ["✅ Yes", "❌ No", "❌ No", "⚠️ Borderline", "✅ Yes", "⚠️ Borderline"]
audit["reason"] = [HUMAN[i][1] for i in audit_ids]
st.markdown("Six comments, **two from each VADER label** (Positive: R02, R09 · Neutral: R01, R14 · Negative: R13, R08):")
st.dataframe(audit, hide_index=True)
st.markdown(
    "**Other disagreements among the 18:** R15 (Positive, but the bottle fails its main job), R07 and R11 (mixed, but given one label). "
    "Overall, VADER and my reading agree on clear cases and disagree on **mixed**, **sarcasm-free complaints** (R09) and "
    "**factual praise** (R01), where the opinion is implied rather than stated with emotional words."
)

st.markdown("**Negation test**")
c1, c2 = st.columns(2)
orig = "The bottle is easy to clean."
s0, s1 = analyzer.polarity_scores(orig)["compound"], None
c1.markdown(f"Original wording: *{orig}*  \nCompound: **{s0:+.2f}** → {label_sentiment(orig)[0]}")
test = c2.text_input("Test sentence", "The bottle is not easy to clean.")
lab, sc = label_sentiment(test)
c2.markdown(f"Compound: **{sc:+.2f}** → **{lab}**")
st.markdown(f"VADER handles this simple negation correctly: adding *not* flips the score from {s0:+.2f} to "
            f"{analyzer.polarity_scores('The bottle is not easy to clean.')['compound']:+.2f}. It looks back up to three words for negators. "
            "It is less reliable with negations that are further away, or implied, as in R09 *'I expected better'*.")

st.subheader("4. Compare sentiment by topic")
by_topic = df.groupby(["topic", "sentiment"]).size().reset_index(name="Comments")
topic_order = df["topic"].value_counts().index.tolist()
chart = alt.Chart(by_topic).mark_bar().encode(
    y=alt.Y("topic:N", sort=topic_order, title="Main topic"),
    x=alt.X("Comments:Q", title="Number of comments", axis=alt.Axis(tickMinStep=1)),
    color=alt.Color("sentiment:N", scale=SENT_COLORS, sort=ORDER, title="VADER label"),
    order=alt.Order("sentiment:N", sort="descending"),
    tooltip=["topic", "sentiment", "Comments"],
).properties(height=280, title="VADER sentiment by topic (n = 18)")
c1, c2 = st.columns([3, 2])
c1.altair_chart(chart, width="stretch")
c2.dataframe(df.groupby("topic").agg(comments=("id", "count"), mean_compound=("compound", "mean")).round(2)
             .sort_values("comments", ascending=False))
st.markdown(
    "**Why this comparison is not fair yet:** the largest topic has only 4 comments and four topics have just one, so a single comment "
    "changes a topic's picture completely. Insulation also shows the audit problem: VADER calls 3 of its 4 comments positive, but my reading "
    "finds 2 of them are complaints (R09, R15). The chart is useful for **spotting themes to investigate**, not for ranking topics."
)

st.subheader("📝 Summary for the product team")
summary = """
**Finding.** Insulation is the most discussed feature: four of eighteen comments mention keeping drinks cold. It is also the
most divided topic. Two customers praise it, while two say it falls short ("I expected better insulation", "does not keep
drinks cold"). Durability problems (a leak, a broken lid, scratched paint) are the clearest negative theme.

**Limitation.** The automated labels count 9 positive comments, but a manual check found that at least two of these
are complaints, because the tool reacts to words like "better" and "nice" rather than meaning. With only eighteen practice
comments, and some topics mentioned once, the results cannot be generalised to all customers.

**Recommendation.** Collect a larger, structured sample. Ask customers to rate specific features (insulation, lid, cleaning,
durability) on a 1–5 scale, and add one open comment box. Feature ratings give numbers that can be compared fairly by topic,
and the comments explain the reasons behind them. Keep a human review step for mixed or low-confidence labels.
"""
st.markdown(summary)
st.caption(f"Word count: {len(summary.replace('**', '').split())} words.")

st.divider()
insights([
    "Sentiment counts summarise the *tone*, but the actionable information (what to fix) sits in the mixed and negative comments, which the counts hide.",
    "The word cloud shows *what* people talk about, not *how they feel* about it. Pairing it with the labelled table keeps the summary checkable against the source.",
    "Automated sentiment is a starting point for analysis, not a measurement. Validating it with a manual audit is essential before drawing conclusions.",
])

key_concepts(
    [
        ("Qualitative vs quantitative data", "Text describes experiences; numbers measure them. Word counts and sentiment scores are *derived* numeric summaries, "
         "so the original text should be kept to check them."),
        ("VADER", "A lexicon- and rule-based sentiment model built for short social-media text. Each word has a valence; rules adjust for "
         "negation, intensifiers ('very'), 'but' and punctuation. The compound score is normalised to −1…+1."),
        ("Thresholds", "±0.05 is a convention, not a law. Moving the threshold moves comments between Neutral and Positive/Negative."),
        ("Word cloud", "Size encodes frequency only. It ignores context, negation and meaning, and long words look more important. Use it for themes, not conclusions."),
        ("Validation", "Compare automated labels with human labels on a sample. The agreement rate tells you how far to trust the model."),
    ],
    [
        ("Why did VADER label 'I expected better insulation' as positive?", "It is lexicon-based: 'better' has positive valence, and the model does not understand "
         "that 'expected better' means disappointment."),
        ("What does a single sentiment label leave out?", "Mixed opinions. One comment can praise one feature and criticise another, and the label keeps only the net tone."),
        ("How would you validate the labels?", "Hand-label a random sample, measure agreement with the model (accuracy or Cohen's kappa), and review every disagreement."),
    ],
)
