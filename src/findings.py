"""Key results of the final group analysis, shown in the demo's "What we found" tab.

Source: EP-climate-votes 2/notebooks/climate_analysis.ipynb (114 final climate & energy votes of the
current Parliament vs 652 final votes on other topics, HowTheyVote.eu export of 12 Dec 2026).
The numbers are copied from the notebook output so the demo matches the poster exactly.
"""

# 1 – Group or country? Share of other MEPs taking the same position (114 votes, 675 MEPs)
AGREEMENT = {"Same group,\nother country": 87.0, "Same country,\nother group": 59.8, "Other group,\nother country": 59.2}
AGREEMENT_ONE_PER_LAW = (86.4, 62.4, 61.9)
MEPS_CLOSER_TO_GROUP = (674, 675)

# 2 – Group unity: share of members in the group's most common position (average over votes)
UNITY = {"GREEN_EFA": 96.8, "SD": 95.3, "EPP": 93.3, "ESN": 93.2, "RENEW": 91.8,
         "GUE_NGL": 89.6, "ECR": 88.7, "PFE": 86.5, "NI": 62.1}

# 3 – How often each group takes the same position as the EPP: (climate, other topics)
EPP_PARTNERS = {"RENEW": (88, 94), "SD": (78, 88), "ECR": (68, 69), "GREEN_EFA": (61, 78),
                "PFE": (51, 43), "ESN": (51, 22), "GUE_NGL": (48, 49)}

# 3 – Winning coalitions, % of votes: (climate, other topics)
COALITIONS = {"EPP + S&D + right": (51, 64), "EPP + S&D, without the right": (27, 23),
              "EPP + right, without S&D": (17, 6), "Other (EPP lost)": (5, 7)}

# 3 – Climate laws won by "EPP + right, without S&D"
RIGHT_WINS = [("Delay of the anti-deforestation law", "Nov 2024 – Dec 2025"),
              ("Cutting company sustainability reporting (Omnibus)", "Apr – Dec 2025"),
              ("Postponing methane-emission rules", "Oct – Nov 2026"),
              ("Lowering the protection of the wolf", "May 2025")]

# 4 – Average size of the winning side (%), lower = more divided: (all votes, one vote per law)
DIVISION = {"Agriculture": (77, 78), "Environment & energy": (78, 81), "EU institutions": (79, 79),
            "Industry": (82, 82), "Budget": (82, 83), "All other topics": (82, 83), "Employment": (83, 85),
            "Information & communication": (83, 87), "Trade": (85, 87),
            "Relations with other countries": (85, 86), "Foreign & security policy": (88, 88)}
