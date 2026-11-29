import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c3m import metrics as m  # noqa: E402


def test_ts_pct_matches_hand_calculation():
    # 30 pts on 20 FGA and 10 FTA -> 30 / (2 * (20 + 4.4)) = 0.6148
    assert m.ts_pct(30, 20, 10) == pytest.approx(30 / 48.8)


def test_efg_credits_threes_as_one_and_a_half():
    # 5-for-10 with 2 threes: (5 + 1) / 10
    assert m.efg_pct(5, 2, 10) == pytest.approx(0.6)


def test_relative_ts_is_in_percentage_points():
    assert m.relative_ts(0.621, 0.575) == pytest.approx(4.6)


def test_splits_sum_totals_before_dividing():
    games = pd.DataFrame({"FG": [3, 12], "FGA": [6, 30], "3P": [1, 4], "3PA": [2, 12],
                          "FTA": [0, 10], "PTS": [7, 36]})
    s = m.shooting_splits(games)
    assert s["fg_pct"] == pytest.approx(15 / 36)                       # pooled
    assert s["fg_pct"] != pytest.approx((3 / 6 + 12 / 30) / 2)         # not the mean of game %s
    assert s["fg2_pct"] == pytest.approx((15 - 5) / (36 - 14))


def test_recent_vs_rest_partitions_the_log():
    games = pd.DataFrame({"FG": range(1, 11), "FGA": [20] * 10, "3P": [1] * 10, "3PA": [5] * 10,
                          "FTA": [4] * 10, "PTS": [20] * 10})
    out = m.recent_vs_rest(games, last_n=4)
    assert out.loc["before_last_4", "games"] == 6
    assert out.loc["last_4", "games"] == 4
    assert out.loc["full_season", "games"] == 10
    with pytest.raises(ValueError):
        m.recent_vs_rest(games, last_n=10)


def test_on_off_swing():
    assert m.on_off_swing(13.7, -6.3) == pytest.approx(20.0)


def test_wowy_filters_small_samples_and_reports_points():
    df = pd.DataFrame({"player": ["A", "B", "C"], "min_with": [300, 300, 50],
                       "min_without": [150, 80, 300], "ts_with": [0.70, 0.60, 0.50], "ts_without": [0.58, 0.55, 0.60]})
    out = m.wowy(df, min_minutes=100)
    assert list(out["player"]) == ["A"]                                # B and C fail the minutes filter
    assert out.loc[0, "ts_diff"] == pytest.approx(12.0)


def test_diff_pct_negative_means_better_defense():
    assert m.diff_pct(37.4, 45.0) == pytest.approx(-7.6)


def test_win_pace_and_expectation():
    assert m.win_pace(15, 3) == pytest.approx(68.33, abs=0.01)
    assert m.wins_above_expectation(15, 3, 46.5) == pytest.approx(21.83, abs=0.01)
