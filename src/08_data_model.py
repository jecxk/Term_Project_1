"""Step 8 – draw the data model (entity-relationship schema) of the HowTheyVote export.

Row counts are read from data/raw so the figure stays true to the files.
Run from the project root:  .venv/bin/python src/08_data_model.py
Output: figures/F0_data_model.png
"""
from functools import cache

import duckdb
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RAW = "data/raw"


@cache
def nrows(t):
    """True row count (a line count would over-count: some titles contain line breaks)."""
    return duckdb.sql(f"SELECT count(*) FROM read_csv_auto('{RAW}/{t}.csv')").fetchall()[0][0]


USED, OTHER, FACT = "#1F3A93", "#9AA3AE", "#2E7D32"
W, LH, HH = 21, 1.55, 2.6         # box width, line height, header height
# name: (x, y_top, colour, [columns], note)
T = {
    "members": (0, 58, USED, ["PK id", "first_name, last_name", "FK country_code", "date_of_birth"], "one MEP"),
    "group_memberships": (0, 44, OTHER, ["FK member_id", "FK group_code", "term, start_date, end_date"], "MEP in group, over time"),
    "national_party_memberships": (0, 33, OTHER, ["FK member_id", "FK national_party_id", "start_date, end_date"], "MEP in party, over time"),
    "national_parties": (0, 20.5, OTHER, ["PK id", "label, short_label", "FK country_code"], "one national party"),

    "member_votes": (31, 50, FACT, ["FK vote_id", "FK member_id", "position  FOR / AGAINST /", "     ABSTENTION / DID_NOT_VOTE",
                                    "FK group_code  (at vote time)", "FK country_code", "FK national_party_id"],
                     "one MEP × one vote"),
    "groups": (31, 25, USED, ["PK code", "label, short_label"], "one political group"),
    "countries": (31, 15, USED, ["PK code", "iso_alpha_2, label"], "one member state"),

    "votes": (62, 58, USED, ["PK id", "timestamp", "display_title", "is_main   (final vote?)", "procedure_reference",
                             "result  ADOPTED / REJECTED", "count_for / against / abst."], "one roll-call vote"),
    "groups_required_for_majority": (62, 31, OTHER, ["FK vote_id", "group_codes  e.g. EPP+SD"], "groups needed to win"),

    "oeil_subject_votes": (93, 58, USED, ["FK vote_id", "FK oeil_subject_code"], "topic tag of a vote"),
    "eurovoc_concept_votes": (93, 49, OTHER, ["FK vote_id", "FK eurovoc_concept_id"], "keyword tag"),
    "geo_area_votes": (93, 40, OTHER, ["FK vote_id", "FK geo_area_code"], "country/region tag"),
    "responsible_committee_votes": (93, 31, OTHER, ["FK vote_id", "FK committee_code"], "committee in charge"),
    "amendment_authors_votes": (93, 22, OTHER, ["FK vote_id", "author_type, group_code"], "who tabled it"),
    "amendment_urls": (93, 13, OTHER, ["FK vote_id", "amendment_number, url"], "link to text"),

    "oeil_subjects": (124, 58, USED, ["PK code   e.g. 3.70.03", "label   e.g. Climate change"], "topic list"),
    "eurovoc_concepts": (124, 49, OTHER, ["PK id", "label"], "keyword list"),
    "geo_areas": (124, 40, OTHER, ["PK code", "label, iso_alpha_2"], "area list"),
    "committees": (124, 31, OTHER, ["PK code", "label, abbreviation"], "committee list"),
}

fig, ax = plt.subplots(figsize=(24, 13.5))
ax.set_xlim(-1, 146); ax.set_ylim(0.5, 66); ax.axis("off")
box = {}
for name, (x, y, col, cols, note) in T.items():
    h = HH + LH * (len(cols) + 1) + 0.6
    box[name] = FancyBboxPatch((x, y - h), W, h, boxstyle="round,pad=0.15,rounding_size=0.6",
                               fc="white", ec=col, lw=2.4 if col != OTHER else 1.4, zorder=2)
    ax.add_patch(box[name])
    ax.add_patch(FancyBboxPatch((x, y - HH), W, HH, boxstyle="round,pad=0.15,rounding_size=0.6",
                                fc=col, ec=col, zorder=3))
    ax.text(x + 0.6, y - HH / 2, name, color="white", fontsize=11.5 if len(name) < 20 else 10, fontweight="bold", va="center", zorder=4)
    for i, c in enumerate(cols):
        key = c[:2] in ("PK", "FK")
        ax.text(x + 0.7, y - HH - LH * (i + .75), c, fontsize=10, zorder=4,
                color="#B71C1C" if c.startswith("PK") else ("#1F3A93" if c.startswith("FK") else "#333333"),
                fontweight="bold" if key else "normal", family="monospace" if key else None)
    ax.text(x + 0.7, y - HH - LH * (len(cols) + .75), f"{note}  ·  " + (f"{nrows(name)/1e6:.1f} M rows" if nrows(name) > 1e6 else f"{nrows(name):,} rows"), fontsize=9.5,
            style="italic", color="#666666", zorder=4)

# links drawn as polylines (child end first): N rows of the child point to 1 row of the parent
LINKS = [  # waypoints, used-by-project?
    ([(52, 47), (62, 47)], True),                                   # member_votes -> votes
    ([(31, 49), (21, 49)], True),                                   # member_votes -> members
    ([(41.5, 34.4), (41.5, 25)], True),                             # member_votes -> groups
    ([(52, 38), (56, 38), (56, 11), (52, 11)], True),               # member_votes -> countries
    ([(31, 38), (26, 38), (26, 16), (21, 16)], False),              # member_votes -> national_parties
    ([(10.5, 44), (10.5, 47.05)], False),                            # group_memberships -> members
    ([(21, 29), (23.5, 29), (23.5, 53), (21, 53)], False),          # national_party_memberships -> members
    ([(10.5, 23.6), (10.5, 20.5)], False),                            # national_party_memberships -> national_parties
    ([(93, 55), (83, 55)], True),                                   # oeil_subject_votes -> votes
    ([(114, 55), (124, 55)], True),                                 # oeil_subject_votes -> oeil_subjects
    ([(114, 45), (124, 45)], False), ([(114, 36), (124, 36)], False), ([(114, 27), (124, 27)], False),
    ([(72.5, 31), (72.5, 42.4)], False),                            # groups_required_for_majority -> votes
]
for pts, used in LINKS:
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color="#333333" if used else "#B0B0B0", lw=2.2 if used else 1.1, zorder=1)
    for (px, py), (qx, qy), lab in [(pts[0], pts[1], "N"), (pts[-1], pts[-2], "1")]:
        dx, dy = (qx - px), (qy - py)
        n = max(abs(dx), abs(dy)) or 1
        d = min(1.3, n / 4)
        ox, oy = px + dx / n * d, py + dy / n * d
        ax.text(ox + (0.6 if dx == 0 else 0), oy + (0.6 if dy == 0 else 0), lab, fontsize=10,
                fontweight="bold", color="#333333" if used else "#999999", ha="left",
                va="center" if dx == 0 else "bottom")
# the other vote-tag tables also point to votes: one bracket instead of five lines
ax.plot([83, 88.5, 88.5], [46, 46, 9.1], color="#B0B0B0", lw=1.1, zorder=1)
for y in [45.1, 36.1, 27.1, 18.1, 9.1]:
    ax.plot([88.5, 93], [y, y], color="#B0B0B0", lw=1.1, zorder=1)
ax.text(84, 46.5, "1", fontsize=10, fontweight="bold", color="#999999")
ax.text(91.3, 36.6, "N", fontsize=10, fontweight="bold", color="#999999")

ax.text(0, 64.3, "HowTheyVote.eu data model – 20 tables, linked by IDs", fontsize=20, fontweight="bold")
ax.text(0, 61.9, "Each line is a link: N rows on one side point to 1 row on the other "
                 "(e.g. one vote has ~720 rows in member_votes).  Numbers = rows in the file.",
        fontsize=12, color="#444444")
for i, (c, t) in enumerate([(FACT, "fact table (the 18 million individual votes)"),
                            (USED, "table used in this project"), (OTHER, "available, not used")]):
    ax.add_patch(FancyBboxPatch((62 + i * 28, 1.6), 2.2, 1.4, boxstyle="round,pad=0.1", fc=c, ec=c))
    ax.text(65 + i * 28, 2.3, t, fontsize=10.5, va="center")
ax.text(0, 2.3, "PK = primary key (unique ID)   FK = foreign key (points to another table)",
        fontsize=10.5, va="center", color="#444444")
plt.savefig("figures/F0_data_model.png", dpi=200, bbox_inches="tight"); plt.close()
print("saved figures/F0_data_model.png")
