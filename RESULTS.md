# Final Bayesian NB2 Power Outage Analysis

## Design
Three independent Bayesian NB2 fits were rerun on all training rows: one global fit and separate D.C. and New Castle fits. The global strategy and the combined county-specific strategy are compared. Training targets are from 2015–2020; testing targets are from 2021–2022. All rows, including zero-filled targets, enter fitting and evaluation. Every model uses exactly 11 predictors: ten weather variables and log1p current-hour outages; no observation or missingness indicator is included. MAE uses the predictive median; MAE_mean retains the original mean-based comparison. The test is retrospective because both years were previously examined.

## Combined 2021–2022 test performance
| period    | county   | strategy                     |     n |     MSE |    RMSE |     MAE |   MAE_mean |     R2 |   avg_posterior_predictive_log_likelihood |
|:----------|:---------|:-----------------------------|------:|--------:|--------:|--------:|-----------:|-------:|------------------------------------------:|
| 2021–2022 | Combined | Global Bayesian NB2          | 35040 | 96654.5 | 310.893 | 65.6178 |    76.2305 | 0.2537 |                                   -4.119  |
| 2021–2022 | Combined | County-specific Bayesian NB2 | 35040 | 97552   | 312.333 | 65.5525 |    75.7273 | 0.2468 |                                   -4.1052 |
| 2021–2022 | Combined | Persistence                  | 35040 | 94944.2 | 308.13  | 48.4445 |    48.4445 | 0.2669 |                                  nan      |

## County-level test performance
| period    | county     | strategy                     |     n |      MSE |    RMSE |     MAE |   MAE_mean |     R2 |   avg_posterior_predictive_log_likelihood |
|:----------|:-----------|:-----------------------------|------:|---------:|--------:|--------:|-----------:|-------:|------------------------------------------:|
| 2021–2022 | DC         | Global Bayesian NB2          | 17520 | 142484   | 377.47  | 74.6257 |    82.8634 | 0.2394 |                                   -3.9418 |
| 2021–2022 | DC         | County-specific Bayesian NB2 | 17520 | 144841   | 380.58  | 76.1042 |    84.6809 | 0.2268 |                                   -3.9491 |
| 2021–2022 | DC         | Persistence                  | 17520 | 134837   | 367.201 | 53.4581 |    53.4581 | 0.2802 |                                  nan      |
| 2021–2022 | New_Castle | Global Bayesian NB2          | 17520 |  50825.5 | 225.445 | 56.6099 |    69.5976 | 0.2897 |                                   -4.2962 |
| 2021–2022 | New_Castle | County-specific Bayesian NB2 | 17520 |  50262.6 | 224.193 | 55.0007 |    66.7738 | 0.2976 |                                   -4.2612 |
| 2021–2022 | New_Castle | Persistence                  | 17520 |  55051.5 | 234.631 | 43.4308 |    43.4308 | 0.2306 |                                  nan      |

## Supplementary year-specific diagnostics
|   period | county   | strategy                     |     n |      MSE |    RMSE |     MAE |   MAE_mean |     R2 |   avg_posterior_predictive_log_likelihood |
|---------:|:---------|:-----------------------------|------:|---------:|--------:|--------:|-----------:|-------:|------------------------------------------:|
|     2021 | Combined | Global Bayesian NB2          | 17520 |  78113.5 | 279.488 | 70.1862 |    80.5606 | 0.2899 |                                   -4.28   |
|     2021 | Combined | County-specific Bayesian NB2 | 17520 |  77290.1 | 278.011 | 70.3182 |    80.0105 | 0.2974 |                                   -4.2647 |
|     2021 | Combined | Persistence                  | 17520 |  78573.8 | 280.31  | 52.8685 |    52.8685 | 0.2857 |                                  nan      |
|     2022 | Combined | Global Bayesian NB2          | 17520 | 115196   | 339.405 | 61.0494 |    71.9004 | 0.2268 |                                   -3.9581 |
|     2022 | Combined | County-specific Bayesian NB2 | 17520 | 117814   | 343.24  | 60.7868 |    71.4442 | 0.2092 |                                   -3.9456 |
|     2022 | Combined | Persistence                  | 17520 | 111314   | 333.638 | 44.0204 |    44.0204 | 0.2528 |                                  nan      |

## Posterior diagnostics
| fit        | source_model   |   training_rows |   chains |   posterior_draws |   sampling_seconds |   max_rhat |   min_ess_bulk |   min_ess_tail |   divergences |   treedepth_warnings | diagnostics_pass   |
|:-----------|:---------------|----------------:|---------:|------------------:|-------------------:|-----------:|---------------:|---------------:|--------------:|---------------------:|:-------------------|
| Global     | M6             |          105168 |        4 |              4000 |            4051.53 |     1.0034 |        1653.63 |        2080.11 |             0 |                    0 | True               |
| DC         | M8             |           52584 |        4 |              4000 |            2114.63 |     1.003  |        1717.35 |        2169.4  |             0 |                    0 | True               |
| New_Castle | M8             |           52584 |        4 |              4000 |            2512.12 |     1.0034 |        1687.84 |        2076.91 |             0 |                    0 | True               |

## Retrospective severity diagnostics
| county   | severity   | strategy                     |     n |     RMSE |      MAE |   MAE_mean |   mean_error_prediction_minus_actual |
|:---------|:-----------|:-----------------------------|------:|---------:|---------:|-----------:|-------------------------------------:|
| Combined | ≤100       | Global Bayesian NB2          | 30472 |   70.576 |   10.069 |     43.342 |                               42.081 |
| Combined | ≤100       | County-specific Bayesian NB2 | 30472 |   70.629 |   10.019 |     42.598 |                               41.273 |
| Combined | 101–1000   | Global Bayesian NB2          |  4103 |  216.616 |  246.005 |    139.681 |                              -56.623 |
| Combined | 101–1000   | County-specific Bayesian NB2 |  4103 |  225.434 |  246.246 |    141.727 |                              -57.184 |
| Combined | >1000      | Global Bayesian NB2          |   465 | 2557.92  | 2114.09  |   1671.58  |                            -1664.14  |
| Combined | >1000      | County-specific Bayesian NB2 |   465 | 2564.31  | 2110.32  |   1664.38  |                            -1643.62  |

## Interpretation
On the pooled 2021–2022 zero-inclusive test rows, the global Bayesian NB2 strategy has the lower RMSE (310.893 versus 312.333); persistence RMSE is 308.130. County-specific minus global RMSE is -1.252 in New Castle and +3.111 in D.C. Large-event errors are reported separately in the severity table. The county coefficient contrasts should be read separately from predictive performance. These results are retrospective and do not establish real-time forecast availability or causal effects.

7 of 11 predictor difference intervals exclude zero. See `results/tables/county_coefficient_differences.csv` for posterior means, intervals, and P(D.C. > New Castle). The coefficients are conditional associations on one shared standardized scale.

## Limitations
New fit status files include input hashes. Missing outage records are assumed zero. Weather units, timestamp interval meaning, and forecast-time availability remain unverified. Results are retrospective and cover only two counties. Severity groups use true future outcomes only for diagnosis, never as predictors.

## Reproduction
Run `python run_all.py` to regenerate this report using the saved posterior draws. Only `python run_all.py --refit` launches preprocessing and MCMC. The main notebook is `Analysis.ipynb`; `Analysis.html` provides a read-only view without Python. Data are in `data/`, fitted models in `models/`, tables in `results/tables/`, and figures in `results/figures/`. Source hashes are in `results/source_manifest.json`. Reports are written at the project root and numerical outputs under `results/`.
