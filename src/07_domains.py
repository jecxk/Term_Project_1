"""Step 7 – answer the research questions by comparing climate & energy with other policy domains.

RQ1  Do MEPs vote along European party-group lines or along national lines,
     and is climate & energy different from other domains?
RQ2  Which coalitions win climate & energy votes, and has this changed over the term?

Universe: every final vote (is_main) of the 10th term (since 2024-07-16) that has an OEIL subject.
A vote can belong to several domains (it can carry several OEIL codes).
Run from the project root:  .venv/bin/python src/07_domains.py
Outputs: data/domain_votes.csv, data/domain_summary.csv,
         figures/F10_party_vs_country.png, F11_coalitions.png, F12_coalitions_time.png, F13_win_rate.png
"""
import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

RAW = "data/raw"
TERM10_START = "2024-07-16"
DPI = 300
plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold"})

GROUPS = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN"]   # left -> right
LABEL = {"GUE_NGL": "The Left", "GREEN_EFA": "Greens/EFA", "SD": "S&D", "RENEW": "Renew",
         "EPP": "EPP", "ECR": "ECR", "PFE": "PfE", "ESN": "ESN"}
COL = {"GUE_NGL": "#8B1A1A", "GREEN_EFA": "#3A9E3A", "SD": "#E3242B", "RENEW": "#F5B700",
       "EPP": "#1F5FA8", "ECR": "#4FA3D9", "PFE": "#4B2C83", "ESN": "#5C3A1E"}
SCOPE = "Climate & energy"
DOMAINS = {                       # label -> OEIL code prefixes (2nd level)
    SCOPE: ["3.70", "3.60"],
    "Agriculture": ["3.10"],
    "Industry": ["3.40"],
    "Transport": ["3.20"],
    "Social & employment": ["4.10", "4.15"],
    "Migration & justice": ["7.10", "7.30"],
    "Trade": ["6.20"],
    "Foreign policy": ["6.10"],
    "Budget": ["8.70"],
}

con = duckdb.connect()
votes = con.execute(f"""
    SELECT id AS vote_id, timestamp, display_title, procedure_type, result
    FROM read_csv_auto('{RAW}/votes.csv')
    WHERE is_main AND timestamp >= TIMESTAMP '{TERM10_START}'
""").df().set_index("vote_id")
subj = con.execute(f"SELECT vote_id, oeil_subject_code AS code FROM read_csv_auto('{RAW}/oeil_subject_votes.csv')").df()
subj = subj[subj.vote_id.isin(votes.index)]
votes = votes.loc[votes.index.isin(subj.vote_id)]
for d, prefixes in DOMAINS.items():
    hit = subj[subj.code.str.startswith(tuple(p + "." for p in prefixes)) | subj.code.isin(prefixes)].vote_id
    votes[d] = votes.index.isin(hit)
votes["Other domains"] = ~votes[SCOPE]

ids = votes.index.tolist()
con.execute("CREATE TEMP TABLE ids AS SELECT UNNEST(?) AS vote_id", [ids])
mv = con.execute(f"""
    SELECT m.vote_id, m.member_id, m.position, m.country_code, m.group_code
    FROM read_csv_auto('{RAW}/member_votes.csv') m JOIN ids USING (vote_id)
    WHERE m.position <> 'DID_NOT_VOTE'
""").df()
mv = mv[mv.group_code.isin(GROUPS)].copy()          # non-attached MEPs have no group line to follow
mv["x"] = mv.position.map({"FOR": 1.0, "AGAINST": -1.0, "ABSTENTION": 0.0})
POS = ["FOR", "AGAINST", "ABSTENTION"]

# ---------------- RQ1a: how much of each vote is explained by group vs country (eta squared) ----------------
def eta2(df, key):
    tot = df.groupby("vote_id").x.transform("mean")
    grp = df.groupby(["vote_id", key]).x.transform("mean")
    sst = ((df.x - tot) ** 2).groupby(df.vote_id).sum()
    ssb = ((grp - tot) ** 2).groupby(df.vote_id).sum()
    return (ssb / sst).where(sst > 0)

votes["eta2_group"] = eta2(mv, "group_code")
votes["eta2_country"] = eta2(mv, "country_code")

# ---------------- RQ1b: when group line and national line disagree, whom does the MEP follow? ----------------
def majority_of_others(df, key):
    """Position chosen by most colleagues of the same `key` (excluding the MEP); None if tie or no colleague."""
    c = pd.crosstab([df.vote_id, df[key]], df.position).reindex(columns=POS, fill_value=0)
    c = c.reindex(pd.MultiIndex.from_frame(df[["vote_id", key]])).to_numpy().copy()
    own = np.stack([(df.position == p).to_numpy() for p in POS], axis=1)
    c = c - own                                              # remove the MEP's own vote
    top = c.max(axis=1)
    unique = (c == top[:, None]).sum(axis=1) == 1
    out = np.array(POS, dtype=object)[c.argmax(axis=1)]
    return np.where(unique & (top > 0), out, None)

mv["group_line"] = majority_of_others(mv, "group_code")
mv["nation_line"] = majority_of_others(mv, "country_code")
mv["with_group"] = mv.position == mv.group_line
mv["with_nation"] = mv.position == mv.nation_line
conflict = mv[mv.group_line.notna() & mv.nation_line.notna() & (mv.group_line != mv.nation_line)].copy()

# ---------------- RQ2: winning coalition of each vote ----------------
cnt = pd.crosstab([mv.vote_id, mv.group_code], mv.position).reindex(columns=POS, fill_value=0)
gmaj = cnt.idxmax(axis=1).unstack()[GROUPS]                       # vote x group: plurality position
win_side = votes.result.map({"ADOPTED": "FOR", "REJECTED": "AGAINST"})
decided = win_side.dropna().index.intersection(gmaj.index)
won = gmaj.loc[decided].eq(win_side.loc[decided], axis=0)          # vote x group: on the winning side?

def coalition(r):
    if r.EPP and r.SD:
        return "Centre: EPP + S&D together"
    if r.EPP:
        return "Right: EPP without S&D"
    if r.SD:
        return "Left: S&D without EPP"
    return "Other"

votes["coalition"] = won.apply(coalition, axis=1)
votes["right_bloc_won"] = won[["EPP", "ECR", "PFE"]].all(axis=1) & ~won.SD   # EPP + ECR + PfE beat S&D
for g in GROUPS:
    votes[f"won_{g}"] = won[g]
votes.to_csv("data/domain_votes.csv")

# ---------------- summary table per domain ----------------
ALL = list(DOMAINS) + ["Other domains"]
rows = []
for d in ALL:
    v = votes[votes[d]]
    m, c = mv[mv.vote_id.isin(v.index)], conflict[conflict.vote_id.isin(v.index)]
    dv = v.dropna(subset=["coalition"])
    rows.append({
        "domain": d, "votes": len(v),
        "eta2_group": v.eta2_group.mean(), "eta2_country": v.eta2_country.mean(),
        "loyal_group_%": m.with_group[m.group_line.notna()].mean() * 100,
        "loyal_nation_%": m.with_nation[m.nation_line.notna()].mean() * 100,
        "conflict_cases": len(c),
        "conflict_follow_group_%": (c.position == c.group_line).mean() * 100,
        "conflict_follow_nation_%": (c.position == c.nation_line).mean() * 100,
        **{k: (dv.coalition == k).mean() * 100 for k in
           ["Centre: EPP + S&D together", "Right: EPP without S&D", "Left: S&D without EPP", "Other"]},
        "right_bloc_won_%": dv.right_bloc_won.mean() * 100,
    })
summary = pd.DataFrame(rows).set_index("domain")
summary.round(2).to_csv("data/domain_summary.csv")

# ---------------- F10: party vs country ----------------
order = summary.drop(index="Other domains").sort_values("eta2_group").index.tolist()
order = [d for d in order if d != SCOPE] + [SCOPE]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6.2), sharey=True)
y = np.arange(len(order))
s = summary.loc[order]
a1.hlines(y, s.eta2_country * 100, s.eta2_group * 100, color="#BBBBBB", lw=3)
a1.scatter(s.eta2_group * 100, y, s=110, color="#1F5FA8", label="Political group", zorder=3)
a1.scatter(s.eta2_country * 100, y, s=110, color="#9E9E9E", label="Country", zorder=3)
for yi, (g, c) in enumerate(zip(s.eta2_group, s.eta2_country)):
    a1.text(g * 100 + 2, yi, f"{g*100:.0f}%", va="center", color="#1F5FA8", fontweight="bold")
    a1.text(c * 100 + 2, yi, f"{c*100:.0f}%", va="center", color="#666666")
a1.set_xlim(0, 100); a1.set_xlabel("Share of the vote explained (eta², average per vote)")
a1.set_title("A. What explains how an MEP votes?")
a1.legend(loc="lower right", frameon=False)
a1.set_yticks(y, [f"{d}  ({int(summary.votes[d])})" for d in order])
a1.get_yticklabels()[-1].set_fontweight("bold")

a2.barh(y, s["conflict_follow_group_%"], color="#1F5FA8", label="Followed own group")
a2.barh(y, s["conflict_follow_nation_%"], left=s["conflict_follow_group_%"], color="#9E9E9E",
        label="Followed own country")
rest = 100 - s["conflict_follow_group_%"] - s["conflict_follow_nation_%"]
a2.barh(y, rest, left=100 - rest, color="#E0E0E0", label="Neither")
for yi, v in enumerate(s["conflict_follow_group_%"]):
    a2.text(v / 2, yi, f"{v:.0f}%", va="center", ha="center", color="white", fontweight="bold")
for yi, (g, v) in enumerate(zip(s["conflict_follow_group_%"], s["conflict_follow_nation_%"])):
    a2.text(g + v / 2, yi, f"{v:.0f}%", va="center", ha="center", color="white", fontweight="bold")
a2.set_xlim(0, 100); a2.set_xlabel("% of conflict cases")
a2.set_title("B. When group and country disagree, whom does the MEP follow?")
a2.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=3, frameon=False)
sns.despine(); plt.tight_layout()
plt.savefig("figures/F10_party_vs_country.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------------- F11: coalitions per domain ----------------
CK = ["Centre: EPP + S&D together", "Right: EPP without S&D", "Left: S&D without EPP", "Other"]
CC = ["#7F8C8D", "#1F5FA8", "#C0392B", "#DDDDDD"]
order2 = summary.drop(index="Other domains").sort_values("Right: EPP without S&D").index.tolist()
order2 = [d for d in order2 if d != SCOPE] + [SCOPE]
s2 = summary.loc[order2, CK]
fig, ax = plt.subplots(figsize=(11, 5.8))
left = np.zeros(len(order2))
for k, c in zip(CK, CC):
    ax.barh(order2, s2[k], left=left, color=c, label=k)
    for yi, (l, v) in enumerate(zip(left, s2[k])):
        if v >= 6:
            ax.text(l + v / 2, yi, f"{v:.0f}%", ha="center", va="center",
                    color="black" if k == "Other" else "white", fontweight="bold")
    left += s2[k].values
ax.get_yticklabels()[-1].set_fontweight("bold")
ax.set_xlim(0, 100); ax.set_xlabel("% of decided final votes")
ax.set_title("Who forms the winning majority? (10th term, final votes)")
ax.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=4, frameon=False, fontsize=9.5)
sns.despine(); plt.savefig("figures/F11_coalitions.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------------- F12: coalitions over time (climate & energy vs other) ----------------
dv = votes.dropna(subset=["coalition"]).copy()
dv["half"] = dv.timestamp.dt.year.astype(str) + np.where(dv.timestamp.dt.month <= 6, "-H1", "-H2")
fig, ax = plt.subplots(figsize=(10, 5))
for flag, name, c in [(True, SCOPE, "#2E7D32"), (False, "Other domains", "#9E9E9E")]:
    t = dv[dv[SCOPE] == flag].groupby("half").agg(n=("coalition", "size"),
                                                   right=("coalition", lambda s: (s == CK[1]).mean() * 100))
    ax.plot(t.index, t.right, marker="o", lw=2.5, color=c, label=name)
    for x, (n, r) in t.iterrows():
        ax.annotate(f"n={int(n)}", (x, r), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color=c)
ax.set_ylabel("% of votes won by EPP without S&D")
ax.set_title("Right-leaning majorities over the term")
ax.set_ylim(0, max(60, ax.get_ylim()[1])); ax.legend(frameon=False)
sns.despine(); plt.savefig("figures/F12_coalitions_time.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------------- F13: how often each group is on the winning side ----------------
wr = pd.DataFrame({name: dv[dv[SCOPE] == flag][[f"won_{g}" for g in GROUPS]].mean().values * 100
                   for flag, name in [(True, SCOPE), (False, "Other domains")]}, index=[LABEL[g] for g in GROUPS])
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(GROUPS)); w = .38
ax.bar(x - w / 2, wr[SCOPE], w, color=[COL[g] for g in GROUPS], label=SCOPE)
ax.bar(x + w / 2, wr["Other domains"], w, color=[COL[g] for g in GROUPS], alpha=.35, label="Other domains")
for xi, (a, b) in enumerate(zip(wr[SCOPE], wr["Other domains"])):
    ax.text(xi - w / 2, a + 1, f"{a:.0f}", ha="center", fontsize=9, fontweight="bold")
    ax.text(xi + w / 2, b + 1, f"{b:.0f}", ha="center", fontsize=9, color="#555555")
ax.set_xticks(x, wr.index); ax.set_ylim(0, 105); ax.set_ylabel("% of votes on the winning side")
ax.set_title("How often is each group on the winning side?\n(dark = climate & energy, light = other domains)")
sns.despine(); plt.savefig("figures/F13_win_rate.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------------- key numbers ----------------
pd.set_option("display.width", 200)
print(f"Final votes with an OEIL subject, 10th term: {len(votes)}  (decided: {len(dv)})")
print(f"MEP-vote rows (cast, in a group): {len(mv):,}   conflict cases: {len(conflict):,}")
print(summary.round(1).to_string())
print("\nWin rate by group (%):\n", wr.round(0).to_string())
print("\nClimate & energy votes won by EPP without S&D:")
print(dv[dv[SCOPE] & (dv.coalition == CK[1])][["timestamp", "display_title"]]
      .assign(display_title=lambda d: d.display_title.str[:80]).to_string())
