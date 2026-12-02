# Expected FG%: An NBA Shot Quality Model

**Status:** in progress. Data cleaning and exploratory analysis are done; modeling is next.

**Question:** How likely is an average NBA player to make a given shot, and which players make (or take) better shots than expected?

## Key design choice
The model does not know who is shooting. It rates the **shot**, not the shooter. That separates two things:
- **Shot quality / selection:** the average expected FG% of a player's attempts.
- **Shot-making:** actual FG% minus expected FG%.

## Data
- **Source:** shot-level data from NBA.com, via the public dataset [DomSamangy/NBA_Shots_04_25](https://github.com/DomSamangy/NBA_Shots_04_25) (regular season, one row per shot, makes and misses). See that repository for its terms. The raw files are not committed here.
- **Seasons used:** 2021-22, 2022-23, 2023-24 (training) and 2024-25 (out-of-time test). I limited training to recent seasons because league shot selection has shifted toward threes over the last two decades.
- **Why not the NBA API directly:** I first tried `nba_api` (`ShotChartDetail`). Requests to `stats.nba.com` and `cdn.nba.com` timed out or were denied from my network, so I switched to the public dataset. The attempt is documented in `notebooks/01_pull_shots.ipynb`.
- **Size after cleaning:** 870,091 shots.

### Data cleaning (`notebooks/01_pull_shots.ipynb`)
- **Coordinates:** the shot coordinates were in different units across season files (2021-22 was ten times smaller than the other three) and the hoop sat at a different position on the `LOC_Y` axis. I measured the hoop position from the data, converted everything to feet with the hoop at the origin, and checked the result against the recorded shot distance (median absolute error about 0.48 ft in every season).
- Dropped 41 exact duplicate rows.
- Dropped 2,038 shots over 40 ft (0.23% of rows). These are mostly end-of-period heaves rather than shot-selection decisions.
- Grouped overtime periods into one value, and parsed game dates.

## Exploratory findings (`notebooks/02_eda_features.ipynb`)
- **League FG%** is stable by season, between 46.2% and 47.6%.
- **By zone:** restricted area 66.2%; corner threes about 38.5%; above-the-break threes 35.4%; paint outside the restricted area 43.9%; mid-range 41.5%.
- **By distance:** FG% falls from about 76% at 0 ft to about 44% at 4 ft, holds near 42-45% from 5 to 15 ft, then declines steadily.
- **2s vs 3s:** twos go in 54.3% of the time and threes 36.2%, which works out to about 1.09 points per shot for each. FG% alone cannot compare 2s and 3s, so v2 uses expected points.
- **Shot mix shift:** threes are about 39% of attempts in the training seasons and 42.0% in 2024-25, so the test season has a different shot mix.
- **Clock:** FG% is 33.1% in the last 5 seconds of a period against 47.3% otherwise. Overtime FG% is 42.4%.

### Features and leakage
Each candidate column was checked against one test: is it known when the shot goes up?
- **Used:** shot distance, court location in feet, shot zone, shot type, shot style (`action_type`, grouped into families), period, and seconds left.
- **Excluded as leakage:** the outcome columns. `event_type` is a one-to-one text copy of the target (checked on the 2021-22 and 2024-25 files).
- **Excluded by design:** player, team, position, and home/away columns.

## Plan (v1)
- **Model:** train on 2021-22 to 2023-24 with a held-out test split. Baseline logistic regression, then gradient boosting. Evaluate with log loss, AUC, and a calibration plot (does a "40% shot" go in about 40% of the time?).
- **Out-of-time test:** score every 2024-25 shot and compare average predicted FG% with actual league FG%.
- **Leaderboards** (minimum 300 shots), using 2024-25: shot-making (actual FG% minus expected FG%) and shot quality (average expected FG% of a player's attempts).
- One shot chart.

Results will be added here when the model is finished.

## Limitations / v2
- **Average-player baseline:** a midrange jumper is a good shot for Curry and a bad one for Gobert. v2: player-adjusted shot quality, shrinking each player's zone-level FG% toward the league average based on sample size.
- **No defender data:** public shot data doesn't include defender distance, so a wide-open shot and a contested one from the same spot get the same rating.
- **Shot style carries some shooter information:** `action_type` values like pullup and step-back describe how a shot was created, which partly reflects the shooter's skill.
- **Expected points:** v1 predicts makes. v2 multiplies by shot value (2 or 3) to compare shot quality across 2s and 3s.
- **Data ends at 2024-25,** so the leaderboards will be one season behind the live season.
- **Third-party data:** the dataset is a community copy of NBA.com data. I checked it for internal consistency (coordinates against distance, duplicates, nulls, label agreement), but I did not compare it against the NBA's own feed.
