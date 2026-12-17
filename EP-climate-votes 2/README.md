# Party or country? How the European Parliament votes on climate and energy

Ali · Keyhan · Bach — Master MIAGE 2IS, Université Toulouse Capitole.

**Question:** on climate and energy, do Members of the European Parliament vote along European political group lines or
along national lines? (1) group or country, (2) how united each group is, (3) is climate more divisive than other domains.

| Folder | Content |
|---|---|
| `notebooks/climate_analysis.ipynb` | the analysis (data: HowTheyVote.eu export of 12 Dec 2026, in `data/raw/`, not committed) |
| `figures/` | charts saved by the notebook |
| `dashboard/` | interactive dashboard (desktop + phone): `build_data.py` re-runs the notebook's methods on the raw CSVs → `data.js`; `index.html` · `app.js` · `style.css` draw it (no library) |
| `poster/poster_final_A2.pdf`, `poster_final_A0.pdf`, `poster_final_preview.png` | final poster (Canva design) |
| `poster/eu_theme/` | poster source (HTML + `make_charts.py`), A3 export |
| `poster/qr_dashboard.svg` / `.png` | QR code to the dashboard, <https://jecxk.github.io/Term_Project_1/> |

**Answer:** MEPs vote with their group, not their country: 87% agreement with group colleagues from other countries vs
60% with compatriots from other groups (59% with MEPs who share neither); 674 of 675 MEPs. Groups are 87–97% united.
Climate is only slightly more divided than other topics (winning side 78% vs 82%).
