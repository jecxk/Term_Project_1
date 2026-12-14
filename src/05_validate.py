"""Step 5 – does the quiz find the right camp? Validation with simulated citizens. Figure F8.
Run from the project root:  .venv/bin/python src/05_validate.py
Simulated citizen = a real MEP's votes on the first L quiz questions (by divisiveness),
abstentions/absences = "no opinion", then a share p of answers flipped at random.
Leave-one-out: that MEP is removed from their group's majority profile.
Score = top-1 / top-2 accuracy of the MEP's own group among the 8 political groups
(ties at the top share the credit). Random baseline = 1/8.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import sys
sys.path.insert(0, "src")
from match import GROUPS, LABEL, Matcher, load

Mq, meps, quiz = load()
m = Matcher(Mq, meps)
rows = np.where(np.isin(m.groups, GROUPS))[0]            # MEPs of political groups (not NI)
LENGTHS, NOISE, SEEDS = [5, 10, 15, 20, 25], [0.0, 0.1, 0.2, 0.3, 0.4], [0, 1, 2]


def credit(scores, true_idx, k):
    """Share of top-k credit for the true group; ties at the cut-off share the credit."""
    s = np.nan_to_num(scores, nan=-1)
    t = s[true_idx]
    higher, equal = (s > t).sum(), (s == t).sum()
    slots = k - higher
    if slots <= 0:
        return 0.0
    return min(1.0, slots / equal)


results = []
for L in LENGTHS:
    cols = list(range(L))                                  # quiz.csv is sorted by divisiveness
    for p in NOISE:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            top1 = top2 = 0.0
            for r in rows:
                a = m.X[r, cols].copy()
                a[a == 0] = np.nan                         # abstention -> no opinion
                ans = np.where(~np.isnan(a))[0]
                flip = ans[rng.random(len(ans)) < p]
                a[flip] *= -1
                sc = m.group_scores(a, exclude_row=r, cols=cols)
                g = GROUPS.index(m.groups[r])
                top1 += credit(sc, g, 1); top2 += credit(sc, g, 2)
            results.append(dict(L=L, noise=p, seed=seed, top1=top1 / len(rows), top2=top2 / len(rows)))

res = pd.DataFrame(results).groupby(["L", "noise"])[["top1", "top2"]].mean().reset_index()
res.to_csv("data/validation.csv", index=False)
print(f"Simulated citizens: {len(rows)} MEPs × {len(SEEDS)} seeds; random baseline top-1 = {1/8:.1%}, top-2 = {2/8:.1%}\n")
print("Top-1 accuracy (rows: quiz length, cols: noise):")
print((res.pivot(index="L", columns="noise", values="top1") * 100).round(1).to_string())
print("\nTop-2 accuracy:")
print((res.pivot(index="L", columns="noise", values="top2") * 100).round(1).to_string())

# per-group accuracy for the full quiz with 20% noise (which groups are hard to tell apart?)
rng = np.random.default_rng(0)
per = {g: [] for g in GROUPS}
confused = []
for r in rows:
    a = m.X[r].copy(); a[a == 0] = np.nan
    ans = np.where(~np.isnan(a))[0]; a[ans[rng.random(len(ans)) < .2]] *= -1
    sc = m.group_scores(a, exclude_row=r)
    per[m.groups[r]].append(credit(sc, GROUPS.index(m.groups[r]), 1))
    confused.append((m.groups[r], GROUPS[int(np.nanargmax(sc))]))
print("\nTop-1 by true group (25 questions, 20% noise):")
print(pd.Series({LABEL[g]: np.mean(v) * 100 for g, v in per.items()}).round(1).to_string())
cm = pd.crosstab(pd.Series([LABEL[t] for t, _ in confused], name="true"),
                 pd.Series([LABEL[p] for _, p in confused], name="predicted (first)"))
print("\nConfusion (true group → first-ranked group):"); print(cm.to_string())

# F8
fig, ax = plt.subplots(figsize=(8.5, 5.5))
pal = sns.color_palette("viridis", len(NOISE))
for c, p in zip(pal, NOISE):
    d = res[res.noise == p]
    ax.plot(d.L, d.top1 * 100, "-o", color=c, lw=2, label=f"{int(p*100)}% answers changed")
ax.axhline(100 / 8, color="grey", ls="--"); ax.text(25, 100 / 8 + 1.5, "random guess (12.5%)", ha="right", color="grey")
ax.set_xticks(LENGTHS); ax.set_ylim(0, 100)
ax.set_xlabel("Number of quiz questions answered"); ax.set_ylabel("Own group ranked 1st (%)")
ax.set_title("Does the quiz find the right camp?\nSimulated citizens built from 679 real MEPs (leave-one-out)")
ax.legend(frameon=False, fontsize=9, loc="upper left")
sns.despine(); plt.savefig("figures/F8_validation.png", dpi=300, bbox_inches="tight"); plt.close()

# sanity profiles
def profile(group):
    """Answer each question like the majority of `group`."""
    prof = m.group_scores  # noqa
    cnt = m.gcount[GROUPS.index(group)]
    vals = np.array([1.0, 0.0, -1.0])[cnt.argmax(axis=1)]
    return {q: (None if v == 0 else int(v)) for q, v in zip(m.qids, vals)}

print("\nHand-made profiles (top 3 groups / top 3 MEPs):")
for name, grp in [("very green (= Greens majority)", "GREEN_EFA"),
                  ("anti-regulation (= PfE majority)", "PFE"),
                  ("centrist (= EPP majority)", "EPP")]:
    mep, group, country = m.match(profile(grp))
    print(f"  {name:34s} groups: " + ", ".join(f"{g} {p:.0f}%" for g, p in zip(group.group.head(3), group.pct.head(3)))
          + " | MEPs: " + ", ".join(f"{n} ({g})" for n, g in zip(mep.name.head(3), mep.group.head(3))))
