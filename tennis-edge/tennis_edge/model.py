"""Ratings, features and the win-probability model.

Everything is computed walk-forward: each match's features use only matches
played before it, so backtests never peek at the future.

Model = logistic regression on top of Elo. Elo carries almost all the signal;
the extra terms (handedness, surface, fatigue, best-of-5, experience) are only
kept if the fit gives them weight, and their coefficients are printed so you can
see whether e.g. "lefty vs righty" actually adds anything beyond ratings.
"""
from __future__ import annotations

import math
import pickle
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from .data import name_key

from .data import DATA_DIR
STATE_PATH = DATA_DIR / "model_state.pkl"

FEATURES = [
    "elo_diff",        # overall Elo difference / 400
    "selo_diff",       # surface Elo difference / 400
    "elo_bo5",         # elo_diff in best-of-5 (favourites convert more often)
    "lefty",           # +1 p1 lefty vs righty, -1 reverse, 0 otherwise
    "lefty_grass",     # lefty * grass
    "lefty_clay",      # lefty * clay
    "load7",           # matches in previous 7 days, p1 - p2 (fatigue)
    "rust",            # +1 if p1 idle > 45 days, -1 if p2 is, 0 otherwise
    "exp_diff",        # log(1+career matches) difference (rating reliability)
    "h2h",             # head-to-head balance, shrunk toward 0
]


def k_factor(n: int) -> float:
    return 250.0 / (n + 5) ** 0.4


def expected(r1: float, r2: float) -> float:
    return 1.0 / (1.0 + 10 ** ((r2 - r1) / 400.0))


@dataclass
class State:
    elo: dict = field(default_factory=lambda: defaultdict(lambda: 1500.0))
    selo: dict = field(default_factory=lambda: defaultdict(lambda: 1500.0))
    n: dict = field(default_factory=lambda: defaultdict(int))
    sn: dict = field(default_factory=lambda: defaultdict(int))
    recent: dict = field(default_factory=lambda: defaultdict(lambda: deque(maxlen=20)))
    h2h: dict = field(default_factory=lambda: defaultdict(int))
    hand: dict = field(default_factory=dict)
    display: dict = field(default_factory=dict)
    coef: np.ndarray | None = None
    w_model: float = 1.0
    last_date: pd.Timestamp | None = None

    # pickling defaultdicts with lambdas fails, so convert on save/load
    def save(self, path: Path = STATE_PATH) -> None:
        d = {k: (dict(v) if isinstance(v, defaultdict) else v) for k, v in self.__dict__.items()}
        d["recent"] = {k: list(v) for k, v in self.recent.items()}
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(pickle.dumps(d))

    @classmethod
    def load(cls, path: Path = STATE_PATH) -> "State":
        if not path.exists():
            raise SystemExit("No trained model yet. Run:  python -m tennis_edge train")
        d = pickle.loads(path.read_bytes())
        s = cls()
        for k in ("elo", "selo", "n", "sn", "h2h"):
            getattr(s, k).update(d[k])
        for k, v in d["recent"].items():
            s.recent[k].extend(v)
        s.hand, s.display, s.coef, s.last_date = d["hand"], d["display"], d["coef"], d["last_date"]
        s.w_model = d.get("w_model", 1.0)
        return s

    # ---------------------------------------------------------------- features
    def features(self, tour, p1, p2, surface, best_of, date, h1="U", h2="U") -> dict:
        a, b = f"{tour}:{p1}", f"{tour}:{p2}"
        sa, sb = f"{a}|{surface}", f"{b}|{surface}"
        h1 = h1 if h1 != "U" else self.hand.get(a, "U")
        h2 = h2 if h2 != "U" else self.hand.get(b, "U")
        lefty = (1 if (h1, h2) == ("L", "R") else -1 if (h1, h2) == ("R", "L") else 0)

        def load7(k):
            return sum(1 for d in self.recent[k] if 0 <= (date - d).days <= 7)

        def idle(k):
            r = self.recent[k]
            return bool(r) and (date - r[-1]).days > 45

        hk = (a, b) if a < b else (b, a)
        h2h_bal = self.h2h[hk + ("w1",)] - self.h2h[hk + ("w2",)]
        if a > b:
            h2h_bal = -h2h_bal
        h2h_n = self.h2h[hk + ("w1",)] + self.h2h[hk + ("w2",)]

        # surface rating = average of surface-specific and overall Elo
        s1 = 0.5 * (self.selo[sa] + self.elo[a])
        s2 = 0.5 * (self.selo[sb] + self.elo[b])
        ed = (self.elo[a] - self.elo[b]) / 400.0
        return {
            "elo_diff": ed,
            "selo_diff": (s1 - s2) / 400.0,
            "elo_bo5": ed * (best_of == 5),
            "lefty": lefty,
            "lefty_grass": lefty * (surface == "Grass"),
            "lefty_clay": lefty * (surface == "Clay"),
            "load7": load7(a) - load7(b),
            "rust": int(idle(a)) - int(idle(b)),
            "exp_diff": math.log1p(self.n[a]) - math.log1p(self.n[b]),
            "h2h": h2h_bal / (h2h_n + 4),
            "elo_p": expected(s1, s2),          # plain surface-Elo probability
            "n1": self.n[a], "n2": self.n[b],
        }

    def update(self, tour, p1, p2, surface, date, y, retired=False) -> None:
        a, b = f"{tour}:{p1}", f"{tour}:{p2}"
        sa, sb = f"{a}|{surface}", f"{b}|{surface}"
        w = 0.5 if retired else 1.0
        e = expected(self.elo[a], self.elo[b])
        es = expected(self.selo[sa], self.selo[sb])
        ka, kb = k_factor(self.n[a]), k_factor(self.n[b])
        ksa, ksb = k_factor(self.sn[sa]), k_factor(self.sn[sb])
        self.elo[a] += w * ka * (y - e)
        self.elo[b] -= w * kb * (y - e)
        self.selo[sa] += w * ksa * (y - es)
        self.selo[sb] -= w * ksb * (y - es)
        for k in (a, b):
            self.n[k] += 1
            self.recent[k].append(date)
        self.sn[sa] += 1
        self.sn[sb] += 1
        hk = (a, b) if a < b else (b, a)
        winner_first = (y == 1) == (a < b)
        self.h2h[hk + ("w1" if winner_first else "w2",)] += 1
        self.last_date = date


def build_features(m: pd.DataFrame) -> tuple[pd.DataFrame, State]:
    """Run through every match in date order; return pre-match features per row
    and the final rating state."""
    st = State()
    rows = []
    for r in m.itertuples(index=False):
        k1, k2 = name_key(r.p1), name_key(r.p2)
        for k, h, disp in ((k1, r.p1_hand, r.p1), (k2, r.p2_hand, r.p2)):
            if h in ("L", "R"):
                st.hand[f"{r.tour}:{k}"] = h
            st.display[f"{r.tour}:{k}"] = disp
        rows.append(st.features(r.tour, k1, k2, r.surface, r.best_of, r.date, r.p1_hand, r.p2_hand))
        st.update(r.tour, k1, k2, r.surface, r.date, r.y, r.retired)
    return pd.DataFrame(rows, index=m.index), st


# ---------------------------------------------------------------- logistic fit

def fit_logit(X: np.ndarray, y: np.ndarray, l2: float = 1.0, iters: int = 50) -> np.ndarray:
    """Newton-Raphson logistic regression with an L2 penalty (no intercept:
    player order is arbitrary so the intercept is 0 by symmetry)."""
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + l2 * w
        H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(len(w))
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return w


def coef_se(X: np.ndarray, w: np.ndarray, l2: float = 1.0) -> np.ndarray:
    p = 1 / (1 + np.exp(-X @ w))
    H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(len(w))
    return np.sqrt(np.diag(np.linalg.inv(H)))


def predict(X: np.ndarray, w: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-X @ w))


def usable(m: pd.DataFrame, F: pd.DataFrame, min_matches: int = 10) -> pd.Series:
    """Rows where both players have enough history for ratings to mean much."""
    return (F["n1"] >= min_matches) & (F["n2"] >= min_matches)


def walk_forward(m: pd.DataFrame, F: pd.DataFrame, min_train_years: int = 2) -> pd.Series:
    """Out-of-sample model probability for every match: for each season, fit on
    all earlier seasons only."""
    years = m["date"].dt.year
    ok = usable(m, F)
    p = pd.Series(np.nan, index=m.index)
    for yr in sorted(years.unique())[min_train_years:]:
        tr = ok & (years < yr) & ~m["retired"]
        te = years == yr
        w = fit_logit(F.loc[tr, FEATURES].to_numpy(float), m.loc[tr, "y"].to_numpy(float))
        p[te] = predict(F.loc[te, FEATURES].to_numpy(float), w)
    return p
