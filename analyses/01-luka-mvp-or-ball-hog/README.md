# Luka: MVP or Ball Hog?

**Question:** Luka Dončić has the third-highest usage rate in NBA history. Is that heliocentric style a problem for the Lakers (a "ball hog"), or is it the reason they win (an MVP case)?

**Short answer:** Not a ball hog by any measure tested here. The MVP case is closer: Victor Wembanyama leads every all-in-one impact metric, but those numbers are on a pace no player has ever sustained, and Luka carries the heavier load on a team that is beating expectations by more.

📺 Video: [Luka Isn't a Ball Hog. He's the MVP.](https://www.youtube.com/watch?v=hbE7_VUpUGM) · Data as of **Nov 25, 2026** (~20 games into 2026-27)

---

## Approach

"Ball hog" is a vague insult, so the first step was to turn it into claims the data can test. If Luka's usage were hurting the team, at least one of these should be true:

| # | Sub-question | What would make him a ball hog | Metric(s) |
|---|---|---|---|
| 1 | How historic is the usage? | (context) | Usage % vs every season in NBA history |
| 2 | Is he efficient at that volume? | Below-average efficiency at high volume | Era-adjusted true shooting (rTS%) |
| 3 | Does it hurt his teammates? | Teammates shoot worse, or he turns it over without creating | AST% vs TOV%, teammate TS% with/without (WOWY) |
| 4 | Does the team win because of it? | Team is no better, or worse, with him on the floor | On/off net rating, team eFG%, team TOV% |
| 5 | Is he the MVP? | (comparison) | BPM, on/off swing, defensive tracking, record vs preseason expectations |

## Findings

### 1–2. Usage is historic, and so is the efficiency

![Usage vs efficiency](charts/01_usage_vs_efficiency.png)

- 2026-27 usage of **40.4%** ranks **#3 all-time**, behind only Westbrook '17 (41.7%) and essentially tied with Harden '19 (40.5%). Seven of the 30 highest-usage seasons ever are Luka's.
- All seven sit **above league-average efficiency**. This season is **+4.6 TS points** above the league.
- The real "ball-hog zone" (high usage, below-average efficiency) holds Iverson '02, Jordan '02, LaMelo '25, Jaylen Brown '26 and Jermaine O'Neal '05.
- The closest comparable season is Harden '19: same usage, similar efficiency. Adjusted for era, Harden was slightly more efficient (+5.6).

**Why rTS% and not raw TS%:** league efficiency has risen sharply since the 2000s. Measuring each season against its own league average lets a 2002 season and a 2027 season be compared fairly.

### 3. Turnovers are real, but so is the creation

![AST vs TOV](charts/03_ast_vs_tov.png)

- TOV% of **14.7** is 6th highest of the 30 seasons, and four of the six highest are Luka's. That part of the criticism is fair.
- But he sits in the **high-risk creator** quadrant with Westbrook '17 and Harden '19, not the "turnovers without creating" corner.
- His AST% of **39.9** is the lowest of his career (other seasons: 40.5–46.0). This is the most score-first version of Luka yet.

![Teammates WOWY](charts/04_teammates_wowy.png)

- **6 of 7** rotation Lakers (100+ minutes both with and without him) shoot better with Luka on the floor. Reaves goes from 57.9% to 71.2% TS (+13.3).
- The exception, Walker Kessler (−5.7), has only ~200 minutes without Luka, so his split can swing on a handful of shots.

### 4. The team is 20 points better per 100 possessions with him

![On/off](charts/05_lakers_on_off.png)

- Net rating **+13.7 with Luka, −6.3 without**: a 20-point swing.
- Most of it is offense: 126.3 vs 110.8 points per 100 possessions, and team eFG% of 59.7% vs 50.8%.
- Despite his own turnover rate, the **team turns it over less with him** (15.8% vs 18.3%).

### 5. The MVP race

![Scorecard](charts/06_mvp_scorecard.png)

- **Wembanyama leads on impact:** BPM of 16.3 against a single-season record of 14.2 (Jokić, 2025-26), and a +41 on/off swing.
- **The case for Luka** rests on three things:
  - **Load:** usage 40.4% vs Wemby's 36.0%, and AST% nearly double Wemby's (39.9 vs 20.6).
  - **Expectations:** the Lakers are on a 68-win pace against a preseason win total of 46.5 (+22). The Spurs are on the same pace, but their total was ~60 (+8).
  - **Defense:** opponents are shooting 7.6 points below their usual FG% with Luka as the closest defender, after three straight seasons near zero.

![Expectations](charts/08_win_totals_vs_pace.png)
![Defense](charts/07_luka_defense_diff.png)

**Verdict:** Not a ball hog. Wemby leads every impact number, but a 16.3 BPM would beat the all-time record by more than two points, and I expect it to come down. On load, playmaking and wins above expectation, I'd take Luka. That last call is a judgment, not something the data proves. It's laid out here so you can weigh it differently.

## Metric definitions

| Metric | Definition | Why it's used |
|---|---|---|
| **Usage %** | Share of team plays ending with the player (shot, free throws, turnover) while on the floor | Measures how ball-dominant a player is |
| **TS%** | PTS / (2 × (FGA + 0.44 × FTA)) | Scoring efficiency including 3s and free throws |
| **rTS%** | Player TS% − league TS% that season (pct. points) | Makes efficiency comparable across eras |
| **AST% / TOV%** | Share of teammate baskets assisted / turnovers per 100 plays | Creation vs ball security |
| **WOWY** | Teammate TS% with vs without the player (minimum minutes in both) | Does the player help or hurt teammates' shooting? |
| **On/off net rating** | Team point differential per 100 possessions with the player on vs off | Team impact, unadjusted for lineups |
| **BPM** | Box Plus/Minus: estimated points added per 100 possessions vs average | All-in-one impact from the box score |
| **DIFF%** | Opponent FG% when he's the closest defender, minus their usual FG% | Individual shot defense from player tracking |

## Limitations

- **Small sample.** ~20 games of 2026-27 are compared against full seasons. Current-season numbers, especially on/off and defensive tracking, are noisy and will move.
- **On/off is confounded by lineups.** When Luka sits, the Lakers usually play bench-heavy units, so part of the 20-point swing reflects who replaces him, not only what he adds.
- **WOWY depends on a threshold.** The 100-minute cutoff drops Ziaire Williams and Jarred Vanderbilt. Both also shoot better with Luka, so the cutoff makes the result more conservative, not less.
- **BPM is box-score based.** It credits blocks and rebounds heavily on defense, which favors bigs like Wembanyama and under-reads perimeter defense.
- **DIFF% measures the closest defender only.** It doesn't capture help defense or scheme, and it swings with matchups over small samples.
- **Win pace is a straight-line extrapolation.** It ignores schedule strength, and the comparison treats a sportsbook total as the market's expectation.

## What I'd do next

- **Shrink early-season BPM toward a prior.** Regress the current season toward each player's previous seasons to estimate how much of Wemby's 16.3 is likely to hold.
- **Put intervals on the on/off numbers.** Bootstrap them by game so the uncertainty in the 20-point swing is visible.
- **Use lineup-adjusted impact.** RAPM-style numbers separate Luka's effect from the bench units he's replaced by.
- **Re-run at the All-Star break** and check how well the November verdict held up.

## Files

| Path | Contents |
|---|---|
| `notebooks/01_data_collection.ipynb` | Scrapes the usage/efficiency data and the game log (uses `c3m.bbref`) |
| `charts.py` | Builds every chart from `data/` using `c3m.metrics` and `c3m.viz` |
| `data/top30_usage_seasons.csv` | Top 30 usage seasons: usage %, rTS%, TOV%, AST% (Basketball Reference) |
| `data/teammates_ts_with_without_luka.csv` | Teammate minutes and TS% with/without Luka (pbpstats WOWY) |
| `data/lakers_on_off_luka.csv` | Team ORtg, DRtg, eFG%, TOV% with Luka on/off (Basketball Reference) |
| `data/mvp_candidates.csv` | BPM, on/off, record, usage and efficiency for Luka, SGA and Wemby |
| `data/defense_*.csv` | DIFF% defensive tracking (NBA.com) |
| `data/win_totals.csv` | Preseason sportsbook win totals and current records |

Reproduce the charts from the repo root:
```bash
python analyses/01-luka-mvp-or-ball-hog/charts.py
```
