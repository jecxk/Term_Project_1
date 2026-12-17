"""Build dashboard/data.js from the HowTheyVote CSVs.

Same selection and methods as notebooks/climate_analysis.ipynb, exported as one
small JSON object for the interactive dashboard (dashboard/index.html).

    python dashboard/build_data.py        # from the project folder, ~1 minute
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = Path(__file__).resolve().parent / "data.js"

# ---------------------------------------------------------------- 1. load
votes = pd.read_csv(RAW / "votes.csv")
votes["timestamp"] = pd.to_datetime(votes["timestamp"].str[:19])
member_votes = pd.read_csv(
    RAW / "member_votes.csv",
    usecols=["vote_id", "member_id", "position", "group_code", "country_code"],
    dtype={"vote_id": "int32", "member_id": "int32", "position": "category",
           "group_code": "category", "country_code": "category"})
members = pd.read_csv(RAW / "members.csv")
oeil_subject_votes = pd.read_csv(RAW / "oeil_subject_votes.csv", dtype={"oeil_subject_code": str})
oeil_subjects = pd.read_csv(RAW / "oeil_subjects.csv", dtype={"code": str})

# ---------------------------------------------------------------- 2. select
is_climate = oeil_subject_votes["oeil_subject_code"].str.startswith(("3.70", "3.60"))
climate_ids = oeil_subject_votes.loc[is_climate, "vote_id"].unique()
final_t10 = votes[votes["is_main"] & (votes["timestamp"] >= "2024-07-16")]
climate = final_t10[final_t10["id"].isin(climate_ids)].sort_values("timestamp").copy()

desc = climate["description"].fillna("").str.lower()
climate["vote_type"] = np.select(
    [desc.str.contains("rejet"), desc.str.contains("urgence"), desc.str.contains("négociations"),
     climate["display_title"].str.contains("objection", case=False)],
    ["Rejection of a proposal", "Urgent procedure", "Opening negotiations", "Objection to a measure"],
    default="Vote on a text")
one_per_procedure = (climate[~climate["vote_type"].isin(
    ["Rejection of a proposal", "Urgent procedure", "Opening negotiations"])]
    .drop_duplicates("procedure_reference", keep="last"))

topics = (oeil_subject_votes[is_climate & oeil_subject_votes["vote_id"].isin(climate["id"])]
          .merge(oeil_subjects[["code", "label"]], left_on="oeil_subject_code", right_on="code")
          .groupby(["code", "label"])["vote_id"].nunique()
          .sort_values(ascending=False).reset_index(name="votes"))

# ---------------------------------------------------------------- 3. encode
cmv = member_votes[member_votes["vote_id"].isin(climate["id"])].copy()
cmv["group_code"] = cmv["group_code"].cat.remove_unused_categories()
cmv["value"] = cmv["position"].map({"FOR": 1, "ABSTENTION": 0, "AGAINST": -1}).astype(float)


# ---------------------------------------------------------------- 4.1 group or country
def agreement(data):
    d = data.dropna(subset=["value"]).copy()

    def count(*cols):
        return d.groupby(["vote_id", *cols], observed=True)["member_id"].transform("size")

    voted = {"all": count(), "group": count("group_code"), "country": count("country_code"),
             "both": count("group_code", "country_code")}
    same = {"all": count("value"), "group": count("group_code", "value"),
            "country": count("country_code", "value"),
            "both": count("group_code", "country_code", "value")}

    def share(f):
        return f(same) / f(voted).replace(0, np.nan)

    d["g"] = share(lambda n: n["group"] - n["both"])
    d["c"] = share(lambda n: n["country"] - n["both"])
    d["b"] = share(lambda n: n["all"] - n["group"] - n["country"] + n["both"])
    d = d[d["group_code"] != "NI"]
    by_mep = d.groupby("member_id")[["g", "c", "b"]].mean()
    enough = d.groupby("member_id").size() > data["vote_id"].nunique() / 2
    return by_mep[enough]


agree = agreement(cmv)
check = agreement(cmv[cmv["vote_id"].isin(one_per_procedure["id"])])

# PCA map (numpy SVD, as in the notebook)
table = cmv.pivot_table(index="member_id", columns="vote_id", values="value", aggfunc="first")
table = table[table.notna().sum(axis=1) > table.shape[1] / 2]
X = table.fillna(0).values
Xc = X - X.mean(axis=0)
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
P = Xc @ Vt[:2].T
ev = S ** 2 / (S ** 2).sum() * 100
main_group = (cmv.groupby("member_id")["group_code"].agg(lambda s: s.value_counts().index[0]).astype(str))
main_country = (cmv.groupby("member_id")["country_code"].agg(lambda s: s.value_counts().index[0]).astype(str))
g_pca = main_group.reindex(table.index).values
if P[g_pca == "GUE_NGL", 0].mean() > 0:
    P[:, 0] *= -1
if P[g_pca == "EPP", 1].mean() < 0:
    P[:, 1] *= -1
pca = pd.DataFrame(P, index=table.index, columns=["x", "y"])

# ---------------------------------------------------------------- 4.2 unity
def group_unity(data):
    d = data.dropna(subset=["value"])
    counts = d.groupby(["group_code", "vote_id", "value"], observed=True).size().unstack(fill_value=0)
    return counts.max(axis=1) / counts.sum(axis=1)


unity = group_unity(cmv)
unity_check = group_unity(cmv[cmv["vote_id"].isin(one_per_procedure["id"])])

# ---------------------------------------------------------------- 4.3 who votes with whom
is_clim = final_t10["id"].isin(climate["id"])
other_votes = final_t10.loc[~is_clim, "id"]


def group_counts(vote_ids):
    d = member_votes[member_votes["vote_id"].isin(vote_ids) & (member_votes["position"] != "DID_NOT_VOTE")]
    return d.groupby(["vote_id", "group_code", "position"], observed=True).size().unstack(fill_value=0)


counts_clim = group_counts(climate["id"])
counts_other = group_counts(other_votes)


def positions(counts):
    c = counts.drop(index="NI", level="group_code", errors="ignore")
    return c.idxmax(axis=1).astype(str).unstack()


pos_climate, pos_other = positions(counts_clim), positions(counts_other)
ORDER = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN"]


def matrix(pos):
    return [[round(float((pos[a] == pos[b]).mean() * 100), 1) for b in ORDER] for a in ORDER]


# ---------------------------------------------------------------- 4.4 division by domain
sizes = final_t10.set_index("id")[["count_for", "count_against"]]
winners, losers = sizes.max(axis=1), sizes.min(axis=1)
domains = {"Agriculture": "3.10", "Information and communication": "3.30", "Industry": "3.40",
           "Employment": "4.15", "Foreign and security policy": "6.10", "Trade": "6.20",
           "Relations with other countries": "6.40", "EU institutions": "8.40", "EU budget": "8.70"}
domain_votes = {n: oeil_subject_votes.loc[oeil_subject_votes["oeil_subject_code"].str.startswith(c), "vote_id"]
                for n, c in domains.items()}
domain_votes["Environment and energy"] = climate["id"]
domain_votes["All other topics"] = other_votes
division = []
for name, ids in domain_votes.items():
    m = sizes.index.isin(ids)
    w, l = int(winners[m].sum()), int(losers[m].sum())
    division.append({"name": name, "votes": int(m.sum()), "won": round(w / (w + l) * 100, 1)})
division.sort(key=lambda r: r["won"])

# ---------------------------------------------------------------- seats (last climate vote)
last_id = climate["id"].iloc[-1]
seats = (member_votes[member_votes["vote_id"] == last_id]["group_code"]
         .value_counts().reindex(ORDER + ["NI"]).fillna(0).astype(int).to_dict())

# ---------------------------------------------------------------- MEPs
mem = members.set_index("id")
ids = sorted(set(agree.index) | set(pca.index))
meps = []
for i in ids:
    r = mem.loc[i]
    meps.append({
        "id": int(i),
        "n": f"{r['first_name']} {str(r['last_name']).title()}",
        "g": main_group.get(i, "NI"),
        "c": main_country.get(i, str(r["country_code"])),
        "x": round(float(pca.at[i, "x"]), 3) if i in pca.index else None,
        "y": round(float(pca.at[i, "y"]), 3) if i in pca.index else None,
        "ag": round(float(agree.at[i, "g"]) * 100, 1) if i in agree.index else None,
        "ac": round(float(agree.at[i, "c"]) * 100, 1) if i in agree.index else None,
    })

# ---------------------------------------------------------------- the 114 votes
vote_list = []
for _, v in climate.iterrows():
    c = counts_clim.xs(v["id"], level="vote_id")
    g = {code: [int(c.at[code, p]) if (code in c.index and p in c.columns) else 0
                for p in ["FOR", "AGAINST", "ABSTENTION"]] for code in ORDER + ["NI"]}
    f, a = int(v["count_for"]), int(v["count_against"])
    vote_list.append({
        "id": int(v["id"]), "d": v["timestamp"].strftime("%Y-%m-%d"), "t": v["display_title"],
        "r": v["result"], "f": f, "a": a, "ab": int(v["count_abstention"]), "type": v["vote_type"],
        "proc": v["procedure_reference"] if isinstance(v["procedure_reference"], str) else None,
        "win": round(max(f, a) / (f + a) * 100, 1), "g": g,
        "u": {code: round(float(unity.get((code, v["id"]), np.nan)) * 100, 1)
              for code in ORDER if (code, v["id"]) in unity.index},
    })

data = {
    "funnel": [len(votes), int(votes["is_main"].sum()), len(final_t10), len(climate)],
    "otherFinal": int(len(other_votes)),
    "procedures": int(climate["procedure_reference"].nunique()),
    "onePerProc": int(len(one_per_procedure)),
    "mepsClimate": int(cmv["member_id"].nunique()),
    "absence": round(float(cmv["value"].isna().mean() * 100), 1),
    "voteTypes": climate["vote_type"].value_counts().to_dict(),
    "topics": topics[["code", "label", "votes"]].to_dict("records"),
    "agree": {"all": (agree.mean() * 100).round(1).to_dict(), "check": (check.mean() * 100).round(1).to_dict(),
              "n": int(len(agree)), "closerGroup": int((agree["g"] > agree["c"]).sum())},
    "pcaVar": [round(float(ev[0]), 1), round(float(ev[1]), 1)],
    "unity": {code: [round(float(unity.loc[code].mean() * 100), 1),
                     round(float(unity_check.loc[code].mean() * 100), 1)]
              for code in ORDER + ["NI"]},
    "order": ORDER,
    "heat": {"climate": matrix(pos_climate), "other": matrix(pos_other)},
    "eppEsn": [round(float((pos_climate["EPP"] == pos_climate["ESN"]).mean() * 100)),
               round(float((pos_other["EPP"] == pos_other["ESN"]).mean() * 100))],
    "division": division,
    "seats": seats,
    "meps": meps,
    "votes": vote_list,
}
OUT.write_text("window.EP = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
print("agree", data["agree"], "seats", seats, "eppEsn", data["eppEsn"])
