# tennis-edge

Finds value bets in ATP/WTA tour matches by comparing your bookmaker's odds (e.g. Vivatbet)
with a walk-forward model: surface Elo plus handedness, fatigue, rust, best-of-5, experience
and head-to-head terms, optionally blended with Pinnacle's sharp price.

It does **not** place bets. It tells you which bets have positive expected value and how much to stake;
you place them yourself. Many days it will say "no bet", which is the correct answer when there's no edge.

## Setup (on your computer)
```
cd tennis-edge
pip install -r requirements.txt
python -m tennis_edge fetch --from 2012     # tennis-data.co.uk odds + results, Sackmann handedness
python -m tennis_edge train                 # ratings, model, factor studies, backtests -> reports/report.md
```
Read `reports/report.md` first. It shows whether lefty-vs-righty, fatigue, favourites, etc. actually beat
the market on real data, and whether the model would have made money at Bet365/average prices.

## Daily
1. `python -m tennis_edge template` writes `today.csv`.
2. Fill in today's matches. Write names as `Last F.` (e.g. `Sinner J.`). Put Vivatbet's odds in
   `odds1/odds2`, and if you can, Pinnacle's odds (e.g. from an odds comparison site) in `sharp1/sharp2`.
   **The sharp price is the most valuable input**: in testing, the model alone doesn't beat a soft book's margin.
3. `python -m tennis_edge picks` prints every match with model %, fair odds, EV and a quarter-Kelly stake,
   and saves `reports/picks_<date>.csv`.

Run `fetch` + `train` weekly so ratings stay current. Settings live in `config.json`
(bankroll, min_edge, kelly_fraction, max_stake_pct, min/max odds).

## Notes
- Retirements are treated as void in backtests; check Vivatbet's retirement rule.
- Track your own bets' CLV (your odds vs Pinnacle's closing odds). Positive CLV over a few hundred bets is
  the real proof of an edge; profit over 50 bets is mostly luck.
- See `EDGE_RESEARCH.md` for what betting guides and research say about where edges come from.
- Gamble only what you can afford to lose. Estonian help line: www.mangurlus.ee
