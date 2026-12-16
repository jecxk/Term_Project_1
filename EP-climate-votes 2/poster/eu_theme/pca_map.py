"""PCA map: each dot is an MEP, placed by how they voted on the 114 climate and energy votes.

Run from the Term_project_1 root (about a minute: member_votes.csv has 18.4 million rows):
    .venv/bin/python "EP-climate-votes 2/poster/eu_theme/pca_map.py"
Output: pca_map.png next to this script.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw"

# ---------- 1. Select the 114 climate votes (final votes, since 16 July 2024, topic codes 3.70 or 3.60)
votes = pd.read_csv(RAW / "votes.csv")
votes["timestamp"] = pd.to_datetime(votes["timestamp"].str[:19])
topics = pd.read_csv(RAW / "oeil_subject_votes.csv", dtype={"oeil_subject_code": str})
climate_ids = topics.loc[topics["oeil_subject_code"].str.startswith(("3.70", "3.60")), "vote_id"].unique()
final = votes[votes["is_main"] & (votes["timestamp"] >= "2024-07-16")]
climate = final[final["id"].isin(climate_ids)]                       # 114 votes

# ---------- 2. Encode the votes: FOR +1, ABSTENTION 0, AGAINST -1, absent = empty (NaN)
mv = pd.read_csv(RAW / "member_votes.csv", usecols=["vote_id", "member_id", "position", "group_code"])
mv = mv[mv["vote_id"].isin(climate["id"])]
mv["x"] = mv["position"].map({"FOR": 1.0, "ABSTENTION": 0.0, "AGAINST": -1.0})

# ---------- 3. Matrix: one row = one MEP, one column = one vote
M = mv.pivot_table(index="member_id", columns="vote_id", values="x", aggfunc="first")
M = M[M.notna().sum(axis=1) > len(climate) / 2]                      # present on more than half the votes -> 705 MEPs

# ---------- 4. PCA: compress the 114 columns into the 2 axes that keep the most differences
X = M.fillna(0).values                       # absent = neutral (only for this map)
Xc = X - X.mean(axis=0)                      # centre each column
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
P = Xc @ Vt[:2].T                            # coordinates on the first 2 axes
ev = S**2 / (S**2).sum() * 100               # % of the differences kept by each axis -> 39% and 18%

# each MEP's group (the group they voted with most often) — used ONLY for the colours, never for the positions
group = mv.groupby("member_id")["group_code"].agg(lambda s: s.value_counts().index[0]).reindex(M.index)
if P[group.values == "GUE_NGL", 0].mean() > 0:   # the sign of an axis is arbitrary: flip it so the left is on the left
    P[:, 0] *= -1
if P[group.values == "EPP", 1].mean() < 0:       # same for the second axis: EPP at the top, as on the poster
    P[:, 1] *= -1

# ---------- 5. Plot
COLOR = {"GUE_NGL": "#8B1A1A", "GREEN_EFA": "#3A9E3A", "SD": "#E3242B", "RENEW": "#F5B700", "EPP": "#1F5FA8",
         "ECR": "#4FA3D9", "PFE": "#4B2C83", "ESN": "#7A4E2A", "NI": "#A0A0A0"}
LABEL = {"GUE_NGL": "The Left", "GREEN_EFA": "Greens/EFA", "SD": "S&D", "RENEW": "Renew", "EPP": "EPP",
         "ECR": "ECR", "PFE": "PfE", "ESN": "ESN", "NI": "Non-attached"}

fig, ax = plt.subplots(figsize=(7, 4.5))
for code, col in COLOR.items():
    m = group.values == code                 # the MEPs of this group
    ax.scatter(P[m, 0], P[m, 1], s=11, color=col, alpha=.85, lw=0, label=LABEL[code])
# Axis names come from the votes that weigh most on each axis:
# left-right = for or against climate laws; top-bottom = with or against the usual majority (EPP, Renew, S&D)
ax.set_xlabel(f"For or against climate laws  ({ev[0]:.0f}% of the differences)", labelpad=13, fontweight="bold")
ax.set_ylabel(f"With or against the majority  ({ev[1]:.0f}%)", labelpad=13, fontweight="bold")
END = dict(transform=ax.transAxes, fontsize=8, color="#5A6478")
ax.text(0, -.02, "← for climate laws", ha="left", va="top", **END)
ax.text(1, -.02, "against climate laws →", ha="right", va="top", **END)
ax.text(-.02, 1, "with the majority →", ha="right", va="top", rotation=90, **END)
ax.text(-.02, 0, "← against it", ha="right", va="bottom", rotation=90, **END)
ax.set_xticks([]); ax.set_yticks([])         # the axis values have no unit: hide them
ax.spines[["top", "right"]].set_visible(False)
ax.legend(ncol=5, loc="lower center", bbox_to_anchor=(.5, 1.0), frameon=False, fontsize=8, markerscale=1.6)
plt.tight_layout()
plt.savefig(HERE / "pca_map.png", dpi=300)
print(f"{len(M)} MEPs, axes {ev[0]:.0f}% / {ev[1]:.0f}%")              # -> 705 MEPs, axes 39% / 18%
