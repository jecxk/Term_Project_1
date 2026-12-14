"""Step 4 – choose the quiz votes, classify vote types, figure F7.
Run from the project root:  .venv/bin/python src/04_quiz.py
Inputs : data/votes_scope.csv, data/vote_stats.csv (from step 3)
Outputs: data/quiz.csv, data/vote_types.csv, figures/F7_divisive.png

quiz.csv columns to finish BY HAND after reading each law on the Legislative Observatory:
  question_text  – final wording (empty: the app falls back to question_draft)
  invert         – True if answering "Yes" to the question = the MEP voting AGAINST
  needs_check    – True for drafts we could not phrase confidently from the title
"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

GROUPS = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN"]
SIGN = {"FOR": "+", "AGAINST": "−", "ABSTENTION": "o"}

votes = pd.read_csv("data/votes_scope.csv").set_index("id")
stats = pd.read_csv("data/vote_stats.csv").set_index("id")

def vote_type(desc, title):
    d, t = str(desc).lower(), str(title).lower()
    if "urgence" in d or "négociations" in d or "negociations" in d:
        return "procedural"
    if "rejet" in d:
        return "rejection"            # FOR = kill the law
    if t.startswith("objection"):
        return "objection"            # FOR = block a Commission act
    if "accord provisoire" in d:
        return "final_deal"
    if "proposition de la commission" in d:
        return "law"
    if "résolution" in d or "resolution" in d:
        return "resolution"
    return "other"

votes["vote_type"] = [vote_type(d, t) for d, t in zip(votes.description, votes.display_title)]
votes = votes.join(stats[["closeness", "mean_group_AI", "divisiveness"] + GROUPS])
votes["pattern"] = votes[GROUPS].apply(lambda r: " ".join(SIGN.get(x, "?") for x in r), axis=1)

# one vote per law: prefer the final deal, otherwise the most divisive non-procedural vote
cand = votes[votes.vote_type != "procedural"].copy()
cand["pref"] = (cand.vote_type == "final_deal").astype(int)
one_per_law = (cand.sort_values(["pref", "divisiveness"], ascending=False)
                   .reset_index().drop_duplicates("procedure_reference").set_index("id"))
votes.assign(kept_one_per_law=votes.index.isin(one_per_law.index)).to_csv("data/vote_types.csv")
print("Vote types among the 114:\n", votes.vote_type.value_counts().to_string())
print("Laws:", votes.procedure_reference.nunique(), "| candidate votes after one-per-law:", len(one_per_law))

# the 25 votes chosen by the team, with draft wording (from PIPELINE_EN.md section 1b)
# (vote_id, draft question, invert, needs_check)  – Yes = FOR unless invert=True
QUIZ = [
    (184178, "Should the EU adopt a legally binding 2040 climate target?", False, False),
    (170528, "Should the EU push for more ambitious global climate action at COP29?", False, False),
    (196438, "Should the EU stop cancelling surplus emission allowances held in its carbon-market reserve?", False, True),
    (195361, "Should Parliament block the Commission's rule that gradually reduces how much high land-use-change-risk biofuels count towards EU renewable-energy targets?", False, False),
    (170398, "Should the EU delay its anti-deforestation rules for companies?", False, False),
    (181813, "Should the EU lighten companies' obligations under the anti-deforestation law?", False, False),
    (180948, "Should the EU reduce companies' sustainability reporting and due-diligence duties?", False, False),
    (199592, "Should the EU postpone some methane-emission obligations for the energy sector?", False, False),
    (201445, "Should environmental impact assessments be simplified to speed up projects?", False, False),
    (196109, "Should the EU extend its carbon border tax (CBAM) to more products and create a temporary fund to protect EU exporters?", False, False),
    (176305, "Should the wolf keep its 'strictly protected' status in the EU?", False, False),   # rejection vote: FOR = keep protection
    (180520, "Should the EU adopt the Soil Monitoring Directive (common rules to monitor soil health)?", True, False),  # rejection of Council position: FOR = kill the law
    (180954, "Should the EU implement the UN treaty protecting high-seas biodiversity?", False, False),
    (179508, "Should Parliament oppose authorising a genetically modified maize?", False, False),
    (198194, "Should Parliament block the EU restriction on lead in hunting ammunition?", False, False),
    (169418, "Should Parliament oppose new residue limits for a banned pesticide in food?", False, False),
    (176302, "Should carmakers get 3 years instead of 1 to meet their CO2 targets?", False, False),
    (179226, "Should zero-emission trucks keep their exemption from (or reduction of) road tolls for longer?", False, False),
    (178472, "Should new cars be designed to be recycled and to use recycled materials?", False, False),
    (182807, "Should the EU phase out all imports of Russian gas?", False, False),
    (177670, "Should EU gas storage still have to be 90% full before each winter until 2027, with more flexibility on timing?", False, False),
    (177532, "Should the EU invest massively in electricity grids?", False, False),
    (177454, "Should the EU support industry's shift to clean production (Clean Industrial Deal)?", False, False),
    (177739, "Should the EU step up its work on the UN Sustainable Development Goals?", False, False),
    (201176, "Should Parliament block adding two Indian ship-recycling yards to the EU-approved list, over environmental and worker-safety concerns?", False, False),
]
NOTES = {  # checked on howtheyvote.eu/votes/<id> and the Legislative Observatory, 14 Dec 2026
    196438: "Title only: Decision amending the ETS Market Stability Reserve (Decision 2015/1814), 'ceasing the invalidation of allowances'; partial vote at 1st reading, referred back to committee. Mechanics not described in sources.",
    195361: "Objection (Rule 114(3)) to Commission delegated regulation C(2026)02306 amending 2019/807: trajectory to reduce the contribution of high ILUC-risk biofuels to renewable targets. Objection adopted 388-248: act rejected.",
    196109: "Commission proposal, partial vote at 1st reading: adds downstream products to CBAM, tougher anti-circumvention rules, temporary decarbonisation fund to protect EU firms in export markets.",
    176305: "Motion to reject the Habitats Directive amendment downgrading the wolf's protection. FOR = reject (keep strict protection). Motion failed 171-365; Directive 2025/1237 adopted.",
    180520: "Motion to reject the Council's 2nd-reading position on the Soil Monitoring Directive. FOR = kill the law, so invert=True. Failed 220-341; Directive 2025/2360 adopted.",
    179226: "Commission proposal amending Directive 1999/62 (Eurovignette: road charging of heavy goods vehicles) to extend the derogation for zero-emission trucks; adopted, Directive 2025/2459.",
    177670: "Provisional agreement amending Regulation 2017/1938: 90% gas-storage filling obligation extended to end-2027, to be met between 1 Oct and 1 Dec, flexibility in difficult market conditions, transparency on Russian gas. Regulation 2025/1733.",
    201176: "Objection (Rule 115) to Commission draft implementing decision adding Shree Ram and YSI Recyclers (Alang, India) to the European List of ship recycling facilities, citing environmental and worker-safety shortcomings. Objection adopted 377-214.",
}
REPLACED = {194461: "UWWTD resolution: tabled by S&D/Renew/Greens/Left who then voted against the final text – meaning unclear, replaced by 196109",
            177733: "Energy-supply resolution: no content description in sources – replaced by 177670"}
q = pd.DataFrame(QUIZ, columns=["vote_id", "question_draft", "invert", "needs_check"])
missing = set(q.vote_id) - set(votes.index)
assert not missing, f"vote ids not in scope: {missing}"
v = votes.loc[q.vote_id]
quiz = pd.DataFrame({
    "vote_id": q.vote_id.values,
    "date": v.timestamp.str[:10].values,
    "procedure_reference": v.procedure_reference.values,
    "display_title": v.display_title.values,
    "subtopic": v.subtopic.values,
    "vote_type": v.vote_type.values,
    "count_for": v.count_for.values,
    "count_against": v.count_against.values,
    "count_abstention": v.count_abstention.values,
    "divisiveness": v.divisiveness.round(3).values,
    "pattern_L_G_S_R_E_C_P_N": v.pattern.values,
    "question_draft": q.question_draft.values,
    "question_text": "",
    "invert": q.invert.values,
    "needs_check": q.needs_check.values,
    "source_note": q.vote_id.map(NOTES).fillna("").values,
})
quiz = quiz.sort_values("divisiveness", ascending=False)
quiz.to_csv("data/quiz.csv", index=False)

# F7 – 5 most divisive vs 5 most consensual of the 114
ranked = votes[votes.vote_type != "procedural"].sort_values("closeness", ascending=False)
pick = pd.concat([ranked.head(5).assign(kind="Most divisive"), ranked.tail(5).assign(kind="Most consensual")])
def short(t, n=55):
    t = str(t).replace("Objection pursuant to Rule ", "Objection R.")
    return t if len(t) <= n else t[: n - 1] + "…"
pick["label"] = [f"{short(t)} ({d[:7]})" for t, d in zip(pick.display_title, pick.timestamp)]
fig, ax = plt.subplots(figsize=(12, 6.5))
y = list(range(len(pick)))[::-1]
y = [yy + (0.6 if k == "Most divisive" else 0) for yy, k in zip(y, pick.kind)]
left = 0
for colname, col, lab in [("count_for", "#1B5E20", "FOR"), ("count_against", "#C62828", "AGAINST"),
                          ("count_abstention", "#BDBDBD", "ABSTENTION")]:
    ax.barh(y, pick[colname], left=left, color=col, label=lab, height=.8)
    left = left + pick[colname].values
for yy, f, a in zip(y, pick.count_for, pick.count_against):
    ax.text(f / 2, yy, str(f), va="center", ha="center", color="white", fontsize=9, fontweight="bold")
    if a > 40:
        ax.text(f + a / 2, yy, str(a), va="center", ha="center", color="white", fontsize=9, fontweight="bold")
ax.set_yticks(y, pick.label, fontsize=9)
ax.axvline(360, color="black", ls=":", lw=1)
ax.text(362, max(y) + .7, "half of 720 MEPs", fontsize=8)
ax.text(-5, max(y) + .9, "MOST DIVISIVE", ha="right", fontweight="bold", fontsize=10)
ax.text(-5, 4.45, "MOST CONSENSUAL", ha="right", fontweight="bold", fontsize=10)
ax.set_xlabel("Number of MEPs")
ax.set_title("Where the Parliament splits and where it agrees\n(climate, environment & energy, procedural votes excluded)")
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)
sns.despine(); plt.savefig("figures/F7_divisive.png", dpi=300, bbox_inches="tight"); plt.close()

pd.set_option("display.width", 220, "display.max_colwidth", 70)
print("\nQUIZ (sorted by divisiveness):")
print(quiz[["vote_id", "date", "vote_type", "count_for", "count_against", "divisiveness",
            "pattern_L_G_S_R_E_C_P_N", "invert", "needs_check", "question_draft"]].to_string(index=False))
print("\nReplaced:", REPLACED)
print("\nSubtopics in quiz:\n", quiz.subtopic.value_counts().to_string())
