"""VoteMatch EU – matching a citizen with MEPs, political groups and countries.

Answers: {vote_id: +1 (Yes) / -1 (No) / None (no opinion)}.
Quiz matrix: +1 always means "Yes" to the question (votes with invert=True are sign-flipped).
Per-question score = 1 - |mep - answer| / 2  → same side 1, opposite 0, MEP abstained 0.5.
No-opinion answers and absent MEPs (NaN) are ignored.
Groups and countries are compared through their MAJORITY position on each question.
"""
import numpy as np
import pandas as pd

GROUPS = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN"]   # NI is not a group
LABEL = {"GUE_NGL": "The Left", "GREEN_EFA": "Greens/EFA", "SD": "S&D", "RENEW": "Renew", "EPP": "EPP",
         "ECR": "ECR", "PFE": "PfE", "ESN": "ESN", "NI": "Non-attached"}
VALUES = np.array([1.0, 0.0, -1.0])       # order used for majority counts: FOR, ABST, AGAINST


def load(data_dir="data"):
    quiz = pd.read_csv(f"{data_dir}/quiz.csv")
    quiz["question"] = quiz.question_text.fillna("").where(quiz.question_text.fillna("") != "", quiz.question_draft)
    M = pd.read_parquet(f"{data_dir}/matrix.parquet")
    M.columns = M.columns.astype(int)
    Mq = M[quiz.vote_id].copy()
    flip = quiz.set_index("vote_id").invert.astype(bool)
    Mq.loc[:, flip[flip].index] *= -1
    meps = pd.read_csv(f"{data_dir}/meps.csv").set_index("member_id").loc[Mq.index]
    return Mq, meps, quiz


def _counts(Mq_values, labels, keys):
    """counts[k, q, v] = number of MEPs with label k voting VALUES[v] on question q."""
    out = np.zeros((len(keys), Mq_values.shape[1], 3))
    for k, key in enumerate(keys):
        sub = Mq_values[labels == key]
        for v, val in enumerate(VALUES):
            out[k, :, v] = (sub == val).sum(axis=0)
    return out


def _profiles(counts):
    """Majority position per (key, question); NaN if nobody voted."""
    prof = VALUES[counts.argmax(axis=2)]
    prof[counts.sum(axis=2) == 0] = np.nan
    return prof


def _score(prof, a, w):
    """prof: (n, Q) positions; a: (Q,) answers with NaN = no opinion; w: (Q,) weights."""
    s = 1 - np.abs(prof - a) / 2
    valid = ~np.isnan(s)
    s = np.where(valid, s, 0.0)
    num = (s * w).sum(axis=1)
    den = (valid * w).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return num / den, valid.sum(axis=1)


class Matcher:
    def __init__(self, Mq, meps):
        self.Mq, self.meps = Mq, meps
        self.X = Mq.values
        self.qids = list(Mq.columns)
        self.groups = meps.group_code.values
        self.countries = meps.country_code.values
        self.country_keys = sorted(meps.country_code.unique())
        self.gcount = _counts(self.X, self.groups, GROUPS)
        self.ccount = _counts(self.X, self.countries, self.country_keys)

    def _vector(self, answers):
        a = np.array([np.nan if answers.get(q) is None else float(answers[q]) for q in self.qids])
        return a

    def group_scores(self, a, w=None, exclude_row=None, cols=None):
        """Fast path used by the validation: a is a vector over self.qids (or cols subset)."""
        cnt = self.gcount
        if exclude_row is not None:
            cnt = cnt.copy()
            g = GROUPS.index(self.groups[exclude_row]) if self.groups[exclude_row] in GROUPS else None
            if g is not None:
                x = self.X[exclude_row]
                for v, val in enumerate(VALUES):
                    cnt[g, :, v] -= (x == val)
        if cols is not None:
            cnt = cnt[:, cols, :]
        w = np.ones(len(a)) if w is None else w
        return _score(_profiles(cnt), a, w)[0]

    def match(self, answers, weights=None, min_common=15):
        """answers: {vote_id: +1/-1/None}; weights: {vote_id: 2.0} for 'important to me'."""
        a = self._vector(answers)
        w = np.array([float((weights or {}).get(q, 1.0)) for q in self.qids])
        n_answered = int((~np.isnan(a)).sum())
        mep_pct, n_common = _score(self.X, a, w)
        mep = self.meps[["first_name", "last_name", "country_code", "group_code"]].copy()
        mep["name"] = mep.first_name + " " + mep.last_name.str.title()
        mep["group"] = mep.group_code.map(LABEL)
        mep["pct"], mep["n_common"] = mep_pct * 100, n_common
        mep = mep[mep.n_common >= min(min_common, n_answered)].sort_values("pct", ascending=False)
        g_pct, _ = _score(_profiles(self.gcount), a, w)
        group = pd.DataFrame({"group_code": GROUPS, "group": [LABEL[g] for g in GROUPS], "pct": g_pct * 100})
        c_pct, _ = _score(_profiles(self.ccount), a, w)
        country = pd.DataFrame({"country_code": self.country_keys, "pct": c_pct * 100})
        return (mep[["name", "group", "group_code", "country_code", "pct", "n_common"]],
                group.sort_values("pct", ascending=False),
                country.sort_values("pct", ascending=False))


def project(answers, quiz, bundle):
    """Place a citizen on the PCA map using only the answered votes (least squares on the PCA loadings).
    answers: {vote_id: +1/-1/None} on the question scale; bundle: data/pca.joblib."""
    import numpy as np
    pca, sign, cols = bundle["pca"], bundle["pc1_sign"], bundle["columns"]
    flip = quiz.set_index("vote_id").invert.astype(bool)
    idx, y = [], []
    for q, v in answers.items():
        if v is not None:
            idx.append(cols.index(q))
            y.append(-v if flip[q] else v)          # back to the FOR/AGAINST scale used by the PCA
    W = pca.components_[:, idx].T
    z = np.linalg.lstsq(W, np.array(y, float) - pca.mean_[idx], rcond=None)[0]
    z[0] *= sign
    return z
