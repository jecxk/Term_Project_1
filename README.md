# VoteMatch EU – Who in the European Parliament votes like you?

Term project, *Data Science for Collective Decision Making* – Master MIAGE 2IS, Université Toulouse Capitole.
Team: Ali · Keyhan · Bach — Supervisor: Juan Ignacio Zambrano.

A citizen answers 25 real European Parliament votes on **climate, environment and energy** and is matched with
MEPs, political groups and countries, based on how they **actually voted**.

![App screenshot](docs/img/app_results.png)

**Main findings:** the Parliament splits into two camps (Left, Greens, S&D, Renew vs ECR, PfE, ESN) with EPP as the
kingmaker; MEPs vote by group, not by country (ARI 0.67 vs 0.06); with 25 questions the right group comes first for
78% of simulated citizens (chance 12.5%).

📄 Full overview: [docs/PROJECT_SUMMARY.pdf](docs/PROJECT_SUMMARY.pdf) · 🖼️ Poster: [poster/poster_A0.pdf](poster/poster_A0.pdf)

## Quick start (demo only)
The processed data the app needs is in `data/`, so the demo runs without the raw export:
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py          # http://localhost:8501
```

## Reproduce the whole pipeline (≈ 10 s)
1. Download `export.zip` (HowTheyVote.eu export of 12 Dec 2026, ODbL) from
   <https://github.com/HowTheyVote/data/releases> and unzip it into `data/raw/` (825 MB, not committed).
2. Run:
```bash
for s in 01_prepare 02_process_diagram 03_analysis 04_quiz 05_validate 06_demo_figure; do
  .venv/bin/python src/$s.py
done
```
Scope: final votes since 16 July 2024 on OEIL subjects 3.70 (environment) and 3.60 (energy):
114 votes, 79 laws, 705 MEPs present in more than half of them.

## Repository structure
```
app.py                  Streamlit demo (dark theme: .streamlit/config.toml)
src/
  01_prepare.py         scope + MEP x vote matrix (DuckDB)
  02_process_diagram.py F1 process diagram
  03_analysis.py        cohesion, group agreement, PCA, k-means/ARI (F2–F6)
  04_quiz.py            25 quiz questions (F7, data/quiz.csv)
  05_validate.py        validation with simulated citizens (F8)
  06_demo_figure.py     F9 app result picture
  match.py              matching engine (app + validation)
data/                   processed data (raw/ is ignored)
figures/                F1–F9
poster/                 A0 poster: poster.html (source), poster_A0.pdf, poster.png
docs/                   PROJECT_SUMMARY.pdf (simple explanation), PIPELINE_EN.md (detailed method),
                        FINAL_CHECK.md (demo prep), PROMPTS.md, poster_text.md, research plan
```

## Method in short
- Encoding: For = +1, Against = −1, Abstention = 0, **did not vote = missing** (not abstention).
- Score per question = 1 − |MEP − answer| / 2 (same side 1, opposite 0, MEP abstained 0.5); agreement % = mean over shared questions.
- Groups and countries are compared through their majority position on each question.
- Validation: 679 MEPs used as simulated citizens (leave-one-out), 5–25 questions, 0–40% random answers.

## Data licence
Vote data © HowTheyVote.eu, Open Database License (ODbL).
