# VoteMatch EU – Data model and research findings

This document explains **what the data is**, **how the tables link together**, and **what we found** when we used it to answer our research questions. The quiz app is built on top of this analysis, but the analysis is the core of the project.

Scripts: `src/07_domains.py` (analysis), `src/08_data_model.py` (schema figure).

---

## 1. The research questions (our "problematic")

> **RQ1. On climate, environment and energy, do MEPs vote along their European party group, or along the interests of their home country?**
> **RQ2. Does this domain reshape coalitions, meaning which groups form the winning majority, compared with other policy domains?**

To answer "is climate different?", we need a **baseline**. So the domain analysis uses **all 758 final votes of the current Parliament** (since 16 July 2024) that carry a topic code. It compares *Climate & energy* (114 votes) with 8 other domains and with "all other votes" (644).

---

## 2. The data: HowTheyVote.eu

* Source: HowTheyVote.eu open data export (ODbL licence), downloaded 12 Dec 2026.
* 20 CSV tables, covering every roll-call vote of the European Parliament from July 2019 to November 2026.
* All tables are joined by IDs.

![Data model](../figures/F0_data_model.png)

### 2.1 The 7 tables we use

| Table | One row is… | Rows | Key columns | Links to |
|---|---|---:|---|---|
| **member_votes** (fact table) | one MEP's position on one vote | 18,417,130 | `vote_id`, `member_id`, `position`, `group_code`, `country_code` | votes, members, groups, countries |
| **votes** | one roll-call vote | 25,962 | `id`, `timestamp`, `display_title`, `is_main`, `result` | – |
| **members** | one MEP | 1,280 | `id`, names, `country_code` | countries |
| **groups** | one political group | 11 | `code`, `label` | – |
| **countries** | one member state | 28 | `code`, `label` | – |
| **oeil_subject_votes** | one topic tag on one vote (a vote can have several) | 49,045 | `vote_id`, `oeil_subject_code` | votes, oeil_subjects |
| **oeil_subjects** | one topic of the EP Legislative Observatory | 379 | `code` (e.g. `3.70.03`), `label` (e.g. *Climate change*) | – |

### 2.2 The links (in plain words)

* **votes 1 → N member_votes**: each vote has about 720 rows, one per MEP. Each row says FOR, AGAINST, ABSTENTION or DID_NOT_VOTE.
* **members 1 → N member_votes**: each MEP appears once per vote.
* **member_votes → groups / countries**: each row stores the MEP's group and country *at the time of the vote*. This matters because some MEPs change group during the term. We never need `group_memberships` to know an MEP's group on a given day.
* **votes 1 → N oeil_subject_votes N → 1 oeil_subjects**: this is a **many-to-many** link. One vote can have several topics, and one topic covers many votes. This is how we find "climate" votes.

The `groups_required_for_majority` table (minimal sets of groups needed to win) only exists for some procedure types. So for RQ2 we compute the winning side of **every** vote ourselves, from `member_votes`.

### 2.3 Tables we did not use, and why

| Table(s) | Why not |
|---|---|
| eurovoc_concept(s)_votes, geo_area(s)_votes | Other tagging systems. OEIL subjects are the official EP policy areas, so we use only those. |
| responsible_committee_votes, committees | Committee in charge. This is an interesting alternative way to define the domain (e.g. ENVI committee), but we kept OEIL. |
| amendment_authors_votes, amendment_urls | We study final votes only, not amendments. |
| national_parties, national_party_memberships, group_memberships | `member_votes` already holds group and country at vote time. National parties would be a next step: does an MEP follow the national party or the EU group? |

### 2.4 From raw data to our dataset

```
member_votes 18.4 M rows ── votes 25,962 (2019–2026)
   │  keep votes since 16 Jul 2024 (10th term)          → current Parliament
   │  keep is_main = true  (the final vote on a text)   → 766 final votes
   │  keep votes with an OEIL topic                      → 758  ← domain comparison (RQ1, RQ2)
   │  keep topic 3.70.* (environment) or 3.60.* (energy) → 114 votes on 79 laws ← climate map & quiz
   ▼
MEP × vote matrix: 705 MEPs × 114 votes,  FOR = +1, AGAINST = −1, ABSTENTION = 0, absent = empty
```

The domains used for comparison are taken from the 2nd level of the OEIL code: Agriculture 3.10, Industry 3.40, Transport 3.20, Social & employment 4.10 + 4.15, Migration & justice 7.10 + 7.30, Trade 6.20, Foreign policy 6.10, Budget 8.70. A vote with several topic codes counts in each matching domain.

---

## 3. RQ1 – Party group or country?

We use two measures. Both are computed for each vote and then averaged over the votes in a domain:

1. **Share of the vote explained (eta², η²).** This tells you how much of the spread in positions (FOR / AGAINST / ABSTENTION) you can predict just by knowing the MEP's *group*. We do the same with the MEP's *country*. 100% would mean "everyone in the same group votes the same way". (Note: the country figure also partly reflects the mix of groups within each country, so it is an upper bound for the national effect.)
2. **Conflict cases.** For every MEP on every vote we compute two "lines":
   - the **group line**: the position chosen by most of the other MEPs in the same group;
   - the **national line**: the position chosen by most of the other MEPs from the same country.

   When the two lines **disagree** (98,000 cases in total), we check which one the MEP followed.

![Party vs country](../figures/F10_party_vs_country.png)

| Domain | Votes | Explained by group | Explained by country | Followed group (in conflicts) | Followed country (in conflicts) |
|---|---:|---:|---:|---:|---:|
| **Climate & energy** | 114 | **67%** | 14% | **81%** | 13% |
| Industry | 59 | 69% | 13% | 79% | 12% |
| Budget | 100 | 66% | 14% | 80% | 10% |
| Foreign policy | 135 | 60% | 14% | 74% | 15% |
| Trade | 65 | 60% | 17% | 70% | 20% |
| **Agriculture** | 75 | **48%** | **20%** | **66%** | **29%** |
| All other votes | 644 | 62% | 15% | 74% | 16% |

**Answer:** on climate and energy, MEPs vote **by party group, not by country**. Climate & energy is one of the most party-driven domains (81% follow the group in a conflict, against 74% elsewhere). **Agriculture is the exception**: there, national interest matters about twice as much (29% follow their country), especially on GMO authorisations.

The clustering result points the same way (`03_analysis.py`). k-means clusters of MEPs on the 114 climate votes match political groups well (ARI 0.67) and countries hardly at all (ARI 0.06).

---

## 4. RQ2 – Does the domain reshape coalitions?

For each final vote we find the **winning side**: FOR if the text was adopted, AGAINST if it was rejected. A group is "on the winning side" if most of its MEPs voted that way. We then classify the winning majority:

* **Centre**: EPP and S&D both win (the classic "grand coalition", usually with Renew).
* **Right**: EPP wins **without** S&D, i.e. with ECR, PfE and/or ESN.
* **Left**: S&D wins **without** EPP.

![Coalitions by domain](../figures/F11_coalitions.png)

| Domain | Centre | Right (EPP without S&D) | Left (S&D without EPP) |
|---|---:|---:|---:|
| **Climate & energy** | 78% | **18%** | 4% |
| Migration & justice | 72% | **28%** | 0% |
| Agriculture | 43% | 12% | **45%** |
| Foreign policy, Budget, Industry, Trade, Social, Transport | 93–96% | 0–6% | 0–4% |
| All other votes | 88% | 6% | 6% |

**Answer: yes.** In most domains the centre (EPP + S&D) wins more than 9 votes out of 10. On **climate & energy, about 1 vote in 5 is won by a right-leaning majority** (EPP + ECR + PfE, with S&D on the losing side). That is three times the rate in other domains. Only migration is higher. These votes are mostly **delays and simplifications** of Green Deal laws:

* the Deforestation Regulation (delay, 2024 and 2025);
* the CSRD / due-diligence "Omnibus";
* methane-emission rules (postponement);
* the wolf protection status;
* the Omnibus on environmental assessments (2026).

![Right-leaning majorities over time](../figures/F12_coalitions_time.png)

Over the term, the share of right-leaning wins on climate & energy rose from 10% (2nd half of 2024) to about 20% (2025 and 2nd half of 2026). In the other domains it stayed between 4% and 8%.

![Winning side by group](../figures/F13_win_rate.png)

**Who gains and who loses on climate & energy, compared with other domains:**

* Greens/EFA: 84% → **65%** on the winning side.
* S&D: 94% → **82%**.
* ESN (far right): 26% → **50%**.
* EPP: 96%. It is almost always on the winning side; it is the **kingmaker** that chooses between a centre majority and a right majority.

---

## 5. Key messages for the poster

1. **Party beats country.** On climate & energy, the political group explains 67% of how an MEP votes, and the country explains 14%. Agriculture is the domain where national interest matters most.
2. **Climate is where the centre breaks.** About 1 climate/energy vote in 5 is won by EPP with the right, without S&D. In other domains this happens about 1 time in 16.
3. **EPP decides.** It is on the winning side 96% of the time and can build a majority either with the centre-left or with the right.
4. **The quiz app** uses the same data. Because positions are so party-driven, 25 answers are enough to identify a citizen's closest group 78% of the time.

## 6. Limits

* `is_main` is a HowTheyVote classification, not an official EP label, so a few final votes may be missing.
* Domains are defined by OEIL topic codes, and one vote can belong to several domains.
* "Majority of colleagues" includes abstentions as a position. Ties are left out of the conflict analysis.
* Country eta² includes the effect of each country's group composition, so it slightly overstates the pure national effect.
