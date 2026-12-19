"""Download and load historical match data.

Two public sources:
  * tennis-data.co.uk  - every ATP/WTA tour-level match since 2000s with results,
                         surface, round, ranks and bookmaker odds (Pinnacle,
                         Bet365, market max/average). This is the master table.
  * Jeff Sackmann's tennis_atp / tennis_wta player lists - handedness, height,
                         birth date. Joined onto tennis-data by name.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import requests

import os
DATA_DIR = Path(os.environ.get("TENNIS_EDGE_DATA", Path(__file__).resolve().parent.parent / "data"))

TD_URL = {
    "atp": "http://www.tennis-data.co.uk/{y}/{y}.xlsx",
    "wta": "http://www.tennis-data.co.uk/{y}w/{y}.xlsx",
}
PLAYERS_URL = {
    "atp": "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master/atp_players.csv",
    "wta": "https://raw.githubusercontent.com/JeffSackmann/tennis_wta/master/wta_players.csv",
}


def _get(url: str, dest: Path) -> bool:
    try:
        r = requests.get(url, timeout=60, headers={"User-Agent": "tennis-edge/0.1"})
    except requests.RequestException as e:
        print(f"  ! {url}: {e}")
        return False
    if r.status_code != 200 or len(r.content) < 1000:
        print(f"  ! {url}: HTTP {r.status_code}")
        return False
    dest.write_bytes(r.content)
    return True


def fetch(first_year: int, last_year: int, tours=("atp", "wta"), force_recent: bool = True) -> None:
    """Download match files. The latest year is always re-downloaded so new
    results flow in (tennis-data updates its current-year file weekly)."""
    DATA_DIR.mkdir(exist_ok=True)
    for tour in tours:
        for y in range(first_year, last_year + 1):
            dest = DATA_DIR / f"{tour}_{y}.xlsx"
            if dest.exists() and not (force_recent and y == last_year):
                continue
            print(f"  fetching {tour} {y}")
            _get(TD_URL[tour].format(y=y), dest)
        dest = DATA_DIR / f"{tour}_players.csv"
        if not dest.exists():
            print(f"  fetching {tour} player list")
            _get(PLAYERS_URL[tour], dest)


# ---------------------------------------------------------------- names

def _ascii(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def name_key(name: str) -> str:
    """'Nadal R.' / 'Rafael Nadal' / 'Auger-Aliassime F.' -> 'nadal r'.

    tennis-data writes 'Last F.' ; Sackmann and most bookmakers write
    'First Last'. Both collapse to '<last letters only> <first initial>'."""
    if not isinstance(name, str) or not name.strip():
        return ""
    s = _ascii(name).strip()
    parts = s.replace(",", " ").split()
    if len(parts) == 1:
        return re.sub(r"[^a-z]", "", parts[0])
    if re.fullmatch(r"[a-z]|([a-z]\.-?)+", parts[-1]):          # 'Last F.' or 'Last J.L.'
        last, first = " ".join(parts[:-1]), parts[-1]
    else:                                                   # 'First Last'
        first, last = parts[0], " ".join(parts[1:])
    return f"{re.sub(r'[^a-z]', '', last)} {first[0]}"


def load_players(tour: str) -> pd.DataFrame:
    path = DATA_DIR / f"{tour}_players.csv"
    if not path.exists():
        return pd.DataFrame(columns=["key", "hand", "height", "dob"])
    p = pd.read_csv(path, dtype=str, encoding="latin-1")
    # Build 'Last F.' directly so multi-word first names ('Juan Martin') key right.
    p["key"] = [name_key(f"{l} {f[0]}.") if isinstance(f, str) and f else name_key(str(l))
                for f, l in zip(p["name_first"], p["name_last"])]
    p["dob"] = pd.to_datetime(p["dob"], format="%Y%m%d", errors="coerce")
    p["height"] = pd.to_numeric(p.get("height"), errors="coerce")
    # Several players can share a key (e.g. two 'Zhang Z'): keep the most recent
    # one born, which is far likelier to appear in modern tour data, and mark
    # the key ambiguous if their hands disagree.
    p = p.sort_values("dob")
    amb = p.groupby("key")["hand"].nunique()
    p = p.drop_duplicates("key", keep="last").set_index("key")
    p.loc[amb[amb > 1].index.intersection(p.index), "hand"] = "U"
    return p[["hand", "height", "dob"]]


# ---------------------------------------------------------------- matches

ODDS_COLS = ["PS", "B365", "Max", "Avg"]


def load_matches(tours=("atp", "wta"), first_year: int | None = None) -> pd.DataFrame:
    """One row per completed match, with handedness attached and the two players
    put in a fixed (alphabetical) order so the model never sees who won."""
    frames = []
    for tour in tours:
        files = sorted(DATA_DIR.glob(f"{tour}_*.xls*"))
        players = load_players(tour)
        for f in files:
            year = int(re.search(r"(\d{4})", f.name).group(1))
            if first_year and year < first_year:
                continue
            df = pd.read_excel(f)
            df["tour"] = tour
            frames.append(_normalise(df, players))
    if not frames:
        raise SystemExit("No match files in data/. Run:  python -m tennis_edge fetch")
    m = pd.concat(frames, ignore_index=True).sort_values(["date", "tour"]).reset_index(drop=True)
    return m


def _normalise(df: pd.DataFrame, players: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=str.strip)
    out = pd.DataFrame({
        "date": pd.to_datetime(df["Date"], errors="coerce"),
        "tour": df["tour"],
        "tournament": df.get("Tournament"),
        "series": df.get("Series", df.get("Tier")),
        "surface": df["Surface"].astype(str).str.strip().str.title(),
        "court": df.get("Court"),
        "round": df.get("Round"),
        "best_of": pd.to_numeric(df.get("Best of", 3), errors="coerce").fillna(3).astype(int),
        "winner": df["Winner"].astype(str).str.strip(),
        "loser": df["Loser"].astype(str).str.strip(),
        "wrank": pd.to_numeric(df.get("WRank"), errors="coerce"),
        "lrank": pd.to_numeric(df.get("LRank"), errors="coerce"),
        "comment": df.get("Comment", "Completed"),
    })
    for c in ODDS_COLS:
        out[f"{c}_w"] = pd.to_numeric(df.get(f"{c}W"), errors="coerce")
        out[f"{c}_l"] = pd.to_numeric(df.get(f"{c}L"), errors="coerce")

    out = out[out["date"].notna()]
    # Walkovers never started: drop. Retirements stay for ratings but are
    # flagged, because most books void or settle them differently.
    out = out[~out["comment"].astype(str).str.contains("Walkover|w/o", case=False, na=False)]
    out["retired"] = out["comment"].astype(str).str.contains("Retired|Def", case=False, na=False)

    wk = out["winner"].map(name_key)
    lk = out["loser"].map(name_key)
    hand = players["hand"] if len(players) else pd.Series(dtype=str)
    out["whand"] = wk.map(hand).fillna("U")
    out["lhand"] = lk.map(hand).fillna("U")

    # Fixed player order: p1 = alphabetically first. y = 1 if p1 won.
    swap = out["winner"].values > out["loser"].values
    def pick(a, b):
        return np.where(swap, out[b].values, out[a].values), np.where(swap, out[a].values, out[b].values)
    out["p1"], out["p2"] = pick("winner", "loser")
    out["p1_hand"], out["p2_hand"] = pick("whand", "lhand")
    out["p1_rank"], out["p2_rank"] = pick("wrank", "lrank")
    for c in ODDS_COLS:
        out[f"{c}_1"], out[f"{c}_2"] = pick(f"{c}_w", f"{c}_l")
    out["y"] = (~swap).astype(int)
    return out.reset_index(drop=True)
