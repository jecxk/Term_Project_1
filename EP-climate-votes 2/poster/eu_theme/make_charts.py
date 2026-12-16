"""Charts for the EU-themed A3 poster (SVG, EU blue and gold).
Run from the Term_project_1 root:  .venv/bin/python "EP-climate-votes 2/poster/eu_theme/make_charts.py"
Numbers: EP-climate-votes 2/notebooks/climate_analysis.ipynb; PCA map: data/pca_coords.csv (114 votes, 705 MEPs).
"""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).parent / "charts"
OUT.mkdir(exist_ok=True)
EU, NAVY, GOLD, GREY, INK, MUTED = "#003399", "#0A1F5C", "#FFCC00", "#C5CBD6", "#1B2233", "#5A6478"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial"], "font.size": 11, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK, "svg.fonttype": "none",
                     "axes.spines.top": False, "axes.spines.right": False})
MM = 1 / 25.4
GROUPS = ["The Left", "Greens/EFA", "S&D", "Renew", "EPP", "ECR", "PfE", "ESN"]
GCOL = {"GUE_NGL": "#8B1A1A", "GREEN_EFA": "#3A9E3A", "SD": "#E3242B", "RENEW": "#F5B700", "EPP": "#1F5FA8",
        "ECR": "#4FA3D9", "PFE": "#4B2C83", "ESN": "#7A4E2A", "NI": "#A0A0A0"}
GLAB = {"GUE_NGL": "The Left", "GREEN_EFA": "Greens/EFA", "SD": "S&D", "RENEW": "Renew", "EPP": "EPP",
        "ECR": "ECR", "PFE": "PfE", "ESN": "ESN", "NI": "Non-attached"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# 1 – group or country
fig, ax = plt.subplots(figsize=(122 * MM, 46 * MM))
labels = ["Same group,\nother country", "Same country,\nother group", "Share nothing\n(baseline)"]
vals = [87, 60, 59]
ax.barh(labels, vals, color=[EU, GREY, GREY], height=.66)
for i, v in enumerate(vals):
    ax.text(v + 1.5, i, f"{v}%", va="center", fontsize=15, fontweight="bold", color=EU if i == 0 else INK)
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xticks([])
ax.spines[["bottom"]].set_visible(False); ax.tick_params(axis="y", length=0, labelsize=10.5)
save(fig, "c1_group_or_country")

# 2 – PCA map
pca = pd.read_csv(Path(__file__).parents[3] / "data" / "pca_coords.csv")
fig, ax = plt.subplots(figsize=(130 * MM, 74 * MM))
for code, col in GCOL.items():
    d = pca[pca.group_code == code]
    ax.scatter(d.PC1, d.PC2, s=11, color=col, alpha=.85, lw=0, label=GLAB[code])
ax.set_xlabel("Main axis of disagreement (39% of differences)", fontsize=10)
ax.set_ylabel("Second axis (18%)", fontsize=10)
ax.set_xticks([]); ax.set_yticks([])
ax.spines[["left", "bottom"]].set_color(GREY)
ax.legend(ncol=5, loc="lower center", bbox_to_anchor=(.5, 1.0), frameon=False, fontsize=8.5, handletextpad=.2,
          columnspacing=.9, markerscale=1.6)
save(fig, "c2_pca")

# 3 – heatmap: % of climate votes where two groups take the same position (notebook values)
M = [[None, 83, 69, 61, 48, 32, 23, 22], [83, None, 80, 73, 61, 35, 21, 21], [69, 80, None, 89, 78, 53, 36, 34],
     [61, 73, 89, None, 88, 61, 44, 42], [48, 61, 78, 88, None, 68, 51, 51], [32, 35, 53, 61, 68, None, 75, 72],
     [23, 21, 36, 44, 51, 75, None, 89], [22, 21, 34, 42, 51, 72, 89, None]]
cmap = matplotlib.colors.LinearSegmentedColormap.from_list("eu", ["#EEF2FB", "#7F9BD8", EU, NAVY])
fig, ax = plt.subplots(figsize=(122 * MM, 90 * MM))
A = pd.DataFrame(M, dtype=float).values
# cells drawn as vector rectangles (not a raster image) so they stay sharp when printed at A0
norm = matplotlib.colors.Normalize(vmin=15, vmax=95)
for i in range(8):
    for j in range(8):
        if i != j:
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color=cmap(norm(A[i, j])), lw=0))
ax.set_xlim(-.5, 7.5); ax.set_ylim(7.5, -.5); ax.set_aspect("equal")
for i in range(8):
    for j in range(8):
        if i == j:
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color="white"))
        else:
            ax.text(j, i, int(A[i, j]), ha="center", va="center", fontsize=10.5,
                    color="white" if A[i, j] >= 55 else INK, fontweight="bold" if A[i, j] >= 85 else "normal")
ax.set_xticks(range(8), GROUPS, rotation=40, ha="right", fontsize=9.5)
ax.set_yticks(range(8), GROUPS, fontsize=9.5)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
# frame the EPP row
ax.add_patch(plt.Rectangle((-.5, 3.5), 8, 1, fill=False, ec=GOLD, lw=2.6))
save(fig, "c3_heatmap")

# 4 – winning coalitions
fig, ax = plt.subplots(figsize=(122 * MM, 62 * MM))
cats = ["EPP + S&D\n+ right", "EPP + S&D,\nno right", "EPP + right,\nno S&D", "Other\n(EPP lost)"]
clim, oth = [51, 27, 17, 5], [64, 23, 6, 7]
y = range(len(cats))
ax.barh([i - .19 for i in y], clim, height=.36, color=EU, label="Climate & energy")
ax.barh([i + .19 for i in y], oth, height=.36, color=GREY, label="Other topics")
for i in y:
    ax.text(clim[i] + 1, i - .19, f"{clim[i]}%", va="center", fontsize=11, fontweight="bold", color=EU)
    ax.text(oth[i] + 1, i + .19, f"{oth[i]}%", va="center", fontsize=11, color=INK)
ax.set_yticks(list(y), cats, fontsize=10)
lab = ax.get_yticklabels()[2]
lab.set_fontweight("bold"); lab.set_bbox(dict(facecolor=GOLD, edgecolor="none", boxstyle="round,pad=0.25"))
ax.invert_yaxis(); ax.set_xlim(0, 78); ax.set_xticks([])
ax.spines[["bottom"]].set_visible(False); ax.tick_params(axis="y", length=0)
ax.legend(loc="lower right", frameon=False, fontsize=9.5)
save(fig, "c4_coalitions")
print("charts →", OUT)
