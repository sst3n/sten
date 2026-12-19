"""Write fake tennis-data.co.uk style files to a folder, for testing without network.
Usage: python tests/make_synthetic.py OUT_DIR"""
import sys, string
from pathlib import Path
import numpy as np, pandas as pd

rng = np.random.default_rng(7)
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for tour in ("atp", "wta"):
    n = 300
    last = ["".join(rng.choice(list(string.ascii_lowercase), 7)).title() for _ in range(n)]
    first = ["".join(rng.choice(list(string.ascii_lowercase), 5)).title() for _ in range(n)]
    hand = np.where(rng.random(n) < 0.13, "L", "R")
    skill = rng.normal(0, 1, n)
    pd.DataFrame({"player_id": range(n), "name_first": first, "name_last": last, "hand": hand,
                  "dob": "19980101", "ioc": "EST", "height": 185}).to_csv(out / f"{tour}_players.csv", index=False)
    for y in range(2018, 2025):
        rows = []
        for d in pd.date_range(f"{y}-01-05", f"{y}-11-20", periods=1800):
            i, j = rng.choice(n, 2, replace=False)
            surf = rng.choice(["Hard", "Clay", "Grass"], p=[.55, .33, .12])
            edge = skill[i] - skill[j] + 0.15 * ((hand[i] == "L") - (hand[j] == "L")) * (surf == "Grass")
            p = 1 / (1 + np.exp(-1.2 * edge))
            win = rng.random() < p
            w, l = (i, j) if win else (j, i)
            pw = p if win else 1 - p
            ps = np.clip(pw + rng.normal(0, .03), .03, .97)
            bq = np.clip(pw + rng.normal(0, .06), .03, .97)
            rows.append({"ATP": 1, "Location": "X", "Tournament": "T", "Date": d, "Series": "ATP250",
                         "Court": "Outdoor", "Surface": surf, "Round": "1st Round", "Best of": 3,
                         "Winner": f"{last[w]} {first[w][0]}.", "Loser": f"{last[l]} {first[l][0]}.",
                         "WRank": 10, "LRank": 20, "Comment": "Completed",
                         "PSW": 1 / (ps * 1.025), "PSL": 1 / ((1 - ps) * 1.025),
                         "B365W": 1 / (bq * 1.06), "B365L": 1 / ((1 - bq) * 1.06),
                         "MaxW": 1 / (bq * 1.01), "MaxL": 1 / ((1 - bq) * 1.01),
                         "AvgW": 1 / (pw * 1.05), "AvgL": 1 / ((1 - pw) * 1.05)})
        pd.DataFrame(rows).to_excel(out / f"{tour}_{y}.xlsx", index=False)
print("written", out)
