"""VoteMatch EU – Party or country? Who in the European Parliament votes like you on climate?
Run from the project root:  .venv/bin/streamlit run app.py
Needs the outputs of src/01–04 in data/ (quiz.csv, matrix.parquet, meps.csv, pca.joblib, pca_coords.csv).

The QR code points to DEMO_URL (environment variable or Streamlit secret) when it is set, else to the address
the page was opened with; on a laptop (localhost) it uses the laptop's network address so phones on the same
network can open it.
"""
import os
import socket
import sys
from urllib.parse import urlsplit

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, "src")
import findings as F  # noqa: E402
from match import GROUPS, LABEL, Matcher, load, project  # noqa: E402
from qr import qr_svg  # noqa: E402

st.set_page_config(page_title="VoteMatch EU – Party or country?", layout="wide")

# One accent colour; group colours are muted and only used on the map, where groups must be told apart
# Dark palette: soft dark background (not pure black), light text, one light-blue accent
ACCENT, GREY, LIGHT, INK, MUTED, LINE = "#6FA0E8", "#5C636E", "#2A2F37", "#E6E8EB", "#9AA1AB", "#2E333B"
BG, PANEL, OTHER = "#14171C", "#1B1F25", "#B8BEC7"
MAP_COL = {"GUE_NGL": "#9C4A4A", "GREEN_EFA": "#5B8C5A", "SD": "#C46A6A", "RENEW": "#C9A23A", "EPP": "#3F6FA8",
           "ECR": "#6FA6C8", "PFE": "#7B66A0", "ESN": "#8C6E55", "NI": "#A3A9B3"}
TOPIC = {"3.60.03": "Energy", "3.70.01": "Nature", "3.70.02": "Air pollution", "3.70.03": "Climate",
         "3.70.04": "Water", "3.70.12": "Waste", "3.70.13": "Chemicals", "3.70.20": "Sustainability"}
OPTIONS = ["Yes", "No opinion", "No"]
TO_VALUE = {"Yes": 1, "No opinion": None, "No": -1, None: None}
TO_OPTION = {1: "Yes", -1: "No", None: None}
MIN_ANSWERS = 5
# Quick mode for poster visitors: 10 votes that separate the groups well and cover both sides of the
# EPP's choice (with the right: omnibus, deforestation, methane, wolf; with the centre-left: 2040, COP29, gas, grids)
QUICK = [184178, 170398, 180948, 182807, 176305, 170528, 199592, 177532, 178472, 177454]
MODES = ["Short (10 questions)", "Full (25 questions)"]

# ---------------------------------------------------------------- style
st.markdown(f"""
<style>
  .block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px; }}
  header[data-testid="stHeader"] {{ background: transparent; }}
  p, li {{ line-height: 1.55; }}

  .top {{ display: flex; gap: 32px; align-items: center; padding-bottom: 18px; border-bottom: 1px solid {LINE};
          margin-bottom: 8px; }}
  .top .txt {{ flex: 1; min-width: 0; }}
  .top h1 {{ font-size: 2.1rem; font-weight: 650; line-height: 1.15; margin: 0 0 8px; padding: 0; color: {INK}; }}
  .top p {{ color: {MUTED}; font-size: 1.05rem; margin: 0; max-width: 700px; }}
  .facts {{ color: {MUTED}; font-size: .9rem; margin-top: 10px; }}
  .qrbox {{ flex: none; width: 150px; text-align: center; font-size: .8rem; color: {MUTED}; }}
  .qrbox svg {{ width: 100%; height: auto; display: block; border: 1px solid {LINE}; border-radius: 6px; }}
  .qrbox div {{ margin-top: 4px; line-height: 1.3; }}

  .label {{ font-size: .85rem; font-weight: 600; color: {MUTED}; margin: 18px 0 6px; }}

  /* questions */
  [class*="st-key-card_"] {{ background: {PANEL}; border: 1px solid {LINE}; border-radius: 8px; padding: 14px 16px 8px; }}
  .qmeta {{ font-size: .85rem; color: {MUTED}; }}
  .qtext {{ font-size: 1.12rem; font-weight: 600; color: {INK}; line-height: 1.4; margin: 4px 0 4px; }}
  .qreal {{ font-size: .85rem; color: {MUTED}; margin-bottom: 6px; }}
  [class*="st-key-card_"] button[aria-checked] {{ min-width: 64px; }}
  [class*="st-key-card_"] button[aria-checked="true"] {{ background: {ACCENT} !important; border-color: {ACCENT} !important; }}
  [class*="st-key-card_"] button[aria-checked="true"] p {{ color: {BG} !important; font-weight: 600; }}

  /* results */
  /* the result column stays on screen while scrolling; it is taller than the screen, so it scrolls by itself */
  div[data-testid="stColumn"]:has(.st-key-results) {{ position: sticky; top: 3rem; align-self: flex-start;
      max-height: calc(100vh - 4rem); overflow-y: auto; overscroll-behavior: contain; }}
  .endresult {{ background: {PANEL}; border: 1px solid {ACCENT}; border-radius: 8px; padding: 14px 16px; margin-top: 14px; }}
  .endresult b {{ font-size: 1.3rem; }}
  .endresult span {{ color: {ACCENT}; font-weight: 650; font-size: 1.3rem; }}
  .box {{ background: {PANEL}; border: 1px solid {LINE}; border-radius: 8px; padding: 14px 16px; margin-bottom: 12px; }}
  .best {{ font-size: 1rem; color: {MUTED}; }}
  .best b {{ display: block; font-size: 1.6rem; color: {INK}; font-weight: 650; }}
  .best span {{ font-size: 1.6rem; color: {ACCENT}; font-weight: 650; }}
  .row {{ display: grid; grid-template-columns: 110px 1fr 48px; align-items: center; gap: 10px; margin: 6px 0;
          font-size: .95rem; }}
  .row .t {{ height: 8px; background: {LIGHT}; border-radius: 4px; overflow: hidden; }}
  .row .t i {{ display: block; height: 100%; background: {GREY}; }}
  .row.top1 .t i {{ background: {ACCENT}; }}
  .row .v {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 6px; }}
  .two div {{ background: {PANEL}; border-radius: 6px; padding: 8px 12px; font-size: .88rem; color: {MUTED}; }}
  .two b {{ display: block; font-size: 1.4rem; color: {INK}; font-weight: 650; }}
  .list div {{ display: flex; justify-content: space-between; gap: 10px; padding: 6px 0; border-bottom: 1px solid {LIGHT};
              font-size: .95rem; }}
  .list div:last-child {{ border-bottom: none; }}
  .list span {{ color: {MUTED}; font-size: .85rem; }}
  .list .p {{ font-variant-numeric: tabular-nums; font-weight: 600; color: {INK}; }}
  .note {{ color: {MUTED}; font-size: .92rem; }}
  .laws span {{ white-space: nowrap; }}

  /* findings */
  .text {{ font-size: 1rem; color: {INK}; line-height: 1.6; margin: 2px 0 10px; }}
  .bigqr {{ max-width: 360px; margin: 0 auto; }}
  .bigqr svg {{ width: 100%; height: auto; display: block; border: 1px solid {LINE}; border-radius: 8px; }}
  .phone-only {{ display: none; }}

  @media (max-width: 760px) {{
    .block-container {{ padding-left: 1rem; padding-right: 1rem; padding-top: 1.2rem; }}
    .top h1 {{ font-size: 1.6rem; }}
    h3 {{ font-size: 1.3rem !important; }}
    .qrbox {{ display: none; }}
    .phone-only {{ display: block; }}
    div[data-testid="stColumn"]:has(.st-key-results) {{ position: static; max-height: none; overflow: visible; }}
  }}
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
ALL_QIDS = list(quiz.vote_id)


def lan_ip():
    """The laptop's address on the local network (no packet is sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def demo_url():
    url = os.environ.get("DEMO_URL")
    if not url:
        try:
            url = st.secrets.get("DEMO_URL")
        except Exception:  # no secrets file
            url = None
    if url:
        return url.rstrip("/")
    parts = urlsplit(st.context.url or "")
    if parts.hostname in (None, "", "localhost", "127.0.0.1", "0.0.0.0"):
        return f"http://{lan_ip()}:{parts.port or 8501}"
    return f"{parts.scheme}://{parts.netloc}"


@st.cache_data
def qr(url):
    return qr_svg(url, dark="#111111", light="#FFFFFF")  # QR must stay dark on light to scan


URL = demo_url()


def group_profile(group):
    """Answers equal to the majority of a political group (abstention -> no opinion)."""
    cnt = matcher.gcount[GROUPS.index(group)]
    vals = np.array([1, 0, -1])[cnt.argmax(axis=1)]
    return {q: (None if v == 0 else int(v)) for q, v in zip(matcher.qids, vals)}


def fill(profile):
    for q in ALL_QIDS:
        st.session_state[f"q_{q}"] = TO_OPTION[profile.get(q)]
        st.session_state[f"w_{q}"] = False


for q in ALL_QIDS:
    st.session_state.setdefault(f"q_{q}", None)
    st.session_state.setdefault(f"w_{q}", False)
st.session_state.setdefault("mode", MODES[0])


def chart(fig, height, **kw):
    fig.update_layout(template="plotly_dark", paper_bgcolor=BG, plot_bgcolor=BG, height=height, margin=dict(l=10, r=40, t=10, b=10),
                      font=dict(size=14, color=INK), showlegend=kw.pop("showlegend", False), **kw)
    fig.update_xaxes(gridcolor=LIGHT, zeroline=False)
    fig.update_yaxes(gridcolor=LIGHT, zeroline=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def hbar(labels, values, colors, height, xmax=100, xmin=0, suffix="%"):
    fig = go.Figure(go.Bar(x=values, y=labels, orientation="h", marker_color=colors,
                           text=[f"{v:.0f}{suffix}" for v in values], textposition="outside", cliponaxis=False))
    chart(fig, height, xaxis=dict(range=[xmin, xmax], ticksuffix=suffix), yaxis=dict(autorange="reversed"))


def paired(labels, climate, other, height, xmax=100):
    fig = go.Figure([go.Bar(name="Climate and energy", y=labels, x=climate, orientation="h", marker_color=ACCENT,
                            text=[f"{v}%" for v in climate], textposition="outside"),
                     go.Bar(name="Other topics", y=labels, x=other, orientation="h", marker_color=GREY,
                            text=[f"{v}%" for v in other], textposition="outside")])
    chart(fig, height, barmode="group", showlegend=True, xaxis=dict(range=[0, xmax], ticksuffix="%"),
          yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=-0.12))


# ---------------------------------------------------------------- header
st.markdown(f"""
<div class="top">
  <div class="txt">
    <h1>Do you vote like your party or like your country?</h1>
    <p>Answer real votes of the European Parliament on climate, environment and energy.
       We compare your answers with how each Member of the European Parliament (MEP) actually voted.</p>
    <div class="facts">25 real votes · 705 MEPs · 8 political groups · 27 countries ·
       Data: HowTheyVote.eu, July 2024 – November 2026</div>
  </div>
  <div class="qrbox">{qr(URL)}<div>Scan to open on your phone</div></div>
</div>""", unsafe_allow_html=True)

tab_quiz, tab_found, tab_share = st.tabs(["Quiz", "Our findings", "Open on your phone"])

# ================================================================ QUIZ
with tab_quiz:
    c1, c2 = st.columns([1, 1.6], vertical_alignment="bottom")
    c1.segmented_control("Quiz length", MODES, key="mode")
    with c2:
        st.markdown('<div class="label">Or fill in the answers of a typical voter</div>', unsafe_allow_html=True)
        b1, b2, b3, b4 = st.columns(4)
        b1.button("Green", on_click=fill, args=(group_profile("GREEN_EFA"),), width="stretch")
        b2.button("Centre-right", on_click=fill, args=(group_profile("EPP"),), width="stretch")
        b3.button("Nationalist right", on_click=fill, args=(group_profile("PFE"),), width="stretch")
        b4.button("Clear all", on_click=fill, args=({},), width="stretch")

    QIDS = ALL_QIDS if st.session_state.mode == MODES[1] else QUICK
    questions = quiz.set_index("vote_id").loc[QIDS].reset_index()

    # only the questions shown in the current mode count
    answers = {q: (TO_VALUE[st.session_state[f"q_{q}"]] if q in QIDS else None) for q in ALL_QIDS}
    n_answered = sum(v is not None for v in answers.values())
    n_touched = sum(st.session_state[f"q_{q}"] is not None for q in QIDS)

    left, right = st.columns([1.5, 1], gap="large")

    with left:
        st.progress(n_touched / len(QIDS), text=f"{n_touched} of {len(QIDS)} questions answered")
        for i, r in enumerate(questions.itertuples(), 1):
            with st.container(key=f"card_{r.vote_id}"):
                st.markdown(f"""
<div class="qmeta">Question {i} of {len(QIDS)} · {TOPIC.get(r.subtopic, 'Environment')}</div>
<div class="qtext">{r.question}</div>
<div class="qreal">The Parliament voted on {pd.Timestamp(r.date):%d %B %Y}: {r.count_for} for,
  {r.count_against} against, {r.count_abstention} abstentions.</div>""", unsafe_allow_html=True)
                a, b = st.columns([2.4, 1.3], vertical_alignment="center")
                a.segmented_control("Your answer", OPTIONS, key=f"q_{r.vote_id}", label_visibility="collapsed")
                b.checkbox("Important", key=f"w_{r.vote_id}", help="Important to me: this question counts twice")
        # short result right under the last question, so it is visible whatever the screen layout
        if n_answered >= MIN_ANSWERS:
            g = matcher.match(answers, weights={q: 2.0 for q in QIDS if st.session_state[f"w_{q}"]
                                                and answers[q] is not None})[1].iloc[0]
            st.markdown(f'<div class="endresult"><div class="note">Your result</div><b>You vote most like {g.group}</b> '
                        f'<span>{g.pct:.0f}%</span><div class="note" style="margin-top:4px">Details: next to the questions '
                        f'on a computer, just below on a phone.</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="endresult note">Answer at least {MIN_ANSWERS} questions with Yes or No to see your '
                        f'result ({n_answered} of {MIN_ANSWERS} so far).</div>', unsafe_allow_html=True)

    weights = {q: 2.0 for q in QIDS if st.session_state[f"w_{q}"] and answers[q] is not None}

    with right:
        with st.container(key="results"):
            st.markdown('<div class="label" style="margin-top:0">Your result</div>', unsafe_allow_html=True)
            my_country = st.selectbox("Your country (optional)", list(countries.index), index=None,
                                      format_func=lambda c: countries.get(c, c), key="my_country",
                                      placeholder="Choose a country")
            if n_answered < MIN_ANSWERS:
                st.markdown(f'<div class="box note">Answer at least {MIN_ANSWERS} questions with Yes or No to see '
                            f'your result ({n_answered} of {MIN_ANSWERS} so far).</div>', unsafe_allow_html=True)
            else:
                mep, group, country = matcher.match(answers, weights=weights)
                best = group.iloc[0]
                st.markdown(f'<div class="box best">You vote most like<b>{best.group} '
                            f'<span>{best.pct:.0f}%</span></b>agreement on the questions you answered</div>',
                            unsafe_allow_html=True)

                if my_country:
                    cp = float(country.set_index("country_code").pct[my_country])
                    cname = countries.get(my_country, my_country)
                    verdict = ("Like most MEPs, you are closer to a political group than to your country."
                               if best.pct >= cp else
                               f"You are closer to the MEPs of {cname} than to any political group.")
                    st.markdown(f"""<div class="box"><div class="label" style="margin-top:0">Party or country?</div>
  <div class="two"><div>Closest group ({best.group})<b>{best.pct:.0f}%</b></div>
  <div>MEPs of {cname} (majority)<b>{cp:.0f}%</b></div></div>
  <p class="note" style="margin:10px 0 0">{verdict}</p></div>""", unsafe_allow_html=True)

                rows = "".join(f'<div class="row{" top1" if k == 0 else ""}"><span>{g.group}</span><div class="t">'
                               f'<i style="width:{g.pct:.0f}%"></i></div><span class="v">{g.pct:.0f}%</span></div>'
                               for k, g in enumerate(group.itertuples()))
                st.markdown(f'<div class="box"><div class="label" style="margin-top:0">Agreement with each political '
                            f'group</div>{rows}</div>', unsafe_allow_html=True)
                meps_html = "".join(
                    f'<div><span style="color:{INK};font-size:.95rem">{m.name}<br><span>{m.group}, '
                    f'{countries.get(m.country_code, m.country_code)}</span></span><span class="p">{m.pct:.0f}%</span></div>'
                    for m in mep.head(5).itertuples())
                ctry_html = "".join(f'<div>{countries.get(c.country_code, c.country_code)}<span class="p">{c.pct:.0f}%</span></div>'
                                    for c in country.head(5).itertuples())
                st.markdown(f"""<div class="box"><div class="label" style="margin-top:0">Closest MEPs</div>
<div class="list">{meps_html}</div></div>
<div class="box"><div class="label" style="margin-top:0">Closest countries (majority of their MEPs)</div>
<div class="list">{ctry_html}</div></div>""", unsafe_allow_html=True)
                st.caption(f"Based on {n_answered} answers" + (f", {len(weights)} marked important." if weights else "."))

    # ------------------------------------------------------------ map
    st.subheader("Your position among the MEPs", anchor=False)
    pca = pca_bundle["pca"]
    ev = pca.explained_variance_ratio_ * 100
    fig = go.Figure()
    for code in MAP_COL:
        d = coords[coords.group_code == code]
        fig.add_trace(go.Scattergl(x=d.PC1, y=d.PC2, mode="markers", name=LABEL[code], text=d.name,
                                   hovertemplate="%{text}<extra>" + LABEL[code] + "</extra>",
                                   marker=dict(size=7, color=MAP_COL[code], opacity=.8, line=dict(width=0))))
    if n_answered >= MIN_ANSWERS:
        you = project(answers, quiz, pca_bundle)
        fig.add_trace(go.Scatter(x=[you[0]], y=[you[1]], mode="markers+text", name="You", text=["You"],
                                 textposition="middle right", textfont=dict(size=16, color=INK),
                                 marker=dict(symbol="diamond", size=18, color=INK, line=dict(width=2, color=BG)),
                                 hoverinfo="skip"))
    chart(fig, 500, showlegend=True, legend=dict(orientation="h", y=-0.14),
          xaxis_title=f"Main axis ({ev[0]:.0f}%): greener on the left, less regulation on the right",
          yaxis_title=f"Second axis ({ev[1]:.0f}%)")
    st.caption("Each dot is one MEP, placed from their 114 climate votes: MEPs who vote alike are close together. "
               "The dots form clusters by political group, not by country. Your position is estimated from your "
               "answers only, so it is approximate.")

    with st.expander("How does the matching work?"):
        st.markdown(
            "- Each question is a real **roll-call vote** of the European Parliament on a whole text.\n"
            "- For each question: same side as the MEP = 1, opposite side = 0, MEP abstained = 0.5. "
            "*No opinion* answers and MEP absences are not counted.\n"
            "- **Agreement** = average over the questions you both answered.\n"
            "- Groups and countries are compared through the position of the **majority** of their MEPs. "
            "Questions marked *important* count twice.\n"
            "- Tested on simulated citizens built from real MEPs: the right group comes first in **78%** of cases "
            "with 25 questions and **76%** with 10 (12.5% by chance).")

# ================================================================ FINDINGS
with tab_found:
    st.markdown('<p class="text">We studied the <b>114 final votes</b> on climate, environment and energy of the current '
                'European Parliament (July 2024 – November 2026) and compared them with <b>652</b> final votes on '
                'other topics. Question: <b>do MEPs vote with their political group or with their country, and does '
                'climate change who wins?</b></p>', unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.subheader("1. Party, not country", anchor=False)
        hbar([n.replace("\n", "<br>") for n in F.AGREEMENT], list(F.AGREEMENT.values()), [ACCENT, GREY, GREY], 240)
        st.markdown(f'<p class="text">An MEP votes the same way as <b>group colleagues from other countries 87%</b> of the '
                    f'time, but as <b>people from their own country in other groups only 60%</b>, almost the same as '
                    f'complete strangers (59%). {F.MEPS_CLOSER_TO_GROUP[0]} of {F.MEPS_CLOSER_TO_GROUP[1]} MEPs are '
                    f'closer to their group than to their country.</p>', unsafe_allow_html=True)
    with c2:
        st.subheader("2. Groups are very united", anchor=False)
        u = pd.Series(F.UNITY).sort_values(ascending=False)
        hbar([LABEL[g] for g in u.index], list(u.values), [GREY] * len(u), 300)
        st.markdown('<p class="text">On a typical climate vote, <b>87% to 97%</b> of a group\'s MEPs vote the same way: '
                    'each group acts almost like one voter. MEPs without a group (non-attached) only reach 62%.</p>',
                    unsafe_allow_html=True)

    st.subheader("3. On climate, the EPP changes partners", anchor=False)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.caption("How often each group votes the same way as the EPP")
        p = F.EPP_PARTNERS
        paired([LABEL[g] for g in p], [v[0] for v in p.values()], [v[1] for v in p.values()], 380, xmax=110)
    with c2:
        st.caption("Which coalition won the vote")
        k = F.COALITIONS
        paired(list(k), [v[0] for v in k.values()], [v[1] for v in k.values()], 380, xmax=78)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown('<p class="text">The EPP (centre-right) is the largest group: there is no majority without it. '
                    'On climate it votes <b>less often with the centre-left</b> (S&amp;D: 78% instead of 88%) and '
                    '<b>more often with the far right</b> (ESN: 51% instead of 22%). It wins <b>with the right and without '
                    'S&amp;D on 17%</b> of climate votes, against 6% on other topics: about one climate vote in six.</p>',
                    unsafe_allow_html=True)
    with c2:
        laws = "".join(f'<div>{name}<span>{when}</span></div>' for name, when in F.RIGHT_WINS)
        st.markdown(f'<div class="box"><div class="label" style="margin-top:0">Examples won by the EPP with the right, '
                    f'without S&amp;D</div><div class="list laws">{laws}</div></div>', unsafe_allow_html=True)

    st.subheader("4. Climate is only slightly more divisive", anchor=False)
    c1, c2 = st.columns([1.4, 1], gap="large")
    with c1:
        dv = pd.Series({k: v[0] for k, v in F.DIVISION.items()}).sort_values()
        colors = [ACCENT if k == "Environment & energy" else (OTHER if k == "All other topics" else GREY) for k in dv.index]
        hbar(list(dv.index), list(dv.values), colors, 400, xmin=50, xmax=92)
    with c2:
        st.markdown('<p class="text">We measure division by the <b>size of the winning side</b>. The delay of the '
                    'anti-deforestation law passed 371 to 240 (61%: divided). The Solidarity Fund passed 632 to 7 '
                    '(99%: almost unanimous).</p><p class="text">Climate and energy: <b>78%</b>; all other topics: '
                    '<b>82%</b>. Only agriculture is more divided. What makes climate special is not how divided it is, '
                    'but <b>who wins together</b>.</p>', unsafe_allow_html=True)

    st.subheader("Conclusion", anchor=False)
    st.markdown('<p class="text">On climate and energy, the European Parliament votes <b>by party, not by country</b>. '
                'The usual alliance of EPP and S&amp;D still wins most votes, but the EPP decides which side wins, and on '
                'about one climate vote in six it chooses the right.</p>', unsafe_allow_html=True)
    st.caption("Source: HowTheyVote.eu (ODbL), export of 12 December 2026. Final roll-call votes of the current "
               "Parliament. The results hold when each law is counted only once (76 votes).")

# ================================================================ SHARE
with tab_share:
    c1, c2 = st.columns(2, gap="large", vertical_alignment="center")
    with c1:
        st.markdown(f'<div class="bigqr">{qr(URL)}</div>', unsafe_allow_html=True)
    with c2:
        st.subheader("Try the quiz on your phone", anchor=False)
        st.markdown(f'<p class="text">Open your phone camera and point it at the code. The short quiz has 10 questions '
                    f'and takes about two minutes.</p><p class="note">Address: {URL}</p>', unsafe_allow_html=True)
        if URL.startswith("http://"):
            st.markdown('<p class="note">This address is on the local network: your phone must be connected to the '
                        'same Wi-Fi as this computer.</p>', unsafe_allow_html=True)
