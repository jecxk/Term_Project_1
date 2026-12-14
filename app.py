"""VoteMatch EU – Who in the European Parliament votes like you?
Run from the project root:  .venv/bin/streamlit run app.py
Needs the outputs of src/01–04 in data/ (quiz.csv, matrix.parquet, meps.csv, pca.joblib, pca_coords.csv).
"""
import sys

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, "src")
from match import GROUPS, LABEL, Matcher, load, project  # noqa: E402

st.set_page_config(page_title="VoteMatch EU", page_icon="🇪🇺", layout="wide")

# Group colours, brightened for a dark background (same hues as the poster)
COL = {"GUE_NGL": "#D64545", "GREEN_EFA": "#4CC76A", "SD": "#FF5A66", "RENEW": "#FFC93C", "EPP": "#4C8DFF",
       "ECR": "#6FC3F0", "PFE": "#A27BE8", "ESN": "#B98557", "NI": "#9AA0AA"}
TOPIC = {"3.60.03": "⚡ Energy", "3.70.01": "🌳 Nature", "3.70.02": "💨 Air pollution", "3.70.03": "🌍 Climate",
         "3.70.04": "💧 Water", "3.70.12": "♻️ Waste", "3.70.13": "☣️ Chemicals", "3.70.20": "🌱 Sustainability"}
OPTIONS = ["👍 Yes", "😐 No opinion", "👎 No"]
TO_VALUE = {"👍 Yes": 1, "😐 No opinion": None, "👎 No": -1, None: None}
TO_OPTION = {1: "👍 Yes", -1: "👎 No", None: None}
MIN_ANSWERS = 5

# ---------------------------------------------------------------- style
st.markdown("""
<style>
  .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1400px; }
  header[data-testid="stHeader"] { background: transparent; }
  h1, h2, h3 { letter-spacing: -.3px; }

  .hero { position: relative; overflow: hidden; border-radius: 22px; padding: 34px 40px 30px;
          background: radial-gradient(1200px 400px at 85% -20%, rgba(255,204,0,.18), transparent 60%),
                      linear-gradient(135deg, #0E2A6B 0%, #102A5C 45%, #0B1838 100%);
          border: 1px solid rgba(255,255,255,.08); box-shadow: 0 20px 50px rgba(0,0,0,.35); margin-bottom: 18px; }
  .hero .ring { position: absolute; right: 40px; top: 50%; width: 150px; height: 150px; transform: translateY(-50%); opacity: .95; }
  .hero .ring span { position: absolute; color: #FFCC00; font-size: 22px; transform: translate(-50%,-50%); }
  .hero .kicker { color: #FFCC00; font-weight: 700; letter-spacing: 3px; font-size: 13px; text-transform: uppercase; }
  .hero h1 { color: #fff; font-size: 46px; line-height: 1.05; margin: 6px 0 10px; font-weight: 800; padding: 0; }
  .hero h1 em { font-style: normal; color: #FFCC00; }
  .hero p { color: #C9D3EA; font-size: 17px; max-width: 760px; margin: 0; }
  .chips { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 18px; }
  .chip { background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.12); color: #E8ECF5;
          padding: 6px 12px; border-radius: 999px; font-size: 13.5px; }
  .chip b { color: #FFCC00; }

  .section { font-size: 13px; letter-spacing: 2.5px; text-transform: uppercase; color: #8A96B5; font-weight: 700; margin: 6px 0 8px; }

  /* question cards */
  [class*="st-key-card_"] { background: #121A2D; border: 1px solid #1F2942; border-radius: 16px;
                            padding: 16px 18px 10px; transition: border-color .15s, box-shadow .15s; }
  [class*="st-key-card_"]:hover { border-color: #2F3E66; box-shadow: 0 6px 20px rgba(0,0,0,.25); }
  .qhead { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
  .qnum { flex: none; width: 30px; height: 30px; border-radius: 50%; display: inline-flex; align-items: center;
          justify-content: center; font-weight: 800; font-size: 14px; background: #1F2942; color: #C9D3EA; }
  .qnum.done { background: #FFCC00; color: #0A0F1E; }
  .tag { font-size: 12.5px; color: #AAB6D3; background: #1A2338; padding: 3px 9px; border-radius: 999px; }
  .qtext { font-size: 17.5px; font-weight: 600; color: #F2F5FB; line-height: 1.35; margin: 6px 0 6px; }
  .real { display: flex; align-items: center; gap: 10px; font-size: 12.5px; color: #8A96B5; margin: 2px 0 6px; }
  .rbar { display: flex; width: 140px; height: 7px; border-radius: 4px; overflow: hidden; background: #2A3350; }
  .rbar i { display: block; height: 100%; }

  /* results panel */
  div[data-testid="stColumn"]:has(.st-key-results) { position: sticky; top: 3.2rem; align-self: flex-start; }
  .best { border-radius: 18px; padding: 18px 20px; margin-bottom: 14px; color: #0A0F1E;
          box-shadow: 0 12px 30px rgba(0,0,0,.35); }
  .best small { font-weight: 700; letter-spacing: 2px; text-transform: uppercase; font-size: 12px; opacity: .8; }
  .best .name { font-size: 30px; font-weight: 800; line-height: 1.1; margin-top: 2px; }
  .best .pct { font-size: 56px; font-weight: 900; line-height: 1; float: right; margin-top: -6px; }
  .gbar { display: grid; grid-template-columns: 96px 1fr 44px; align-items: center; gap: 10px; margin: 7px 0; font-size: 14.5px; }
  .gbar .t { height: 12px; background: #1F2942; border-radius: 6px; overflow: hidden; }
  .gbar .t i { display: block; height: 100%; border-radius: 6px; }
  .gbar .v { text-align: right; font-weight: 700; color: #F2F5FB; }
  .panel { background: #121A2D; border: 1px solid #1F2942; border-radius: 16px; padding: 16px 18px; margin-bottom: 14px; }
  .mep { display: flex; align-items: center; gap: 12px; padding: 8px 0; border-bottom: 1px solid #1F2942; }
  .mep:last-child { border-bottom: none; }
  .dot { flex: none; width: 34px; height: 34px; border-radius: 50%; display: inline-flex; align-items: center;
         justify-content: center; font-weight: 800; font-size: 13px; color: #0A0F1E; }
  .mep .who { flex: 1; line-height: 1.2; } .mep .who b { color: #F2F5FB; } .mep .who span { color: #8A96B5; font-size: 13px; }
  .mep .p { font-weight: 800; color: #FFCC00; font-size: 17px; }
  .ctry { display: inline-block; margin: 4px 6px 0 0; padding: 5px 11px; border-radius: 999px; background: #1A2338;
          font-size: 13.5px; color: #E8ECF5; } .ctry b { color: #FFCC00; }
  .empty { text-align: center; padding: 34px 18px; color: #AAB6D3; }
  .empty .big { font-size: 46px; }
  [class*="st-key-card_"] button[aria-checked] { border-radius: 10px; }
  [class*="st-key-card_"] button[aria-checked="true"] { background: #FFCC00 !important; border-color: #FFCC00 !important; }
  [class*="st-key-card_"] button[aria-checked="true"] p { color: #0A0F1E !important; font-weight: 800; }
  [class*="st-key-card_"] button[aria-checked="false"]:hover { border-color: #FFCC00 !important; }
  div[data-testid="stButton"] button { border-radius: 12px; height: 46px; font-weight: 600; background: #141B2E; border-color: #26324F; }
  div[data-testid="stButton"] button:hover { border-color: #FFCC00; color: #FFCC00; }
  div[data-testid="stProgress"] > div > div > div > div { background: linear-gradient(90deg, #FFCC00, #FFB000); }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- data
@st.cache_resource
def setup():
    Mq, meps, quiz = load()
    matcher = Matcher(Mq, meps)
    pca_bundle = joblib.load("data/pca.joblib")
    coords = pd.read_csv("data/pca_coords.csv")
    coords["group"] = coords.group_code.map(LABEL)
    coords["name"] = coords.first_name + " " + coords.last_name.str.title()
    countries = pd.read_csv("data/countries.csv").set_index("code").label
    return matcher, quiz, pca_bundle, coords, countries


matcher, quiz, pca_bundle, coords, countries = setup()
QIDS = list(quiz.vote_id)


def group_profile(group):
    """Answers equal to the majority of a political group (abstention -> no opinion)."""
    cnt = matcher.gcount[GROUPS.index(group)]
    vals = np.array([1, 0, -1])[cnt.argmax(axis=1)]
    return {q: (None if v == 0 else int(v)) for q, v in zip(matcher.qids, vals)}


def fill(profile):
    for q in QIDS:
        st.session_state[f"q_{q}"] = TO_OPTION[profile.get(q)]
        st.session_state[f"w_{q}"] = False


for q in QIDS:
    st.session_state.setdefault(f"q_{q}", None)
    st.session_state.setdefault(f"w_{q}", False)

# ---------------------------------------------------------------- hero
ring = "".join(f'<span style="left:{75 + 58 * np.sin(a):.0f}px;top:{75 - 58 * np.cos(a):.0f}px">★</span>'
               for a in np.linspace(0, 2 * np.pi, 12, endpoint=False))
st.markdown(f"""
<div class="hero">
  <div class="ring">{ring}</div>
  <div class="kicker">VoteMatch EU · climate, environment &amp; energy</div>
  <h1>Who in the European Parliament<br>votes like <em>you?</em></h1>
  <p>Answer real votes of the European Parliament. We compare you with how each MEP <b>actually voted</b> –
     not with what parties promise.</p>
  <div class="chips">
    <span class="chip"><b>25</b> real votes</span><span class="chip"><b>705</b> MEPs</span>
    <span class="chip"><b>8</b> political groups</span><span class="chip"><b>27</b> countries</span>
    <span class="chip">Data: HowTheyVote.eu (ODbL), Jul 2024 – Nov 2026</span>
  </div>
</div>""", unsafe_allow_html=True)

st.markdown('<div class="section">Try a sample citizen</div>', unsafe_allow_html=True)
b1, b2, b3, b4 = st.columns(4)
b1.button("🌿 Very green", on_click=fill, args=(group_profile("GREEN_EFA"),), width="stretch")
b2.button("🏭 Anti-regulation", on_click=fill, args=(group_profile("PFE"),), width="stretch")
b3.button("⚖️ Centrist", on_click=fill, args=(group_profile("EPP"),), width="stretch")
b4.button("↺ Start over", on_click=fill, args=({},), width="stretch")

answers = {q: TO_VALUE[st.session_state[f"q_{q}"]] for q in QIDS}
n_answered = sum(v is not None for v in answers.values())
n_touched = sum(st.session_state[f"q_{q}"] is not None for q in QIDS)

# ---------------------------------------------------------------- layout
left, right = st.columns([1.45, 1], gap="large")

with left:
    st.markdown('<div class="section">Your answers</div>', unsafe_allow_html=True)
    st.progress(n_touched / len(QIDS), text=f"{n_touched} of {len(QIDS)} questions answered")
    for i, r in enumerate(quiz.itertuples(), 1):
        done = st.session_state[f"q_{r.vote_id}"] is not None
        tot = r.count_for + r.count_against + r.count_abstention
        with st.container(key=f"card_{r.vote_id}"):
            st.markdown(f"""
<div class="qhead"><span class="qnum {'done' if done else ''}">{i}</span>
  <span class="tag">{TOPIC.get(r.subtopic, '🌍 Environment')}</span></div>
<div class="qtext">{r.question}</div>
<div class="real">Parliament, {pd.Timestamp(r.date):%d %b %Y}:
  <span class="rbar"><i style="width:{r.count_for / tot * 100:.0f}%;background:#3FB36A"></i><i style="width:{r.count_against / tot * 100:.0f}%;background:#E5484D"></i></span>
  {r.count_for} for · {r.count_against} against · {r.count_abstention} abst.</div>""", unsafe_allow_html=True)
            c1, c2 = st.columns([3.2, 1], vertical_alignment="center")
            c1.segmented_control("Your answer", OPTIONS, key=f"q_{r.vote_id}", label_visibility="collapsed",
                                 help=f"Real vote: {r.display_title}")
            c2.toggle("⭐ Important", key=f"w_{r.vote_id}", help="Counts twice in the match")

weights = {q: 2.0 for q in QIDS if st.session_state[f"w_{q}"] and answers[q] is not None}

with right:
    with st.container(key="results"):
        st.markdown('<div class="section">Your match · updates live</div>', unsafe_allow_html=True)
        if n_answered < MIN_ANSWERS:
            st.markdown(f"""<div class="panel empty"><div class="big">🗳️</div>
                <b>Answer at least {MIN_ANSWERS} questions with Yes or No</b><br>
                ({n_answered}/{MIN_ANSWERS} so far) – or try a sample citizen above.</div>""", unsafe_allow_html=True)
        else:
            mep, group, country = matcher.match(answers, weights=weights)
            best = group.iloc[0]
            bars = "".join(
                f'<div class="gbar"><span>{g.group}</span><div class="t"><i style="width:{g.pct:.0f}%;'
                f'background:{COL[g.group_code]}"></i></div><span class="v">{g.pct:.0f}%</span></div>'
                for g in group.itertuples())
            st.markdown(f"""
<div class="best" style="background:linear-gradient(135deg,{COL[best.group_code]},{COL[best.group_code]}CC)">
  <span class="pct">{best.pct:.0f}%</span><small>You vote most like</small><div class="name">{best.group}</div>
</div>
<div class="panel"><div class="section" style="margin-top:0">Agreement with each group</div>{bars}</div>""",
                        unsafe_allow_html=True)

            meps_html = "".join(
                f'<div class="mep"><span class="dot" style="background:{COL.get(m.group_code, "#9AA0AA")}">'
                f'{"".join(w[0] for w in m.name.split()[:2])}</span><div class="who"><b>{m.name}</b><br>'
                f'<span>{m.group} · {countries.get(m.country_code, m.country_code)}</span></div>'
                f'<span class="p">{m.pct:.0f}%</span></div>' for m in mep.head(5).itertuples())
            ctry_html = "".join(f'<span class="ctry">{countries.get(c.country_code, c.country_code)} <b>{c.pct:.0f}%</b></span>'
                                for c in country.head(6).itertuples())
            st.markdown(f"""
<div class="panel"><div class="section" style="margin-top:0">Closest MEPs</div>{meps_html}</div>
<div class="panel"><div class="section" style="margin-top:0">Closest countries (majority of their MEPs)</div>{ctry_html}</div>""",
                        unsafe_allow_html=True)
            st.caption(f"Based on {n_answered} answers" + (f", {len(weights)} marked important." if weights else "."))

# ---------------------------------------------------------------- map
st.markdown('<div class="section" style="margin-top:28px">Where are you on the climate map of the Parliament?</div>',
            unsafe_allow_html=True)
pca = pca_bundle["pca"]
ev = pca.explained_variance_ratio_ * 100
fig = go.Figure()
for code in COL:
    d = coords[coords.group_code == code]
    fig.add_trace(go.Scattergl(x=d.PC1, y=d.PC2, mode="markers", name=LABEL[code], text=d.name,
                               hovertemplate="%{text}<extra>" + LABEL[code] + "</extra>",
                               marker=dict(size=7, color=COL[code], opacity=.75, line=dict(width=0))))
if n_answered >= MIN_ANSWERS:
    you = project(answers, quiz, pca_bundle)
    fig.add_trace(go.Scatter(x=[you[0]], y=[you[1]], mode="markers+text", name="You", text=["  YOU"],
                             textposition="middle right", textfont=dict(size=18, color="#FFCC00"),
                             marker=dict(symbol="star", size=32, color="#FFCC00", line=dict(width=2, color="#0A0F1E")),
                             hoverinfo="skip"))
fig.update_layout(template="plotly_dark", paper_bgcolor="#121A2D", plot_bgcolor="#121A2D", height=540,
                  margin=dict(l=20, r=20, t=20, b=20), legend=dict(orientation="h", y=-0.12, font=dict(size=13)),
                  xaxis=dict(title=f"PC1 ({ev[0]:.0f}% of variance)   ← pro-environment · anti-regulation →",
                             gridcolor="#1F2942", zeroline=False),
                  yaxis=dict(title=f"PC2 ({ev[1]:.0f}%)", gridcolor="#1F2942", zeroline=False))
st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
st.caption("Each dot is one MEP (114 votes). Your star is placed from your answers only, so it is approximate.")

with st.expander("ℹ️ How does the matching work?"):
    st.markdown(
        "- Each question is a real **roll-call vote** of the European Parliament on a whole text.\n"
        "- Per question: **same side as the MEP = 1**, **opposite = 0**, MEP **abstained = 0.5**. "
        "*No opinion* answers and MEP absences are skipped (**not voting ≠ abstaining**).\n"
        "- **Agreement %** = average over the questions you both answered (an MEP needs at least 15 in common).\n"
        "- **Groups and countries** are compared through their **majority position**. ⭐ Important questions count twice.\n"
        "- Tested on 679 simulated citizens built from real MEPs: with 25 questions the right group comes "
        "**1st in 78%** of cases (58% with 20% random errors), vs 12.5% by chance.")
