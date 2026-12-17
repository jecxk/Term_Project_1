# How the European Parliament votes on climate and energy

Term project, *Data Science for Collective Decision Making*, Master MIAGE 2IS, Université Toulouse Capitole.
Team: Ali Alhaj, Keyhan Salemi, Nguyen Trong Bach. Supervisor: Juan Ignacio Zambrano.

**Question.** On climate and energy, do Members of the European Parliament (MEPs) vote along European political group
lines or along national lines?

1. Do MEPs vote more like their group or their country?
2. How united is each political group?
3. Which groups vote together?
4. Is climate more divisive than other policy domains?

**Data.** HowTheyVote.eu export of 12 Dec 2026 (ODbL): 25,962 roll-call votes → 2,578 final votes → 766 since
16 July 2024 → **114 on climate and energy** (official EP topic codes 3.70 environment and 3.60 energy).

**Answers.**
- **Group, not country.** An MEP takes the same position as group colleagues from other countries on 87% of votes, as
  compatriots from other groups on 60%, and as MEPs who share neither on 59%. 674 of 675 MEPs are closer to their group.
- **Every group votes almost as one:** 87% (PfE) to 97% (Greens/EFA). Non-attached MEPs: 62%.
- **Two blocs, EPP in between:** left and centre (The Left, Greens/EFA, S&D, Renew) against the right (ECR, PfE, ESN).
- **Climate is only a bit more divided:** the winning side gets 79% of the votes, against 82% on other topics.

**Dashboard:** <https://jecxk.github.io/Term_Project_1/> · **Poster:** [poster/poster_final_A0.pdf](poster/poster_final_A0.pdf)

## Folders

```
notebooks/climate_analysis.ipynb   the analysis
figures/                           charts saved by the notebook
dashboard/                         interactive dashboard: code, build script, README
poster/                            final poster (A0 PDF and PNG) and QR code to the dashboard
docs/                              copy of the dashboard served by GitHub Pages
data/raw/                          HowTheyVote.eu CSV files (not on GitHub, see below)
```

## Run it

1. Download the CSV export from <https://howtheyvote.eu> and put the files in `data/raw/`. The analysis needs
   `votes.csv`, `member_votes.csv`, `members.csv`, `oeil_subject_votes.csv` and `oeil_subjects.csv`.
2. Install the packages and open the notebook:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt jupyter
jupyter notebook notebooks/climate_analysis.ipynb
```

3. Rebuild the dashboard data after a change (about one minute), then copy the site to `docs/`:

```bash
python dashboard/build_data.py
cp dashboard/index.html dashboard/app.js dashboard/style.css dashboard/data.js docs/
```

GitHub Pages serves `docs/` from the `main` branch.
