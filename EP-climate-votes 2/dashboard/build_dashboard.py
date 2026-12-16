"""Interactive dashboard: "Party or country? How the European Parliament votes on climate and energy".

Recomputes the vote analyses of notebooks/climate_analysis.ipynb (sections 2, 3, 4.1, 4.2, 4.3 without the
winning coalitions, and 4.4) from the raw
HowTheyVote.eu export and writes one static web page (no server needed: it opens from a file or GitHub Pages).

Run from the Term_project_1 root (takes about a minute, member_votes.csv has 18.4 million rows):
    .venv/bin/python "EP-climate-votes 2/dashboard/build_dashboard.py"
Output: EP-climate-votes 2/dashboard/index.html (+ plotly.min.js), copied to docs/ for GitHub Pages.
"""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import plotly

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw"
PAGES = HERE.parents[1] / "docs"           # GitHub Pages folder of the repository
PAGE_URL = "https://jecxk.github.io/Term_Project_1/"
TERM10_START = "2024-07-16"

# ---------------------------------------------------------------- 1. load (notebook section 1)
votes = pd.read_csv(RAW / "votes.csv")
votes["timestamp"] = pd.to_datetime(votes["timestamp"].str[:19])
member_votes = pd.read_csv(RAW / "member_votes.csv",
                           usecols=["vote_id", "member_id", "position", "group_code", "country_code"],
                           dtype={"vote_id": "int32", "member_id": "int32", "position": "category",
                                  "group_code": "category", "country_code": "category"})
members = pd.read_csv(RAW / "members.csv")
groups = pd.read_csv(RAW / "groups.csv")
osv = pd.read_csv(RAW / "oeil_subject_votes.csv", dtype={"oeil_subject_code": str})
osubj = pd.read_csv(RAW / "oeil_subjects.csv", dtype={"code": str})

# ---------------------------------------------------------------- 2. select the climate votes (section 2)
is_climate = osv["oeil_subject_code"].str.startswith(("3.70", "3.60"))
climate_ids = osv.loc[is_climate, "vote_id"].unique()
final_t10 = votes[votes["is_main"] & (votes["timestamp"] >= TERM10_START)]
climate = final_t10[final_t10["id"].isin(climate_ids)].sort_values("timestamp").copy()

desc = climate["description"].fillna("").str.lower()
climate["vote_type"] = np.select(
    [desc.str.contains("rejet"), desc.str.contains("urgence"), desc.str.contains("négociations"),
     climate["display_title"].str.contains("objection", case=False)],
    ["Rejection of a proposal", "Urgent procedure", "Opening negotiations", "Objection to a measure"],
    default="Vote on a text")
not_on_text = ["Rejection of a proposal", "Urgent procedure", "Opening negotiations"]
one_per_procedure = climate[~climate["vote_type"].isin(not_on_text)].drop_duplicates("procedure_reference", keep="last")

topics = (osv[is_climate & osv["vote_id"].isin(climate["id"])]
          .merge(osubj[["code", "label"]], left_on="oeil_subject_code", right_on="code")
          .groupby(["code", "label"])["vote_id"].nunique().sort_values(ascending=False).reset_index(name="votes"))

# ---------------------------------------------------------------- 3. encode (section 3)
cmv = member_votes[member_votes["vote_id"].isin(climate["id"])].copy()
cmv["group_code"] = cmv["group_code"].cat.remove_unused_categories()
cmv["value"] = cmv["position"].map({"FOR": 1, "ABSTENTION": 0, "AGAINST": -1}).astype(float)


# ---------------------------------------------------------------- 4.1 group or country?
def agreement(data, per_vote=False):
    """For each MEP: average share of other MEPs who took the same position (notebook 4.1).
    per_vote=True: the same shares averaged over the MEPs of each vote instead (for the trend over time)."""
    d = data.dropna(subset=["value"]).copy()

    def count(*cols):
        return d.groupby(["vote_id", *cols], observed=True)["member_id"].transform("size")

    voted = {"all": count(), "group": count("group_code"), "country": count("country_code"),
             "both": count("group_code", "country_code")}
    same = {"all": count("value"), "group": count("group_code", "value"),
            "country": count("country_code", "value"), "both": count("group_code", "country_code", "value")}

    def share(f):
        return f(same) / f(voted).replace(0, np.nan)

    d["group"] = share(lambda n: n["group"] - n["both"])
    d["country"] = share(lambda n: n["country"] - n["both"])
    d["neither"] = share(lambda n: n["all"] - n["group"] - n["country"] + n["both"])
    d = d[d["group_code"] != "NI"]
    if per_vote:
        return d.groupby("vote_id")[["group", "country", "neither"]].mean()
    by_mep = d.groupby("member_id")[["group", "country", "neither"]].mean()
    enough = d.groupby("member_id").size() > data["vote_id"].nunique() / 2
    return by_mep[enough]


agree = agreement(cmv)
agree_one = agreement(cmv[cmv["vote_id"].isin(one_per_procedure["id"])])
agree_vote = agreement(cmv, per_vote=True)


# ---------------------------------------------------------------- 4.2 group unity
def group_unity(data):
    d = data.dropna(subset=["value"])
    counts = d.groupby(["group_code", "vote_id", "value"], observed=True).size().unstack(fill_value=0)
    return counts.max(axis=1) / counts.sum(axis=1)


unity = group_unity(cmv).groupby("group_code", observed=True).mean() * 100
unity_one = group_unity(cmv[cmv["vote_id"].isin(one_per_procedure["id"])]).groupby("group_code", observed=True).mean() * 100

# ---------------------------------------------------------------- 4.3 which groups vote together? (no coalitions)
MATRIX_ORDER = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN"]     # left to right


def group_positions(vote_ids):
    """One row per vote, one column per group: the group's most common position (absences and NI left out)."""
    d = member_votes[member_votes["vote_id"].isin(vote_ids) & (member_votes["position"] != "DID_NOT_VOTE")
                     & (member_votes["group_code"] != "NI")]
    counts = d.groupby(["vote_id", "group_code", "position"], observed=True).size().unstack(fill_value=0)
    return counts.idxmax(axis=1).astype(str).unstack()


pos_climate = group_positions(climate["id"])
pos_other = group_positions(final_t10.loc[~final_t10["id"].isin(climate["id"]), "id"])


def pair_matrix(pos):
    return [[None if a == b else round(float((pos[a] == pos[b]).mean() * 100), 2) for b in MATRIX_ORDER]
            for a in MATRIX_ORDER]


matrix = {"climate": pair_matrix(pos_climate), "other": pair_matrix(pos_other)}
epp_like = {g: [round(float((pos_climate["EPP"] == pos_climate[g]).mean() * 100), 2),
                round(float((pos_other["EPP"] == pos_other[g]).mean() * 100), 2)]
            for g in MATRIX_ORDER if g != "EPP"}

# ---------------------------------------------------------------- 4.4 is climate more divisive?
sizes = final_t10.set_index("id")[["count_for", "count_against"]]
winning_side = sizes.max(axis=1) / sizes.sum(axis=1) * 100


def one_vote_per_procedure(v):
    text = v[~v["description"].fillna("").str.lower().str.contains("rejet|urgence|négociations")]
    text = text.sort_values("timestamp")
    return text[text["procedure_reference"].isna() | ~text["procedure_reference"].duplicated(keep="last")]


one = one_vote_per_procedure(final_t10)["id"]
other_votes = final_t10.loc[~final_t10["id"].isin(climate["id"]), "id"]
domains = {"Agriculture": "3.10", "Information and communication": "3.30", "Industry": "3.40",
           "Employment": "4.15", "Foreign and security policy": "6.10", "Trade": "6.20",
           "Relations with other countries": "6.40", "EU institutions": "8.40", "EU budget": "8.70"}
domain_votes = {n: osv.loc[osv["oeil_subject_code"].str.startswith(c), "vote_id"] for n, c in domains.items()}
domain_votes["Environment and energy"] = climate["id"]
domain_votes["All other topics"] = other_votes
division = pd.DataFrame({n: {"votes": int(winning_side.index.isin(ids).sum()),
                             "all": winning_side[winning_side.index.isin(ids)].mean(),
                             "one": winning_side[winning_side.index.isin(ids) & winning_side.index.isin(one)].mean()}
                         for n, ids in domain_votes.items()}).T.sort_values("all")

# ---------------------------------------------------------------- climate map (PCA, as on the poster)
M = cmv.pivot_table(index="member_id", columns="vote_id", values="value", aggfunc="first")
M = M[M.notna().sum(axis=1) > len(climate) / 2]              # MEPs present on more than half of the votes
X = M.fillna(0).values                                         # absent = neutral, only for this map
Xc = X - X.mean(axis=0)
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
P = Xc @ Vt[:2].T
ev = S ** 2 / (S ** 2).sum() * 100

# one group / country per MEP (the one they voted with most often on these votes)
mep_group = cmv.groupby("member_id")["group_code"].agg(lambda s: s.value_counts().index[0]).astype(str)
mep_country = cmv.groupby("member_id")["country_code"].agg(lambda s: s.value_counts().index[0]).astype(str)
names = members.set_index("id")
mep_name = (names["first_name"].fillna("") + " " + names["last_name"].fillna("").str.title()).str.strip()
pca = pd.DataFrame({"x": P[:, 0], "y": P[:, 1]}, index=M.index)
if pca.loc[mep_group.reindex(pca.index) == "GUE_NGL", "x"].mean() > 0:   # The Left on the left
    pca["x"] *= -1
if pca.loc[mep_group.reindex(pca.index) == "EPP", "y"].mean() < 0:        # EPP at the top
    pca["y"] *= -1

# ---------------------------------------------------------------- vote explorer data
ORDER = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN", "NI"]
GLABEL = {"GUE_NGL": "The Left", "GREEN_EFA": "Greens/EFA", "SD": "S&D", "RENEW": "Renew", "EPP": "EPP",
          "ECR": "ECR", "PFE": "PfE", "ESN": "ESN", "NI": "Non-attached"}
GCOLOR = {"GUE_NGL": "#8B1A1A", "GREEN_EFA": "#3A9E3A", "SD": "#E3242B", "RENEW": "#F5B700", "EPP": "#1F5FA8",
          "ECR": "#4FA3D9", "PFE": "#4B2C83", "ESN": "#7A4E2A", "NI": "#A0A0A0"}
GFULL = groups.set_index("code")["label"].to_dict()
GFULL["NI"] = "Non-attached members"
COUNTRY = {"AUT": "Austria", "BEL": "Belgium", "BGR": "Bulgaria", "HRV": "Croatia", "CYP": "Cyprus",
           "CZE": "Czechia", "DNK": "Denmark", "EST": "Estonia", "FIN": "Finland", "FRA": "France",
           "DEU": "Germany", "GRC": "Greece", "HUN": "Hungary", "IRL": "Ireland", "ITA": "Italy", "LVA": "Latvia",
           "LTU": "Lithuania", "LUX": "Luxembourg", "MLT": "Malta", "NLD": "Netherlands", "POL": "Poland",
           "PRT": "Portugal", "ROU": "Romania", "SVK": "Slovakia", "SVN": "Slovenia", "ESP": "Spain", "SWE": "Sweden"}

present = cmv[cmv["position"].isin(["FOR", "AGAINST", "ABSTENTION"])].copy()
present["position"] = present["position"].astype(str)
present["group_code"] = present["group_code"].astype(str)
present["country_code"] = present["country_code"].astype(str)
gcount = present.groupby(["vote_id", "group_code", "position"]).size().unstack(fill_value=0)
ccount = present.groupby(["vote_id", "country_code", "position"]).size().unstack(fill_value=0)
for t in (gcount, ccount):
    for p in ["FOR", "AGAINST", "ABSTENTION"]:
        if p not in t:
            t[p] = 0


def cohesion(t):
    """Share of voting MEPs who took the most common position of their own group / country."""
    return float(t.max(axis=1).sum() / t.sum(axis=1).sum() * 100)


vote_list = []
for _, v in climate.sort_values("timestamp", ascending=False).iterrows():
    g = gcount.loc[v["id"]][["FOR", "AGAINST", "ABSTENTION"]]
    c = ccount.loc[v["id"]][["FOR", "AGAINST", "ABSTENTION"]]
    vote_list.append({
        "id": int(v["id"]), "date": v["timestamp"].strftime("%d %b %Y"), "title": v["display_title"],
        "type": v["vote_type"], "result": v["result"] if isinstance(v["result"], str) else "",
        "for": int(v["count_for"]), "against": int(v["count_against"]), "abst": int(v["count_abstention"]),
        "win": round(float(winning_side[v["id"]]), 2),
        "g_coh": round(cohesion(g.drop(index="NI", errors="ignore")), 2), "c_coh": round(cohesion(c), 2),
        "groups": {k: g.loc[k].astype(int).tolist() for k in ORDER if k in g.index},
        "countries": {COUNTRY.get(k, k): c.loc[k].astype(int).tolist() for k in c.index},
    })
avg_g = np.mean([v["g_coh"] for v in vote_list])
avg_c = np.mean([v["c_coh"] for v in vote_list])

# ---------------------------------------------------------------- trend by month
mv = climate.set_index("id")[["timestamp"]].join(agree_vote * 100)
mv["win"] = winning_side.reindex(mv.index)
mv["month"] = mv["timestamp"].dt.to_period("M")
monthly = mv.groupby("month").agg(n=("win", "size"), g=("group", "mean"), c=("country", "mean"),
                                  x=("neither", "mean"), win=("win", "mean"))
monthly = monthly.reindex(pd.period_range(monthly.index.min(), monthly.index.max(), freq="M"))   # months without votes
MONTHLY = [{"m": str(m), "n": int(r.n) if r.n == r.n else 0,
            **{k: (round(float(getattr(r, k)), 2) if getattr(r, k) == getattr(r, k) else None) for k in ["g", "c", "x", "win"]}}
           for m, r in monthly.iterrows()]

# ---------------------------------------------------------------- checks against the notebook outputs
r = agree.mean() * 100
assert len(climate) == 114 and len(final_t10) == 766 and len(votes) == 25962, "selection changed"
assert len(agree) == 675 and int((agree["group"] > agree["country"]).sum()) == 674
assert round(r["group"]) == 87 and round(r["country"]) == 60 and round(r["neither"]) == 59
assert round(unity["GREEN_EFA"]) == 97 and round(unity["PFE"]) == 87 and round(unity["NI"]) == 62
assert {g: [round(v) for v in x] for g, x in epp_like.items()} == {"GUE_NGL": [48, 49], "GREEN_EFA": [61, 78],
       "SD": [78, 88], "RENEW": [88, 94], "ECR": [68, 69], "PFE": [51, 43], "ESN": [51, 22]}, "4.3 changed"
assert round(matrix["climate"][6][7]) == 89 and len(pos_climate) == 114 and len(pos_other) == 652
assert round(division.loc["Environment and energy", "all"]) == 78 and round(division.loc["All other topics", "all"]) == 82
print(f"checks OK · PCA: {len(pca)} MEPs, axes {ev[0]:.0f}% / {ev[1]:.0f}% · cohesion group {avg_g:.0f}% country {avg_c:.0f}%")

# ---------------------------------------------------------------- data for the page
r1 = agree_one.mean() * 100
DATA = {
    "funnel": [["All roll-call votes", "July 2019 – Nov 2026", len(votes)],
               ["Final votes", "the vote on the whole text", int(votes["is_main"].sum())],
               ["Current Parliament", "since 16 July 2024", len(final_t10)],
               ["Climate & energy", "OEIL topics 3.70 and 3.60", len(climate)]],
    "types": climate["vote_type"].value_counts().to_dict(),
    "topics": [[c, l, int(n)] for c, l, n in topics[["code", "label", "votes"]].itertuples(index=False)],
    "gc": {"all": [round(r["group"], 2), round(r["country"], 2), round(r["neither"], 2)],
           "one": [round(r1["group"], 2), round(r1["country"], 2), round(r1["neither"], 2)],
           "n_all": len(climate), "n_one": len(one_per_procedure), "meps": len(agree),
           "closer": int((agree["group"] > agree["country"]).sum())},
    "meps": [{"n": mep_name.get(i, str(i)), "g": mep_group[i], "c": COUNTRY.get(mep_country[i], mep_country[i]),
              "x": round(row.country * 100, 1), "y": round(row.group * 100, 1)} for i, row in agree.iterrows()],
    "unity": {"order": [g for g in unity.drop("NI").sort_values(ascending=False).index],
              "all": {g: round(float(unity[g]), 2) for g in unity.index},
              "one": {g: round(float(unity_one[g]), 2) for g in unity_one.index}},
    "pca": {"ev": [round(float(ev[0]), 0), round(float(ev[1]), 0)], "n": len(pca),
            "pts": [{"n": mep_name.get(i, str(i)), "g": mep_group.get(i, "NI"),
                     "c": COUNTRY.get(mep_country.get(i, ""), ""), "x": round(float(p.x), 3),
                     "y": round(float(p.y), 3)} for i, p in pca.iterrows()]},
    "division": [{"d": d, "n": int(row["votes"]), "all": round(float(row["all"]), 2), "one": round(float(row["one"]), 2)}
                 for d, row in division.iterrows()],
    "monthly": MONTHLY, "n_final_t10": len(final_t10),
    "win_other": round(float(division.loc["All other topics", "all"]), 2),
    "votes": vote_list, "avg_g": round(float(avg_g), 0), "avg_c": round(float(avg_c), 0),
    "glabel": GLABEL, "gcolor": GCOLOR, "gfull": GFULL, "order": ORDER,
    "n_meps_any": int(cmv["member_id"].nunique()), "n_proc": int(climate["procedure_reference"].nunique()),
    "url": PAGE_URL,
    "matrix": matrix, "matrix_order": MATRIX_ORDER, "epp_like": epp_like, "n_climate_votes": len(pos_climate), "n_other_votes": len(pos_other),
    "rows": {"votes": len(votes), "member_votes": len(member_votes), "members": len(members), "groups": len(groups),
             "oeil_subject_votes": len(osv), "oeil_subjects": len(osubj),
             "groups_required_for_majority": sum(1 for _ in open(RAW / "groups_required_for_majority.csv")) - 1},
}

html = (HERE / "template.html").read_text(encoding="utf-8")
html = html.replace("/*__DATA__*/null", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
html = html.replace("__PLOTLY_VERSION__", plotly.offline.get_plotlyjs_version())
(HERE / "index.html").write_text(html, encoding="utf-8")
local_js = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"   # offline fallback
shutil.copy(local_js, HERE / "plotly.min.js")

PAGES.mkdir(exist_ok=True)
for f in ["index.html", "plotly.min.js"]:
    shutil.copy(HERE / f, PAGES / f)
(PAGES / ".nojekyll").touch()
print("dashboard →", HERE / "index.html", "and", PAGES / "index.html")
