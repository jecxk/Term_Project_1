"""Step 3 – describe the groups and map the Parliament. Figures F2–F6.
Run from the project root:  .venv/bin/python src/03_analysis.py
Inputs : data/matrix.parquet, data/meps.csv, data/votes_scope.csv, data/member_votes_scope.parquet
Outputs: figures/F2_matrix.png, F3_cohesion.png, F4_group_agreement.png, F5_pca.png/.html,
         F6_ari.png ; data/pca.joblib, data/pca_coords.csv, data/vote_stats.csv
"""
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score

COL = {"GUE_NGL": "#8B1A1A", "GREEN_EFA": "#3A9E3A", "SD": "#E3242B", "RENEW": "#F5B700",
       "EPP": "#1F5FA8", "ECR": "#4FA3D9", "PFE": "#4B2C83", "ESN": "#5C3A1E", "NI": "#9E9E9E"}
ORDER = list(COL)                      # left -> right
GROUPS = ORDER[:-1]                    # political groups (Non-attached is not a group)
LABEL = {"GUE_NGL": "The Left", "GREEN_EFA": "Greens/EFA", "SD": "S&D", "RENEW": "Renew",
         "EPP": "EPP", "ECR": "ECR", "PFE": "PfE", "ESN": "ESN", "NI": "Non-attached"}
DPI = 300
plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold"})

M = pd.read_parquet("data/matrix.parquet")
M.columns = M.columns.astype(int)
meps = pd.read_csv("data/meps.csv").set_index("member_id").loc[M.index]
votes = pd.read_csv("data/votes_scope.csv").set_index("id")
mv = pd.read_parquet("data/member_votes_scope.parquet")
cast = mv[mv.position != "DID_NOT_VOTE"]

# ---------- vote-level statistics: cohesion (Hix Agreement Index) and divisiveness ----------
cnt = cast.groupby(["vote_id", "group_code", "position"]).size().unstack(fill_value=0)
cnt = cnt.reindex(columns=["FOR", "AGAINST", "ABSTENTION"], fill_value=0)
tot, mx = cnt.sum(axis=1), cnt.max(axis=1)
ai = ((mx - 0.5 * (tot - mx)) / tot).rename("AI").reset_index()          # per vote × group
ai = ai[ai.group_code.isin(GROUPS)]
majority = cnt.idxmax(axis=1).unstack()[GROUPS]                          # vote × group

stats = votes[["display_title", "subtopic", "count_for", "count_against", "count_abstention"]].copy()
stats["closeness"] = 1 - (stats.count_for - stats.count_against).abs() / (stats.count_for + stats.count_against)
stats["mean_group_AI"] = ai.groupby("vote_id").AI.mean()
stats["divisiveness"] = stats.closeness * stats.mean_group_AI
stats = stats.join(majority)
stats.to_csv("data/vote_stats.csv")

def short(t, n=38):
    t = str(t).replace("Objection pursuant to Rule ", "Objection R.")
    return t if len(t) <= n else t[: n - 1] + "…"

# ---------- F2: illustrative vote matrix ----------
top15 = stats.sort_values("divisiveness", ascending=False).index[:15]
rows = []
for g in GROUPS:
    ids = meps[meps.group_code == g].sort_values("n_votes_present", ascending=False).index[:3]
    rows += list(ids)
sub = M.loc[rows, top15]
code = sub.map(lambda x: 3 if pd.isna(x) else {1.0: 0, 0.0: 1, -1.0: 2}[x])   # FOR, ABST, AGAINST, NO VOTE
cmap = ListedColormap(["#1B5E20", "#BDBDBD", "#C62828", "#FFFFFF"])
fig, ax = plt.subplots(figsize=(13, 10))
ax.imshow(code.values, cmap=cmap, vmin=0, vmax=3, aspect="auto")
ax.set_xticks(range(15), [short(votes.display_title[i], 32) for i in top15], rotation=60, ha="right", fontsize=8.5)
ax.set_yticks(range(len(rows)), [f"{LABEL[meps.group_code[m]]} – {meps.first_name[m]} {meps.last_name[m].title()}"
                                 for m in rows], fontsize=8.5)
for i, m in enumerate(rows):
    ax.get_yticklabels()[i].set_color(COL[meps.group_code[m]])
ax.set_xticks(np.arange(-.5, 15, 1), minor=True); ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="minor", length=0)
for k in range(3, len(rows), 3):
    ax.axhline(k - .5, color="black", lw=1.2)
ax.legend(handles=[Patch(fc=c, ec="grey", label=l) for c, l in
                   zip(cmap.colors, ["FOR", "ABSTENTION", "AGAINST", "NO VOTE"])],
          loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=4, frameon=False)
ax.set_title("Each MEP is a vector of votes (3 MEPs per group × 15 most divisive votes)", pad=32)
plt.savefig("figures/F2_matrix.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------- F3: group cohesion ----------
coh = ai.groupby("group_code").AI.mean().reindex(GROUPS)
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.barh([LABEL[g] for g in GROUPS][::-1], coh.values[::-1], color=[COL[g] for g in GROUPS][::-1])
for y, v in enumerate(coh.values[::-1]):
    ax.text(v + 0.01, y, f"{v:.2f}", va="center")
ax.set_xlim(0, 1.08); ax.set_xlabel("Agreement Index (0 = split evenly, 1 = fully united)")
ax.set_title("How united is each group? (114 climate, environment & energy votes)")
sns.despine(); plt.savefig("figures/F3_cohesion.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------- F4: group × group agreement ----------
agree = pd.DataFrame({a: {b: (majority[a] == majority[b]).mean() * 100 for b in GROUPS} for a in GROUPS})
agree.index = agree.columns = [LABEL[g] for g in GROUPS]
fig, ax = plt.subplots(figsize=(8.5, 7))
sns.heatmap(agree, annot=True, fmt=".0f", cmap="RdYlGn", vmin=0, vmax=100, square=True,
            cbar_kws={"label": "% of votes where the two group majorities agree"}, ax=ax)
ax.set_title("Who votes with whom? Group-to-group agreement (%)")
plt.xticks(rotation=45, ha="right"); plt.yticks(rotation=0)
plt.savefig("figures/F4_group_agreement.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------- F5: PCA map ----------
X = M.fillna(0).values                 # absent = neutral; MEPs absent >50% already removed
pca = PCA(n_components=2).fit(X)
P = pca.transform(X)
sign = -1 if P[meps.group_code.values == "GREEN_EFA", 0].mean() > 0 else 1   # put the left on the left
P[:, 0] *= sign
ev = pca.explained_variance_ratio_ * 100
joblib.dump({"pca": pca, "pc1_sign": sign, "columns": list(M.columns)}, "data/pca.joblib")
coords = meps[["first_name", "last_name", "country_code", "group_code", "group_short_label"]].copy()
coords["PC1"], coords["PC2"] = P[:, 0], P[:, 1]
coords.to_csv("data/pca_coords.csv")

fig, ax = plt.subplots(figsize=(10, 7.5))
for g in ORDER:
    sel = coords.group_code == g
    ax.scatter(coords.PC1[sel], coords.PC2[sel], s=22, c=COL[g], alpha=.8, label=f"{LABEL[g]} ({sel.sum()})",
               edgecolors="white", linewidths=.3)
ax.set_xlabel(f"PC1 ({ev[0]:.0f}% variance)  ← pro-environment      anti-regulation →")
ax.set_ylabel(f"PC2 ({ev[1]:.0f}% variance)")
ax.set_title("The climate map of the European Parliament: 705 MEPs, 114 votes (PCA)")
ax.legend(loc="best", fontsize=9, frameon=False, markerscale=1.5)
sns.despine(); plt.savefig("figures/F5_pca.png", dpi=DPI, bbox_inches="tight"); plt.close()

coords["name"] = coords.first_name + " " + coords.last_name.str.title()
coords["group"] = coords.group_code.map(LABEL)
fig = px.scatter(coords, x="PC1", y="PC2", color="group", hover_name="name",
                 hover_data={"country_code": True, "PC1": ":.2f", "PC2": ":.2f", "group": False},
                 color_discrete_map={LABEL[g]: COL[g] for g in ORDER},
                 category_orders={"group": [LABEL[g] for g in ORDER]},
                 labels={"PC1": f"PC1 ({ev[0]:.0f}% variance)", "PC2": f"PC2 ({ev[1]:.0f}% variance)"},
                 title="The climate map of the European Parliament (PCA, 705 MEPs)")
fig.update_traces(marker=dict(size=7, line=dict(width=.4, color="white")))
fig.write_html("figures/F5_pca.html")

load = pd.Series(pca.components_[0] * sign, index=M.columns)
print("\nPC1 – votes pushing to the RIGHT (anti-regulation side):")
for i in load.nlargest(5).index:
    print(f"  {load[i]:+.3f}  {votes.display_title[i][:90]}")
print("PC1 – votes pushing to the LEFT (pro-environment side):")
for i in load.nsmallest(5).index:
    print(f"  {load[i]:+.3f}  {votes.display_title[i][:90]}")

# ---------- F6: clusters vs groups / countries ----------
km = KMeans(n_clusters=9, n_init=10, random_state=0).fit(X)
ari_g = adjusted_rand_score(meps.group_code, km.labels_)
ari_c = adjusted_rand_score(meps.country_code, km.labels_)
nmi_g = normalized_mutual_info_score(meps.group_code, km.labels_)
nmi_c = normalized_mutual_info_score(meps.country_code, km.labels_)
sil = {k: silhouette_score(X, KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X))
       for k in range(2, 11)}

fig, ax = plt.subplots(figsize=(6.5, 4.8))
bars = ax.bar(["Political group", "Country"], [ari_g, ari_c], color=["#1F5FA8", "#9E9E9E"], width=.55)
for b, v in zip(bars, [ari_g, ari_c]):
    ax.text(b.get_x() + b.get_width() / 2, v + .02, f"{v:.2f}", ha="center", fontsize=14, fontweight="bold")
ax.set_ylim(0, 1); ax.set_ylabel("Adjusted Rand Index (1 = perfect match)")
ax.set_title("Do voting clusters match\nparties or countries? (k-means, k = 9)")
sns.despine(); plt.savefig("figures/F6_ari.png", dpi=DPI, bbox_inches="tight"); plt.close()

# ---------- key numbers ----------
print("\n=== KEY NUMBERS ===")
print(f"MEPs × votes: {M.shape}")
print(f"PCA explained variance: PC1 {ev[0]:.1f}%, PC2 {ev[1]:.1f}%")
print(f"ARI clusters vs group: {ari_g:.2f} | vs country: {ari_c:.2f}")
print(f"NMI clusters vs group: {nmi_g:.2f} | vs country: {nmi_c:.2f}")
print("Silhouette by k:", {k: round(v, 3) for k, v in sil.items()}, "→ best k =", max(sil, key=sil.get))
print("\nGroup cohesion (Agreement Index):"); print(coh.rename(LABEL).round(2).to_string())
print("\nGroup-to-group agreement (%):"); print(agree.round(0).astype(int).to_string())
print("\nCluster × group table:")
print(pd.crosstab(km.labels_, meps.group_code.map(LABEL))[[LABEL[g] for g in ORDER]].to_string())
print("\nMost divisive votes:")
print(stats.sort_values("divisiveness", ascending=False)[["display_title", "count_for", "count_against", "divisiveness"]]
      .head(10).assign(display_title=lambda d: d.display_title.str[:70]).round(2).to_string())
