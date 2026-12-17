# Party or country? How the European Parliament votes on climate and energy

Term project, *Data Science for Collective Decision Making* – Master MIAGE 2IS, Université Toulouse Capitole.
Team: Ali · Keyhan · Bach — Supervisor: Juan Ignacio Zambrano.

**Research question.** On climate and energy, do Members of the European Parliament (MEPs) vote along European
political group lines or along national lines? (1) Group or country? (2) How united is each group? (3) Is climate more
divisive than other policy domains?

**Data.** HowTheyVote.eu export of 12 Dec 2026: 25,962 roll-call votes → 2,578 final votes → 766 in the current
Parliament (since 16 July 2024) → **114 on environment & energy** (OEIL topics 3.70 and 3.60).

**Answers** (`EP-climate-votes 2/notebooks/climate_analysis.ipynb`):
- **Group, not country.** An MEP takes the same position as group colleagues from other countries on 87% of votes, as
  compatriots from other groups on 60%, and as MEPs who share neither on 59%. 674 of 675 MEPs are closer to their group.
- **Groups vote almost as one:** 87% (PfE) to 97% (Greens/EFA); non-attached MEPs 62%.
- **Climate is only slightly more divided:** the winning side gets 78% of the votes, vs 82% on other topics.

📊 **Interactive dashboard:** <https://jecxk.github.io/Term_Project_1/> · 🖼️ **Poster:**
`EP-climate-votes 2/poster/poster_final_A2.pdf` (A0: `poster_final_A0.pdf`)

The `src/` pipeline and `docs/` reports below are the team's first exploration (VoteMatch EU, 10th-term domains).

First-exploration report (data model, 10th-term domains): [docs/DATA_ANALYSIS_REPORT.pdf](docs/DATA_ANALYSIS_REPORT.pdf)

![Data model](figures/F0_data_model.png)

📄 Full overview: [docs/PROJECT_SUMMARY.pdf](docs/PROJECT_SUMMARY.pdf) · first poster: [poster/poster_A0.pdf](poster/poster_A0.pdf)

## Interactive dashboard (demo)
**Live:** <https://jecxk.github.io/Term_Project_1/> (QR code on the poster: `EP-climate-votes 2/poster/qr_dashboard.svg`).

A static web page built from the group's notebook (`EP-climate-votes 2/notebooks/climate_analysis.ipynb`): selection of
the 114 climate votes, group vs country (with every MEP as a dot), group unity, the climate map (PCA), division by policy
domain, and a vote explorer showing how each group and each country voted. It runs without a server: open
`docs/index.html` in a browser (works offline), or serve it with GitHub Pages.

Rebuild it after a change (needs the raw export in `EP-climate-votes 2/data/raw/`, about 1 minute):
```bash
.venv/bin/python "EP-climate-votes 2/dashboard/build_data.py"   # raw CSVs → dashboard/data.js (copy dashboard/* to docs/ for GitHub Pages)
```
**Publish:** GitHub → *Settings → Pages* → *Deploy from a branch* → `main`, folder `/docs`.

## Reproduce the whole pipeline (≈ 10 s)
1. Download `export.zip` (HowTheyVote.eu export of 12 Dec 2026, ODbL) from
   <https://github.com/HowTheyVote/data/releases> and unzip it into `data/raw/` (825 MB, not committed).
2. Run:
```bash
for s in 01_prepare 02_process_diagram 03_analysis 04_quiz 05_validate 06_demo_figure 07_domains 08_data_model; do
  .venv/bin/python src/$s.py
done
```
Scope: final votes since 16 July 2024 on OEIL subjects 3.70 (environment) and 3.60 (energy):
114 votes, 79 laws, 705 MEPs present in more than half of them.

## Repository structure
```
src/
  01_prepare.py         scope + MEP x vote matrix (DuckDB)
  02_process_diagram.py F1 process diagram
  03_analysis.py        cohesion, group agreement, PCA, k-means/ARI (F2–F6)
  04_quiz.py            25 quiz questions (F7, data/quiz.csv)
  05_validate.py        validation with simulated citizens (F8)
  06_demo_figure.py     F9 app result picture
  07_domains.py         RQ1/RQ2: party vs country and winning coalitions by domain (F10–F13)
  08_data_model.py      F0 data model (entity-relationship schema)
  match.py              matching engine (app + validation)
data/                   processed data (raw/ is ignored)
figures/                F0–F13
poster/                 first A0 poster (VoteMatch EU): poster.html (source), poster_A0.pdf, poster.png
EP-climate-votes 2/      final group folder: notebook, figures, dashboard/ (build_data.py → data.js; index.html · app.js · style.css), poster/ (final A2/A0 + QR)
docs/index.html         the dashboard, served by GitHub Pages
docs/                   DATA_ANALYSIS_REPORT.pdf (main report: data model, analysis, RQ answers), DATA_AND_FINDINGS.md, PROJECT_SUMMARY.pdf (simple explanation), PIPELINE_EN.md (detailed method),
                        FINAL_CHECK.md (demo prep), PROMPTS.md, poster_text.md, research plan
```

## Method in short
- Encoding: For = +1, Against = −1, Abstention = 0, **did not vote = missing** (not abstention).
- Score per question = 1 − |MEP − answer| / 2 (same side 1, opposite 0, MEP abstained 0.5); agreement % = mean over shared questions.
- Groups and countries are compared through their majority position on each question.
- Validation: 679 MEPs used as simulated citizens (leave-one-out), 5–25 questions, 0–40% random answers.

## Data licence
Vote data © HowTheyVote.eu, Open Database License (ODbL).
