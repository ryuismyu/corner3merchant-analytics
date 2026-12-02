# Corner 3 Merchant: NBA debates, settled with data

The analysis code behind **[Corner 3 Merchant](https://www.youtube.com/@corner3merchant)**, a YouTube channel that takes a common NBA argument, turns it into questions the data can answer, and lands on a verdict. The repo also holds standalone modeling projects.

Each analysis follows the same workflow:

1. **Frame the debate** as a claim ("Luka is a ball hog").
2. **Turn it into testable sub-questions.** If the claim were true, what would we expect to see in the numbers?
3. **Collect and clean the data**, using reusable, tested code where possible.
4. **Pick metrics that fit each question**, with era and context adjustments where they matter.
5. **Reach a verdict**, and be clear about where the data stops and judgment starts.

## Analyses

| # | Type | Question | Verdict | Write-up | Video |
|---|---|---|---|---|---|
| 01 | Video analysis | Is Luka Dončić a ball hog or the MVP? | Not a ball hog; MVP case strong but contested | [Case study](analyses/01-luka-mvp-or-ball-hog/README.md) | [Watch](https://www.youtube.com/watch?v=hbE7_VUpUGM) |
| 02 | Project | Expected FG%: how likely is an average player to make a given shot, and who beats that? | *In progress* (data cleaning and EDA done, modeling next) | [Project README](analyses/02-shot-quality-model/README.md) | n/a |
| 03 | Video analysis | Sixers: Finals bound or second-round exit? | *Planned* | | |

![Usage vs efficiency](analyses/01-luka-mvp-or-ball-hog/charts/01_usage_vs_efficiency.png)

## Repository structure

```
c3m/                     Reusable library, shared by every analysis
  metrics.py             TS%, eFG%, era-adjusted rTS%, game-log splits, on/off, WOWY, DIFF%, win pace
  bbref.py               Rate-limited, cached Basketball Reference scraper
  viz.py                 Chart theme (1920x1080, team-color accent)
tests/                   pytest suite for metrics and scraper parsing (offline)
analyses/
  01-luka-mvp-or-ball-hog/
    notebooks/           Data collection
    data/                Tidy CSV snapshots used by the charts
    charts.py            Builds every chart from data/
    charts/              Output PNGs
  02-shot-quality-model/
    notebooks/           Data cleaning, EDA, feature decisions
    data/                Local only (raw shot files are not committed)
fonts/                   Barlow (SIL Open Font License)
```

## Quickstart

```bash
git clone https://github.com/ryuismyu/corner3merchant-analytics.git
cd corner3merchant-analytics
pip install -r requirements.txt

pytest                                            # run the tests
python analyses/01-luka-mvp-or-ball-hog/charts.py # rebuild the charts from the data snapshots
```

The analysis 01 notebooks pull fresh data from Basketball Reference. Responses are cached in `.cache/`, and requests wait 4 seconds between calls to stay within the site's rate limits.

## Metrics used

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

## Data sources

[Basketball Reference](https://www.basketball-reference.com) (usage, advanced stats, game logs, on/off, BPM) · [pbpstats](https://www.pbpstats.com) (WOWY) · [NBA.com](https://www.nba.com/stats) (defensive tracking) · preseason sportsbook win totals.

---

Built by **Ryan Bajaj**, MS Business Analytics & Information Management, Purdue University (2027).
[YouTube](https://www.youtube.com/@corner3merchant) · [LinkedIn](https://www.linkedin.com/in/ryan-bajaj-a1748b1b5/)
