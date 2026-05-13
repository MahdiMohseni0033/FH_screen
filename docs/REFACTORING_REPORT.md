# Refactoring Report

## Summary

I inspected the repository, which contained only two source files: `2025PageCPhD-127-243.pdf` and `FH_Screener.ipynb`. I created a standalone Python project that extracts the demographic population model, FH inheritance, family tracing, screening strategies, cascade testing, validation, and economic-output scaffolding from the thesis/notebook material.

## Files Created

- `fh_screener/`: reusable Python package.
- `scripts/`: command-line workflows for population simulation, screening, validation, and compact reproduction.
- `configs/`: default and small example YAML configuration.
- `tests/`: pytest tests for configuration, inheritance, population, family links, screening, and economics.
- `docs/`: model overview, assumptions, parameters, this report, and a paper draft.
- `README.md`, `requirements.txt`, and `pyproject.toml`.

## What Was Extracted

The useful notebook logic included:

- the eight-field individual tuple schema;
- seeded FH prevalence of approximately 1 in 250;
- Gaussian-style fertility and mortality parameterisation;
- childlessness/fertility parameter values including `N = 1.648`;
- FH inheritance rules;
- family relationship logic using family, couple, and parental couple identifiers;
- screening age bands for universal child screening and FAMCAT2;
- sensitivity/specificity classification;
- cascade testing through first-, second-, and third-degree relatives;
- age-bracket cost and QALY calculation structure.

## What Was Removed

The notebook was largely an `ipywidgets` prototype. I removed:

- widget construction and callbacks;
- notebook display code;
- Plotly/Matplotlib UI dashboards;
- repeated commented plotting blocks;
- global widget state;
- monolithic nested functions inside `show_home()`;
- web-app pages such as home, contact, publications, algorithms, and help.

## Organisation

The new implementation is modular:

- `config.py` centralises parameters.
- `population.py` handles initialisation, mate selection, births, deaths, and snapshots.
- `family.py` handles relatives.
- `fh_inheritance.py` handles inheritance probabilities.
- `screening.py` handles index screening and cascade testing.
- `economics.py` adds cost/QALY columns.
- `validation.py` creates prevalence reports.

## How To Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run a small example:

```bash
python scripts/run_population_simulation.py --config configs/example.yaml --output outputs/example/population.csv --snapshot-output outputs/example/population_snapshot.csv
python scripts/run_screening_simulation.py --config configs/example.yaml --population outputs/example/population.csv --strategy universal_child --output outputs/example/universal_child_results.csv
python scripts/run_validation.py --config configs/example.yaml --population outputs/example/population.csv --year 30 --output outputs/example/validation_report.md
```

Run tests:

```bash
pytest
```

## Clarified Assumptions

The new code preserves the original tuple fields and adds sex plus parent IDs for clarity. Siblings are treated as first-degree relatives, as described in the screening chapter. Spouses are traceable but are not blood relatives for cascade testing. Economic values default to zero because final widget-entered costs and QALYs were not available as durable data.

## Inconsistencies Or Risks Found

- The notebook stores nearly all code inside one `show_home()` function and relies on global/widget state.
- The notebook imports UI and plotting libraries twice and contains extensive commented/duplicated plotting code.
- The notebook uses tuple indices heavily, making relationship and economic logic hard to audit.
- Economic values are pulled from widgets, not from a source table.
- The original data files used for census, fertility, mortality, and regional results are absent from the repository.

## Reproducibility Status

The refactored code can run without the notebook and includes tests plus a small example workflow. It should be treated as a first clean implementation of the model specification, not yet a full reproduction of thesis figures. Full reproduction requires the original input data, final calibrated parameters, and economic values.

## Difficulty And Next Steps

The task is moderately difficult scientifically because the notebook mixes UI, model logic, stochastic simulation, plotting, and economics in one cell. The main next steps are:

1. Add the original input datasets to `data/` and update config defaults from those sources.
2. Confirm final economic cost and QALY tables.
3. Calibrate the refactored model against thesis figures.
4. Add regional HSCT configurations.
5. Replace paper placeholders with reproduced tables and figures.
