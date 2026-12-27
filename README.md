# Forecasting hourly bike rentals one day ahead

Can a rental team plan tomorrow’s workload more accurately than by copying the same hour last week? On the final 112 days of the ISLP Bikeshare dataset, gradient boosting reduced mean absolute error by **29.7%**, from 51.77 to 36.41 rentals per observed hour. It beat the baseline on **75 of 112 days**.

[Download the interactive dashboard](https://github.com/Harmeetkalda/bike-demand-forecasting/raw/refs/heads/main/index.html) and open it in a browser. Select a window to compare hourly demand, prediction errors and days won. It works offline.

## Results

Each row compares the same observed hours. Lower mean absolute error (MAE) is better.

| Days | Last week MAE | Model MAE | Error reduction |
|---|---:|---:|---:|
| 254–281 | 59.13 | 35.21 | 40.4% |
| 282–309 | 53.88 | 38.38 | 28.8% |
| 310–337 | 46.82 | 34.63 | 26.0% |
| 338–365 | 47.25 | 37.40 | 20.9% |
| **All 2,682 hours** | **51.77** | **36.41** | **29.7%** |

The advantage narrowed in successive windows. On day 266 at 17:00, the model forecast about 490 rentals against 99 observed. Both approaches overestimated demand that hour. Before using this for staffing, I would test whether weather forecasts available at prediction time improve these large misses.

## How the backtest works

1. [SQL](features.sql) joins observations by day and hour. The file contains 8,645 observations across 365 days. A seven-day lag means the same hour seven calendar days earlier, even if some intervening rows are missing.
2. [Python](forecast.py) fits a histogram-based gradient boosting regressor on earlier days and refits it every 28 days. Each morning, the model can use the previous day's actual counts. This simulates 112 day-ahead forecasts, not one forecast made 112 days in advance.
3. Inputs include calendar flags, yesterday's and last week's demand, and rolling averages for the same hour. Actual target-day weather and the casual and registered counts are excluded. Those two counts sum to the target.
4. The baseline uses last week's count. Missing lags fall back to the previous seven days' same-hour mean and then the same weekday over four weeks. Missing targets are excluded, never treated as zero.
5. [Tests](test_forecast.py) check forecast coverage, missing-hour alignment and whether changing current and future targets alters a day's features.

The prediction is for system-wide rentals. Station stock, unmet demand and future years are outside this evaluation. Results describe this historical backtest only.

## Reproduce locally

Use Python 3.12 in a fresh virtual environment. Only the packaged CSV is needed from ISLP, so its optional modelling stack can be skipped.

```sh
python -m pip install -r requirements.txt
python -m pip install --no-deps ISLP==0.4.0
python -m unittest -v
python forecast.py
```

Open the regenerated index.html. The dashboard embeds aggregated figures and needs no server. The raw data is not committed.

## Data credit

[ISLP Bikeshare](https://islp.readthedocs.io/en/stable/datasets/Bikeshare.html), using Capital Bikeshare observations. Original source: Hadi Fanaee-T, [Bike Sharing Dataset](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository. The code uses the 365-day extract packaged with ISLP 0.4.0.
