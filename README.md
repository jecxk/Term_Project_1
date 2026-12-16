# VoteMatch EU – Who in the European Parliament votes like you?

Term project, *Data Science for Collective Decision Making* – Master MIAGE 2IS, Université Toulouse Capitole.
Team: Ali · Keyhan · Bach — Supervisor: Juan Ignacio Zambrano.

**Research questions.** On climate, environment and energy, do MEPs vote along their European party group or along
national lines? And does this domain reshape the coalitions that win votes, compared with other policy domains?

**Main findings** (758 final votes of the 10th term, 114 of them on climate & energy):
- **Party beats country.** On climate & energy the group explains 67% of how an MEP votes, the country 14%; when the
  two disagree, MEPs follow their group 81% of the time. Agriculture is the most "national" domain (29%).
- **Climate is where the centre breaks.** 18% of climate & energy votes are won by EPP with the right and without S&D,
  against 6% in other domains (Deforestation delay, CSRD Omnibus, methane rules, wolf protection…).
- **EPP is the kingmaker**: on the winning side in 96% of climate & energy votes.

On top of the analysis, **VoteMatch EU** is a demo app: a citizen answers 25 of these real votes and is matched with
MEPs, groups and countries (right group first for 78% of simulated citizens; chance 12.5%).

Full report (data model, visualisations, answers): [docs/DATA_ANALYSIS_REPORT.pdf](docs/DATA_ANALYSIS_REPORT.pdf)

![Data model](figures/F0_data_model.png)

![App screenshot](docs/img/app_results.png)

📄 Full overview: [docs/PROJECT_SUMMARY.pdf](docs/PROJECT_SUMMARY.pdf) · 🖼️ Poster: [poster/poster_A0.pdf](poster/poster_A0.pdf)

## Quick start (demo only)
The processed data the app needs is in `data/`, so the demo runs without the raw export:
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py          # http://localhost:8501
```
The app has 3 tabs: **Take the quiz** (quick 10 or full 25 questions, party-vs-country result),
**What we found** (the 4 findings of the poster) and **Scan & share** (a large QR code).

### Online demo and QR code for the poster session
1. Deploy on [Streamlit Community Cloud](https://share.streamlit.io): *Create app* → repository `jecxk/Term_Project_1`,
   branch `main`, file `app.py`, custom URL `votematch-eu` → <https://votematch-eu.streamlit.app>.
2. In the app settings → *Secrets*, add `DEMO_URL = "https://votematch-eu.streamlit.app"` (the in-app QR code uses it).
3. Printable QR code for the poster: `poster/qr_demo.svg` / `poster/qr_demo.png`. If you choose another URL:
   `.venv/bin/python src/qr.py https://<your-url>.streamlit.app`.

Without internet, run the app on a laptop: the QR code then points to the laptop's Wi-Fi address
(phones must be on the same Wi-Fi network).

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
app.py                  Streamlit demo (dark theme: .streamlit/config.toml)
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
  findings.py           key numbers of the final notebook shown in the app's "What we found" tab
  qr.py                 QR code (in-app card + poster/qr_demo.png/.svg)
data/                   processed data (raw/ is ignored)
figures/                F0–F13
poster/                 A0 poster: poster.html (source), poster_A0.pdf, poster.png; qr_demo.svg/.png (demo QR)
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
