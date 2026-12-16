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
# Axis names come from the votes that weigh most on each axis (src/03_analysis.py loadings):
# left-right = for or against climate laws; top-bottom = with or against the usual majority (EPP, Renew, S&D)
ax.set_xticks([]); ax.set_yticks([])
ax.set_xlabel("For or against climate laws  (39% of the differences)", fontsize=9.5, labelpad=13,
              fontweight="bold", color=EU)
ax.set_ylabel("With or against the majority  (18%)", fontsize=9.5, labelpad=13, fontweight="bold", color=EU)
END = dict(transform=ax.transAxes, fontsize=8.5, color=MUTED)
ax.text(0, -.02, "← for climate laws", ha="left", va="top", **END)
ax.text(1, -.02, "against climate laws →", ha="right", va="top", **END)
ax.text(-.02, 1, "with the majority →", ha="right", va="top", rotation=90, **END)
ax.text(-.02, 0, "← against it", ha="right", va="bottom", rotation=90, **END)
ax.spines[["left", "bottom"]].set_color(GREY)
ax.legend(ncol=5, loc="lower center", bbox_to_anchor=(.5, 1.0), frameon=False, fontsize=8.5, handletextpad=.2,
          columnspacing=.9, markerscale=1.6)
save(fig, "c2_pca")

# 3 – heatmap: % of climate votes where two groups take the same position (notebook values)
M = [[None, 83, 69, 61, 48, 32, 23, 22], [83, None, 80, 73, 61, 35, 21, 21], [69, 80, None, 89, 78, 53, 36, 34],
     [61, 73, 89, None, 88, 61, 44, 42], [48, 61, 78, 88, None, 68, 51, 51], [32, 35, 53, 61, 68, None, 75, 72],
     [23, 21, 36, 44, 51, 75, None, 89], [22, 21, 34, 42, 51, 72, 89, None]]
cmap = matplotlib.colors.LinearSegmentedColormap.from_list("eu", ["#EEF2FB", "#7F9BD8", EU, NAVY])
fig, ax = plt.subplots(figsize=(80 * MM, 72 * MM))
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
            ax.text(j, i, int(A[i, j]), ha="center", va="center", fontsize=9,
                    color="white" if A[i, j] >= 55 else INK, fontweight="bold" if A[i, j] >= 85 else "normal")
ax.set_xticks(range(8), GROUPS, rotation=45, ha="right", rotation_mode="anchor", fontsize=8.5)
ax.set_yticks(range(8), GROUPS, fontsize=8.5)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
# frame the EPP row
ax.add_patch(plt.Rectangle((-.5, 3.5), 8, 1, fill=False, ec=GOLD, lw=2.2, clip_on=False))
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
# 0 – data & method: how the 114 climate votes are selected (funnel, log-scaled bars)
# text drawn as paths (fonts embedded) so the SVG/PNG look the same in the HTML poster and in Canva
import math  # noqa: E402
from matplotlib import font_manager  # noqa: E402
font_manager.fontManager.addfont(str(Path(__file__).parent / "assets" / "fonts" / "Montserrat.ttf"))
font_manager.fontManager.addfont(str(Path(__file__).parent / "assets" / "fonts" / "Inter.ttf"))
steps = [(25962, "roll-call votes, 2019–2026"), (2578, "final votes on a text"),
         (766, "since July 2024"), (114, "on climate & energy")]
with plt.rc_context({"svg.fonttype": "path", "font.family": ["Helvetica Neue"]}):
    fig, ax = plt.subplots(figsize=(122 * MM, 19 * MM))
    base = 40  # log scale starts at 40 votes so the smallest bar stays visible
    for i, (v, lab) in enumerate(steps):
        w = math.log10(v / base)
        last = i == len(steps) - 1
        ax.barh(i, w, height=.62, color=GOLD if last else [NAVY, EU, "#3F66C4"][i])
        num = ax.text(w + .06, i, f"{v:,}", va="center", ha="left", fontsize=10.5, fontweight=700,
                      color=NAVY if last else INK, family="Avenir Next")
        ax.annotate(lab, xy=(1, .5), xycoords=num, xytext=(5, 0), textcoords="offset points", va="center",
                    fontsize=8, color=NAVY if last else MUTED, fontweight="bold" if last else "normal")
    ax.set_xlim(0, 4.1); ax.set_ylim(3.45, -.45); ax.axis("off")
    for ext in ("svg", "png"):
        fig.savefig(OUT / f"c0_scope.{ext}", transparent=True, bbox_inches="tight", pad_inches=0.02, dpi=600)
    plt.close(fig)
# 5 – group unity (notebook 4.2, all 114 votes)
unity = [("Greens/EFA", 96.79), ("S&D", 95.32), ("EPP", 93.27), ("ESN", 93.16), ("Renew", 91.77), ("The Left", 89.63),
         ("ECR", 88.72), ("PfE", 86.53), ("Non-attached", 62.11)]
fig, ax = plt.subplots(figsize=(80 * MM, 64 * MM))
lab, val = [u[0] for u in unity], [u[1] for u in unity]
ax.barh(lab, val, height=.68, color=[EU] * 8 + [GREY])
for i, v in enumerate(val):
    ax.text(v + 1.2, i, f"{round(v)}%", va="center", fontsize=10, fontweight="bold", color=EU if i < 8 else MUTED)
ax.invert_yaxis(); ax.set_xlim(0, 112); ax.set_xticks([])
ax.spines[["bottom"]].set_visible(False); ax.tick_params(axis="y", length=0, labelsize=9)
ax.get_yticklabels()[-1].set_color(MUTED)
save(fig, "c5_unity")

# 6 – division by policy domain (notebook 4.4): average size of the winning side, lower = more divided
div = [("Agriculture", 76.78), ("Environment & energy", 78.49), ("EU institutions", 79.36), ("Industry", 81.74),
       ("EU budget", 82.02), ("All other topics", 82.19), ("Employment", 83.28), ("Information & comm.", 83.38),
       ("Trade", 84.95), ("Other countries", 85.10), ("Foreign & security", 87.76)]
fig, ax = plt.subplots(figsize=(80 * MM, 64 * MM))
lab, val = [d[0] for d in div], [d[1] for d in div]
col = [EU if l.startswith("Environment") else MUTED if l.startswith("All other") else GREY for l in lab]
ax.barh(lab, val, height=.68, color=col)
for i, v in enumerate(val):
    hl = lab[i].startswith(("Environment", "All other"))
    ax.text(v + 1.5, i, f"{round(v)}%", va="center", fontsize=9.5 if hl else 8.5, fontweight="bold" if hl else "normal",
            color=EU if lab[i].startswith("Environment") else INK)
ax.axvline(50, color=MUTED, lw=.8, ls=(0, (2, 2)))
ax.text(50, -0.95, "50% = split in half", ha="center", va="bottom", fontsize=7.5, color=MUTED)
ax.invert_yaxis(); ax.set_xlim(0, 106); ax.set_xticks([])
ax.spines[["bottom"]].set_visible(False); ax.tick_params(axis="y", length=0, labelsize=8.5)
for t in ax.get_yticklabels():
    if t.get_text().startswith(("Environment", "All other")):
        t.set_fontweight("bold")
    if t.get_text().startswith("Environment"):
        t.set_color(EU)
save(fig, "c6_division")
print("charts →", OUT)
