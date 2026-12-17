# Party or country? Dashboard

Interactive dashboard for our term project on how the European Parliament votes on climate and energy (114 final votes, July 2024 to Nov 2026).

Live version: https://jecxk.github.io/Term_Project_1/

## What is in this folder

| File | What it does |
|---|---|
| `index.html` | The page: two tabs, **Findings** and **Data** |
| `app.js` | Draws the charts (plain JavaScript and SVG, no library) |
| `style.css` | Layout and colours (same fonts and colours as the poster) |
| `data.js` | The numbers behind the charts, made by `build_data.py` |
| `build_data.py` | Reads the HowTheyVote.eu CSV files and writes `data.js` |
| `requirements.txt` | Python packages for `build_data.py` |
| `assets/` | Poster, data model diagram, topics chart, EU flag icons |

## Open it

Double-click `index.html`. It works offline because `data.js` is already built. You need an internet connection only for the fonts.

## Rebuild the data

You only need this if you change the analysis.

1. Download the CSV export from https://howtheyvote.eu (open data, ODbL licence). You need these files: `votes.csv`, `member_votes.csv`, `members.csv`, `oeil_subject_votes.csv`, `oeil_subjects.csv`.
2. Put them in `data/raw/` at the top of the project, or anywhere else.
3. Run:

```bash
pip install -r requirements.txt
python build_data.py                 # if the CSVs are in data/raw
python build_data.py path/to/raw     # if they are somewhere else
```

The script uses the same steps as our notebook (`../notebooks/climate_analysis.ipynb`):

1. **Select**: final votes (`is_main`) since 16 July 2024 with an official topic code starting with 3.70 (environment) or 3.60 (energy). That gives 114 votes.
2. **Encode**: FOR = +1, ABSTENTION = 0, AGAINST = −1. Absences are left out.
3. **Group or country**: how often two MEPs take the same position when they share a group, a country or neither.
4. **Map**: PCA of the MEP × vote table, so that MEPs who vote alike sit close together.
5. **Unity**: share of members voting with their group's majority.
6. **Who votes with whom**: how often two groups take the same majority position.
7. **Division**: size of the winning side, by policy domain.

## Put it online

Copy `index.html`, `app.js`, `style.css`, `data.js` and `assets/` to any static host. We use GitHub Pages: the same files are in the repository's `docs/` folder.

## Team

Ali Alhaj, Keyhan Salemi, Nguyen Trong Bach. MIAGE M1 2IS, Université Toulouse Capitole.
Data: HowTheyVote.eu (ODbL), export of 12 Dec 2026.
