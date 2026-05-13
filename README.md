# FH Screener Microsimulation

Standalone Python implementation of a familial hypercholesterolaemia (FH) population, inheritance, screening, and economic evaluation microsimulation.

## What This Is

This repository refactors work from `FH_Screener.ipynb` and thesis chapters in `2025PageCPhD-127-243.pdf`. The supervisor request was to remove the notebook/web-app prototype layer, preserve the scientifically useful model logic, and make the work reproducible for a researcher who has not seen the project before.

The refactored code implements:

- a demographic microsimulation with individual records, family IDs, couple IDs, parent links, births, deaths, mate selection, and FH status;
- autosomal dominant FH inheritance with explicit configurable probabilities;
- relationship tracing up to third-degree relatives;
- screening strategies for universal screening of 1-2-year-olds and FAMCAT2/EHR screening of 18-39-year-olds;
- cascade testing of relatives;
- annual and cumulative detection, missed cases, diagnostic classification counts, and cost/QALY columns;
- command-line scripts, tests, and documentation.

The original notebook is untouched and is not required to run the new package.

## Repository Structure

```text
fh_screener/                 Python package
  config.py                  Dataclass configuration and YAML/JSON loading
  schemas.py                 Individual schema
  distributions.py           Birth and mortality distributions
  population.py              Population microsimulation
  family.py                  Relationship tracing
  fh_inheritance.py          FH inheritance and seeding
  screening.py               Screening and cascade testing
  economics.py               Cost/QALY calculations
  validation.py              Prevalence validation reports
  simulation.py              High-level helpers
  io.py                      CSV input/output
  cli.py                     CLI functions used by scripts
scripts/                     Runnable workflows
configs/                     Default and example YAML configs
tests/                       Pytest tests
docs/                        Model documentation and reports
outputs/example/             Small generated example outputs
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For editable package use:

```bash
pip install -e ".[test]"
```

## Run Tests

```bash
pytest
```

## Run a Small Example

`configs/example.yaml` uses a small population and intentionally enriched FH prevalence so the demonstration finishes quickly and usually produces visible FH/cascade outputs. Use `configs/default.yaml` for the thesis-style 1-in-250 prevalence.

```bash
python scripts/run_population_simulation.py \
  --config configs/example.yaml \
  --output outputs/example/population.csv \
  --snapshot-output outputs/example/population_snapshot.csv

python scripts/run_screening_simulation.py \
  --config configs/example.yaml \
  --population outputs/example/population.csv \
  --strategy universal_child \
  --output outputs/example/universal_child_results.csv

python scripts/run_validation.py \
  --config configs/example.yaml \
  --population outputs/example/population.csv \
  --year 30 \
  --output outputs/example/validation_report.md
```

## Run the Default Simulation

```bash
python scripts/run_population_simulation.py \
  --config configs/default.yaml \
  --output outputs/population.csv \
  --snapshot-output outputs/population_snapshot.csv

python scripts/run_screening_simulation.py \
  --config configs/default.yaml \
  --population outputs/population.csv \
  --strategy universal_child \
  --output outputs/universal_child_results.csv

python scripts/run_screening_simulation.py \
  --config configs/default.yaml \
  --population outputs/population.csv \
  --strategy famcat2 \
  --output outputs/famcat2_results.csv
```

`scripts/reproduce_results.py` runs a compact end-to-end workflow. It does not yet claim to reproduce every thesis figure because original source data tables and widget-entered economic values were not present as standalone data files.

## Modify Parameters

Edit `configs/default.yaml` or copy it to a new file. Important parameters include:

- initial population size and age range;
- start year, burn-in period, and total simulation years;
- fertility age range, age-difference limits, childlessness, and TPFR;
- mortality distribution parameters for general and FH populations;
- FH seeding prevalence and inheritance probabilities;
- screening age bands, participation, sensitivity, specificity, and cascade degree;
- screening/genetic test costs, treatment costs, QALY assumptions, and discounting.

All parameters are documented in [docs/PARAMETERS.md](docs/PARAMETERS.md).

## Individual Record Schema

Each individual has:

| Field | Meaning |
|---|---|
| `family_id` | Progenitor family line inherited by descendants |
| `birth_year` | Simulated year of birth |
| `birth_order` | Order among siblings in a parental couple |
| `personal_id` | Unique individual identifier |
| `couple_id` | Identifier shared by spouses/partners |
| `parental_couple_id` | Couple ID of the parents |
| `fh_status` | `0` no FH, `1` heterozygous FH, `2` homozygous FH |
| `death_year` | Simulated year of death |
| `sex` | `F` or `M` |
| `mother_id`, `father_id` | Explicit parent links added during refactoring |

The first eight fields preserve the notebook/thesis tuple schema; sex and parent IDs are added for clarity and robust tracing.

## Model Summary

The population model initialises unrelated progenitors aged 0-44, seeds FH at approximately 1 in 250, assigns mortality, matches eligible couples, simulates births, propagates FH inheritance, and stores individual-level records. The default burn-in is 200 years.

Screening strategies select eligible index cases by age and year, apply participation and test sensitivity/specificity, identify relatives of true positive index cases up to the configured degree, genetically test relatives, and avoid double-counting detected people across years.

Economic columns are produced, but cost and QALY defaults are zero because the notebook used interactive widget values and the repository does not contain a stable source table for those inputs. Fill these in through `configs/default.yaml` before interpreting cost-effectiveness results.

## Known Limitations

- The thesis PDF gives model assumptions, but the repository does not include the original NISRA input tables.
- The notebook code is nested inside an `ipywidgets` prototype; some values were widget state rather than durable data.
- The refactored population model is a clean, auditable implementation of the described logic, not a byte-for-byte execution of the notebook.
- Full reproduction of thesis figures requires confirming source datasets, final parameter values, and economic inputs.

## Troubleshooting

- `ModuleNotFoundError: fh_screener`: run commands from the repository root or install with `pip install -e .`.
- `yaml` import errors: install dependencies with `pip install -r requirements.txt`.
- Empty screening outputs: check `screening_start_year`, age bands, population size, and whether the population file covers the screening years.
- Zero ICER/cost per QALY: configure economics values; defaults are placeholders.

## Further Reading

- [docs/MODEL_OVERVIEW.md](docs/MODEL_OVERVIEW.md)
- [docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md)
- [docs/REFACTORING_REPORT.md](docs/REFACTORING_REPORT.md)
- [docs/PAPER_DRAFT.md](docs/PAPER_DRAFT.md)
