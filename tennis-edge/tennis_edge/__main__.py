"""python -m tennis_edge <command>

  fetch [--from 2015]     download match + odds history and player handedness
  train                   rebuild ratings, fit model, write factor + backtest reports
  template                write an example today.csv to fill in
  picks [today.csv]       score today's matches against your bookmaker's odds
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis, daily, data, model

ROOT = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)


def md(df: pd.DataFrame) -> str:
    return "```\n" + df.to_string() + "\n```\n"


def cmd_train(a):
    m = data.load_matches(first_year=a.first_year)
    print(f"{len(m):,} matches {m.date.min().date()} → {m.date.max().date()}")
    hands = pd.concat([m.p1_hand, m.p2_hand])
    print(f"handedness known for {100 * hands.isin(['L', 'R']).mean():.0f}% of player-matches")
    F, st = model.build_features(m)
    print("walk-forward predictions ...")
    p = model.walk_forward(m, F)

    ok = model.usable(m, F) & ~m.retired
    st.coef = model.fit_logit(F.loc[ok, model.FEATURES].to_numpy(float), m.loc[ok, "y"].to_numpy(float))
    oos = p.notna()
    ps = analysis.fair(m.PS_1, m.PS_2)
    both = oos & ps.notna() & ok
    st.w_model, blend_tbl = analysis.best_blend(p[both].to_numpy(), ps[both].to_numpy(), m.y[both].to_numpy())
    st.save()

    acc = pd.DataFrame({
        "logloss": [analysis.logloss(F.elo_p[both], m.y[both]), analysis.logloss(p[both], m.y[both]),
                    analysis.logloss(ps[both], m.y[both])],
        "accuracy%": [100 * ((F.elo_p[both] > .5) == m.y[both]).mean(), 100 * ((p[both] > .5) == m.y[both]).mean(),
                      100 * ((ps[both] > .5) == m.y[both]).mean()],
    }, index=["surface Elo", "model (Elo + factors)", "Pinnacle closing (de-vigged)"]).round(4)

    out = [f"# Tennis edge report — {dt.date.today()}\n",
           f"{len(m):,} matches, out-of-sample years {sorted(m.date[oos].dt.year.unique())}\n",
           "## How good is the model vs the sharpest market?\n", md(acc),
           f"Best blend with Pinnacle price: model weight **{st.w_model}** (0 = trust market fully)\n", md(blend_tbl)]
    for title, tbl in analysis.factor_report(m, F, a.book).items():
        out += [f"## {title}\n", md(tbl)]
    for book in dict.fromkeys([a.book, "B365", "Avg"]):
        for sharp in (True, False):
            bt = analysis.backtest(m, p, book=book, min_edge=a.min_edge, use_sharp=sharp, w_model=st.w_model)
            lbl = "model + Pinnacle blend" if sharp else "model only"
            out += [f"## Backtest @ {book} odds, {lbl}, min EV {a.min_edge:.0%}\n",
                    md(bt["total"]), md(bt["by_tour"]), md(bt["by_year"])]
    rep = ROOT / "reports"
    rep.mkdir(exist_ok=True)
    (rep / "report.md").write_text("\n".join(out))
    print("\n".join(out))
    print(f"\nsaved reports/report.md and model state ({st.last_date.date()})")


def cmd_picks(a):
    out = daily.run(Path(a.file))
    bets = out[out.BET == "YES"]
    print(out.drop(columns=["BET"]).to_string(index=False))
    print()
    if bets.empty:
        print("No bet clears the edge threshold today. That is a normal, common outcome: skip the day.")
    else:
        print(f"{len(bets)} value bet(s), total stake {bets.stake.sum():.2f}:")
        print(bets[["pick", "odds", "fair_odds", "EV%", "stake"]].to_string(index=False))


def main():
    ap = argparse.ArgumentParser(prog="tennis_edge")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--from", dest="first", type=int, default=2012)
    f.add_argument("--to", dest="last", type=int, default=dt.date.today().year)
    t = sub.add_parser("train")
    t.add_argument("--first-year", type=int, default=None)
    t.add_argument("--book", default="Max", help="odds column for angle ROI: Max, Avg, B365, PS")
    t.add_argument("--min-edge", type=float, default=0.04)
    sub.add_parser("template")
    pk = sub.add_parser("picks")
    pk.add_argument("file", nargs="?", default=str(ROOT / "today.csv"))
    a = ap.parse_args()
    if a.cmd == "fetch":
        data.fetch(a.first, a.last)
    elif a.cmd == "train":
        cmd_train(a)
    elif a.cmd == "template":
        (ROOT / "today.csv").write_text(daily.TEMPLATE)
        print("wrote today.csv")
    elif a.cmd == "picks":
        cmd_picks(a)


if __name__ == "__main__":
    main()
