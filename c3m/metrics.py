"""Basketball efficiency and impact metrics used across Corner 3 Merchant analyses.

Every function works on plain numbers or pandas objects, so it can be applied to a
single season, a split of games, or a whole DataFrame column. Formulas follow
Basketball Reference conventions unless noted.
"""
from __future__ import annotations

import pandas as pd

FTA_WEIGHT = 0.44  # share of a possession a free-throw attempt uses (and-ones, technicals, 3-shot fouls)


# ── shooting efficiency ────────────────────────────────────────────────────────

def ts_pct(pts, fga, fta):
    """True shooting %: points per scoring attempt, counting 2s, 3s and free throws.

    TS% = PTS / (2 * (FGA + 0.44 * FTA))
    """
    return pts / (2 * (fga + FTA_WEIGHT * fta))


def efg_pct(fg, fg3, fga):
    """Effective FG %: FG% with a made three counted as 1.5 makes. Ignores free throws."""
    return (fg + 0.5 * fg3) / fga


def relative_ts(player_ts, league_ts):
    """Era-adjusted efficiency: player TS% minus that season's league TS%, in percentage points.

    League scoring efficiency has risen sharply since the early 2000s, so raw TS% is not
    comparable across eras. +5.0 means five points more efficient than an average player
    in the same season.
    """
    return (player_ts - league_ts) * 100


def shooting_splits(games: pd.DataFrame) -> pd.Series:
    """Shooting profile for a stretch of games.

    Totals are summed first and the percentages computed once. Averaging per-game
    percentages would weight a 3-for-6 night the same as a 12-for-30 night.
    Expects columns: FG, FGA, 3P, 3PA, FTA, PTS.
    """
    t = games[["FG", "FGA", "3P", "3PA", "FTA", "PTS"]].sum()
    return pd.Series({
        "games": len(games),
        "fg_pct": t["FG"] / t["FGA"],
        "fg2_pct": (t["FG"] - t["3P"]) / (t["FGA"] - t["3PA"]),
        "fg3_pct": t["3P"] / t["3PA"],
        "efg_pct": efg_pct(t["FG"], t["3P"], t["FGA"]),
        "ts_pct": ts_pct(t["PTS"], t["FGA"], t["FTA"]),
        "fg3a_per_game": t["3PA"] / len(games),
    })


def recent_vs_rest(games: pd.DataFrame, last_n: int) -> pd.DataFrame:
    """Split a game log into 'before the last N games', 'last N games' and 'full season'."""
    if not 0 < last_n < len(games):
        raise ValueError(f"last_n must be between 1 and {len(games) - 1}")
    return pd.DataFrame({
        f"before_last_{last_n}": shooting_splits(games.iloc[:-last_n]),
        f"last_{last_n}": shooting_splits(games.iloc[-last_n:]),
        "full_season": shooting_splits(games),
    }).T


# ── team impact ────────────────────────────────────────────────────────────────

def net_rating(ortg, drtg):
    """Points scored minus points allowed, per 100 possessions."""
    return ortg - drtg


def on_off_swing(net_on, net_off):
    """How much better the team's net rating is with the player on the floor than off it."""
    return net_on - net_off


def wowy(df: pd.DataFrame, min_minutes: int = 100) -> pd.DataFrame:
    """'With or without you' teammate shooting comparison.

    Keeps teammates with at least `min_minutes` both with and without the player, so a
    handful of garbage-time possessions cannot drive the result. Adds `ts_diff` in
    percentage points (positive = teammate shoots better with the player).
    Expects columns: player, min_with, min_without, ts_with, ts_without.
    """
    keep = (df["min_with"] >= min_minutes) & (df["min_without"] >= min_minutes)
    out = df.loc[keep].copy()
    out["ts_diff"] = (out["ts_with"] - out["ts_without"]) * 100
    return out.sort_values("ts_diff").reset_index(drop=True)


# ── defense ────────────────────────────────────────────────────────────────────

def diff_pct(dfg_pct, normal_fg_pct):
    """NBA.com DIFF%: opponents' FG% when this player is the closest defender, minus
    what those same shooters normally make. Negative = shooters do worse against him."""
    return dfg_pct - normal_fg_pct


# ── team context ───────────────────────────────────────────────────────────────

def win_pace(wins, losses, games=82):
    """Wins over a full season at the current winning percentage."""
    return wins / (wins + losses) * games


def wins_above_expectation(wins, losses, preseason_total, games=82):
    """Current win pace minus the preseason sportsbook win total."""
    return win_pace(wins, losses, games) - preseason_total
