"""Offline tests for the scraper's parsing and joining logic (no network: get_tables is stubbed)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c3m import bbref  # noqa: E402

LEADERS = pd.DataFrame({"Rank": [1, 2], "Player": ["Russell Westbrook*", "Luka Dončić"],
                        "Season": ["2016-17", "2026-27"], "Usg%": [41.65, 40.44]})
ADV = {
    2017: pd.DataFrame({"Player": ["Russell Westbrook", "Player", "Other Guy"], "TS%": [".554", "TS%", ".500"],
                        "TOV%": ["15.9", "TOV%", "10"], "AST%": ["57.3", "AST%", "10"]}),
    # traded player: combined row first, then team rows -> keep the first
    2027: pd.DataFrame({"Player": ["Luka Dončić", "Luka Dončić"], "TS%": [".621", ".600"],
                        "TOV%": ["14.7", "15.0"], "AST%": ["39.9", "40.0"]}),
}
LEAGUE = pd.DataFrame({"Season": ["2026-27", "2016-17", "Season"], "PTS": ["115", "105.6", "PTS"],
                       "FGA": ["88", "85.4", "FGA"], "FTA": ["22", "23.1", "FTA"]})


@pytest.fixture
def fake_site(monkeypatch):
    def fake_get_tables(url, refresh=False):
        if "leaders" in url:
            return [LEADERS.iloc[:0], LEADERS, LEADERS.iloc[:0]]
        if "advanced" in url:
            return [ADV[int(url.split("NBA_")[1][:4])]]
        return [LEAGUE]
    monkeypatch.setattr(bbref, "get_tables", fake_get_tables)


def test_season_end_year():
    assert bbref.season_end_year("2016-17") == 2017
    assert bbref.season_end_year("1999-00") == 2000


def test_usage_vs_efficiency_joins_and_adjusts(fake_site):
    out = bbref.usage_vs_efficiency(n=2).set_index("Player")
    assert "Russell Westbrook" in out.index                 # Hall of Fame asterisk stripped
    assert out.loc["Luka Dončić", "TS%"] == pytest.approx(0.621)   # combined row kept for traded player
    lg = 115 / (2 * (88 + 0.44 * 22))
    assert out.loc["Luka Dončić", "rTS%"] == pytest.approx((0.621 - lg) * 100)


def test_unmatched_player_raises(fake_site, monkeypatch):
    monkeypatch.setitem(ADV, 2027, ADV[2027].assign(Player="Someone Else"))
    with pytest.raises(ValueError, match="No TS% match"):
        bbref.usage_vs_efficiency(n=2)
