"""F9: static picture of the app result for the 'very green' sample citizen (same logic as app.py)."""
import sys

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from match import GROUPS, LABEL, Matcher, load, project  # noqa: E402

COL = {"GUE_NGL": "#8B1A1A", "GREEN_EFA": "#3A9E3A", "SD": "#E3242B", "RENEW": "#F5B700",
       "EPP": "#1F5FA8", "ECR": "#4FA3D9", "PFE": "#4B2C83", "ESN": "#5C3A1E", "NI": "#9E9E9E"}

Mq, meps, quiz = load()
m = Matcher(Mq, meps)


def profile(group):
    cnt = m.gcount[GROUPS.index(group)]
    vals = np.array([1, 0, -1])[cnt.argmax(axis=1)]
    return {q: (None if v == 0 else int(v)) for q, v in zip(m.qids, vals)}


answers = profile("GREEN_EFA")
_, groups, _ = m.match(answers)

you = project(answers, quiz, joblib.load("data/pca.joblib"))
coords = pd.read_csv("data/pca_coords.csv")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1, 1.25]})
g = groups.sort_values("pct")
a1.barh(g.group, g.pct, color=[COL[c] for c in g.group_code])
for y, v in enumerate(g.pct):
    a1.text(v + 1, y, f"{v:.0f}%", va="center", fontsize=12)
a1.set_xlim(0, 112)
a1.set_xlabel("% agreement with the group's majority", fontsize=12)
a1.tick_params(labelsize=12)
a1.set_title("Your match by political group", fontsize=14, loc="left")
for s in ["top", "right"]:
    a1.spines[s].set_visible(False)

for code in COL:
    d = coords[coords.group_code == code]
    a2.scatter(d.PC1, d.PC2, s=10, alpha=.55, color=COL.get(code, "#999"), label=LABEL.get(code, code))
a2.scatter(*you[:2], marker="*", s=700, color="black", edgecolor="white", zorder=5)
a2.annotate("YOU", you[:2], xytext=(10, 10), textcoords="offset points", fontsize=14, weight="bold")
a2.set_xlabel("PC1  ← pro-environment · anti-regulation →", fontsize=12)
a2.set_ylabel("PC2", fontsize=12)
a2.set_title("Your position on the Parliament's climate map", fontsize=14, loc="left")
a2.legend(fontsize=9, markerscale=2, frameon=False, loc="center left", bbox_to_anchor=(1, .5))
for s in ["top", "right"]:
    a2.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig("figures/F9_demo.png", dpi=200, bbox_inches="tight")
print(groups.head(3).to_string(index=False))
