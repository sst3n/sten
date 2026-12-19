"""Factor studies and betting backtests.

The question for every factor is not "does it predict wins?" but "does the
market misprice it?". Lefties may well win more than their ranking says, but
if bookmakers already know that, betting on them makes no money. So every study
here compares results against the de-vigged Pinnacle price (the sharpest
closing line in the data), and reports what flat-staking the angle would have
returned at a soft book's prices.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .model import FEATURES, coef_se, fit_logit, usable


def fair(o1, o2):
    """Remove the bookmaker margin proportionally; returns p1."""
    i1, i2 = 1 / o1, 1 / o2
    return i1 / (i1 + i2)


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def logloss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def _se(p_hat, n):
    return np.sqrt(p_hat * (1 - p_hat) / max(n, 1))


# ---------------------------------------------------------------- factor report

def coefficients(m, F) -> pd.DataFrame:
    ok = usable(m, F) & ~m["retired"]
    X, y = F.loc[ok, FEATURES].to_numpy(float), m.loc[ok, "y"].to_numpy(float)
    w = fit_logit(X, y)
    se = coef_se(X, w)
    return pd.DataFrame({"coef": w, "se": se, "z": w / se}, index=FEATURES).round(3)


def _angle_table(df: pd.DataFrame, back_p1: pd.Series, groups, book: str) -> pd.DataFrame:
    """For matches in df, back the side flagged by back_p1 (True = player 1).
    Report win rate vs Elo-expected vs market-expected, and flat-stake ROI."""
    d = df.copy()
    d["won"] = np.where(back_p1, d["y"], 1 - d["y"])
    d["elo_exp"] = np.where(back_p1, d["elo_p"], 1 - d["elo_p"])
    d["mkt_exp"] = np.where(back_p1, d["ps_fair"], 1 - d["ps_fair"])
    d["odds"] = np.where(back_p1, d[f"{book}_1"], d[f"{book}_2"])
    d = d[d["odds"].notna() & d["mkt_exp"].notna() & ~d["retired"]]
    d["pnl"] = np.where(d["won"] == 1, d["odds"] - 1, -1.0)

    def summarise(g):
        n = len(g)
        win = g["won"].mean()
        return pd.Series({
            "matches": n,
            "win%": 100 * win,
            "elo_exp%": 100 * g["elo_exp"].mean(),
            "market_exp%": 100 * g["mkt_exp"].mean(),
            "vs_market_pp": 100 * (win - g["mkt_exp"].mean()),
            "±2se_pp": 200 * _se(win, n),
            f"ROI%@{book}": 100 * g["pnl"].mean(),
        })
    out = d.groupby(groups).apply(summarise, include_groups=False) if groups else summarise(d).to_frame("all").T
    return out.round(1)


def factor_report(m: pd.DataFrame, F: pd.DataFrame, book: str = "Max") -> dict[str, pd.DataFrame]:
    d = pd.concat([m, F], axis=1)
    d = d[usable(m, F)]
    d["ps_fair"] = fair(d["PS_1"], d["PS_2"])
    r = {}

    r["model coefficients (z>2 = real effect beyond Elo)"] = coefficients(m, F)

    lr = d[d["lefty"] != 0]
    r["LEFTY vs RIGHTY: back the lefty"] = _angle_table(lr, lr["lefty"] == 1, ["tour", "surface"], book)
    r["LEFTY vs RIGHTY: all surfaces"] = _angle_table(lr, lr["lefty"] == 1, ["tour"], book)

    fav = d["ps_fair"] >= 0.5
    d["fav_bucket"] = pd.cut(np.maximum(d["ps_fair"], 1 - d["ps_fair"]),
                             [0.5, 0.6, 0.7, 0.8, 0.9, 1.0], include_lowest=True)
    r["FAVOURITE-LONGSHOT: back the favourite, by fair prob"] = _angle_table(d, fav, ["tour", "fav_bucket"], book)
    r["FAVOURITE-LONGSHOT: back the underdog"] = _angle_table(d, ~fav, ["tour", "fav_bucket"], book)

    bo5 = d[d["best_of"] == 5]
    if len(bo5):
        r["BEST-OF-5: back the favourite"] = _angle_table(bo5, bo5["ps_fair"] >= 0.5, ["fav_bucket"], book)

    tired = d[d["load7"] != 0]
    r["FATIGUE: back the fresher player (fewer matches in 7 days)"] = _angle_table(
        tired, tired["load7"] < 0, ["tour", "surface"], book)

    rust = d[d["rust"] != 0]
    r["RUST: back the player who was NOT idle 45+ days"] = _angle_table(rust, rust["rust"] < 0, ["tour"], book)

    d["elo_vs_mkt"] = d["elo_p"] - d["ps_fair"]
    big = d[d["elo_vs_mkt"].abs() > 0.08]
    r["ELO DISAGREES WITH MARKET by >8pp: back Elo's side"] = _angle_table(
        big, big["elo_vs_mkt"] > 0, ["tour"], book)
    return r


# ---------------------------------------------------------------- backtest

def blend(p_model, p_market, w_model):
    """Combine in log-odds space. With no sharp price, use the model alone."""
    out = 1 / (1 + np.exp(-(w_model * logit(p_model) + (1 - w_model) * logit(p_market))))
    return np.where(np.isnan(p_market), p_model, out)


def best_blend(p_model, p_market, y) -> tuple[float, pd.DataFrame]:
    ok = ~np.isnan(p_model) & ~np.isnan(p_market)
    rows = []
    for w in np.round(np.arange(0, 1.01, 0.1), 1):
        rows.append({"model_weight": w, "logloss": logloss(blend(p_model[ok], p_market[ok], w), y[ok])})
    t = pd.DataFrame(rows)
    return float(t.loc[t["logloss"].idxmin(), "model_weight"]), t.round(5)


def kelly(p, odds, fraction, cap):
    f = (p * odds - 1) / (odds - 1)
    return np.clip(f * fraction, 0, cap)


def backtest(m, p_model, book="B365", min_edge=0.03, kelly_frac=0.25, cap=0.02,
             use_sharp=True, w_model=None, min_odds=1.3, max_odds=5.0):
    """Simulate betting `book`'s prices whenever our probability beats them by
    `min_edge` (expected value). Retirements are treated as void (stake back),
    which matches most books' rule when the first set wasn't finished; check
    Vivatbet's own rule."""
    d = m.copy()
    d["p_model"] = p_model
    d["ps_fair"] = fair(d["PS_1"], d["PS_2"])
    d = d[d["p_model"].notna() & d[f"{book}_1"].notna() & d[f"{book}_2"].notna()]

    if use_sharp:
        if w_model is None:
            w_model, _ = best_blend(d["p_model"].to_numpy(), d["ps_fair"].to_numpy(), d["y"].to_numpy())
        d["p"] = blend(d["p_model"].to_numpy(), d["ps_fair"].to_numpy(), w_model)
    else:
        d["p"] = d["p_model"]

    bets = []
    for side, col_p, col_o, won in ((1, "p", f"{book}_1", d["y"]), (2, None, f"{book}_2", 1 - d["y"])):
        p = d["p"] if side == 1 else 1 - d["p"]
        o = d[col_o]
        ev = p * o - 1
        sel = (ev >= min_edge) & (o >= min_odds) & (o <= max_odds)
        b = d[sel].copy()
        b["side"], b["prob"], b["odds"], b["ev"], b["won"] = side, p[sel], o[sel], ev[sel], won[sel]
        b["sharp_close"] = np.where(side == 1, 1 / b["ps_fair"], 1 / (1 - b["ps_fair"]))
        bets.append(b)
    b = pd.concat(bets).sort_values("date")
    b["stake"] = kelly(b["prob"], b["odds"], kelly_frac, cap)
    b["pnl"] = np.where(b["retired"], 0.0, np.where(b["won"] == 1, b["stake"] * (b["odds"] - 1), -b["stake"]))
    b["flat_pnl"] = np.where(b["retired"], 0.0, np.where(b["won"] == 1, b["odds"] - 1, -1.0))
    # Closing-line value: did we get a better price than the sharp fair close?
    b["clv%"] = 100 * (b["odds"] / b["sharp_close"] - 1)

    def summ(g):
        return pd.Series({
            "bets": len(g),
            "avg_odds": g["odds"].mean(),
            "hit%": 100 * g["won"].mean(),
            "flat_ROI%": 100 * g["flat_pnl"].mean(),
            "kelly_ROI%": 100 * g["pnl"].sum() / max(g["stake"].sum(), 1e-9),
            "bankroll_growth%": 100 * g["pnl"].sum(),
            "avg_CLV%": g["clv%"].mean(),
        })
    by_year = b.groupby(b["date"].dt.year).apply(summ, include_groups=False).round(2)
    by_tour = b.groupby("tour").apply(summ, include_groups=False).round(2)
    total = summ(b).to_frame("ALL").T.round(2)
    return {"w_model": w_model, "bets": b, "by_year": by_year, "by_tour": by_tour, "total": total}
