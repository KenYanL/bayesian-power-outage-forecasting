# Bayesian NB2 Power Outage Analysis — Final Delivery

This package compares a global Bayesian negative binomial regression with two independently fitted county regressions for next-hour outages in D.C. and New Castle. It contains the completed analysis, all 12 posterior chains, prediction tables, figures, and reproduction code. Input datasets are not included in this GitHub repository.

## Start here

1. Open [Analysis.ipynb](Analysis.ipynb), the main analysis notebook, to view the executed code, tables, and all nine figures directly on GitHub.
2. Download [Analysis.html](Analysis.html) and open it in a browser to read the completed report without running Python. GitHub does not render this HTML report as a website.
3. Read [RESULTS.md](RESULTS.md) for the concise numerical findings.

The saved notebook and HTML report can be read without the input datasets or a new model fit. Figure 09 compares the Global NB2 predictive median, predictive mean, and persistence MAE across four observed next-hour outage groups.

| Location | Contents |
|---|---|
| `data/` (not included) | Required local input datasets and standardized model matrices; supplied separately |
| `models/` | Ordered predictors, fitted preprocessing, Stan source, accepted posterior chains, diagnostics, and verified prediction caches |
| `results/tables/` | Test metrics, row-level predictions, posterior summaries, county contrasts, and severity diagnostics |
| `results/figures/` | Nine final PNG figures |
| `src/` | Data preparation, model fitting, predictive summaries, and notebook execution |
| `documentation/` | Data dictionary, analysis specification, row audit, and environment information |

## Fixed analysis specification

- **Training:** 2015–2020 target timestamps; 105,168 rows.
- **Testing:** 2021–2022 target timestamps; 35,040 rows, evaluated together. The two test files are storage partitions, not a validation/test model-selection split.
- **Target:** next-hour maximum customers without power, `target_next_hour`.
- **Inputs:** exactly ten weather variables and `outage_lag_log = log(1 + current-hour outage count)`, plus an intercept. No observation flag, missingness flag, time variable, or census variable is a predictor.
- **Zero treatment:** missing outage records represented in the provided county-hour data are treated as zero; all supplied rows enter fitting and evaluation. Missing weather values use training medians.
- **Preprocessing:** median imputation and standardization are fitted on the pooled training rows only. Both county models use this same scale.
- **Models:** one global fit and independent D.C. and New Castle fits; no hierarchical partial pooling.
- **MCMC:** four chains per fit, each with 1,000 warmup and 1,000 posterior iterations; seed 5870, adapt_delta 0.95, max_treedepth 12.
- **Scoring:** RMSE and R² use posterior predictive means. MAE uses the full posterior predictive mixture median. `MAE_mean` retains mean-based MAE.

| Strategy | Combined test RMSE | MAE, predictive median | R² |
|---|---:|---:|---:|
| Global NB2 | 310.893 | 65.618 | 0.2537 |
| County-specific NB2 | 312.333 | 65.552 | 0.2468 |
| Persistence | 308.130 | 48.444 | 0.2669 |

All three fits pass the stated diagnostics: maximum R-hat < 1.004, minimum bulk ESS > 1,650, and zero divergences or maximum-tree-depth hits. Persistence performs best on the combined RMSE and MAE. County-specific estimation does not improve combined RMSE over the global NB2 fit.

## Regenerate reports from saved fits

Input data are distributed separately and are intentionally omitted from this repository. To regenerate the analysis, restore the following files from the project data package under `data/`:

- `train_2015_2020.csv`
- `test_2021.csv`
- `test_2022.csv`
- `model_matrices/X_train.csv`
- `model_matrices/X_test_2021.csv`
- `model_matrices/X_test_2022.csv`

See [documentation/DATA_DICTIONARY.md](documentation/DATA_DICTIONARY.md) for the schema. Running the commands below without these inputs will fail. The included posterior draws and prediction caches do not replace the required input datasets.

After restoring the data, run from this folder using Python 3.12:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py
```

On Windows, activate with `.venv\Scripts\activate`. The default command regenerates the notebook, HTML, tables, and figures using the included draws; it does **not** launch MCMC. Prediction caches are checked against the code, posterior draws, and evaluation data and recomputed if these change.

## Optional full refit

```sh
python -m pip install -r requirements-training.txt
python -c "import cmdstanpy; cmdstanpy.install_cmdstan(version='2.40.0')"
python run_all.py --refit
```

CmdStan compilation requires a C++ toolchain. An existing CmdStan installation may instead be selected using `CMDSTAN`. Only portable Stan source is included; no machine-specific executable is shipped. A full refit overwrites preprocessing, accepted-fit status files, and report outputs, so use a copy of the delivered folder to preserve the original results. It starts six chains concurrently and may take tens of minutes. MCMC diagnostics must pass before the report is generated.

The delivered chain diagnostics were computed with R `posterior` 1.7.0; the source is `src/diagnostics.R`. Ordinary report regeneration requires no R installation. `sampling_seconds` is the sum of elapsed job times across four chains, not parallel wall-clock duration.

## Interpretation and scope

Missing outage records are assumed to mean zero; this is not confirmation of no outage. Weather units, interval conventions, and availability at forecast time have not been independently verified. Test years were previously examined, so evaluation is retrospective. Coefficients describe conditional associations rather than causal effects. The package begins with the supplied county-hour datasets; it does not recreate the upstream raw-data download and merge.

`results/source_manifest.json` records input and source hashes. `documentation/PACKAGE_SHA256.json` describes the original complete delivery, including separately supplied data; it is not an inventory of this GitHub repository and will differ after documentation edits or regenerated reports.
