"""Step 1 – load the HowTheyVote export and build the MEP × vote matrix.

Scope: final votes (is_main) since 2024-07-16 with an OEIL code starting with 3.70 or 3.60.
Encoding: FOR=+1, AGAINST=-1, ABSTENTION=0, DID_NOT_VOTE=NaN (no vote ≠ abstention).
Run from the project root:  .venv/bin/python src/01_prepare.py
Outputs: data/votes_scope.csv, data/matrix.parquet, data/meps.csv, data/member_votes_scope.parquet
"""
import duckdb
import pandas as pd

RAW = "data/raw"
TERM10_START = "2024-07-16"

con = duckdb.connect("data/votematch.duckdb")
for t in ["votes", "members", "groups", "oeil_subjects", "oeil_subject_votes"]:
    con.execute(f"CREATE OR REPLACE TABLE {t} AS SELECT * FROM read_csv_auto('{RAW}/{t}.csv', header=true)")

# 1. Scope votes + most specific sub-topic (prefer 3.70.03 = climate)
votes = con.execute(f"""
    WITH tags AS (
        SELECT s.vote_id, s.oeil_subject_code AS code
        FROM oeil_subject_votes s
        WHERE s.oeil_subject_code LIKE '3.70%' OR s.oeil_subject_code LIKE '3.60%'
    ),
    best AS (
        SELECT vote_id, code,
               ROW_NUMBER() OVER (PARTITION BY vote_id
                                  ORDER BY (code = '3.70.03') DESC, length(code) DESC, code) AS rk
        FROM tags
    )
    SELECT v.*, b.code AS subtopic, o.label AS subtopic_label
    FROM votes v
    JOIN best b ON b.vote_id = v.id AND b.rk = 1
    LEFT JOIN oeil_subjects o ON o.code = b.code
    WHERE v.is_main AND v.timestamp >= TIMESTAMP '{TERM10_START}'
    ORDER BY v.timestamp
""").df()
ids = votes.id.tolist()

# 2. Only the member_votes rows of these votes (DuckDB streams the 850 MB file)
con.execute("CREATE OR REPLACE TEMP TABLE scope_ids AS SELECT * FROM (SELECT UNNEST(?) AS vote_id)", [ids])
mv = con.execute(f"""
    SELECT m.vote_id, m.member_id, m.position, m.country_code, m.group_code, m.group_short_label
    FROM read_csv_auto('{RAW}/member_votes.csv', header=true) m
    JOIN scope_ids USING (vote_id)
""").df()

# 3. Matrix: rows = MEPs, columns = votes
mv["x"] = mv.position.map({"FOR": 1.0, "AGAINST": -1.0, "ABSTENTION": 0.0})  # DID_NOT_VOTE -> NaN
M = mv.pivot_table(index="member_id", columns="vote_id", values="x", aggfunc="first")
M = M.reindex(columns=ids)
present = M.notna().sum(axis=1)
M = M[present > len(ids) / 2]

# 4. MEP table: group/country at the MEP's latest vote in scope
ts = votes.set_index("id").timestamp
last = (mv.assign(ts=mv.vote_id.map(ts)).sort_values("ts")
          .drop_duplicates("member_id", keep="last").set_index("member_id"))
members = con.execute("SELECT id, first_name, last_name FROM members").df().set_index("id")
meps = (last.loc[M.index, ["country_code", "group_code", "group_short_label"]]
            .join(members, how="left"))
meps["n_votes_present"] = present.loc[M.index]
meps = meps.reset_index().rename(columns={"index": "member_id"})
meps = meps[["member_id", "first_name", "last_name", "country_code", "group_code",
             "group_short_label", "n_votes_present"]]

# 5. Save
votes.to_csv("data/votes_scope.csv", index=False)
M.columns = M.columns.astype(str)          # parquet needs string column names
M.to_parquet("data/matrix.parquet")
meps.to_csv("data/meps.csv", index=False)
pd.read_csv(f"{RAW}/countries.csv").to_csv("data/countries.csv", index=False)  # small lookup used by the app
mv.drop(columns="x").to_parquet("data/member_votes_scope.parquet")  # all MEPs, for group stats

# 6. Sanity checks
print("Votes in scope:        ", len(votes))
print("Distinct procedures:   ", votes.procedure_reference.nunique())
print("MEPs kept (>50% present):", len(M), "of", mv.member_id.nunique())
print("Share of NaN in matrix:", round(float(M.isna().mean().mean()), 3))
print("Votes per sub-topic:\n", votes.subtopic_label.value_counts().to_string())
print("MEPs per group:\n", meps.group_short_label.value_counts().to_string())
