# Data and output dictionary

## Partitions

| File | Role | Target years | Rows |
|---|---|---|---:|
| `data/train_2015_2020.csv` | Model estimation and preprocessing | 2015–2020 | 105,168 |
| `data/test_2021.csv` | First part of the combined test period | 2021 | 17,520 |
| `data/test_2022.csv` | Second part of the combined test period | 2022 | 17,520 |

The delivered source boundaries are preserved; training starts January 2, 2015. Splits follow the target timestamp, not the predictor timestamp. Each model-matrix row corresponds to the same row of its source CSV.

## Model predictors, in order

| Column | Meaning |
|---|---|
| `temperature_2m` | Air temperature |
| `relative_humidity_2m` | Relative humidity |
| `dew_point_2m` | Dew point |
| `precipitation` | Precipitation |
| `surface_pressure` | Surface pressure |
| `cloud_cover` | Cloud cover |
| `wind_speed_10m` | Wind speed |
| `wind_gusts_10m` | Wind gusts |
| `soil_temperature_0_to_7cm` | Soil temperature |
| `soil_moisture_0_to_7cm` | Soil moisture |
| `outage_lag_log` | Natural log of one plus current-hour outage count |

Weather units and timestamp interval semantics remain unverified. The original columns are retained without assigning inferred units.

## Identifiers, target, and audit columns

| Column | Use |
|---|---|
| `row_id` | Unique row identifier used for alignment |
| `county` | `DC` or `New_Castle`; selects the independent county fit |
| `predictor_timestamp` | Current-hour timestamp |
| `target_timestamp` | Next-hour timestamp; exactly one hour later |
| `target_next_hour` | Nonnegative integer response; missing outage records are represented as zero |
| `outage_lag_raw` | Current-hour outage count; persistence prediction |
| `target_observed` | Audit flag for whether the target was originally recorded; never selects modeling/scoring rows and is not a predictor |
| `train_eligible` | Partition bookkeeping; all training rows are 1; not a predictor |

Any additional metadata columns in the source tables are excluded from the model. `models/predictors.json` is the authoritative ordered feature list.

## Main output tables

- `test_metrics.csv`: combined 2021–2022, 2021-only, and 2022-only metrics for both counties and their combined rows; 27 comparisons.
- `test_predictions.csv`: 35,040 aligned observations, predictive means and medians, persistence predictions, and Bayesian predictive log densities.
- `mcmc_diagnostics.csv`: three fits, each with four chains and 4,000 posterior draws.
- `posterior_summary.csv`: parameter means, medians, standard deviations, and 95% credible intervals.
- `county_coefficient_differences.csv`: D.C. minus New Castle contrasts on the common standardized scale.
- `severity_metrics.csv`: retrospective error by actual future outage severity; severity is never used as a predictor.

`global_prediction` and `county_specific_prediction` are predictive means. `global_median` and `county_specific_median` are medians of the full predictive mixture, not medians of coefficient draws. `phi` uses variance μ + μ²/phi; `alpha = 1/phi` is its reciprocal. In coefficient CSVs, `beta.1` through `beta.11` follow the predictor order above.
