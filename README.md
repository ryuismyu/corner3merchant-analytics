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
| 02 | Project | Expected FG%: how likely is an average player to make a given shot, and who beats that? | Complete (v1). Gradient boosting model, 0.6416 log loss and 0.653 AUC on a season it never saw | [Project README](analyses/02-shot-quality-model/README.md) | n/a |
| 03 | Video analysis | Sixers: Finals bound or second-round exit? | Finals bound | [Case study](analyses/03-sixers-finals-or-second-round/README.md) | [Watch](https://www.youtube.com/watch?v=ok7_bNXZmA0) |

### Latest: Expected FG% shot quality model
A model that rates the **shot, not the shooter**, trained on 2021-22 to 2023-24 and tested on the 2024-25 season it never saw. Its average prediction is 46.58% against an actual 46.84%. Shot-making (actual minus expected FG%) separates players who make hard shots from players who take easy ones. The chart shows Nikola Jokić's 2024-25 shots: 58.5% actual vs 46.9% expected. [Full write-up](analyses/02-shot-quality-model/README.md)

![Nikola Jokić shot chart, 2024-25](analyses/02-shot-quality-model/charts/shot_chart_jokic.png)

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
    notebooks/           Data cleaning, EDA, feature decisions, model, leaderboards
    charts/              Calibration plots and shot chart
    data/                Local only (raw shot files are not committed)
  03-sixers-finals-or-second-round/
    README.md            Stats gathered by hand (no code), verdict and video link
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

Analysis 02 runs from notebooks. The raw shot files are not committed, so see [its README](analyses/02-shot-quality-model/README.md) for the data download and the run order.

The analysis 01 notebooks pull fresh data from Basketball Reference. Responses are cached in `.cache/`, and requests wait 4 seconds between calls to stay within the site's rate limits.

## Data sources

[Basketball Reference](https://www.basketball-reference.com) (usage, advanced stats, game logs, on/off, BPM) · [pbpstats](https://www.pbpstats.com) (WOWY) · [NBA.com](https://www.nba.com/stats) (defensive tracking) · preseason sportsbook win totals. Analysis 02 uses shot-level NBA.com data from the public [DomSamangy/NBA_Shots_04_25](https://github.com/DomSamangy/NBA_Shots_04_25) dataset.

---

Built by **Ryan Bajaj**, MS Business Analytics & Information Management, Purdue University (2027).
[YouTube](https://www.youtube.com/@corner3merchant) · [LinkedIn](https://www.linkedin.com/in/ryan-bajaj-a1748b1b5/)
