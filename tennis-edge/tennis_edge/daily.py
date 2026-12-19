"""Score today's matches against the bookmaker odds you enter."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .analysis import blend, fair, kelly
from .data import name_key
from .model import FEATURES, State, predict

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {
    "bankroll": 100.0,       # in your currency
    "min_edge": 0.04,        # minimum expected value per unit staked (4%)
    "kelly_fraction": 0.25,  # quarter Kelly
    "max_stake_pct": 0.02,   # never more than 2% of bankroll on one match
    "min_odds": 1.3,
    "max_odds": 5.0,
    "min_matches": 15,       # skip players the model has barely seen
}

TEMPLATE = """tour,surface,best_of,player1,player2,odds1,odds2,sharp1,sharp2
atp,Hard,3,Jannik Sinner,Carlos Alcaraz,1.85,1.95,,
wta,Hard,3,Sabalenka A.,Swiatek I.,1.70,2.10,1.74,2.18
"""


def config() -> dict:
    p = ROOT / "config.json"
    c = dict(DEFAULTS)
    if p.exists():
        c.update(json.loads(p.read_text()))
    return c


def run(path: Path) -> pd.DataFrame:
    cfg = config()
    st = State.load()
    t = pd.read_csv(path)
    t.columns = [c.strip().lower() for c in t.columns]
    for c in ("sharp1", "sharp2", "hand1", "hand2"):
        if c not in t:
            t[c] = np.nan
    today = pd.Timestamp(dt.date.today())
    if st.last_date is not None and (today - st.last_date).days > 10:
        print(f"! Ratings were last updated {st.last_date.date()}: run `fetch` + `train` for fresher data.\n")

    rows = []
    for r in t.itertuples(index=False):
        tour = str(r.tour).lower().strip()
        surface = str(r.surface).strip().title()
        k1, k2 = name_key(r.player1), name_key(r.player2)
        h1 = r.hand1 if isinstance(r.hand1, str) else "U"
        h2 = r.hand2 if isinstance(r.hand2, str) else "U"
        f = st.features(tour, k1, k2, surface, int(r.best_of), today, h1, h2)
        note = ""
        if min(f["n1"], f["n2"]) < cfg["min_matches"]:
            unknown = [p for p, n in ((r.player1, f["n1"]), (r.player2, f["n2"])) if n < cfg["min_matches"]]
            note = "too little history: " + ", ".join(unknown)
        p_model = float(predict(np.array([[f[c] for c in FEATURES]], float), st.coef)[0])
        p_sharp = fair(r.sharp1, r.sharp2) if pd.notna(r.sharp1) and pd.notna(r.sharp2) else np.nan
        p = float(blend(np.array([p_model]), np.array([p_sharp]), st.w_model)[0])
        book_margin = 100 * (1 / r.odds1 + 1 / r.odds2 - 1)
        for side, name, prob, odds in ((1, r.player1, p, r.odds1), (2, r.player2, 1 - p, r.odds2)):
            ev = prob * odds - 1
            stake = 0.0
            ok = not note and ev >= cfg["min_edge"] and cfg["min_odds"] <= odds <= cfg["max_odds"]
            if ok:
                stake = float(kelly(prob, odds, cfg["kelly_fraction"], cfg["max_stake_pct"])) * cfg["bankroll"]
            rows.append({
                "match": f"{r.player1} v {r.player2}",
                "pick": name,
                "hand_matchup": {1: "L v R", -1: "R v L", 0: ""}[f["lefty"] if side == 1 else -f["lefty"]],
                "model%": round(100 * (p_model if side == 1 else 1 - p_model), 1),
                "sharp%": round(100 * (p_sharp if side == 1 else 1 - p_sharp), 1) if pd.notna(p_sharp) else None,
                "final%": round(100 * prob, 1),
                "odds": odds,
                "fair_odds": round(1 / prob, 2),
                "EV%": round(100 * ev, 1),
                "stake": round(stake, 2),
                "BET": "YES" if stake > 0 else "",
                "book_margin%": round(book_margin, 1),
                "note": note,
            })
    out = pd.DataFrame(rows)
    rep = ROOT / "reports"
    rep.mkdir(exist_ok=True)
    out.to_csv(rep / f"picks_{today.date()}.csv", index=False)
    return out
