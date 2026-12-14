# Poster text – VoteMatch EU (A0 portrait)

All numbers below come from our own scripts (`src/01`–`05`) on the HowTheyVote.eu export of 12 Dec 2026.
Layout: see PIPELINE_EN.md section 4. Group colours are the same in every figure.

---

## TITLE
**Who in the European Parliament votes like YOU?**
*VoteMatch EU – matching citizens with MEPs on climate, environment & energy*

Ali · Keyhan · Bach — Master MIAGE 2IS, Université Toulouse Capitole
Supervisor: Juan Ignacio Zambrano  ·  [UT Capitole logo]  ·  [QR code → demo / repo]

---

## MOTIVATION
Citizens hear campaign promises, but rarely see how their representatives actually vote.
Voting Advice Applications compare you with party manifestos – what parties *say*.
The European Parliament publishes every roll-call vote of every MEP.
We use these **real votes** to show citizens who in Parliament really decides like them
on climate, environment and energy.

## QUESTION
**Can 25 real votes tell a citizen which MEPs, political groups and countries share
their views on climate and energy?**

## DATA
- **HowTheyVote.eu** open data (ODbL), roll-call votes July 2019 – November 2026
- **25,962** roll-call votes · **18.4 million** individual MEP votes · 1,275 MEPs
- Topics from the EP Legislative Observatory (OEIL): codes 3.70 *environment* and 3.60 *energy*
- **Our scope:** 114 final votes since July 2024 (10th term) on **79 laws**
- **705 MEPs** present in more than half of these votes · 8 political groups (+ non-attached)
- Encoding: For = +1 · Against = −1 · Abstention = 0 · **Did not vote = missing** (not abstention!)

## PROCESS (caption F1)
MEPs (actors) vote in plenary by roll-call (mechanism). Each MEP's For / Against /
Abstain is recorded publicly. A text passes with a majority of votes cast (outcome).

## METHOD
1. Build the MEP × vote matrix (705 × 114).
2. Measure group cohesion (Agreement Index) and group-to-group agreement.
3. Project MEPs on a 2-D map with PCA.
4. Cluster with k-means; compare clusters with groups and countries (ARI).
5. Pick 25 divisive votes, one per law, rewrite as questions.
6. Match citizens to MEPs; validate with 679 simulated citizens.

*(F2 caption: Each MEP is a vector of votes – green For, red Against, yellow Abstain, grey absent.)*

## RESULTS – figure captions

**F5 – Climate map of the Parliament (main figure)**
Two camps: Left, Greens, S&D and Renew versus ECR, PfE and ESN. EPP sits between them.
PC1 explains 38.9% of variance, PC2 17.8%; k-means works best with k = 2 (silhouette).

**F4 – Who votes with whom?**
Greens and PfE share the majority position on only 22% of votes; PfE and ESN on 89%.
EPP agrees with Renew 88%, S&D 78%, ECR 68%: the kingmaker.

**F3 – Group cohesion**
All groups are highly united (Agreement Index 0.80–0.95). Greens are most cohesive (0.95),
PfE least (0.80).

**F6 – Group or country?**
k-means clusters match political groups (ARI 0.67, NMI 0.77), not countries (ARI 0.06,
NMI 0.20). MEPs vote by group, not by nationality.

**F7 – Why these 25 questions?**
We kept the most divisive final votes, e.g. the sustainability-reporting Omnibus,
methane rules and the Deforestation Regulation delay – where groups truly disagree.

**F8 – How many questions are enough?**
With 25 answers, the right group ranks first for 78% of simulated citizens (58% with 20%
random errors), versus 12.5% by chance. 5 questions: 26%.

**F9 – The demo** *(screenshot of app.py + QR code)*
Answer 25 questions → % agreement with each group, your closest MEPs and countries,
and your star on the PCA map.

## TAKE-HOME MESSAGE
On climate and energy, MEPs vote by political group, not by country, and the Parliament
splits into two camps with EPP as the swing group.
Because groups are so cohesive, 25 real votes are enough to place a citizen in the right camp.

## LIMITS
- Only recorded roll-call plenary votes; committee work and secret votes are not covered.
- Our questions rewrite legal texts in plain words and may shift their meaning.
- Validation uses simulated citizens built from MEPs, not real users; centrist profiles (Renew) are hardest to match.
- The name is close to the existing "Vote Match" network of voting advice tools.

## REFERENCES
- HowTheyVote.eu, *European Parliament roll-call vote data*, export 12 Dec 2026, ODbL licence.
- European Parliament, *Legislative Observatory (OEIL)*, oeil.secure.europarl.europa.eu.
- Hix, S., Noury, A. & Roland, G. (2007). *Democratic Politics in the European Parliament*. Cambridge University Press (Agreement Index).
- Pedregosa et al. (2011). Scikit-learn: Machine Learning in Python. *JMLR* 12 (PCA, k-means, ARI).
