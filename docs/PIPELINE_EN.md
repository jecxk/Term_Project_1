# VoteMatch EU: 2-day plan

> A "dating app for politics": a citizen answers about 25 real European Parliament votes on **climate, environment and energy**, and is matched with the MEPs, political groups and countries that voted most like them.

---

## 0. What we are graded on (syllabus and slides)

**Syllabus:** the grade is shared by the whole group and has three parts:
1. Progress during the week (daily meeting with the coordinator).
2. **Poster and live demo** at the delivery session (Day 5).
3. The documents we hand in.

The solution must be **"practical, implemented"**, so we need something that runs in the demo.

**Slide 22, the six steps:**

| # | Asked by the teacher | What we do |
|---|---|---|
| 01 | Choose a dataset | Legislative Voting: European Parliament ✅ |
| 02 | **Understand and describe the process behind the data** | Actors → Mechanism → Recorded data → Outcome diagram (slide 21) |
| 03 | Formulate questions | Can a citizen find the MEPs who really vote like them? |
| 04 | Explore the data, select methods | Vote matrix, similarity matrix, PCA, clustering (slides 11–15) |
| 05 | Solution useful to someone | VoteMatch quiz, live demo |
| 06 | **Interpret and communicate results** | Poster and demo (in bold on the slide) |

**Slides 9–15 give the method; we apply it directly:**

| Concept in the slides | In our data |
|---|---|
| Agents *N* | 705 MEPs |
| Alternatives *I* | 114 votes |
| Preference matrix (slides 11, 18) | MEP × vote matrix, cells +1 / −1 / 0 / empty |
| Each agent is a point in a multidimensional space (slide 13) | Each MEP is a point in a 114-dimensional space |
| Similarity matrix, heatmap (slide 14) | Group-to-group (or MEP-to-MEP) agreement heatmap |
| Dimensionality reduction, PCA scatter (slide 15) | PCA: 2D map of the 705 MEPs |
| Clustering (slide 15) | k-means, compared with groups and countries |
| Consensus / disagreement (slides 12, 18) | Most consensual and most divisive votes |
| "No vote ≠ abstention" (slide 18) | Absent = empty (NaN), abstention = 0. **Never merge them** |

---

## 1. Pipeline overview

```
 ┌──────────────────── UNDERSTAND ────────────────────┐
 │ S0. Process behind the data (slide 21 diagram)      │
 └────────────────────────┬───────────────────────────┘
                          ▼
 ┌──────────────────── PREPARE DATA ──────────────────┐
 │ S1. Unzip + DuckDB                                  │
 │ S2. Select 114 votes (3.70* / 3.60*, since Jul 2024)│
 │ S3. Matrix 705 MEPs × 114 votes (+1/−1/0/NaN)       │
 └────────────────────────┬───────────────────────────┘
                          ▼
 ┌──────────────── ANALYSE (slides 12–15) ────────────┐
 │ S4. Group cohesion + group × group heatmap  → F3, F4│
 │ S5. 2D PCA + k-means + ARI                  → F5, F6│
 │ S6. Consensus / division, choose 25 quiz votes → F7 │
 └────────────────────────┬───────────────────────────┘
                          ▼
 ┌──────────────────── SOLUTION ──────────────────────┐
 │ S7. match(): % agreement with MEPs / groups / countries│
 │ S8. Validation with simulated citizens      → F8    │
 │ S9. Demo (Streamlit or notebook)            → F9    │
 └────────────────────────┬───────────────────────────┘
                          ▼
              Poster + live demo (Day 5)
```

F1–F9 are the nine poster figures described in section 3.

---

## 1b. The votes themselves: what is inside the 114

Checked on the 12 Dec 2026 export. Filter: `is_main`, from 16 Jul 2024, OEIL code starting with 3.70 or 3.60.

### By sub-topic (OEIL)

| Sub-topic | Code | Votes |
|---|---|---|
| **Climate policy, climate change** | 3.70.03 | 20 |
| Sustainable development | 3.70.20 | 15 |
| Nature, biodiversity, forests, wildlife | 3.70.01 | 14 |
| Dangerous substances, chemicals, toxic waste | 3.70.13 | 13 |
| Air pollution, vehicle emissions | 3.70.02 | 10 |
| Natural disasters, Solidarity Fund | 3.70.11 | 9 |
| Waste, packaging | 3.70.12 | 7 |
| Water | 3.70.04 | 4 |
| Energy: gas & electricity, renewables, nuclear, oil, networks | 3.60.x | 16 |
| Other environment | 3.70, 3.70.10, 3.70.16 | 6 |

Each vote is counted once, under its most specific code (3.70.03 first).

### One law, several votes: read the `description` column

The 114 votes come from **79 laws/texts**. One law can be voted several times, and **what FOR means depends on the type of vote**. The `description` column (in French) tells which:

| `description` contains | Type of vote | FOR means | Use in the quiz? |
|---|---|---|---|
| Proposition de la Commission (et amendements) | Parliament's position on the law | Support the law (as amended) | ✅ |
| Accord provisoire | Final deal with the Council | Approve the final law | ✅ preferred (final stage) |
| Proposition de rejet / Rejet | Motion to reject | **Kill the law** (inverted!) | ✅ but flip the question |
| Proposition de résolution (ensemble du texte) | Non-binding resolution | Support the resolution | ✅ |
| Title starts with "Objection pursuant to Rule 114/115" | Objection to a Commission act | **Block** the Commission measure | ✅ but explain clearly |
| Demande(s) de décision d'urgence | Request for urgent procedure | Procedural only | ❌ |
| Décision d'engager des négociations | Mandate to negotiate | Procedural only | ❌ |

**Rule:** keep **one vote per law** (prefer the "Accord provisoire" if it exists), and drop procedural votes.

**Update 14 Dec:** six drafts were checked on HowTheyVote + the Legislative Observatory. 194461 (wastewater) and 177733 (energy supply) were replaced by **196109** (CBAM extension + decarbonisation fund) and **177670** (gas storage 90% until 2027). Final wording, `invert` and source notes are in `data/quiz.csv`, which is the source of truth for the quiz.

### 25 candidate quiz votes

Most divisive vote of each law, procedural and purely technical votes removed, spread across sub-topics.
Group pattern = majority of **L**eft · **G**reens · **S**&D · **R**enew · **E**PP · **C** ECR · **P**fE · **N** ESN (+ for, − against, o abstain).

**⚠️ Draft questions are written from the titles only. Read each text before using it** (look up the procedure reference on the Legislative Observatory, oeil.secure.europarl.europa.eu).

| # | vote_id | Date | Law (procedure) | Type | For/Against | L G S R E C P N | Draft question | FOR = |
|---|---|---|---|---|---|---|---|---|
| 1 | 184178 | 2026-02-10 | Climate neutrality: 2040 target (2025/0524 COD) | Final deal | 413/226 | `+ + + + + − − −` | Should the EU adopt a legally binding 2040 climate target? | Yes |
| 2 | 170528 | 2024-11-14 | COP29 Baku (2024/2718 RSP) | Resolution | 429/183 | `+ + + + + − − −` | Should the EU push for more ambitious global climate action at COP29? | Yes |
| 3 | 196438 | 2026-09-15 | EU ETS market stability reserve (2026/0085 COD) | Law | 367/240 | `o o + + + − − −` | Should the EU change how surplus carbon allowances are cancelled? (check) | Support change |
| 4 | 195361 | 2026-07-08 | Biofuels with high land-use impact, objection (2026/2680 DEA) | Objection | 388/248 | `− − − − + + + +` | Should Parliament block the Commission's phase-out path for high-impact biofuels? (check) | Block |
| 5 | 170398 | 2024-11-14 | Deforestation law: date of application (2024/0249 COD) | Law | 371/240 | `− − − + + + + +` | Should the EU delay its anti-deforestation rules for companies? | Delay |
| 6 | 181813 | 2025-11-26 | Deforestation law: obligations of operators (2025/0329 COD) | Law | 402/250 | `− − − − + + + +` | Should the EU lighten companies' obligations under the anti-deforestation law? | Lighten |
| 7 | 180948 | 2025-11-13 | Sustainability reporting & due diligence, Omnibus I (2025/0045 COD) | Law | 382/249 | `− − − − + + + +` | Should the EU reduce companies' sustainability reporting and due-diligence duties? | Reduce |
| 8 | 199592 | 2026-10-22 | Methane emissions in energy: postponement (2026/0325 COD) | Law | 341/225 | `− − − − + + + +` | Should the EU postpone some methane-emission obligations for the energy sector? | Postpone |
| 9 | 201445 | 2026-11-25 | Faster environmental assessments, Omnibus VIII (2025/0391 COD) | Law | 367/268 | `− − − − + + + +` | Should environmental impact assessments be simplified to speed up projects? | Simplify |
| 10 | 194461 | 2026-06-18 | Urban Wastewater Directive & supply risks (2026/2652 RSP) | Resolution | 294/245 | `− − − − + + + +` | (check content) Should the EU revisit the Urban Wastewater Directive because of supply risks? | Revisit |
| 11 | 176305 | 2025-05-08 | Wolf protection status (2025/0058 COD) | **Rejection** | 171/365 | `+ + + − − − − −` | Should the wolf keep its "strictly protected" status? | Yes (keep) |
| 12 | 180520 | 2025-10-23 | Soil Monitoring Law (2023/0232 COD) | **Rejection** | 220/341 | `− − − − + + + +` | Should the EU adopt a Soil Monitoring Law? | **No** (inverted) |
| 13 | 180954 | 2025-11-13 | High-seas biodiversity treaty (2025/0090 COD) | Law | 454/172 | `+ + + + + − − −` | Should the EU implement the UN treaty protecting high-seas biodiversity? | Yes |
| 14 | 179508 | 2025-10-08 | GM maize DP51291, objection (2025/2807 RSP) | Objection | 433/166 | `+ + + + − + + +` | Should Parliament oppose authorising a genetically modified maize? | Oppose |
| 15 | 198194 | 2026-10-08 | Lead in gunshot, objection (2026/2824 RPS) | Objection | 193/333 | `− − − − − + + +` | Should Parliament block the EU restriction on lead in hunting ammunition? | Block |
| 16 | 169418 | 2024-09-18 | Pesticide residue limits (carbendazim), objection (2024/2758 RPS) | Objection | 516/129 | `+ + + + − + + o` | Should Parliament oppose the new residue limits for a banned pesticide in food? | Oppose |
| 17 | 176302 | 2025-05-08 | Car CO2 standards 2025–27 flexibility (2025/0070 COD) | Law | 458/101 | `− − + + + + + +` | Should carmakers get 3 years instead of 1 to meet their CO2 targets? | Yes (more time) |
| 18 | 179226 | 2025-10-07 | Zero-emission trucks derogation (2025/0188 COD) | Law | 458/182 | `+ + + + + − − −` | Should the temporary derogation for zero-emission trucks be extended? (check) | Extend |
| 19 | 178472 | 2025-09-09 | End-of-life vehicles, circular design (2023/0284 COD) | Law | 431/145 | `− o + + + + − −` | Should new cars be designed to be recycled and reuse recycled materials? | Yes |
| 20 | 182807 | 2025-12-17 | Phasing out Russian gas imports (2025/0180 COD) | Final deal | 500/120 | `+ + + + + + − −` | Should the EU phase out all imports of Russian gas? | Yes |
| 21 | 177733 | 2025-07-08 | Security of energy supply (2025/2575 RSP) | Resolution | 459/170 | `− + + + + + − −` | (check content) Resolution on the security of the EU's energy supply | Support |
| 22 | 177532 | 2025-06-19 | Electricity grids (2025/2006 INI) | Resolution | 418/112 | `+ + + + + + − −` | Should the EU invest massively in electricity grids? | Yes |
| 23 | 177454 | 2025-06-19 | Clean Industrial Deal (2025/2656 RSP) | Resolution | 381/173 | `− + + + + + − −` | Should the EU support industry's shift to clean production (Clean Industrial Deal)? | Yes |
| 24 | 177739 | 2025-07-09 | UN Sustainable Development Goals 2025 (2025/2014 INI) | Resolution | 422/219 | `+ + + + + − − −` | Should the EU step up its work on the UN Sustainable Development Goals? | Yes |
| 25 | 201176 | 2026-11-25 | EU list of ship-recycling facilities, objection (2026/2922 RSP) | Objection | 377/214 | `+ + + + − − − −` | (check content) Should Parliament object to the EU list of approved ship-recycling yards? | Object |

**What the patterns show:** most climate votes split the Parliament into two camps: **Left / Greens / S&D / Renew** against **ECR / PfE / ESN**. **EPP decides the majority**: it votes with the left on 2040, COP29 and the high-seas treaty, and with the right on deforestation, Omnibus and methane. This is the central story of the poster.

Swap any candidate for another vote of the 114 if, after reading, the question is too technical or unclear.

---

## 2. Steps in detail

### S0. Process behind the data → figure F1
Use the four boxes of slide 21:

| Actors (who takes part?) | Mechanism (how?) | Recorded data (what is observed?) | Outcome (how is a decision made?) |
|---|---|---|---|
| European Commission (proposes), EP committees (ENVI, ITRE), 720 MEPs in 9 political groups and 27 countries, Council of the EU | Proposal → committee → groups table amendments → **plenary roll-call vote**: amendments first, then the whole text | Each MEP: FOR / AGAINST / ABSTENTION / DID_NOT_VOTE, with group and country **on the day of the vote** | Majority → ADOPTED / REJECTED, then negotiation with the Council |

Say on the poster that the data **only contains plenary roll-call votes**, not committee votes or votes by show of hands. One text has many votes; we keep only the **vote on the whole text** (`is_main`).

### S1. Unzip and load
```bash
mkdir -p data/raw && unzip howtheyvote-data/release/export.zip -d data/raw
pip install duckdb pandas scikit-learn plotly seaborn streamlit
```
```python
import duckdb
con = duckdb.connect("data/votematch.duckdb")
for t in ["votes", "member_votes", "members", "groups", "oeil_subjects", "oeil_subject_votes"]:
    con.execute(f"CREATE OR REPLACE TABLE {t} AS SELECT * FROM read_csv_auto('data/raw/{t}.csv')")
```
`member_votes.csv` is about 850 MB: **do not open it in Excel**.

### S2. Select the 114 votes
```python
votes = con.execute("""
  SELECT DISTINCT v.* FROM votes v JOIN oeil_subject_votes s ON s.vote_id = v.id
  WHERE v.is_main AND v.timestamp >= '2024-07-16'
    AND (s.oeil_subject_code LIKE '3.70%' OR s.oeil_subject_code LIKE '3.60%')
""").df()                                   # 114 votes
mv = con.execute(f"""SELECT vote_id, member_id, position, group_code, country_code
  FROM member_votes WHERE vote_id IN ({','.join(map(str, votes.id))})""").df()
```
Only 20 of the 114 votes are tagged 3.70.03 (climate change itself), so call the scope **"Climate, Environment & Energy"**.

### S3. MEP × vote matrix → figure F2
```python
mv["x"] = mv.position.map({"FOR": 1, "AGAINST": -1, "ABSTENTION": 0})   # DID_NOT_VOTE -> NaN
M = mv.pivot_table(index="member_id", columns="vote_id", values="x")
M = M[M.notna().sum(axis=1) > len(votes) / 2]                           # 705 MEPs
info = mv.drop_duplicates("member_id", keep="last").set_index("member_id").loc[M.index]
```
F2 is an illustration like slide 18: about 20 MEPs × 15 votes, sorted by group, coloured FOR / AGAINST / ABSTAIN / NO VOTE. Blocks of colour by group appear immediately.

### S4. Describe the groups → figures F3, F4
- **Cohesion (Hix Agreement Index)**, computed for each group on each vote, then averaged:
  `AI = (max(Y,N,A) − ½·(Y+N+A − max(Y,N,A))) / (Y+N+A)`, where Y, N, A are the FOR, AGAINST and ABSTAIN counts. AI = 1 means the whole group voted the same way.
- **Agreement between two groups** = % of votes where the two group majorities took the same side. This is the similarity matrix of slide 14, at group level.

### S5. Map the Parliament → figures F5, F6
```python
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score as ari
X = M.fillna(0).values                  # absent = neutral; acceptable since MEPs absent >50% were dropped
pca = PCA(2).fit(X); P = pca.transform(X)
print(pca.explained_variance_ratio_)    # write the % variance on the axes, as on slide 15
lab = KMeans(9, n_init=10, random_state=0).fit_predict(X)
print(ari(info.group_code, lab), ari(info.country_code, lab))   # test run: 0.67 and 0.06
```
**Reading the PCA:** each dot is an MEP; two dots close together means two MEPs who vote alike. PC1 is usually a "for or against environmental policy" axis. To name an axis, look at the votes with the largest loadings on it.

**ARI** (Adjusted Rand Index): 1 = clusters match the groups perfectly; 0 = unrelated. ARI 0.67 with groups and 0.06 with countries means **MEPs vote by political group, not by country**.

### S6. Consensus / division and quiz selection → figure F7
```python
fa = votes.count_for + votes.count_against
votes["closeness"] = 1 - (votes.count_for - votes.count_against).abs() / fa   # 1 = 50/50 split
# divisiveness = closeness × mean group AI on that vote
```
Take the top ~30 votes, **drop technical ones**, keep 25. **Read the actual text** of each one (look up `procedure_reference` on the OEIL site), then rewrite it as a short, neutral question. Watch out for "postpone", "objection" or "rejection" votes: agreeing with them may mean **weakening** a law. Save `quiz.csv` with `vote_id`, `question_text`.

### S7. Matching function
```python
def match(answers, M_quiz, labels):          # answers: {vote_id: +1 / -1 / None}
    a = pd.Series(answers).dropna()
    sub = M_quiz[a.index]
    score = (1 - (sub - a).abs() / 2)         # same side = 1, opposite = 0, MEP abstained = 0.5
    pct = score.mean(axis=1)                  # NaN (absent) is skipped automatically
    pct[sub.notna().sum(axis=1) < 15] = None  # require at least 15 shared questions
    by_group = pct.groupby(labels.group_code).mean().sort_values(ascending=False)
    return pct.sort_values(ascending=False), by_group
```
A cleaner group match: build each group's **majority profile** on every question and compare the citizen with that profile.

### S8. Validation → figure F8
- Simulated citizen: take **one real MEP's votes on the 25 quiz questions** and flip 20% of the answers at random.
- **Leave that MEP out** of their group when computing the group profile (leave-one-out).
- Measure: is the MEP's real group ranked **first** (top-1) or **in the first two** (top-2)?
- **Random baseline:** 1/8 = 12.5% (8 groups; non-attached excluded).
- Plot accuracy against **quiz length** (5, 10, 15, 25 questions) and **noise level** (0–40%).
- Ali's first result (without leave-one-out): top-1 65%, top-2 85%. Rerun it.

### S9. Demo → figure F9
- **Streamlit** (recommended): 25 questions (Agree / Disagree / No opinion) → % bar per group, top 5 MEPs, and the **PCA map with a "you are here" dot**. Place the citizen on the PCA map with `pca.transform`, filling 0 for the 89 votes not asked, so the position is approximate.
- **Fallback:** a notebook where we type answers and print the result.
- Prepare three sample profiles: "very green", "anti-regulation", "centrist".

---

## 3. Nine poster figures

| Figure | Chart type | Library | Message |
|---|---|---|---|
| **F1** Process | 4 boxes + arrows (slide 21) | draw.io / Canva | Where the data comes from |
| **F2** Vote matrix | Small 20×15 heatmap, 4 colours (slide 18) | seaborn `heatmap` | "Each MEP is a vector of votes" |
| **F3** Cohesion | Horizontal bars, 9 groups, 0–1 | matplotlib / plotly | Which groups vote most united |
| **F4** Group × group agreement | 9×9 heatmap with numbers (slide 14) | seaborn `heatmap(annot=True)` | Two camps; EPP in between |
| **F5** PCA map | Scatter of 705 dots, coloured by group, % variance on axes (slide 15) | plotly `scatter` | **Main figure of the poster** |
| **F6** Group or country? | 2 bars: ARI group 0.67 vs ARI country 0.06 | matplotlib | MEPs vote by group |
| **F7** Consensus / division | Stacked FOR / AGAINST / ABST bars: 5 most divisive and 5 most consensual votes | plotly `bar` | Why these questions |
| **F8** Validation | Line: accuracy vs number of questions, with a 12.5% random line | matplotlib | "How many questions are enough?" |
| **F9** Demo result | Horizontal % bars per group, plus the "you" dot on the PCA map | Streamlit + plotly | The real product |

**Colour rule:** give each political group **one fixed colour in every figure** (for example Greens green, S&D red, EPP blue, PfE and ESN dark). Axis labels and titles in English.

---

## 4. Poster layout (from the five past posters)

The past posters all have: a title phrased as a **question**, team names, the Université Toulouse Capitole logo, Introduction/Motivation, Question, Dataset, Method, Results (several figures), Conclusion or Take-home message, and References. The EatYourWay poster has a **QR code**. The politics poster (Gender & Popularity), co-authored by Juan Ignacio Zambrano, uses large figures with short captions.

```
┌──────────────────────────────────────────────────────────────┐
│ "Who in the European Parliament votes like YOU?" names + logo│
├───────────────────────────┬──────────────────────────────────┤
│ MOTIVATION (3 sentences)  │ F5  PCA MAP (largest)            │
│ QUESTION                  │                                  │
│ DATA: 25,962 votes · 18.4M├──────────────────────────────────┤
│   records · scope 114/705 │ F4 group heatmap  │ F3 cohesion  │
│ F1 PROCESS (slide 21)     ├──────────────────────────────────┤
├───────────────────────────┤ F6 group/country? │ F7 division  │
│ METHOD: F2 matrix →       ├──────────────────────────────────┤
│ similarity → PCA → k-means│ F8 validation  │ F9 demo + QR    │
│ → quiz → match            │                                  │
├───────────────────────────┴──────────────────────────────────┤
│ TAKE-HOME: MEPs vote by group, not country; 25 questions are │
│ enough to find your camp.  ·  Limits  ·  References (ODbL)   │
└──────────────────────────────────────────────────────────────┘
```

**Limits** to state: roll-call votes only; our rewritten questions may shift the meaning; simulated citizens are not real users; the name clashes with the existing "Vote Match" network.

---

## 5. Two-day schedule (3 people)

| | **A: Data & analysis** | **B: Quiz & algorithm** | **C: Demo & poster** |
|---|---|---|---|
| **Day 1 morning** | S1–S3: unzip, DuckDB, 705×114 matrix | Read the 114 titles; write the divisiveness score | S0: draw F1; Streamlit skeleton with dummy data |
| **Day 1 afternoon** | S4–S5: F3, F4, F5, F6 | S6: final 25 questions, write `quiz.csv` | Poster draft (layout, text) |
| **Coordinator meeting** | Show: matrix, PCA, ARI | Show: quiz list | Show: process diagram, poster draft |
| **Day 2 morning** | F2, F7; export figures in high resolution | S7–S8: `match()`, validation, F8 | Plug `match()` and the quiz into Streamlit |
| **Day 2 afternoon** | Write Method and Results | Write Limits; test the 3 sample profiles | Finish poster, QR code, 3-minute demo script |
| **Day 2 evening** | **Whole team:** full demo rehearsal; print the poster | | |

**If short on time, drop in this order:** the "you are here" dot → F2 → the noise levels in F8 → Streamlit (use the notebook instead). **Never drop:** F1, F5, the quiz, `match()`, F8.

---

## 6. Three-minute demo script
1. (30 s) Problem: citizens only hear promises, not how MEPs really vote. Point to F1.
2. (60 s) Point to F5 and F4: the Parliament splits into two camps; MEPs vote by group, not country (F6).
3. (60 s) Invite the visitor to take the quiz on the laptop; show the result.
4. (30 s) F8: "With 25 questions the app ranks the right group first 78% of the time (top-2: 93%), against 12.5% by chance."

Data source: HowTheyVote.eu, export of 12 December 2026, Open Database License (ODbL). Table documentation: `README.md` inside `export.zip`.
