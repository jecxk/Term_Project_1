# VoteMatch EU: prompts to finish tonight

How to use:
1. Open a **new AI chat** (Claude, Gemini, ChatGPT…) for each step.
2. Paste **Prompt 0 (context)** first, then the prompt of the step.
3. Run the code it gives you, check the **✅ expected result**, and only then go to the next step.
4. Steps 1 → 3 are in order. After step 3, steps 4, 5 and 7 can run in parallel (one person each).

| Order | Step | Who | Time | Output |
|---|---|---|---|---|
| 1 | Load data + matrix | A | 30 min | `data/matrix.parquet`, `data/meps.csv`, `data/votes_scope.csv` |
| 2 | Process diagram | C | 30 min | `figures/F1_process.png` |
| 3 | Group analysis + PCA + clusters | A | 60 min | `figures/F2–F6` |
| 4 | Quiz selection | B | 60 min | `data/quiz.csv`, `figures/F7` |
| 5 | Matching + validation | B | 60 min | `src/match.py`, `figures/F8` |
| 6 | Streamlit demo | C | 60 min | `app.py` |
| 7 | Poster text | A or C | 45 min | `poster_text.md` |
| 8 | Final check | all | 30 min | rehearsal |

---

## Prompt 0: context (paste this first, in every new chat)

```
You are helping a 3-student team (Master MIAGE 2IS, Université Toulouse Capitole) finish a
term project tonight. Course: "Data Science for Collective Decision-Making" (teacher: Juan
Ignacio Zambrano). Grading: a poster + a live demo of an implemented solution.

PROJECT: "VoteMatch EU" – a "dating app for politics". A citizen answers ~25 real European
Parliament votes on climate, environment and energy (Agree / Disagree / No opinion) and is
matched with the MEPs, political groups and countries that voted most like them.

DATA: HowTheyVote.eu export of 12 Dec 2026 (ODbL licence), unzipped CSV files in data/raw/:
- votes.csv: id, timestamp, display_title, description (French: type of vote), is_main,
  procedure_reference, procedure_title, procedure_type, count_for, count_against,
  count_abstention, count_did_not_vote, result, ...
- member_votes.csv (~850 MB, 18.4M rows): vote_id, member_id, position
  (FOR / AGAINST / ABSTENTION / DID_NOT_VOTE), country_code, group_code, group_short_label,
  national_party_id, national_party_short_label. Group and country are those ON THE DAY OF
  THE VOTE.
- members.csv: id, first_name, last_name, country_code, ...
- groups.csv: code, official_label, label, short_label
- oeil_subjects.csv: code, label ; oeil_subject_votes.csv: vote_id, oeil_subject_code

SCOPE: votes with is_main = true, timestamp >= 2024-07-16 (current Parliament, term 10),
and at least one OEIL code starting with "3.70" (environment, incl. 3.70.03 climate) or
"3.60" (energy). This gives 114 votes from 79 laws. MEPs kept: present (not DID_NOT_VOTE)
in more than half of the 114 votes → 705 MEPs.

ENCODING (the teacher insists "no vote ≠ abstention"): FOR = +1, AGAINST = -1,
ABSTENTION = 0, DID_NOT_VOTE = NaN (missing). Never merge absence and abstention.

TOOLS: Python 3, duckdb, pandas, numpy, scikit-learn, matplotlib, seaborn, plotly,
streamlit. Files must stay small and runnable from the project root.

COLOURS (use the same in every figure, keyed by group_code):
GUE_NGL "#8B1A1A" (The Left), GREEN_EFA "#3A9E3A" (Greens/EFA), SD "#E3242B" (S&D),
RENEW "#F5B700" (Renew), EPP "#1F5FA8" (EPP), ECR "#4FA3D9" (ECR), PFE "#4B2C83" (PfE),
ESN "#5C3A1E" (ESN), NI "#9E9E9E" (Non-attached). Order left → right:
GUE_NGL, GREEN_EFA, SD, RENEW, EPP, ECR, PFE, ESN, NI.

RULES: give complete, runnable code; print sanity checks; save figures as PNG at 300 dpi in
figures/ with English titles and axis labels; do not invent facts about the laws.
```

---

## Prompt 1: load data and build the MEP × vote matrix (person A)

```
Write a script src/01_prepare.py that:
1. Unzips nothing (files are already in data/raw/) and opens DuckDB on data/votematch.duckdb.
2. Selects the 114 scope votes (see context) with a SQL query joining votes and
   oeil_subject_votes; keep all columns of votes plus a column "subtopic" = the most
   specific OEIL code of that vote among those starting with 3.70/3.60 (prefer 3.70.03 if
   present) and "subtopic_label" from oeil_subjects.
3. Reads from member_votes.csv only the rows of those 114 vote_ids (use DuckDB
   read_csv_auto, never pandas on the whole file).
4. Builds the matrix M: rows = member_id, columns = vote_id, values +1/-1/0/NaN.
   Keeps MEPs with more than 57 non-missing votes.
5. Builds a table meps: member_id, first_name, last_name, country_code, group_code,
   group_short_label (group = the one at the MEP's latest vote in scope), n_votes_present.
6. Saves data/votes_scope.csv, data/matrix.parquet, data/meps.csv.
7. Prints: number of votes, number of distinct procedure_reference, number of MEPs,
   share of NaN, count of MEPs per group.
```
✅ Expected: **114 votes, 79 procedures, 705 MEPs**. If the numbers differ, check the date filter and the `> half` rule before going on.

---

## Prompt 2: process diagram, F1 (person C)

```
I need figure F1 for the poster: "the process behind the data", using the four-box frame of
the teacher's slide: Actors → Mechanism → Recorded data → Outcome.
Content:
- Actors: European Commission (proposes laws), EP committees (e.g. ENVI, ITRE), 720 MEPs
  in 9 political groups from 27 countries, Council of the EU.
- Mechanism: proposal → committee report → groups table amendments → plenary roll-call
  vote (amendments first, then the text as a whole) → negotiation with the Council
  (provisional agreement) → final vote.
- Recorded data: for each roll-call vote, each MEP's position FOR / AGAINST / ABSTENTION /
  DID_NOT_VOTE, with group and country on that day; vote type in "description" (Commission
  proposal, provisional agreement, motion to reject, resolution, objection, procedural).
- Outcome: majority → ADOPTED / REJECTED.
- A note: "Our data: plenary roll-call votes only – no committee or show-of-hands votes.
  We keep the vote on the whole text (is_main)."
Give me (a) a Mermaid or Graphviz definition I can render, and (b) a matplotlib script
src/02_process_diagram.py that draws it cleanly as figures/F1_process.png (wide, 300 dpi).
```
✅ Expected: a readable 4-box diagram, plus one line saying what data we observe.

---

## Prompt 3: groups, PCA, clusters, F2–F6 (person A)

```
Using data/matrix.parquet, data/meps.csv and data/votes_scope.csv, write
src/03_analysis.py that produces:

F2 figures/F2_matrix.png – illustrative heatmap: 3 MEPs per group (GUE_NGL…ESN, 24 rows,
   sorted by group) × the 15 most divisive votes; 4 discrete colours FOR / AGAINST /
   ABSTAIN / NO VOTE; row labels "group – MEP name". Caption: "Each MEP is a vector of votes".

F3 figures/F3_cohesion.png – Hix Agreement Index per group, averaged over the 114 votes:
   AI = (max(Y,N,A) - 0.5*((Y+N+A) - max(Y,N,A))) / (Y+N+A) computed per group per vote
   from member_votes counts (exclude DID_NOT_VOTE). Horizontal bars, group colours, 0–1.

F4 figures/F4_group_agreement.png – group × group agreement: for each vote take each
   group's majority position (FOR/AGAINST/ABSTENTION); agreement(g1,g2) = % of votes
   where both majorities are equal. 9×9 seaborn heatmap, annotated with integers,
   groups ordered left → right.

F5 figures/F5_pca.png and figures/F5_pca.html – PCA with 2 components on M.fillna(0);
   scatter of the 705 MEPs coloured by group, axis labels with % explained variance
   ("PC1 (xx% variance)"). Also print the 5 votes with the largest positive and negative
   loadings on PC1 (display_title) so we can name the axis. Save the fitted PCA
   (joblib) to data/pca.joblib for the demo.

F6 figures/F6_ari.png – KMeans(k=9, n_init=10, random_state=0) on M.fillna(0);
   Adjusted Rand Index of the clusters vs group_code and vs country_code; two bars.
   Also report the silhouette score for k = 2..10 and say which k is best.

Print all key numbers at the end.
```
✅ Expected: ARI ≈ **0.67 with groups, ≈ 0.06 with countries**; on F4, two camps (Left/Greens/S&D/Renew against ECR/PfE/ESN) with EPP in between.

---

## Prompt 4: choose the 25 quiz questions, F7 (person B)

```
Using data/votes_scope.csv and member_votes for these votes, write src/04_quiz.py:
1. For each vote: closeness = 1 - |count_for - count_against| / (count_for + count_against);
   mean group AI (as in F3); divisiveness = closeness × mean group AI.
2. Classify the vote type from the French "description" column and the title:
   "Accord provisoire" → final_deal; "Proposition de la Commission" → law;
   "rejet" → rejection (FOR = kill the law, invert the question);
   "Proposition de résolution" → resolution; title starts with "Objection" → objection
   (FOR = block a Commission act); "urgence" or "négociations" → procedural (exclude).
3. Keep one vote per procedure_reference (prefer final_deal, else the most divisive).
4. Pre-select these 25 vote_ids (already chosen by the team):
   184178, 170528, 196438, 195361, 170398, 181813, 180948, 199592, 201445, 196109,
   176305, 180520, 180954, 179508, 198194, 169418, 176302, 179226, 178472, 182807,
   177670, 177532, 177454, 177739, 201176
   and save data/quiz.csv with: vote_id, date, procedure_reference, display_title,
   vote_type, count_for, count_against, count_abstention, divisiveness, majority
   position of each group, question_text (empty), for_means (empty), invert (bool,
   True for rejection votes).
5. F7 figures/F7_divisive.png – stacked horizontal bars FOR / AGAINST / ABSTAIN for the
   5 most divisive and the 5 most consensual of the 114 votes, short titles.
Print the quiz table.
```
Then, **by hand** (do not let the AI invent it): for each of the 25 votes, open `https://oeil.secure.europarl.europa.eu` → search the `procedure_reference` → read the summary → write `question_text` (one short neutral sentence) and `for_means`. Draft wording is in PIPELINE_EN.md section 1b. You may paste the official summary into the AI and ask:
```
Here is the official summary of EP procedure <ref> and the vote type <type>. Write ONE
short, neutral yes/no question a citizen can answer, and say whether "Yes" corresponds to
the MEP voting FOR or AGAINST. Do not add facts not in the summary.
```
✅ Expected: 25 rows, every row with a question and a clear FOR meaning; the two rejection votes (wolf, soil law) marked `invert = True`.

---

## Prompt 5: matching function and validation, F8 (person B)

```
Write src/match.py and src/05_validate.py.

match.py:
- load(): returns M_quiz (705 × 25 matrix restricted to data/quiz.csv vote_ids, with the
  sign flipped for invert=True votes so that +1 always means "Yes" to the question),
  meps, quiz.
- match(answers, M_quiz, meps, min_common=15, exclude_member=None):
  answers = dict {vote_id: +1 (yes) / -1 (no) / None (no opinion)}.
  Per question score = 1 - |mep - answer| / 2 (same side 1, opposite 0, MEP abstained 0.5);
  ignore None answers and NaN MEP votes; MEP % = mean score; drop MEPs with fewer than
  min_common shared questions.
  Group % = compare the answers with each group's majority profile (majority position of
  the group's MEPs on each question, excluding exclude_member). Country % the same way.
  Returns three DataFrames sorted by %: mep (name, group, country, %, n_common),
  group, country.

05_validate.py (simulated citizens, leave-one-out):
- For each of the 705 MEPs: answers = their own votes on the quiz (NaN → None), then flip
  p% of the non-None answers at random; call match(..., exclude_member=that MEP).
- Accuracy top-1 = share where the MEP's own group is ranked first; top-2 likewise.
- Run for quiz length L in [5, 10, 15, 20, 25] (first L questions by divisiveness) and
  noise p in [0, 0.1, 0.2, 0.3, 0.4]; 3 random seeds; report mean.
- Random baseline = 1/9.
- F8 figures/F8_validation.png: accuracy top-1 vs L, one line per noise level, dashed
  horizontal line at 11% labelled "random".
- Also test 3 hand-made profiles: "very green" (Yes on all pro-environment questions),
  "anti-regulation" (the opposite), "centrist" (follow EPP's majority); print their top 3
  groups.
Print a results table.
```
✅ Expected: accuracy clearly above 11% (Ali's first run without leave-one-out: top-1 ≈ 65%, top-2 ≈ 85%; with leave-one-out it may be a bit lower: report the real number). "Very green" → Greens/Left first; "anti-regulation" → PfE/ESN/ECR first.

---

## Prompt 6: Streamlit demo (person C)

```
Write app.py (Streamlit) for "VoteMatch EU – Who in the European Parliament votes like
you?". Use src/match.py (load, match), data/quiz.csv, data/meps.csv, data/pca.joblib.
Page layout:
1. Header + 2-line explanation + data source "HowTheyVote.eu (ODbL), votes Jul 2024–Nov 2026".
2. The 25 questions (question_text), each with a horizontal radio
   Agree / Disagree / No opinion (default No opinion), grouped in an st.form.
   Optional checkbox "important to me" doubling that question's weight.
3. Buttons for 3 sample profiles ("very green", "anti-regulation", "centrist") that fill
   the answers, for a fast live demo.
4. After submit:
   - horizontal bar chart of % agreement per group (group colours, sorted);
   - top 5 MEPs (name, group, country, %, shared questions);
   - top 5 countries;
   - the PCA map (plotly) of the 705 MEPs coloured by group with a big black star
     "You": project the user's vector (25 answers placed at their vote_id columns, 0
     elsewhere, sign un-flipped for inverted votes) with the saved PCA; caption
     "approximate position".
   - a small expander "How does it work?" explaining the scoring rule.
Must run with: streamlit run app.py. No external API calls.
```
✅ Expected: the app opens locally, the 3 profile buttons give sensible results, and it loads in under 5 seconds.

---

## Prompt 7: poster text (person A or C)

```
Write the text of an A0 portrait poster titled "Who in the European Parliament votes like
YOU? – VoteMatch EU", in English, short and punchy (poster, not report). Sections and max
length:
- Motivation (60 words): citizens hear promises, not votes; Voting Advice Applications
  compare with manifestos; we use real roll-call votes.
- Question (1–2 lines).
- Data (bullets): HowTheyVote.eu, 25,962 roll-call votes, 18.4M individual votes,
  2019–2026; our scope: 114 final votes on climate, environment & energy since July 2024
  (79 laws), 705 MEPs.
- Process (caption for F1, 30 words).
- Method (6 numbered steps, ≤12 words each): vote matrix → group cohesion & agreement →
  PCA map → k-means vs groups/countries (ARI) → 25 most divisive votes → matching +
  validation.
- Results: one caption (≤25 words) for each figure F3, F4, F5, F6, F7, F8, using these
  numbers: <PASTE THE NUMBERS PRINTED BY STEPS 3 AND 5>.
- Take-home message (2 sentences).
- Limits (3 bullets): roll-call plenary votes only; questions rewritten by us may shift
  meaning; validation uses simulated citizens; name close to the existing "Vote Match"
  network.
- References: HowTheyVote.eu (ODbL); EP Legislative Observatory; Hix, Noury & Roland
  (2007), Democratic Politics in the European Parliament (Agreement Index).
Do not invent any number that I did not give you.
```
✅ Expected: text that fits the layout in PIPELINE_EN.md section 4. Add the UT Capitole logo, team names and a QR code (to the repo or a demo video).

---

## Prompt 8: final check (whole team, 30 min)

```
Here is our poster text and the list of figures: <PASTE>. Act as the teacher of
"Data Science for Collective Decision-Making". Check against the 6 required steps
(dataset, process behind the data, questions, methods, solution, communication of results)
and list: (1) anything missing, (2) any claim not supported by a number, (3) three
questions the jury is likely to ask, with a 2-sentence answer each.
```
Then rehearse the 3-minute demo script (PIPELINE_EN.md section 6) twice, once with a visitor taking the quiz.

---

**If you run out of time, drop in this order:** the "you are here" star → F2 → the noise lines in F8 → Streamlit (show the notebook instead). **Never drop:** F1, F5, the quiz, `match()`, F8.
