# Model Overview

## Source Material

The repository originally contained `2025PageCPhD-127-243.pdf` and `FH_Screener.ipynb`. Chapter 4 describes the demographic microsimulation and FH inheritance. Chapter 5 describes screening strategies and cost-utility evaluation. The notebook contained model code inside an `ipywidgets` web-app prototype.

## Population Model

The refactored model initialises unrelated progenitors aged 0-44. Each person receives a family ID, birth year, birth order, personal ID, couple ID, parental couple ID, FH status, death year, sex, and explicit parent IDs. Mortality is sampled from configurable general or FH mortality distributions.

Each simulated year:

1. People alive in that year are identified.
2. Eligible unpartnered adults are considered for mate selection.
3. Candidate couples must satisfy reproductive-age and age-difference constraints.
4. Close relatives are excluded using family relationship tracing.
5. Births are simulated from the configured age-specific fertility distribution.
6. Children receive parent links, FH status by inheritance, birth order, and death year.

The default simulation runs for 230 years with screening beginning after a 200-year burn-in.

## FH Inheritance

FH status is coded as:

- `0`: no FH
- `1`: heterozygous FH
- `2`: homozygous FH

The initial population is seeded at 1 in 250. Inheritance probabilities are configurable and default to the thesis assumptions: 50% HeFH from one heterozygous parent; 25% HoFH, 50% HeFH, and 25% unaffected from two heterozygous parents.

## Family Tracing

The `family.py` module implements parents, children, siblings, spouses, first-degree relatives, grouped relatives by degree, and all relatives up to a degree. It uses explicit parent IDs where available and falls back to couple identifiers. Dead relatives can be included or excluded; screening excludes dead relatives by year.

## Screening

The screening framework supports:

- `UniversalChildScreening`: index cases aged 1-2 by default.
- `FAMCAT2Screening`: index cases aged 18-39 by default.
- `OpportunisticScreening`: available as a generic age-band strategy.

For each year, the model selects eligible index cases, applies participation, sensitivity, and specificity, identifies true/false positives and true/false negatives, cascade tests relatives of true positive index cases, and prevents double-counting of detected FH cases.

## Economics

The economic module calculates screening, genetic testing, false-positive follow-up, total costs, cumulative costs, cumulative QALYs, and cost per QALY. Because the repository did not include final cost/QALY tables, defaults are zero and must be supplied before interpreting ICER outputs.

## Validation

`validation.py` reports overall FH prevalence and FH prevalence among relatives of FH cases by degree. The target expectations are approximately 50%, 25%, and 12.5% for first-, second-, and third-degree relatives, subject to stochastic variation and the realised population structure.
