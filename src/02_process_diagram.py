"""Step 2 – Figure F1: the process behind the data (Actors → Mechanism → Recorded data → Outcome).
Run from the project root:  .venv/bin/python src/02_process_diagram.py
Output: figures/F1_process.png
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BOXES = [
    ("ACTORS", "Who takes part?", "#1F5FA8", [
        "European Commission",
        "  proposes the law",
        "EP committees (ENVI, ITRE…)",
        "  write the report",
        "720 MEPs · 9 political groups",
        "  · 27 countries",
        "Council of the EU",
    ]),
    ("MECHANISM", "How do they participate?", "#3A9E3A", [
        "1. Commission proposal",
        "2. Committee report",
        "3. Groups table amendments",
        "4. Plenary roll-call vote:",
        "   amendments, then whole text",
        "5. Deal with the Council",
        "6. Final vote",
    ]),
    ("RECORDED DATA", "What is observed?", "#F5B700", [
        "Each MEP's position:",
        "FOR · AGAINST · ABSTENTION",
        "· DID NOT VOTE",
        "+ group and country",
        "  on the day of the vote",
        "+ vote type (proposal, deal,",
        "  rejection, resolution, objection)",
    ]),
    ("OUTCOME", "How is a decision made?", "#E3242B", [
        "Majority of votes cast",
        "(some votes need an",
        "absolute majority of MEPs)",
        "",
        "→ ADOPTED",
        "→ REJECTED",
        "→ EU law / EP position",
    ]),
]

W, H, GAP, X0, Y0 = 3.75, 4.2, 0.7, 0.3, 0.9
fig, ax = plt.subplots(figsize=(18, 6.6))
ax.set_xlim(0, X0 * 2 + 4 * W + 3 * GAP)
ax.set_ylim(0, 6.6)
ax.axis("off")

for i, (title, sub, col, lines) in enumerate(BOXES):
    x = X0 + i * (W + GAP)
    ax.add_patch(FancyBboxPatch((x, Y0), W, H, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc="#F7F7F7", ec=col, lw=2.5))
    ax.add_patch(FancyBboxPatch((x, Y0 + H - 0.85), W, 0.85, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=col, ec=col, lw=2.5))
    ax.text(x + W / 2, Y0 + H - 0.33, title, ha="center", va="center", fontsize=15,
            fontweight="bold", color="white")
    ax.text(x + W / 2, Y0 + H - 0.68, sub, ha="center", va="center", fontsize=10.5,
            style="italic", color="white")
    for j, line in enumerate(lines):
        ax.text(x + 0.18, Y0 + H - 1.2 - j * 0.42, line, ha="left", va="center", fontsize=11.5)
    if i < 3:
        ax.add_patch(FancyArrowPatch((x + W + 0.08, Y0 + H / 2), (x + W + GAP - 0.08, Y0 + H / 2),
                                     arrowstyle="-|>", mutation_scale=28, lw=2.5, color="#333333"))

ax.text(ax.get_xlim()[1] / 2, 6.25, "The process behind the data: a European Parliament roll-call vote",
        ha="center", fontsize=17, fontweight="bold")
ax.text(ax.get_xlim()[1] / 2, 0.42,
        "Our data (HowTheyVote.eu): plenary roll-call votes only – no committee or show-of-hands votes. "
        "We keep the vote on the whole text (is_main).",
        ha="center", fontsize=11.5, color="#444444")

plt.savefig("figures/F1_process.png", dpi=300, bbox_inches="tight", facecolor="white")
print("saved figures/F1_process.png")
