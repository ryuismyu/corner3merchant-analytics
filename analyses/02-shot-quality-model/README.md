# Expected FG%: An NBA Shot Quality Model

**Status:** v1 complete. Trained on 2021-22 to 2023-24 shots and tested on the 2024-25 season, which the model never saw.

**Question:** How likely is an average NBA player to make a given shot, and which players make (or take) better shots than expected?

## Key design choice
The model does not know who is shooting. It rates the **shot**, not the shooter. That separates two things:
- **Shot quality / selection:** the average expected FG% of a player's attempts.
- **Shot-making:** actual FG% minus expected FG%.

## Results
**Out-of-time test (2024-25, 218,926 shots the model never saw):**

| | Validation (random split) | 2024-25 out-of-time |
|---|---|---|
| Log loss | 0.6404 | 0.6416 |
| AUC | 0.6552 | 0.6526 |
| Average predicted FG% | n/a | 46.58% |
| Actual FG% | n/a | 46.84% |

- **Gradient boosting beat the logistic regression baseline** on validation log loss (0.6404 vs 0.6470), AUC (0.6552 vs 0.6476), and calibration, with only a small gap between training and validation scores (0.6386 vs 0.6404 log loss).
- **The model carries over to a new season.** Log loss and AUC on 2024-25 are slightly worse than on validation, only in the third decimal place, even though the shot mix shifted (more threes).
- **Calibration:** when the model says a shot goes in 40% of the time, about 40% of those shots go in. The points sit close to the diagonal across the whole range of predictions.
- **AUC is modest** (about 0.65). That is expected without defender distance, and with a model that deliberately ignores who is shooting.
- **The model underpredicts the league by about 0.26 percentage points** (46.58% predicted vs 46.84% actual, roughly 580 makes out of 218,926 shots). I did not investigate the cause. Average shot-making values are shifted slightly upward as a result (the average among qualified players is +0.13 points).

![Calibration on 2024-25](charts/calibration_2025.png)

### Leaderboards (2024-25, minimum 300 shots; 276 of 566 players qualify)
**Shot-making** (actual FG% minus expected FG%), top 5:

| Player | Shots | FG% | Expected FG% | Shot-making (pts) |
|---|---|---|---|---|
| Nikola Jokić | 1,340 | 58.5% | 46.9% | +11.6 |
| Ty Jerome | 614 | 52.0% | 43.1% | +8.9 |
| Kevin Durant | 1,124 | 52.7% | 43.9% | +8.7 |
| Payton Pritchard | 858 | 47.7% | 39.7% | +7.9 |
| Brandon Clarke | 380 | 62.1% | 54.3% | +7.8 |

**Shot quality** (average expected FG% of a player's attempts), top 5:

| Player | Shots | FG% | Expected FG% | Shot-making (pts) |
|---|---|---|---|---|
| Rudy Gobert | 510 | 66.9% | 71.9% | -5.1 |
| Jalen Duren | 546 | 69.2% | 68.4% | +0.9 |
| Daniel Gafford | 403 | 70.2% | 66.2% | +4.0 |
| Jarrett Allen | 640 | 70.6% | 64.5% | +6.1 |
| Clint Capela | 390 | 55.9% | 64.3% | -8.4 |

The top 10 of each list is in `notebooks/03_model.ipynb`. The shot-quality list is made up of big men who take most of their shots near the rim.

**How to read these numbers:**
- **Noise:** a player's FG% has a standard error of roughly sqrt(p(1-p)/n), about 1.3 points for 1,340 shots and about 2.7 points for 343 shots. Jokić's +11.6 is far outside that noise. Gaps of +7 for players near the 300-shot cutoff are only a few standard errors, and that estimate ignores the model's own error.
- **Selection:** the top 10 out of 276 players includes some luck as well as skill. I have not tested whether these rankings carry over to another season.
- **Negative values are not a verdict on a player.** The model sees no defender or game context, so a negative shot-making value only means "below expectation given these inputs".

![Nikola Jokić shot chart, 2024-25](charts/shot_chart_jokic.png)

## Data
- **Source:** shot-level data from NBA.com, via the public dataset [DomSamangy/NBA_Shots_04_25](https://github.com/DomSamangy/NBA_Shots_04_25) (regular season, one row per shot, makes and misses). See that repository for its terms. The raw files are not committed here.
- **Seasons used:** 2021-22, 2022-23, 2023-24 (training) and 2024-25 (out-of-time test). I limited training to recent seasons because shot selection changes over time (for example, threes are about 39% of attempts in the training seasons and 42.0% in 2024-25).
- **Why not the NBA API directly:** I first tried `nba_api` (`ShotChartDetail`). Requests to `stats.nba.com` and `cdn.nba.com` timed out or were denied from my network, so I switched to the public dataset. The attempt is documented in `notebooks/01_pull_shots.ipynb`.
- **Size after cleaning:** 870,091 shots.

### Data cleaning (`notebooks/01_pull_shots.ipynb`)
- **Coordinates:** the shot coordinates were in different units across season files (2021-22 was ten times smaller than the other three) and the hoop sat at a different position on the `LOC_Y` axis. I measured the hoop position from the data, converted everything to feet with the hoop at the origin, and checked the result against the recorded shot distance (median absolute error about 0.48 ft in every season).
- Dropped 41 exact duplicate rows.
- Dropped 2,038 shots over 40 ft (0.23% of rows). These look like end-of-period heaves rather than shot-selection decisions, though I did not test that.
- Grouped overtime periods into one value, and parsed game dates.

## Exploratory findings (`notebooks/02_eda_features.ipynb`)
- **League FG%** is stable by season, between 46.2% and 47.6%.
- **By zone:** restricted area 66.2%; corner threes about 38.5%; above-the-break threes 35.4%; paint outside the restricted area 43.9%; mid-range 41.5%.
- **By distance:** FG% falls from about 76% at 0 ft to about 44% at 4 ft, holds near 42-45% from 5 to 15 ft, then declines steadily.
- **2s vs 3s:** twos go in 54.3% of the time and threes 36.2%, which works out to about 1.09 points per shot for each. FG% alone cannot compare 2s and 3s, so v2 uses expected points.
- **Shot mix shift:** threes are about 39% of attempts in the training seasons and 42.0% in 2024-25, so the test season has a different shot mix.
- **Clock:** FG% is 33.1% in the last 5 seconds of a period against 47.3% otherwise. Overtime FG% is 42.4%.

## Method (`notebooks/03_model.ipynb`)
**Features and leakage.** Each candidate column was checked against one test: is it known when the shot goes up?
- **Used (24 model inputs after encoding):** shot distance, court location in feet, period, seconds left in the period, shot zone, shot type (2PT/3PT), and shot style (`action_type`, grouped into 11 families such as dunk, layup, pull-up, step-back).
- **Excluded as leakage:** the outcome columns. `event_type` is a one-to-one text copy of the target (checked on the 2021-22 and 2024-25 files).
- **Excluded by design:** player, team, position, and home/away columns.

**Splits.**
- **Time split:** 2021-22 to 2023-24 for training and 2024-25 held out. The held-out season was not used for any modeling choice.
- **Validation split:** a random 80/20 split inside the training pool, used to compare models.

**Models.**
- **Baseline:** logistic regression (numeric features standardized).
- **Final:** gradient boosting (`HistGradientBoostingClassifier`, default settings), refit on the full training pool before scoring 2024-25.

**Metrics.** Log loss, AUC, and calibration plots. Log loss and calibration matter most here, because the leaderboards use the predicted probabilities directly.

## Reproduce
1. Download `NBA_2022_Shots.csv` to `NBA_2025_Shots.csv` from the dataset linked above into `data/`.
2. Run `notebooks/01_pull_shots.ipynb`, then `02_eda_features.ipynb`, then `03_model.ipynb`, each top to bottom. Notebook 01 writes `data/shots_2022_2025.parquet`.
3. Requirements are in the repo's `requirements.txt` (the model also needs `scikit-learn`).

## Limitations
- **Average-player baseline:** a midrange jumper is a good shot for Curry and a bad one for Gobert. The model rates every shot as if an average player took it.
- **No defender data:** public shot data doesn't include defender distance, so a wide-open shot and a contested one from the same spot get the same rating. This is the main reason AUC is modest.
- **Shot style carries some shooter information:** `action_type` values like pullup and step-back describe how a shot was created, which partly reflects the shooter's skill.
- **Default model settings:** gradient boosting was not tuned.
- **Optimistic validation:** the random validation split puts shots from the same games and players on both sides, so validation scores can be slightly optimistic. The out-of-time test is the cleaner estimate.
- **Underprediction:** the model runs about 0.26 points low on 2024-25, and I did not investigate why.
- **Point estimates only:** leaderboard values have no uncertainty intervals and are noisy for players near the 300-shot cutoff.
- **Data ends at 2024-25,** so the leaderboards are one season behind the live season.
- **Third-party data:** the dataset is a community copy of NBA.com data. I checked it for internal consistency (coordinates against distance, duplicates, nulls, label agreement), but I did not compare it against the NBA's own feed.

## Next steps (v2)
- **Player-adjusted shot quality:** shrink each player's zone-level FG% toward the league average based on sample size (Bayesian-style), so a midrange jumper is rated differently for Curry and Gobert.
- **Expected points:** multiply make probability by shot value (2 or 3) to compare shot quality across 2s and 3s.
- **Uncertainty:** add intervals to the leaderboards, for example with a bootstrap.
- **Tuning:** tune the gradient boosting model, and score the current season once its shot data is available.
