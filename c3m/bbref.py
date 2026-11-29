"""Polite Basketball Reference scraper with on-disk caching.

Basketball Reference rate-limits aggressive clients (roughly 20 requests per minute,
with a temporary ban if you go over), so every request waits `DELAY` seconds and every
page is cached locally. Re-running an analysis reads from the cache instead of the site.
"""
from __future__ import annotations

import hashlib
import io
import time
from pathlib import Path

import pandas as pd
import requests

from .metrics import relative_ts, ts_pct

BASE = "https://www.basketball-reference.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (corner3merchant-analytics; research use)"}
DELAY = 4  # seconds between live requests
CACHE = Path(__file__).resolve().parent.parent / ".cache" / "bbref"


def get_tables(url: str, refresh: bool = False) -> list[pd.DataFrame]:
    """Return every HTML table on a page as a DataFrame, using the local cache when possible."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / (hashlib.md5(url.encode()).hexdigest() + ".html")
    if refresh or not path.exists():
        resp = requests.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        path.write_text(resp.text, encoding="utf-8")
        time.sleep(DELAY)
    return pd.read_html(io.StringIO(path.read_text(encoding="utf-8")))


def _clean_names(s: pd.Series) -> pd.Series:
    return s.astype(str).str.replace("*", "", regex=False).str.strip()  # * marks Hall of Famers


def season_end_year(season: str) -> int:
    """'2016-17' -> 2017, the year Basketball Reference uses in its URLs."""
    return int(season[:4]) + 1


def top_usage_seasons(n: int = 30) -> pd.DataFrame:
    """The `n` highest single-season usage rates in NBA history (NBA only, no ABA)."""
    tables = get_tables(f"{BASE}/leaders/usg_pct_season.html")
    lead = tables[1].copy()  # 0 = NBA+ABA, 1 = NBA, 2 = ABA
    lead = lead.rename(columns=lambda c: "Season" if "Season" in str(c)
                       else ("USG%" if "Usg" in str(c) else str(c)))
    lead["Player"] = _clean_names(lead["Player"])
    lead["USG%"] = pd.to_numeric(lead["USG%"], errors="coerce")
    top = lead.dropna(subset=["USG%"]).head(n).copy()
    top["Year"] = top["Season"].map(season_end_year)
    return top[["Player", "Season", "Year", "USG%"]].reset_index(drop=True)


def advanced_stats(years) -> pd.DataFrame:
    """TS%, TOV% and AST% for every player in each season, from the Advanced stats pages.

    Traded players appear once per team plus a combined row; the combined row comes
    first, so the first occurrence is kept.
    """
    frames = []
    for year in sorted(set(years)):
        adv = get_tables(f"{BASE}/leagues/NBA_{year}_advanced.html")[0]
        adv = adv[adv["Player"] != "Player"].drop_duplicates(subset="Player", keep="first")
        row = {"Player": _clean_names(adv["Player"]), "Year": year}
        for col in ["TS%", "TOV%", "AST%"]:
            row[col] = pd.to_numeric(adv[col], errors="coerce")
        frames.append(pd.DataFrame(row))
    return pd.concat(frames, ignore_index=True)


def league_ts() -> pd.DataFrame:
    """League-average TS% by season, computed from league per-game totals."""
    lg = get_tables(f"{BASE}/leagues/NBA_stats_per_game.html")[0]
    lg.columns = [c[-1] if isinstance(c, tuple) else c for c in lg.columns]  # flatten 2-row header
    lg = lg[lg["Season"].astype(str).str.match(r"^\d{4}-\d{2}$")].copy()
    for col in ["PTS", "FGA", "FTA"]:
        lg[col] = pd.to_numeric(lg[col], errors="coerce")
    lg["Year"] = lg["Season"].map(season_end_year)
    lg["lgTS%"] = ts_pct(lg["PTS"], lg["FGA"], lg["FTA"])
    return lg[["Year", "lgTS%"]]


def usage_vs_efficiency(n: int = 30) -> pd.DataFrame:
    """Top-n usage seasons with TS%, TOV%, AST%, league TS% and era-adjusted rTS%."""
    top = top_usage_seasons(n)
    out = (top.merge(advanced_stats(top["Year"]), on=["Player", "Year"], how="left")
              .merge(league_ts(), on="Year", how="left"))
    missing = out[out["TS%"].isna()]
    if len(missing):
        raise ValueError(f"No TS% match for: {missing[['Player', 'Season']].values.tolist()}")
    out["rTS%"] = relative_ts(out["TS%"], out["lgTS%"])
    return out


def game_log(player_id: str, season_end: int) -> pd.DataFrame:
    """A player's regular-season game log (games played only), e.g. game_log('doncilu01', 2027)."""
    tables = get_tables(f"{BASE}/players/{player_id[0]}/{player_id}/gamelog/{season_end}")
    gl = next(t for t in tables if {"PTS", "FGA", "FTA", "3PA"}.issubset(t.columns) and len(t) > 5)
    gl = gl[pd.to_numeric(gl["PTS"], errors="coerce").notna()].copy()
    for c in ["FG", "FGA", "3P", "3PA", "FT", "FTA", "PTS", "TOV"]:
        gl[c] = pd.to_numeric(gl[c], errors="coerce")
    return gl.reset_index(drop=True)
