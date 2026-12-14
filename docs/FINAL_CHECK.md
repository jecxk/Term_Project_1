# Final check before the presentation

## A. Reproducibility
Re-running `src/01` → `06` from scratch gives the same results: 114 votes, 705 MEPs, the same 25 questions,
top-1 = 78.2% / top-2 = 93.5% (25 questions, no noise). Automated app test: the three sample citizens give
Greens/EFA, PfE and EPP first.

## B. The six required steps (course slide 22)

| Step | Where | Status |
|---|---|---|
| 1. Dataset | HowTheyVote.eu, 25,962 votes, 18.4 M individual votes; scope 114 votes / 79 laws / 705 MEPs | ✅ |
| 2. Process behind the data | F1 (Actors → Mechanism → Recorded data → Outcome); "did not vote ≠ abstention" | ✅ |
| 3. Questions | Can 25 real votes place a citizen with the right MEPs, groups and countries? (+ two camps? group or country? how many questions?) | ✅ |
| 4. Methods | Agreement Index, group agreement, PCA, k-means + ARI/NMI, divisiveness, matching, leave-one-out validation | ✅ |
| 5. Solution | `app.py` (Streamlit), sample-citizen buttons, live results | ✅ |
| 6. Communication | A0 poster `poster/poster_A0.pdf`, `docs/PROJECT_SUMMARY.pdf`, live demo | ✅ (QR code missing) |

## C. Still to do
1. QR code on the poster (repo or demo video).
2. Daily progress log (who did what, each day).
3. Optional: question 196438 (ETS market stability reserve) is still flagged `needs_check` – the wording follows the official title.

## D. Three questions the jury is likely to ask

**Q1. Why not compare citizens with party manifestos, like existing Vote Match tools?**
Manifestos say what parties promise; roll-call votes show what MEPs actually did, and on climate the two can differ
(e.g. the delays of the Deforestation Regulation and the methane rules). Votes are also comparable across the 27 countries
because every MEP votes on the same text.

**Q2. How do you know the matching works without real users?**
We built 679 simulated citizens from real MEPs (their votes as answers, the MEP left out of their group's profile) and added
up to 40% random answers. With 25 questions the right group comes first 78% of the time (58% with 20% random answers),
against 12.5% by chance; mistakes go to neighbouring groups, e.g. Renew to S&D or EPP.

**Q3. How did you choose the 25 questions, and doesn't rewriting them bias the result?**
We ranked the 114 final votes by divisiveness (close result × united groups), kept one vote per law and removed procedural
votes. Each question is written from the official title and checked on HowTheyVote/OEIL; when "Yes" means voting Against
(e.g. rejections) we flip the sign, and the real vote is shown next to every question in the app.

*Backup:* **Why don't absent MEPs count as abstaining?** Not voting is not a position: abstention is a recorded choice,
absence may be illness or a clash. We treat it as missing and require at least 15 shared questions.

## E. Three-minute demo script (rehearse twice, once with a visitor)
1. (30 s) Problem: citizens hear promises, not how MEPs really vote → point to F1.
2. (60 s) PCA map and agreement grid: two camps, EPP in between; MEPs vote by group, not country (ARI 0.67 vs 0.06).
3. (60 s) Visitor takes the quiz on the laptop (or click 🌿 then 🏭 and watch the star jump camps).
4. (30 s) "With 25 questions the app ranks the right group first 78% of the time, against 12.5% by chance."

**Before the session:** start the app (`.venv/bin/streamlit run app.py`) – it runs offline; charge the laptop; keep app
screenshots (`docs/img/`) as a backup.
